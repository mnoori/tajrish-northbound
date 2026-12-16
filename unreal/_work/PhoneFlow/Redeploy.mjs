import {sample,ahead,north,survey,wr,H,Monitor,round,road,junction,stopAt,L,mod,signalArm} from './Field.mjs'
const n=+process.argv[2]||48
const route=process.argv.includes('full')
const cases=[]
function move(c,s,d,v){
 const p=road.at(s,d)
 Object.assign(c,{v,d,s,home:d,speed:v})
 Object.assign(c.body,{x:p.x,y:p.y,a:p.a,c:Math.cos(p.a),s:Math.sin(p.a),vx:v*Math.cos(p.a),vy:v*Math.sin(p.a),w:p.k*v})
}
function test(g,label,origin,opening){
 g.traffic=g.traffic.filter(c=>Math.abs(ahead(c.s,origin))<225||opening&&Math.abs(c.s-north)<150||signalArm(origin)>=0&&signalArm(c.s)>=0)
 g.s=origin
 const recovered=g.reset(opening)
 const s=g.s,d=g.d
 const rear=g.traffic.filter(c=>!c.parked&&Math.abs(c.d-d)<1.9&&ahead(c.s,s)>=0).sort((a,b)=>ahead(a.s,s)-ahead(b.s,s))[0]
 const gap=rear&&ahead(rear.s,s),v=rear&&rear.v,brake=rear&&gap-(v*v/13+v*.1+4.46)
 let crashAt
 for(let i=0;i<7*120;i++){
  g.step(H)
  if(g.crashes&&crashAt===undefined)crashAt=round(i*H)
 }
 cases.push({label,origin,s:round(s),d:round(d),offset:round(ahead(origin,s)),gap:round(gap),v:round(v),brake:round(brake),recovered,crashAt,end:round(g.s),lesson:g.lesson,crashes:g.crashes,loose:g.traffic.filter(c=>c.loose).length})
}
for(const opening of [true,false]){
 for(let k=0;k<n;k++){
  const origin=opening?712.5:368.8
  const gap=5.1+(k%n)*28/n
  const g=sample(origin)
  const c=g.traffic.find(c=>Math.abs(ahead(origin,c.s)+15)<1)
  move(c,origin-gap,opening?-2.87:0,10.55+6*((k*7)%n)/n)
  test(g,opening?'lesson':'repair',origin,opening)
 }
}
if(route){
 const runs=sample(2184)
 runs.input={park:true}
 runs.traffic=runs.traffic.filter(c=>Math.abs(ahead(c.s,712.5))<17*n+180||Math.abs(ahead(c.s,north))<160+17*n)
 for(let k=0;k<n;k++){
  const g=sample(2184)
  g.traffic=structuredClone(runs.traffic)
  g.time=runs.time;g.tick=runs.tick
  test(g,'natural',712.5,true)
  for(let j=0;j<120;j++)runs.step(H)
 }
}
wr('redeploy',cases)
for(const label of ['lesson','repair','natural']){
 const list=cases.filter(c=>c.label===label)
 if(!list.length)continue
 const failures=list.filter(c=>c.crashes||!c.recovered)
 console.log(label,'attempts',list.length,'failures',failures.length,'max shift',Math.max(...list.map(c=>Math.abs(c.offset))),'first',JSON.stringify(failures.slice(0,2)))
}
