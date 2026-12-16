import {sample,road,junction,H,survey,wr,Monitor,round,ahead,signalArm,stopAt,mod,north,locate,gap,Drive} from './Field.mjs'
import assert from 'node:assert/strict'
const base=await import('./bend/route.js')
const n=+process.argv[2]||4
const seed=survey?2184:11
const seconds=+process.argv[3]||36
const runs=[]
function test(cls){
 const g=new cls(road).start('free',1,0,seed)
 g.cruise=true
 for(let i=0;i<4*120;i++)g.step(H)
 const start=performance.now()
 for(let i=0;i<seconds*120;i++)g.step(H)
 const end=performance.now()
 return {step:(end-start)*1e3/(seconds*120),state:[g.s,g.v,g.d,g.yaw,g.turns,g.crashes,g.travel,...g.traffic.flatMap(c=>[c.s,c.v,c.d,c.cap,c.braking])]}
}
for(let i=0;i<n;i++){
 const a=test(i%2?Drive:base.Drive),b=test(i%2?base.Drive:Drive)
 assert.deepEqual(a.state,b.state)
 const old=i%2?b.step:a.step,now=i%2?a.step:b.step
 runs.push({old:round(old),now:round(now),gain:round((1-now/old)*100)})
}
const med=v=>v.sort((a,b)=>a-b)[Math.floor(v.length/2)]
console.log('A/B',JSON.stringify(runs),'median before',med(runs.map(x=>x.old)),'after',med(runs.map(x=>x.now)))
wr('perf',runs)
