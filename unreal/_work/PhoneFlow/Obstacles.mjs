import {sample,road,junction,H,survey,wr,Monitor,round,ahead,signalArm,stopAt,mod,north,locate,gap} from './Field.mjs'
const records=[]
function place(c,s,d,v,yaw=0){
 const p=road.at(s,d),a=p.a+yaw
 Object.assign(c,{v,d,s,home:d,speed:v,yaw})
 Object.assign(c.body,{x:p.x,y:p.y,a,c:Math.cos(a),s:Math.sin(a),vx:v*Math.cos(a),vy:v*Math.sin(a),w:0})
}
function trial(player,s,d,yaw,wet,parked){
 const g=sample(player?mod(s-39):11,0,1)
 const first=g.traffic.find(c=>c.body.l>2&&!c.parked)
 const other=g.traffic.find(c=>c.body.l>2&&!c.parked&&c!==first)
 place(first,s,d,0,yaw)
 Object.assign(first,{parked,loose:true,age:11})
 first.body.damage=.5
 g.traffic=[first]
 g.wet=wet?1:0
 let b
 if(player){
  g.v=13.48;g.body.vx=g.v*g.body.c;g.body.vy=g.v*g.body.s;g.cruise=true
  b=g.body
 }else{
  if(Math.abs(ahead(s,g.s))<88)stopAt(g,652)
  place(other,mod(s-39),0,16.14)
  g.traffic.push(other);b=other.body
 }
 let closest=100,peak=0
 for(let i=0;i<9*120;i++){
  g.step(H)
  closest=Math.min(closest,gap(b,first.body))
  peak=Math.max(peak,Math.abs(first.v))
 }
 const driver=player?g:other
 const at=ahead(s,driver.s),didBrake=at<0
 const row={player,s,d,yaw,wet,parked,at:round(at),contact:!!(g.crashes||other.loose||peak>.04||closest<-.003),closest:round(closest),peak:round(peak),didBrake}
 g.traffic=player?[]:[other]
 for(let i=0;i<6*120;i++)g.step(H)
 row.resumed=!didBrake||ahead(s,driver.s)>0
 records.push(row)
}
const starts=survey?[238,6921,9128,0]:[238,1656,0]
for(const s of starts)for(const player of [true,false])for(const yaw of [.05,.33,1.17,-1.52,-.62])for(const d of [0,1.91,2.12,2.4,-2.2,2.76,-2.88,3.3,-3.18]){
 trial(player,s,d,yaw,Math.abs(yaw)<.85,d>0)
}
const hits=records.filter(r=>r.contact)
console.log('Artificial wrecks',records.length,'contacts',hits.length,'player',hits.filter(r=>r.player).length,'failed to resume',records.filter(c=>!c.resumed&&!c.contact).length)
console.log('First contacts',JSON.stringify(hits.slice(0,4)))
wr('obstacles',records)
