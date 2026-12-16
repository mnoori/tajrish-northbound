import fs from 'node:fs'
import {pathToFileURL} from 'node:url'
import path from 'node:path'
import assert from 'node:assert/strict'
const d=path.resolve(process.argv[2]||'dist')
const {Drive,Road,L,caseFiles}=await import(pathToFileURL(d+'/game/route.js'))
function binary(s,k){const b=fs.readFileSync(d+'/data/'+s+'.bin');return new k(b.buffer,b.byteOffset,b.byteLength/k.BYTES_PER_ELEMENT)}
const r=new Road(binary('route',Float32Array))
r.edges=binary('edges',Uint16Array)
const create=(s=11)=>new Drive(r).start('free',1,0,s)
const run=(g,time,instructions)=>{for(let j=0;j<time*120;j++){if(instructions)instructions(g,j/120);g.step(1/120);if(!Number.isFinite(g.s+g.v+g.d+g.yaw))throw Error('Diverged '+j)}}
function result(g){return [g.s,g.d,g.v*3.6,g.yaw*180/Math.PI,g.turns,g.crashes,g.body.damage,g.travel].map(x=>x.toFixed(3)).join('  ')}
let g=create();run(g,8);console.log('Hill hold',result(g));assert(g.travel<.01)
g=create(90);run(g,2,t=>t.input={brake:true});console.log('Reverse',result(g));assert(g.v<-.2)
run(g,3,t=>t.input={gas:true});console.log('Forward',result(g));assert(g.v>.5)
g=create();run(g,9,t=>t.input={gas:true});console.log('Contact',result(g),g.traffic.filter(c=>c.loose).length)
g.reset();assert.equal(g.body.damage,0)
let wins=0
for(const speed of [2.6,3.35,4,4.8]){
 const v=create(712.5)
 let start=null,done=false
 run(v,15,t=>{
   if(!start&&t.s>727.2&&t.s<740)start=t.body.a
   if(start){let a=t.body.a-start;if(a>0)a-=Math.PI*2;if(a<-171*Math.PI/180)done=true}
   t.input={gas:t.v<speed,brake:t.v>speed+.38,steer:start&&!done?-1:0}
 })
 console.log('Turn',speed,result(v))
 wins+=+(v.turns===1&&v.crashes===0&&Math.abs(v.yaw)<.2)
}
g=create();g.cruise=true
run(g,process.argv.includes('long')?360:64)
console.log('Cruise',result(g))
console.log('turns passed',wins)
for(const n of [0,1]){
 const v=new Drive(r).start('story',0,n)
 run(v,180,t=>{if(t.gate)t.input={steer:Math.sign(t.gate[1]-t.laneIndex)}})
 console.log('Story',n,v.hits,v.done)
 assert(v.hits>=caseFiles[n].need&&v.done)
}
if(wins<3)process.exitCode=1

let count=0
for(const t of [0,4,9,19,27,44,64,101]){
 const v=create(11);run(v,t)
 const prev=v.crashes
 v.reset(true)
 const entry=v.s
 run(v,19,z=>z.input={steer:-1})
 console.log('Lesson',t,entry,v.lesson,result(v))
 count+=+(v.turns===1&&v.crashes===prev&&Math.abs(v.yaw)<.17&&Math.abs(v.v)<.2)
}
console.log('assisted turns',count,'of 8')
if(count<8)process.exitCode=2
