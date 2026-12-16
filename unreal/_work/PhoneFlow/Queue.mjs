import {sample,road,junction,H,survey,wr,Monitor,round,ahead,signalArm,stopAt} from './Field.mjs'
import assert from 'node:assert/strict'
assert(survey)
const n=+process.argv[2]||5
const tests=[]
function trial(arm,offset,phase,duration,target,marker){
 const stations=junction
 const location=stations[arm]+offset
 const gate=arm^1, inBox=Math.abs(offset)<10.8
 const g=sample(location,phase)
 g.input={park:true}
 if(marker!==undefined)stopAt(g,location,marker)
 const time=duration+target,release=duration*120
 // The full fleet is used in main runs. The reduced sweep keeps both approaches
 // and every car within more than the top speed times the simulated duration.
 if(!process.argv.includes('full'))g.traffic=g.traffic.filter(c=>stations.some(p=>ahead(c.s,p)>-120&&ahead(c.s,p)<17*time+170))
 const mon=new Monitor(g)
 let first=0,prior=0,post=0,spoil=0,stuck=0,releaseTime=0,entry=0,redFlat=0
 const ids=new Map(),passed=new Set(),times=[],red=[0,0],amber=new Set()
 for(let i=0;i<time*120;i++){
  if(i===release){g.input={};g.cruise=true}
  g.step(H)
  if(i<release&&inBox&&g.phase[gate])spoil++
  if(!g.phase[0])red[0]++;else red[0]=0
  if(!g.phase[1])red[1]++;else red[1]=0
  for(let j=0;j<g.traffic.length;j++){
   const c=g.traffic[j]
   if(c.parked)continue
   const k=signalArm(c.s)
   if(k<0)continue
   const pos=c.s-stations[k],prev=mon.prevS[j]-stations[k]
   if(pos< -16.6&&pos> -55&&g.phase[k]===1)amber.add(c.id)
   if(pos>=-16.6&&prev< -16.6&&g.phase[k]===0){
    if(!amber.has(c.id)||red[k]>.65*120)redFlat++
   }
   if(pos>=0&&prev<0&&k===gate){
    if(i<release)prior++
    else post++
   }
   if(i<release&&c.v<.25&&pos> -87&&pos<11){
    if(!ids.has(c.id))ids.set(c.id,k)
   }
   if(pos>=10.9&&ids.has(c.id)&&!passed.has(c.id)){
    passed.add(c.id)
    if(i>=release){times.push([c.id,k,round((i-release)*H)]);releaseTime=round((i-release)*H)}
   }
  }
  mon.check({walls:i%60===59})
  if(i===release-1)entry=ids.size-passed.size
 }
 const m=mon.finish()
 const waiting=Array.from(ids.keys()).filter(k=>!passed.has(k))
 const row={arm,offset,phase,hold:duration,lane:marker,peak:m.queuePeak,entries:m.passed,maxWait:m.maxWait,blocked:inBox,
           greenLeaks:spoil,prior,post,atRelease:entry,stillWaiting:waiting.length,releaseTime,redFlat,red:m.stopline,stats:m.stats,loose:m.loose,crashes:m.crashes}
 const bad=Object.keys(row.stats).length||row.crashes||row.loose||row.greenLeaks||inBox&&row.prior||!post||waiting.length||redFlat
 if(bad||process.argv.includes('verbose'))console.log(JSON.stringify(row))
 tests.push({row,bad:!!bad,waiting,times,report:m})
 return row
}
const phases=[0,8.6,12.98,15.99,17,28,33.9,36.98,39.89,47.93]
const offsets=process.argv.includes('off')?[-34,-16.6,-10.79,-8,8,10.79,13,24,37]:[0]
let total=0
for(const arm of [0,1]){
 for(const offset of offsets){
  for(let k=0;k<n;k++){
   const phase=phases[k%phases.length]
   const row=trial(arm,offset,phase,50+4*(k%3),70)
   total+=row.hold+70
   wr('queues'+offsets.length,tests)
  }
 }
}
const rows=tests.map(x=>x.row)
console.log('Trials',tests.length,'seconds',total,'failures',tests.filter(x=>x.bad).length,'cleared',rows.reduce((q,v)=>q+v.atRelease,0),'within',Math.max(...rows.map(x=>x.releaseTime)),'s, peak',Math.max(...rows.flatMap(x=>x.peak)),'across',rows.flatMap(x=>x.entries).reduce((a,b)=>a+b,0),'crossings')
