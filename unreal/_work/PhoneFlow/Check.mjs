// Fail a recorded sweep if a red light, body overlap, unsafe restart, or stuck queue returns.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const report=s=>JSON.parse(readFileSync('reports/candidate-'+s+'.json','utf8'))
const combined=s=>report(s).concat(report('short-'+s))
const sum=a=>a.reduce((x,y)=>x+y,0)
const clean=r=>{
 assert.equal(r.crashes,0)
 assert.equal(r.loose,0)
 assert.deepEqual(r.stats,{})
 assert.deepEqual(r.stopline,[0,0])
}
for(const tag of ['','short-']){
 const run=report(tag+'normal')
 clean(run)
 assert(run.cruise&&run.travel>(tag?3530:13227))
 console.log(tag||'survey',run.travel,'m, crossings',sum(run.passed),'peak wait',run.maxWait)
 const turn=report(tag+'lesson')
 clean(turn)
 assert.equal(turn.turns,1)
}
for(const name of ['starts','turns','wrecks']){
 const items=combined(name)
 for(const item of items)assert.equal(item.bad,false,JSON.stringify(item.row??item.summary))
 console.log(name,items.length)
}
const resets=combined('redeploy')
assert(resets.every(r=>r.recovered&&!r.crashes))
console.log('stationary resets',resets.length)
const held=report('crash')
assert(held.every(t=>!t.bad))
console.log('player remains at crash',held.length)
const queues=report('queues1').concat(report('queues9'))
assert(queues.every(t=>!t.bad&&t.row.stillWaiting===0))
console.log('signals',queues.length,'crossings',sum(queues.flatMap(t=>t.row.entries)),'waiting',sum(queues.map(t=>t.row.atRelease)),'max release',Math.max(...queues.map(t=>t.row.releaseTime)))
const tests=report('short-return')
assert(tests.every(t=>!t.crashes&&t.closest>0&&t.wall>0&&t.playerWall>0))
console.log('short return',tests.length,'clearance',Math.min(...tests.map(t=>t.wall)),Math.min(...tests.map(t=>t.closest)))
const angles=combined('obstacles')
assert(angles.every(a=>!a.contact&&a.resumed))
console.log('stationary obstructions',angles.length)
console.log('OK')
