import {setup,advance as stepVehicle,recover} from './asphalt.js'
// Local, metre-based simulation. X north, Y east, Z up, clockwise from north.
import {L,survey,shift,folder,landmarks} from './layout.js'
export {L}
export const TAU = Math.PI*2, D = Math.PI/180
export const mix = (a,b,u)=>a+(b-a)*u
export const clamp = (x,a=0,b=1)=>Math.max(a,Math.min(x,b))
export const mod = (x,l=L)=>((x%l)+l)%l
export const ahead = (a,b)=>mod(b-a+L*.5)-.5*L
export const rad = (a,b)=>mod(b-a+Math.PI,TAU)-Math.PI
export const damp = (x,t,k,h)=>mix(x,t,1-Math.exp(-k*h))
export const lane = 2.87
export const models = ['Aftab','Cedar','Oxblood']
export const fleet = ['Pearl','SkyBlue','Cedar','Pearl','Oxblood','Aftab']
export const stops = [
 [17,'Tajrish Square','میدان تجریش','FirstLightTajrish'],
 [159,'Valiasr Street','خیابان ولیعصر','ValiasrUnderChenar'],
 [581,'The plane trees','چنارهای ولیعصر','MuseumRoad'],
 [1779,'The turn north','دوربرگردان','ValiasrAtFive'],
 [2410,'Ferdows Garden','باغ فردوس','GardenBalcony'],
 [2520,'Cinema Museum','موزهٔ سینما','CinemaMuseum'],
 [3250,'Shahrdari','خیابان شهرداری','Shahrdari'],
 [3338,'Tajrish Bazaar','بازار تجریش','AWeightOfSummer'],
 [3400,'Emamzadeh Saleh','امامزاده صالح','SalehRoof'],
 [3456,'The fountain','حوض میدان','EramNorth']
]
if(survey){
 for(let i=4;i<stops.length;i++)stops[i][0]+=shift
 stops[3]=[1572,'Valiasr south','ولیعصر به جنوب','ValiasrAtFive']
 stops.push(...landmarks)
}
export const caseFiles = [
 {start:10, end:1380, color:'#ffc34b', need:5, gates:[[92,0],[203,-1],[355,1],[500,0],[679,-1],[835,0],[1020,1],[1187,0],[1314,-1]]},
 {start:1720,end:3422,color:'#70f3e3', need:6,gates:[[1820,-1],[1980,0],[2110,1],[2260,-1],[2416,0],[2560,1],[2714,0],[2924,1],[3060,-1],[3220,0],[3348,1]]}
]
export async function loadRoute(){
 const r=await fetch(folder+'route.bin')
 if(!r.ok)throw Error('Route unavailable')
 const data=new Float32Array(await r.arrayBuffer())
 if(data.length!==(survey?28571:7626)*6)throw Error('Route data incomplete')
 const road=new Road(data)
 if(survey){
  const [cross,curbs]=await Promise.all(['cross.bin','curbs.bin'].map(async id=>{
   const resp=await fetch(folder+id)
   if(!resp.ok)throw Error('Survey unavailable')
   return resp.arrayBuffer()
  }))
  road.cross=new Int16Array(cross)
  road.curbs=new Float32Array(curbs)
  if(road.cross.length!==2*(road.n+1)||!road.curbs.length||road.curbs.length%5)throw Error('Incomplete survey')
 }
 const edges=await fetch(folder+'edges.bin')
 if(!edges.ok)throw Error('Road edges unavailable')
 road.edges=new Uint16Array(await edges.arrayBuffer())
 if(road.edges.length!==2*(road.n+1))throw Error('Incomplete curb geometry')
 try{
  const walk=await fetch(folder+'walk.bin')
  if(walk.ok)road.walk=new Float32Array(await walk.arrayBuffer())
 }catch{}
 return road
}
export class Road{
 constructor(t){this.t=t;this.n=t.length/6-1;this.f=this.n/L}
 at(s,d=0,z=0,out={}){
  const u=mod(s)*this.f,i=Math.min(this.n-1,Math.floor(u)),p=6*i,m=u-i,t=this.t
  const fx=mix(t[p+4],t[p+10],m),fy=mix(t[p+5],t[p+11],m)
  out.x=mix(t[p],t[p+6],m)-fy*d
  out.y=mix(t[p+1],t[p+7],m)+fx*d
  const cross=this.cross,j=i*2
  out.cant=cross?mix(cross[j],cross[j+2],m)*.00001:0
  out.crown=cross?mix(cross[j+1],cross[j+3],m)*.0001:1
  out.z=mix(t[p+2],t[p+8],m)+z+d*out.cant-.012*(Math.sqrt(d*d+.36)-.6)*out.crown
  out.k=mix(t[p+3],t[p+9],m)
  out.a=Math.atan2(fy,fx)
  out.grade=(t[p+8]-t[p+2])*this.f
  return out
 }
 pavement(s,d){
  const q=this.at(s,d),u=mod(s)*this.f,ix=Math.floor(u)
  if(this.walk?.length===this.n+1)q.z=this.at(s).z+mix(this.walk[ix],this.walk[ix+1],u-ix)
  else q.z+=.2
  return q
 }
 curve(s){return this.t[Math.floor(mod(s)*this.f)*6+3]}
 pose(s,d=0,yaw=0){
  const o=this.at(s,d),a=this.at(s-1.32,d),b=this.at(s+1.32,d)
  o.a+=yaw
  o.pitch=Math.atan2(b.z-a.z,Math.hypot(b.x-a.x,b.y-a.y))
  o.z=(a.z+b.z)*.5+.008
  o.roll=.012*d/Math.sqrt(.36+d*d)*o.crown-o.cant
  return o
 }
 limit(s,max=22,grip=4.15){
  let v=max
  for(let i=0;i<=68;i+=4){
   const k=Math.abs(this.curve(s+i))
   if(k>.004)v=Math.min(v,Math.sqrt(grip/k+2*3.5*Math.max(i-5,0)))
  }
  return v
 }
}
export class Drive{
 constructor(road){this.road=road;this.input={};this.events=[]}
 start(mode,car=0,section=0,spawn=11){
  const file=caseFiles[section],story=mode==='story'
  this.file=file;this.section=section;this.story=story;this.mode=mode;this.car=car
  this.s=story?file.start:mod(spawn);this.origin=this.s;this.travel=0;this.d=0
  this.v=0;this.dv=0;this.lat=0;this.lean=0;this.yaw=0;this.time=0;this.target=0
  this.cruise=true;this.moving=false;this.done=false;this.braking=false
  this.handTime=0;this.camera=0;this.blink=0;this.flash=0;this.bump=0
  this.hits=0;this.index=0;this.chain=0;this.best=0;this.misses=0
  this.peak=0;this.clean=0;this.travelLap=0;this.lap=0;this.lapStart=0
  this.input={};this.events.length=0;this.visited=new Set()
  this.traffic=[]
  // Deliberately different headways keep the two carriageways legible on a phone.
  const count=survey?157:story?37:49
  for(let i=0;i<count;i++){
   const s=mod(85+i*L/count+19*Math.sin(i*5.75))
   if(Math.abs(ahead(this.s,s))<57)continue
   const l=([1,-1,1,0,-1,1,-1,0,1])[i%9]
   const speed=story?8.4+(i*23%9)*.7:(l===-1?12.7:10.55)+(i*23%9)*.43
   this.traffic.push({s,d:l*lane,speed,v:speed,id:i,model:fleet[i%fleet.length],passed:false})
  }
  // The other taxi paces the investigation without blocking the gold traces.
  this.cab=story?{s:this.s+39,d:lane,v:8,id:71,model:'Aftab'}:null
  this.manual=false
  if(!story)setup(this)
  this.updateNearest()
  return this
 }
 get gate(){return this.story?this.file.gates[this.index]:null}
 get laneIndex(){return Math.round(this.target/lane)}
 reset(opening=false){return recover(this,opening)}
 nudge(direction){
  if(this.manual){this.cruise=false;return}
  this.target=clamp(this.laneIndex+direction,-1,1)*lane
  this.handTime=.43
 }
 pedal(on){if(on){this.cruise=false;this.input.brake=true}else this.input.brake=false}
 step(h){
  if(this.done)return
  if(this.manual)return stepVehicle(this,h)
  this.time+=h
  const r=this.road,i=this.input
  this.flash=Math.max(0,this.flash-h);this.bump=Math.max(0,this.bump-h)
  this.blink=Math.max(0,this.blink-h);this.handTime-=h
  if(i.steer&&this.handTime<=0){this.nudge(i.steer);this.handTime=.48}
  if(i.gas)this.moving=true
  const p=r.at(this.s,this.d),truth=clamp(1-p.k*this.d,.65,1.35)
  const top=[26,28,30][this.car],engine=[4.4,4.8,5.5][this.car]
  const demand=i.gas?top:(this.cruise?14.2:0)
  const limit=r.limit(this.s,top,Math.min(5.1,4.2*truth))
  let aim=i.brake?0:Math.min(demand,limit)
  let blocked=false
  for(const c of this.traffic){
   let rel=ahead(this.s,c.s)
   if(rel>0&&rel<25&&Math.abs(this.d-c.d)<1.93){
    aim=Math.min(aim,Math.max(0,c.v+.65*(rel-8.6)))
    if(rel<7.6)blocked=true
   }
   if(rel<-5&&!c.passed&&c.inFront&&this.v>c.v+1.2){
    c.passed=true;this.clean++
    if(!this.story)this.events.push(['pass',this.clean])
   }
   if(rel>7&&rel<34){c.inFront=true;c.passed=false}
   if(rel<-25)c.inFront=false
  }
  const acc=i.brake?-9.1:clamp((aim-this.v)*1.6,-(blocked?8.4:demand===0?2:5.4),engine*(1-.38*(this.v/top)**2)-9.81*p.grade)
  this.braking=!!i.brake||acc<-2.25
  this.dv=damp(this.dv,acc,9,h)
  this.v=clamp(this.v+acc*h,0,top)
  if(this.v<.045&&aim===0)this.v=0
  if(this.v>1)this.moving=true
  this.peak=Math.max(this.v,this.peak)
  let desired=this.target
  // A blocked lane change queues until both vehicles clear each other.
  for(const c of this.traffic){
   const rel=ahead(this.s,c.s)
   if(rel>-5.6&&rel<7.2&&Math.abs(c.d-this.d)>1.91&&(desired-c.d)*(this.d-c.d)<=0){
    desired=c.d+Math.sign(this.d-c.d)*lane
    this.blink=.22
   }
  }
  const old=this.d,progress=clamp(this.v/5)
  const adjust=clamp(24*(desired-this.d)-9.8*this.lat,-7.5,7.5)
  this.lat=clamp(this.lat+adjust*h,-3.7,3.7)
  if(!progress)this.lat=0
  this.d=clamp(this.d+this.lat*h*progress,-3.11,3.11)
  if(Math.abs(this.target-this.d)<.005&&Math.abs(this.lat)<.015){this.d=this.target;this.lat=0}
  this.yaw=damp(this.yaw,Math.asin(clamp((this.d-old)/Math.max(.01,this.v*h),-.34,.34)),10,h)
  const turn=this.v*this.v*p.k/truth+(this.lat*2+adjust*.74)*progress
  this.lean=damp(this.lean,clamp(turn*.004,-.033,.033),5,h)
  let advance=this.v*Math.cos(this.yaw)*h/truth
  for(const c of this.traffic){
   const k=r.curve(c.s)
   if((c.id+Math.floor(this.time*120))%11===0)c.cap=r.limit(c.s,c.speed,3.3)
   const t=Math.min(c.speed,c.cap||c.speed)
   c.v+=clamp((t-c.v)*h*3,-4.5*h,2.2*h)
   const rel=ahead(this.s,c.s)
   if(rel<0&&rel>-26&&Math.abs(this.d-c.d)<2)c.v=Math.min(c.v,Math.max(0,this.v+(-rel-8)*.6))
   for(const b of this.traffic){
    if(c===b||b.d!==c.d)continue
    const gap=ahead(c.s,b.s)
    if(gap>0&&gap<19)c.v=Math.min(c.v,Math.max(0,b.v+(gap-9.8)*.55))
   }
   c.s=mod(c.s+c.v*h/Math.max(.65,1-k*c.d))
   if(rel>0&&rel<9&&Math.abs(this.d-c.d)<1.96){
    const gap=ahead(this.s,c.s)-5.12
    if(gap<advance){advance=Math.max(0,gap);this.v=Math.min(this.v,c.v);this.bump=.42}
   }
  }
  this.s=mod(this.s+advance);this.travel+=this.v*h;this.travelLap+=advance
  if(this.cab){
   const c=this.cab;c.v=this.v+Math.cos(this.time*.32)*1.1
   c.s=this.s+34+Math.sin(this.time*.32)*3.5
   c.d=damp(c.d,this.gate&&this.gate[1]===1?-lane:lane,1.75,h)
   if(this.gate&&Math.abs(this.gate[0]-this.s)<42)c.d=damp(c.d,1.8*Math.sign(c.d||1),.5,h)
  }
  if(this.gate&&this.s>=this.gate[0]){
   const hit=Math.abs(this.d-this.gate[1]*lane)<1.49
   if(hit){
    this.hits++;this.chain++;this.best=Math.max(this.chain,this.best);this.flash=.6
   }else{this.chain=0;this.misses++}
   this.index++;this.events.push([hit?'trace':'miss',this.hits])
  }
  if(this.story&&this.s>=this.file.end){this.done=true;this.events.push(['end',this.hits>=this.file.need])}
  if(!this.story&&this.travelLap>=L){
   this.lap++;this.travelLap-=L
   this.events.push(['lap',this.time-this.lapStart]);this.lapStart=this.time
  }
  this.updateNearest()
 }
 updateNearest(){
  let min=Infinity,b=0
  stops.forEach(([s],idx)=>{const d=ahead(this.s,s);if(d>=-30&&d<min){b=idx;min=d}})
  this.next=b;this.distance=min
  if(!this.story&&Math.abs(min)<29&&!this.visited.has(b)){this.visited.add(b);this.events.push(['discover',b])}
 }
}
