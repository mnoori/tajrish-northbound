import fs from 'node:fs'
import {pathToFileURL} from 'node:url'
import path from 'node:path'
import assert from 'node:assert/strict'
const d=path.resolve(process.argv[2]||'dist')
globalThis.location={search:'?route=vanak'}
globalThis.fetch=async name=>new Response(fs.readFileSync(path.join(d,name)))
const {Drive,loadRoute,L,stops,mod}=await import(pathToFileURL(d+'/game/route.js'))
const r=await loadRoute()
assert.equal(r.n,28570)
assert.equal(stops.length,16)
for(let s=0;s<L;s+=7.8){
 for(const d of [0,-2.8,2.8]){
  const p=r.pose(s,d)
  assert(Number.isFinite(p.x+p.y+p.z+p.roll+p.pitch+p.k))
  assert(Math.abs(p.roll)<.25)
 }
}
console.log('Survey',r.n,L,'stops',stops.length)
const create=(s=11)=>new Drive(r).start('free',1,0,s)
const run=(g,time,instructions)=>{
 for(let j=0;j<time*120;j++){
  if(instructions)instructions(g,j/120)
  g.step(1/120)
  if(!Number.isFinite(g.s+g.v+g.d+g.yaw))throw Error('Diverged '+j)
  if(j%1200===0&&process.argv.includes('trace'))console.log('tick',j/120,result(g))
  if(g.crashes||g.lap===1)return
 }
}
function result(g){return [g.s,g.d,g.v*3.6,g.yaw*180/Math.PI,g.turns,g.crashes,g.body.damage,g.travel,g.lap,g.time].map(x=>x.toFixed(3)).join(' ')}
for(const s of [11,2180,2367,3470,5791,6730,9060,10504,11501,12210,13125]){
 const g=create(s);g.cruise=true;run(g,31)
 console.log('Cruise',s,result(g))
 if(g.travel<145||g.crashes||g.body.damage>.001||Math.abs(g.yaw)>.5)process.exitCode=2
}
for(const t of [0,4,9,19,27,44,64,101]){
 const g=create();run(g,t)
 g.reset(true);run(g,19,z=>z.input={steer:-1})
 console.log('Lesson',t,result(g))
 if(g.turns!==1||g.crashes||Math.abs(g.yaw)>.17||Math.abs(g.v)>.2)process.exitCode=2
}
if(process.argv.includes('long')){
 const g=create();g.cruise=true
 const start=performance.now()
 run(g,1500)
 console.log('Circuit',result(g),Math.round(performance.now()-start),'ms')
 if(g.crashes||g.travel<13220)process.exitCode=3
}
console.log('Result',process.exitCode||0)
