import {sample,ahead,simulate,stopAt,stops,signalArm,junction,H,survey,wr,Monitor,round,road,L} from './Field.mjs'
const starts=survey?[11,2184,6759.735955,8998,712.5,3357]:[11,712.5,3357]
const t=Number(process.argv[2])||15
let data=[]
for(const [s,name] of stops)starts.push(signalArm(s)<0?s-8.6:junction[signalArm(s)]-70)
if(process.argv.includes('aux'))starts.push(...junction.flatMap(a=>[-8.6,-15,-23,-37,-87,-122].map(d=>a+d)))
for(const x of starts){
 const g=sample(x)
 const init=new Monitor(g)
 init.check({walls:true})
 g.traffic=g.traffic.filter(c=>Math.abs(ahead(x,c.s))<17*t+56||survey&&junction.some(s=>Math.abs(x-s)<88)&&junction.some(s=>Math.abs(s-c.s)<17*t+56))
 let start=g.traffic.map(c=>({s:round(c.s),id:c.id,d:round(c.d),v:round(c.v)}))
 const rear=g.traffic.find(c=>Math.abs(ahead(x,c.s)+15)<.01)
 let nearest=50,vin=0
 const mon=new Monitor(g)
 for(let i=0;i<t*120;i++){
  if(rear&&Math.abs(rear.d-g.d)<1.95&&ahead(rear.s,g.s)>0&&nearest>ahead(rear.s,g.s)){nearest=ahead(rear.s,g.s);vin=rear.v}
  g.step(H)
  mon.check({walls:i%40===39})
 }
 const rep=mon.finish()
 const row={at:round(x),startV:rear&&round(start.find(c=>c.id===rear.id).v),nearest:nearest<50?round(nearest):undefined,v:nearest<50?round(vin):undefined,end:rep.at,
            lesson:rep.lesson,crash:g.crashes,loose:rep.loose,init:init.stat,stats:rep.stats,stopline:rep.stopline}
 const bad=Object.keys(init.stat).length||Object.keys(rep.stats).length||rep.stopline.some(n=>n)||rep.loose||g.crashes
 if(bad||row.nearest!==undefined)console.log(JSON.stringify(row))
 data.push({summary:row,bad:!!bad,report:rep,initial:init.first,start})
}
console.log('Spawn choices',data.length,'Affected',data.filter(d=>d.bad).length)
wr('starts',data)
for(const s of junction)if(survey){
 const p=road.at(s)
 const q=road.at(s,-2.87)
 console.log('Signal arm',s,'pos',round(p.x),round(p.y),round(p.a),'inner pos',round(q.x),round(q.y))
}
