import {sample,road,junction,H,survey,wr,Monitor,round,ahead,north} from './Field.mjs'
const n=+process.argv[2]||72
const records=[]
const origin=712.5
const relevant=(c,range)=>Math.min(Math.abs(ahead(c.s,origin)),Math.abs(ahead(c.s,north)))<range
const line=sample(survey?2184:11)
line.input={park:true}
line.traffic=line.traffic.filter(c=>relevant(c,17*n+570))
function trial(k,direct){
 const g=sample(direct?origin:11,k,k%3)
 g.wet=k%2
 if(!direct){
  g.time=line.time
  g.tick=line.tick
  g.traffic=structuredClone(line.traffic.filter(c=>relevant(c,510)))
 }else g.traffic=g.traffic.filter(c=>relevant(c,510))
 const success=direct||g.reset(true)
 const start=g.s
 const delay=(k%4)*120
 const m=new Monitor(g)
 let finished=0
 for(let i=0;i<36*120;i++){
  if(i===delay)g.input={steer:-1}
  if(g.lesson==='finish')g.input={}
  g.step(H);m.check()
  if(!g.lesson&&g.turns===1&&Math.abs(g.v)<.11){
   if(!finished)finished=round(i*H)
   if(i*H>=finished+.8)break
  }
 }
 const state=m.finish()
 const row={k,direct,success,start:round(start),delay:delay/120,finished,turns:g.turns,crashes:g.crashes,lesson:g.lesson,offset:round(ahead(north,g.s)),d:round(g.d),stats:state.stats,loose:state.loose}
 const bad=!success||!finished||g.turns!==1||g.crashes||Object.keys(state.stats).length>0
 records.push({row,bad:!!bad,events:g.events,examples:state.first})
 if(bad&&records.filter(c=>c.bad).length<=4)console.log(JSON.stringify(row))
}
for(let k=0;k<8;k++)trial(k,true)
for(let k=0;k<n;k++){
 trial(k,false)
 for(let i=0;i<120;i++)line.step(H)
}
const rows=records.map(d=>d.row)
console.log('Practice runs',records.length,'issues',records.filter(c=>c.bad).length,'crashes',rows.reduce((a,v)=>a+v.crashes,0),'max completion',Math.max(...rows.map(v=>v.finished)),'s')
wr('turns',records)
