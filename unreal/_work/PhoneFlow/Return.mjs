import {sample,road,junction,H,survey,wr,Monitor,round,ahead,signalArm,stopAt,mod,north,locate,gap} from './Field.mjs'
import assert from 'node:assert/strict'
assert(!survey)
const n=+process.argv[2]||45
const tests=[]
for(let k=0;k<n;k++){
 const s=1545.6,d=-2.87
 const g=sample(s,0,k%3),v=k%2?11:0
 g.cruise=true
 g.wet=k%4>=2?1:0
 const b=g.body
 g.v=v;b.vx=b.c*v;b.vy=b.s*v
 const c=g.traffic.find(c=>c.d===-2.87&&c.body.l>2)
 g.traffic=[c]
 const a=c.body
 const start=s-30+55*k/n
 const p=road.at(start,d)
 Object.assign(c,{s:start,v:10+(k*5)%7,speed:12.6+(k%5)*.7,d,home:d})
 Object.assign(a,{x:p.x,y:p.y,a:p.a,c:Math.cos(p.a),s:Math.sin(p.a),vx:c.v*Math.cos(p.a),vy:c.v*Math.sin(p.a),w:p.k*c.v})
 let closest=100,wallMin=10,playerMin=10,aiInfo,sideInfo,inside=5,maxYaw=0
 for(let i=0;i<120*43;i++){
  g.step(H)
  if(c.s>1762&&g.s>1762)break
  if(c.s>1580&&c.s<1750){
   maxYaw=Math.max(maxYaw,Math.abs(c.yaw))
   for(const wall of road.kerbs.get(Math.floor(a.x/9)+Math.floor(a.y/9)*4096)||[]){
    const h=gap(a,wall)
    if(h<wallMin){wallMin=h;aiInfo={at:round(c.s),d:round(c.d),yaw:round(c.yaw)}}
   }
  }
  if(g.s>1580&&g.s<1750){
   inside=Math.min(inside,g.d)
   for(const wall of road.kerbs.get(Math.floor(b.x/9)+Math.floor(b.y/9)*4096)||[])playerMin=Math.min(playerMin,gap(b,wall))
   const z=gap(a,b)
   if(z<closest){closest=z;sideInfo={s:round(g.s),d:round(g.d),ai:round(c.s),lane:round(c.d)}}
  }
 }
 const info={car:g.car,wet:g.wet,start:round(start),v,closest:round(closest),wall:round(wallMin),playerWall:round(playerMin),minD:round(inside),maxYaw:round(maxYaw),crashes:g.crashes,aiInfo,sideInfo}
 tests.push(info)
}
for(const key of ['closest','wall','playerWall'])console.log(key,JSON.stringify(tests.slice().sort((a,b)=>a[key]-b[key])[0]))
console.log('Return sweep',tests.length,'AI curb strikes',tests.filter(c=>c.wall<0).length,'player hits',tests.filter(c=>c.crashes).length)
wr('return',tests)
