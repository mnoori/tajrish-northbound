// Run with node Tools/Pocket/TestHandling.mjs <mobile/dist> [survey] [wetLap]
import {readFileSync as read} from 'node:fs'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
const root=resolve(process.argv[2])
const long=process.argv.includes('survey')
globalThis.location={search:long?'?route=vanak':''}
globalThis.fetch=async name=>new Response(read(join(root,name)))
const {Drive,loadRoute,L,stops,caseFiles}=await import(pathToFileURL(join(root,'game','route.js')))
const {junction,signalArm}=await import(pathToFileURL(join(root,'game','layout.js')))
const road=await loadRoute()
const car=(s=11,id=1)=>new Drive(road).start('free',id,0,s)
const f=x=>+x.toFixed(4)
const record=(kind,params)=>console.log(JSON.stringify({kind,...params}))
const run=(g,seconds,fn=()=>{},early=()=>false)=>{
 for(let j=0;j<seconds*120;j++){
  fn(g,j)
  g.step(1/120)
  assert(Number.isFinite(g.v+g.yaw+g.travel+g.body.vx+g.body.vy+g.body.damage))
  if(early(g,j))break
 }
}
const launch=(g,v)=>{g.body.vx=g.body.c*v;g.body.vy=g.body.s*v;g.v=v}
for(const [s,en,fa,pic] of stops){
 assert(s>=0&&s<L&&fa&&en)
 const a=read(join(root,'atlas',pic+'.webp'))
 assert.equal(a.toString('ascii',8,12),'WEBP')
}
if(long){
 const meta=JSON.parse(read(join(root,'data/survey/meta.json'),'utf8'))
 for(const [file,digest] of Object.entries(meta.sha256)){
  assert.equal(digest,createHash('sha256').update(read(join(root,'data/survey',file))).digest('hex'),file)
 }
}
record('route',{long,L,samples:road.n+1,photos:stops.length})
// A stock car from spawn, no injected speed, pose, traffic or road state.
// Use only full travel digital steering and pedals. A kerb tap does not
// count. The struck car has to acquire momentum in the contact step.
let hit
for(const start of [160,105,78,0,32,53,118,126,162,213,255]){
 for(const len of [28,42,53,60,73,85,100,120,150]){
  const g=car()
  run(g,5,(z,t)=>z.input={gas:true,steer:t<start?0:t<start+len?1:t<start+2*len?-1:0},z=>z.crashes>0)
  const other=g.traffic.find(c=>c.loose&&c.parked)
  if(!other||g.body.damage<.045||other.body.damage<.02)continue
  const x=other.body.x,y=other.body.y,damage=g.body.damage
  run(g,.7,z=>z.input={brake:true})
  const shift=Math.hypot(other.body.x-x,other.body.y-y)
  if(shift<.18)continue
  hit={steerAtFrame:start,frames:len,other:other.model,moved:f(shift),ownDamage:f(damage),theirDamage:f(other.body.damage),crashes:g.crashes}
  assert(g.reset())
  assert.equal(g.body.damage,0)
  assert(g.body.crush.every(v=>v===0)&&!g.cruise&&g.v===0&&Math.abs(g.yaw)<1e-5)
  run(g,2,z=>z.input={gas:true})
  assert(g.v>1&&g.body.damage===0)
  break
 }
 if(hit)break
}
assert(hit,'No successful collision with a real parked car')
record('impactKeys',hit)
// Same spawn and traffic. Start the car at speed for a genuine moving-vs-moving hit.
{
 const g=car()
 launch(g,70/3.6)
 run(g,4,z=>z.input={gas:true},z=>z.crashes>0)
 const other=g.traffic.find(c=>c.loose&&!c.parked)
 assert(other&&other.body.damage>0&&g.body.damage>0,'Did not catch a moving car at the start')
 record('impactMoving',{time:f(g.time),ownDamage:f(g.body.damage),other:other.model,theirDamage:f(other.body.damage),otherSpeed:f(Math.hypot(other.body.vx,other.body.vy)*3.6)})
}
// Isolated downhill straight. Use the actual camber, terrain, tyre and brake code.
// Clear other cars only for this measurement. Full brake from 80 km/h to the
// first standstill, before the reverse latch. The same station for wet and dry.
let line
for(let s=240;s<1465;s+=5){
 if(s<745&&s>650)continue
 const delta=Math.abs(road.at(s).a-road.at(s+52).a)
 const score=delta+Math.abs(road.at(s).grade)*.45
 if(!line||line.score>score)line={s,score}
}
const dist=[]
for(const wet of [0,1]){
 const g=car(line.s)
 g.traffic.length=0;g.wet=wet;g.rain=!!wet
 launch(g,80/3.6)
 run(g,5,z=>z.input={brake:true},z=>z.v<=.025)
 assert(Math.abs(g.v)<.03&&!g.crashes&&!g.reverse)
 assert(g.travel>20&&g.travel<54)
 record('braking',{s:line.s,wet,distance:f(g.travel),seconds:f(g.time),grade:f(road.at(line.s).grade)})
 dist.push(g.travel)
}
assert(dist[1]>1.25*dist[0])
for(const id of [0,1,2]){
 for(const delay of [0,14,46]){
  const g=car(11,id);g.rain=true;g.wet=1
  run(g,delay)
  assert(g.reset(true))
  run(g,23,z=>z.input={steer:-1},z=>z.lesson==='finish'&&z.v<.05)
  assert(g.turns===1&&!g.crashes&&g.lesson==='finish'&&Math.abs(g.v)<.07&&Math.abs(g.yaw)<.17,'Wet turn '+id+' '+delay+' '+[g.turns,g.crashes,g.lesson,g.v,g.yaw])
  record('wetTurn',{id,delay,time:f(g.time-delay),s:f(g.s),speed:f(g.v),yawDeg:f(g.yaw*180/Math.PI)})
 }
}
if(long){
 for(const [i,p] of junction.entries()){
  const g=car(p-61)
  g.wet=1;g.rain=true
  g.time=i===0?17:40
  const t=g.time
  g.cruise=true
  let min=1e3,wait=0,entered=0
  run(g,66,z=>{
   if(z.phase[i]===0&&z.s<p-11&&z.time>t+.5){
    min=Math.min(min,p-z.s)
    if(z.v<.25)wait+=1/120
   }
   if(!entered&&z.s>p-11.1&&z.s<p+11.1){
    assert(z.phase[i]!==0,'Entered on red')
    entered=z.time-t
   }
  },z=>z.s>p+34)
  assert(wait>2&&entered>3&&!g.crashes&&min>14)
  record('wetLight',{i,wait:f(wait),min:f(min),entered:f(entered),s:f(g.s)})
 }
}
if(process.argv.includes('wetLap')){
 const g=car();g.cruise=true;g.wet=1;g.rain=true
 run(g,long?1800:440,()=>{},z=>z.lap===1||z.crashes>0)
 record('wetCircuit',{time:f(g.time),s:f(g.s),lap:g.lap,crashes:g.crashes,damage:f(g.body.damage),travel:f(g.travel)})
 assert(g.lap===1&&!g.crashes&&g.body.damage===0)
}
record('allPass',{long})
