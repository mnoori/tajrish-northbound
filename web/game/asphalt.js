// Northbound. Metres, seconds, clockwise radians. Simulated at 120 Hz.
// Wheelbase, steering rack, vehicle masses and the cut kerb use the same
// scale as the Windows drive. This is the smaller planar model for phones.
import {L,north,south,survey,shift,reserve,updateSignal,governed} from './layout.js'
const pi=Math.PI, tau=pi*2
const abs=Math.abs,cos=Math.cos,sin=Math.sin,hyp=Math.hypot,atan=Math.atan
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x))
const approach=(v,t,d)=>v+clamp(t-v,-d,d)
const smooth=(v,t,k,h)=>v+(t-v)*(1-Math.exp(-k*h))
const angle=a=>a-tau*Math.round(a/tau)
const wrap=a=>a-L*Math.floor(a/L)
const delta=(s,t)=>t-s-L*Math.round((t-s)/L)
const wheelbase=2.63, rear=1.48
const midX=-263.609101,midY=-631.992043,ax=-.85914135,ay=-.51173835
export {north,south}
export const span=9
function body(x,y,a,len=4.46,w=1.808,m=1375){
 return {x,y,a,c:cos(a),s:sin(a),l:len*.5,b:w*.5,im:m?1/m:0,ii:m?12/(1.14*m*(len*len+w*w)):0,
  vx:0,vy:0,w:0,crush:[0,0,0,0],damage:0,hit:0}
}
function pose(b,a){b.a=angle(a);b.c=cos(a);b.s=sin(a)}
const tile=(x,y)=>Math.floor(x/9)+Math.floor(y/9)*4096
// A road with parallel carriageways needs a local projection. A pure
// global nearest sample jumps at the divider. Use the other strip only
// inside the actual paved gap with a narrow hysteresis band.
export function locate(r,b,seed){
 let s=seed,p={},d=0
 for(let i=0;i<4;i++){
  r.at(s,0,0,p)
  const dx=b.x-p.x,dy=b.y-p.y,cx=cos(p.a),cy=sin(p.a)
  d=dy*cx-dx*cy
  const ds=(dx*cx+dy*cy)/clamp(1-p.k*d,.45,1.6)
  if(abs(ds)<.00006)break
  s=wrap(s+ds)
 }
 return {s,d,p}
}
function tag(r,b,s){
 let q=locate(r,b,s)
 if(q.d<-4.5&&(b.x-midX)**2+(b.y-midY)**2<22**2){
  const opp=locate(r,b,s<1400?north:south)
  if(abs(opp.d)+.045<abs(q.d))q=opp
 }
 return q
}
function makeKerbs(r){
 const grid=new Map()
 function add(b){
  for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++){
   const k=tile(b.x,b.y)+i+4096*j
   const bin=grid.get(k)
   if(bin)bin.push(b)
   else grid.set(k,[b])
  }
 }
 if(r.curbs){
  const c=r.curbs
  for(let j=0;j<c.length;j+=5)add(body(c[j],c[j+1],c[j+2],c[j+3],c[j+4],0))
  return grid
 }
 const edges=r.edges,n=Math.ceil(r.n/3)
 for(const sign of [-1,1]){
  let prev
  for(let i=0;i<=n;i++){
   const s=L*i/n,ix=Math.round(r.n*i/n)
   const width=edges?edges[ix*2+(sign<0?1:0)]*.001:sign<0?4.60:4.82
   const next=r.at(s,width*sign)
   if(!i){prev=next;continue}
   let x=prev.x,y=prev.y,xx=next.x,yy=next.y
   prev=next
   if(sign<0&&(abs(s-south)<24||abs(s-north)<24)){
    const u=(x-midX)*ax+(y-midY)*ay,v=(xx-midX)*ax+(yy-midY)*ay
    if(abs(u)<span&&abs(v)<span)continue
    if(abs(u)<span){const m=(Math.sign(v)*span-u)/(v-u);x+=(xx-x)*m;y+=(yy-y)*m}
    else if(abs(v)<span){const m=(Math.sign(u)*span-u)/(v-u);xx=x+(xx-x)*m;yy=y+(yy-y)*m}
   }
   const len=hyp(xx-x,yy-y)
   if(len<.003)continue
   const a=Math.atan2(yy-y,xx-x)
   add(body((x+xx)*.5-sign*.132*sin(a),(y+yy)*.5+sign*.132*cos(a),a,len+.022,.264,0))
  }
 }
 for(const k of [-1,1])add(body(midX+k*(span+.18)*ax,midY+k*(span+.18)*ay,Math.atan2(ay,ax),.36,.794,0))
 return grid
}
function edge(b,x,y){
 const dx=x*b.c+y*b.s,dy=y*b.c-x*b.s
 return abs(dx)>=abs(dy)?dx>0?0:2:dy>0?1:3
}
function mark(b,x,y,impact,rub){
 if(!b.im)return
 const i=edge(b,x,y)
 b.crush[i]=clamp(Math.max(b.crush[i]+Math.max(0,impact-.33)*.118,rub),0,1)
 b.damage=clamp(b.damage+Math.max(0,impact-.91)*.057,0,1)
 b.hit=Math.max(b.hit,impact)
}
function impulse(a,b,x,y,u,v,px,py,j){
 a.vx-=j*x*a.im;a.vy-=j*y*a.im;a.w-=j*(u*y-v*x)*a.ii
 if(b.im){b.vx+=j*x*b.im;b.vy+=j*y*b.im;b.w+=j*(px*y-py*x)*b.ii}
}
// SAT on oriented footprints. The overlap of the projected faces sets the
// contact arm, so a centred bump and a corner strike produce different yaw.
export function contact(a,b){
 const dx=b.x-a.x,dy=b.y-a.y
 if(dx*dx+dy*dy>(a.l+b.l+.94)**2)return 0
 let depth=Infinity,x=0,y=0,ar=0,br=0
 for(let i=0;i<4;i++){
  const p=i<2?a:b,nx=i%2?-p.s:p.c,ny=i%2?p.c:p.s
  const ra=abs(nx*a.c+ny*a.s)*a.l+abs(ny*a.c-nx*a.s)*a.b
  const rb=abs(nx*b.c+ny*b.s)*b.l+abs(ny*b.c-nx*b.s)*b.b
  const h=dx*nx+dy*ny,d=ra+rb-abs(h)
  if(d<=0)return 0
  if(d<depth){depth=d;ar=ra;br=rb;x=h<0?-nx:nx;y=h<0?-ny:ny}
 }
 const tx=-y,ty=x,td=dx*tx+dy*ty
 const ta=abs(tx*a.c+ty*a.s)*a.l+abs(ty*a.c-tx*a.s)*a.b
 const tb=abs(tx*b.c+ty*b.s)*b.l+abs(ty*b.c-tx*b.s)*b.b
 const t=.5*(Math.max(-ta,td-tb)+Math.min(ta,td+tb)),r=ar-depth*.5
 const u=r*x+t*tx,v=r*y+t*ty,px=u-dx,py=v-dy
 const rvx=b.vx-b.w*py-a.vx+a.w*v,rvy=b.vy+b.w*px-a.vy-a.w*u
 const vn=rvx*x+rvy*y,vt=rvx*tx+rvy*ty,im=a.im+b.im
 const corr=Math.max(depth-.0015,0)*.84/im
 a.x-=corr*x*a.im;a.y-=corr*y*a.im
 if(b.im){b.x+=corr*x*b.im;b.y+=corr*y*b.im}
 if(vn>=0)return depth>1e-3?.01:0
 const j=-(1+(vn<-.87?(b.im?.145:.062):0))*vn/(im+(u*y-v*x)**2*a.ii+(px*y-py*x)**2*b.ii)
 const f=clamp(-vt/(im+(u*ty-v*tx)**2*a.ii+(px*ty-py*tx)**2*b.ii),-.29*j,.29*j)
 impulse(a,b,x,y,u,v,px,py,j)
 impulse(a,b,tx,ty,u,v,px,py,f)
 const scuff=Math.min(.13,Math.sqrt(abs(f*vt))*.003)
 mark(a,x,y,j*a.im,scuff);mark(b,-x,-y,j*b.im,scuff)
 return j
}

// The short route's centre kerb steps in by 1.05 m around the old return.
// Ease the inner lane out of its way on both straights.
function innerLine(s,d){
 if(survey||d> -2.4)return d
 const u=clamp((86-abs(s-1662))/42,0,1)
 return d+.455*u*u*(3-2*u)
}
function fitReturn(c){
 c.d=innerLine(c.s,c.home)
 c.yaw=innerLine(c.s+.5,c.home)-innerLine(c.s-.5,c.home)
}
function createCar(r,c){
 c.home=c.d;c.yaw=0
 if(!survey&&c.home< -2.4)fitReturn(c)
 const q=r.at(c.s,c.d),compact=c.model==='Pearl'||c.model==='SkyBlue'||c.model==='Oxblood'
 const b=body(q.x,q.y,q.a+c.yaw,compact?3.91:4.46,compact?1.724:1.808,compact?1095:1370)
 c.body=b;c.loose=false;c.quiet=0
 b.vx=b.c*c.v;b.vy=b.s*c.v
 return c
}
function newCar(game,s,d,v){
 const q=game.road.at(s,d)
 game.s=s;game.d=d;game.v=v;game.yaw=0
 const b=body(q.x,q.y,q.a,game.car===2?3.91:4.46,1.808,game.car===2?1120:1375)
 b.vx=b.c*v;b.vy=b.s*v
 game.body=b;game.steer=0;game.steerInput=0;game.backDelay=0
 game.wheelTravel=0;game.reverse=false;game.lean=0;game.dv=0;game.lat=0
 game.shock=0;game.bump=0;game.lastCrash=-2;game.lastTurn=-2
 game.cameraHeading=q.a;game.speedGoal=13.3
 game.lesson='';game.lockedAt=null;game.lessonTurn=game.turns
}
export function setup(game){
 const r=game.road
 if(!r.kerbs)r.kerbs=makeKerbs(r)
 game.manual=true;game.cruise=false;game.crashes=0;game.turns=0;game.phase=[2,0]
 game.traffic=game.traffic.filter(a=>!reserve(a.s))
 const entry=abs(game.s-712.5)<.3
 newCar(game,game.s,entry?-2.82:0,0)
 if(entry)game.lesson='ready'
 const red={phase:[0,0]}
 for(const c of game.traffic){
  if(survey)c.v=governed(red,c.s,0,c.v)
  createCar(r,c)
 }
 // A hand-picked sequence of local vehicles leaves room for the opening
 // turn. These are physical cars and can be nudged out of their bays.
 let id=500
 const add=(s,d,v,model,parked=false)=>{
  s=wrap(s)
  if(reserve(s)||abs(delta(game.s,s))<7||game.traffic.some(c=>abs(delta(c.s,s))<12&&abs(c.d-d)<2.1))return
  // Keep the intended cruising speed, but let a waiting driver start safely.
  const speed=v,near=delta(s,game.s)
  if(survey)v=governed(red,s,0,v)
  if(near>0&&near<34&&abs(d-game.d)<1.96)v=Math.min(v,Math.max(0,(near-7.13)*.8))
  game.traffic.push(createCar(r,{s,d,v,speed,id:id++,model,parked,passed:false}))
 }
 add(31,-.1,8.2,'Aftab');add(24,-2.87,11.8,'Pearl');add(54,-2.87,12.6,'SkyBlue')
 for(const c of game.traffic)if(c.s===31)c.speed=11.22
 if(game.s>250&&abs(game.s-712.5)>30){
  add(game.s+23,.05,10.55,'Cedar');add(game.s+15,-2.87,13.3,'Aftab')
 }
 add(wrap(game.s-15),-2.87,12.1,'SkyBlue')
 for(const [i,bay] of [29,36,48,65,72,107,119,148,161,202,228,235,265,304,337,354,382,409,427,480,575,650,685,754,775,812,858,915,1057,1132,1284,1370,1460,1920,2012,2184,2382,2536,2608,2731,2767,2899,2956,3022,3085,3175,3224].entries()){
  const s=bay+(bay>1760?shift:0)
  if(!game.traffic.some(c=>c.parked&&abs(delta(s,c.s))<5))add(s,3.44,0,['Pearl','Aftab','Cedar','Oxblood','SkyBlue'][i%5],true)
 }
 if(survey){
  for(let j=0;j<142;j++){
   const s=1518+69.1*j+Math.sin(j*2.1)*21
   if([2380,2343,3472,5889,6946,9142,10673].some(i=>abs(i-s)<105))continue
   const e=r.edges[Math.round(s*r.f)*2]*.001
   if(e<4.54)continue
   add(s,Math.min(3.4,e-1.17),0,['Pearl','Aftab','Cedar','Oxblood','SkyBlue'][j%5],true)
  }
 }
 // Through traffic uses two lanes so the curb lane can remain occupied.
 for(const c of game.traffic)if(!c.parked&&c.d>2){
  c.d=.08;createCar(r,c)
 }
}
export function recover(game,opening=false){
 if(!game.manual)return false
 const r=game.road,origin=opening?712.5:game.s
 for(let i=0;i<28;i++){
  const s=wrap(origin+(opening?-i:Math.ceil(i/2)*(i%2?-1:1))*5.4)
  if(reserve(s))continue
  for(const lane of opening?[-2.82]:[0,-2.78]){
   const d=innerLine(s,lane)
   const q=r.at(s,d)
   if(game.traffic.some(c=>{
    const rear=delta(c.s,s),lane=abs(c.d-d)<2.18+1.4*abs(sin(c.yaw))
    // Leave a full reaction tick and braking distance behind the reset point.
    if(lane&&rear>0&&c.v>0&&rear<7.35+.12*c.v+c.v*c.v/11.6)return true
    return (lane||abs(rear)>80)&&abs(c.body.x-q.x)<8&&abs(c.body.y-q.y)<8&&hyp(c.body.x-q.x,c.body.y-q.y)<(opening?7.4:5.7)
   }))continue
   newCar(game,s,d,0)
   if(opening)game.lesson='ready'
   game.cruise=false;game.target=d;game.input={};game.updateNearest()
   return true
  }
 }
 return false
}


// A 34 m lookahead spans at most three bins, including across the lap seam.
const trafficBins=Math.floor(L/18),perMetre=trafficBins/L
function trafficIndex(g){
 const list=g.traffic
 if(!g.lanes||g.lanes.next.length!==list.length){
  g.lanes={first:new Int32Array(trafficBins),next:new Int32Array(list.length)}
 }
 const {first,next}=g.lanes
 first.fill(-1)
 for(let i=0;i<list.length;i++){
  const c=list[i]
  if(c.parked&&!c.loose)continue
  const bin=Math.floor(c.s*perMetre)
  next[i]=first[bin];first[bin]=i
 }
 return g.lanes
}
// Project a displaced car's full silhouette onto the lane normal. Allow
// for the approaching car and a curved lane through the wreck's corners.
function wreckWidth(r,c){
 return 1.06+c.body.b*abs(cos(c.yaw))+c.body.l*abs(sin(c.yaw))+3*abs(r.curve(c.s))
}
function driveTraffic(g,h){
 if(survey)updateSignal(g)
 const tick=g.tick=((g.tick||0)+1),r=g.road,b=g.body
 const {first,next}=trafficIndex(g)
 // Only oncoming drivers with enough distance to brake yield to the
 // indicated U-turn. Vehicles already in the opening must clear it first.
 const turning=!!g.lesson||((g.s>705&&g.s<745)&&(g.d<-1.84)&&(g.v>0&&g.v<5.4))||
   (abs(g.s-north)<12&&abs(g.yaw)>.28)
 for(const c of g.traffic){
  const o=c.body
  if(c.loose){
   pose(o,o.a+o.w*h);o.w=approach(o.w,0,(.7+abs(o.w))*h)
   let v=o.c*o.vx+o.s*o.vy,t=o.c*o.vy-o.s*o.vx
   v=approach(v,0,h*(c.parked?5.3:c.age<.28?.92:5.2));t=approach(t,0,7.2*h)
   o.vx=o.c*v-o.s*t;o.vy=o.s*v+o.c*t
   o.x+=o.vx*h;o.y+=o.vy*h;c.age+=h;c.v=v
   if(c.age<3.2||hyp(o.vx,o.vy)+abs(o.w)>.006){
    for(const wall of r.kerbs.get(tile(o.x,o.y))||[])contact(o,wall)
    for(const other of g.traffic){
     if(other===c||abs(o.x-other.body.x)>6||abs(o.y-other.body.y)>6)continue
     if(contact(o,other.body)>3){other.loose=true;other.age=0}
    }
   }
   const q=tag(r,o,c.s)
   c.s=q.s;c.d=q.d;c.yaw=angle(o.a-q.p.a)
   if(c.age>4.8&&!c.parked&&abs(c.d-c.home)<.56&&abs(c.yaw)<.093&&o.damage<.28&&abs(delta(c.s,g.s))>75){
    c.loose=false;c.yaw=0;c.v=0
   }
   continue
  }
  if(c.parked)continue
  if((tick+c.id)%11===0||c.cap===undefined){
   c.cap=governed(g,c.s,c.v,r.limit(c.s,c.speed,3.38))
   const near=delta(c.s,g.s),diff=abs(g.d-c.d)
   const wide=1.96+abs(sin(g.yaw))*1.41
   if(near>0&&near<34&&diff<wide)c.cap=Math.min(c.cap,Math.max(0,g.v*cos(g.yaw)+(near-7.13)*.8))
   if(turning){
    const gap=north-c.s
    if(gap>6&&gap<68&&(c.yielding||gap>12+c.v*.13+c.v*c.v/10.6)){
     c.yielding=true
     c.cap=Math.min(c.cap,Math.max(0,Math.min((gap-13)*.88,Math.sqrt(8.4*Math.max(0,gap-12)))))
    }else c.yielding=false
   }else c.yielding=false
   const bin=Math.floor(c.s*perMetre)
   for(let k=0;k<3;k++)for(let j=first[(bin+k)%trafficBins];j>=0;j=next[j]){
    const n=g.traffic[j],d=delta(c.s,n.s)
    if(d<=0||d>=34||abs(c.d-n.d)>(n.loose?wreckWidth(r,n):1.91))continue
    const speed=n.loose?Math.max(0,n.v*cos(n.yaw)):n.v
    c.cap=Math.min(c.cap,Math.max(0,speed+(d-7.35)*.84))
    if(n.loose)c.cap=Math.min(c.cap,Math.sqrt(Math.max(0,speed*speed+10.4*(d-7.35))))
   }
   c.braking=c.cap<c.v-.4
  }
  c.v=approach(c.v,c.cap,h*(c.v>c.cap?6.5:2.25))
  c.s=wrap(c.s+c.v*h/clamp(1-r.curve(c.s)*c.d,.55,1.55))
  if(!survey&&c.home< -2.4)fitReturn(c)
  const q=r.at(c.s,c.d,0,c.location||(c.location={}))
  pose(o,q.a+c.yaw);o.x=q.x;o.y=q.y;o.w=q.k*c.v;o.vx=c.v*o.c;o.vy=c.v*o.s
  const rel=delta(g.s,c.s)
  if(rel>7&&rel<35){c.inFront=true;c.passed=false}
  if(rel<-5&&rel>-20&&!c.passed&&c.inFront&&g.v>c.v+1.2){
   c.passed=true;g.clean++;g.events.push(['pass',g.clean])
  }
  if(rel<-25)c.inFront=false
 }
}
function resolve(g,h){
 const b=g.body
 for(let pass=0;pass<2;pass++){
  for(const wall of g.road.kerbs.get(tile(b.x,b.y))||[])contact(b,wall)
  for(const c of g.traffic){
   if(abs(b.x-c.body.x)>6||abs(b.y-c.body.y)>6)continue
   if(contact(b,c.body)>2){c.loose=true;c.age=0;c.braking=true}
  }
 }
 if(b.hit>.38&&g.time-g.lastCrash>.19){
  g.lesson=''
  g.lastCrash=g.time;g.shock=Math.min(1,b.hit*.18);g.bump=.35*g.shock
  g.cruise=false;g.crashes++
  g.events.push(['impact',b.hit])
 }
 b.hit=0
}
// Force-limited bicycle model. Low-speed no-slip constraints transition
// continuously to a friction circle. A side impact can deflect both cars.
export function advance(g,h){
 const r=g.road,b=g.body,i=g.input
 g.time+=h
 g.handTime=Math.max(0,g.handTime-h);g.shock=Math.max(0,g.shock-h*1.7)
 g.flash=Math.max(0,g.flash-h);g.bump=Math.max(0,g.bump-h)
 g.blink=Math.max(0,g.blink-h)
 const v=b.c*b.vx+b.s*b.vy,u=b.c*b.vy-b.s*b.vx,speed=abs(v)
 const p=r.at(g.s,g.d,0,g.track||(g.track={}))
 let wheel=i.steer||0,gas=i.gas?1:0,stop=i.brake?1:0,parking=!!i.park
 if(gas||stop||parking||abs(wheel)>.01)g.cruise=false
 if(!parking&&stop&&v<.25&&!gas)g.backDelay+=h
 else g.backDelay=0
 if(g.backDelay>.32)g.reverse=true
 if((gas&&v>-.26)||parking||g.cruise)g.reverse=false
 if(g.reverse){const t=gas;gas=stop;stop=t}
 const maxSteer=clamp(.615/(1+.0043*speed*speed),.117,.615)
 // A hill-start lesson only at the practice marker. Holding the left
 // pad meters the pedals. The tyres still have to make the whole turn,
 // including waiting for a safe approach and yielding to crossing cars.
 if(g.lesson){
  if(gas||stop||parking||wheel>.08||g.cruise){g.lesson=''}
  else if(g.lesson==='finish'){
   wheel=0;stop=clamp(v*.47,.28,1)
   if(!i.steer&&speed<.18)g.lesson=''
  }else{
   if(wheel<-.04&&g.lesson==='ready')g.lesson='approach'
   let goal=wheel<-.04?3.38:0
   if(g.lesson==='approach'&&g.s>=727.2&&g.s<755){
    g.lesson='turn'
    g.lockedAt=b.a
   }
   if(g.lesson==='turn'){
    const yaw=angle(g.lockedAt-b.a)
    if((yaw>2.978||yaw<-2.9)&&g.turns>g.lessonTurn){
     g.lesson='rollout';g.rolled=0
    }
   }
   if(g.lesson==='approach'){
    const q=r.at(g.s+3.5,-2.82)
    const x=q.x-b.x+rear*b.c,y=q.y-b.y+rear*b.s
    wheel=clamp(atan(2*wheelbase*(b.c*y-b.s*x)/Math.max(1,x*x+y*y))/maxSteer,-.2,.2)
    for(const car of g.traffic){
     const h=delta(g.s,car.s)
     if(h>0&&h<15&&abs(car.d-g.d)<1.9)goal=Math.min(goal,Math.max(0,car.v+(h-6.6)*.43))
    }
   }else if(g.lesson==='turn')wheel=-1
   else wheel=0
   if(g.lesson==='rollout'){
    g.rolled+=h
    if(g.rolled>.86){goal=0;g.lesson='finish'}
   }
   gas=clamp((goal-v)*1.56+.094,0,1)
   stop=clamp((v-goal-.016)*.63,0,1)
   if(!goal){stop=.79;gas=0}
  }
 }
 if(g.cruise){
  const reach=clamp(2.86+speed*.405,3.7,9.55)
  const aim=r.at(g.s+reach-rear)
  const dx=aim.x-b.x+rear*b.c,dy=aim.y-b.y+rear*b.s
  wheel=clamp(atan(2*wheelbase*(b.c*dy-b.s*dx)/Math.max(1,dx*dx+dy*dy))/maxSteer,-1,1)
  let goal=governed(g,g.s,v,r.limit(g.s,13.48,3.03))
  for(const c of g.traffic){
   const rel=delta(g.s,c.s)
   if(rel<=0||rel>=34)continue
   // Cruise tracks the centreline and cuts slightly inside a bend.
   const side=abs(c.d-g.d)
   if(c.loose?Math.min(abs(c.d),side)>wreckWidth(r,c)+.18:side>1.93)continue
   const speed=c.loose?Math.max(0,c.v*cos(c.yaw)):c.v
   goal=Math.min(goal,Math.max(0,speed+(rel-8)*.72))
  }
  gas=clamp((goal-v)*.73,0,1);stop=clamp((v-goal)*.43,0,1)
 }
 g.steerInput=approach(g.steerInput,wheel,h*(abs(wheel)>.01?3.97:clamp(.856*speed,1.69,5.12)))
 g.steer=g.steerInput*maxSteer
 const grip=(8.58-2.55*(g.wet??(g.rain?1:0)))*(1-.09*b.damage)
 const grade=p.grade*cos(g.yaw)+(p.cant-.012*g.d/Math.sqrt(.36+g.d*g.d)*p.crown)*sin(g.yaw)
 const top=g.reverse?7.2:([32,35,33][g.car]||32)*(1-.36*b.damage)
 const dir=g.reverse?-1:1
 const drive=(g.reverse?3.7:[4.0,4.4,4.77][g.car])*(1-.51*b.damage)
 let a=dir*gas*drive*clamp(1-(v/top)**2,0,1)-.00056*v*speed-.019*v-9.81*grade
 if(gas&&v*dir<-.08){stop=1;a=0}
 const rolling=.135+(gas?.01:.28)
 const brake=parking?5.45:stop*grip
 let f=approach(v+a*h,0,(brake+rolling)*h)
 if(!gas&&speed<.08)f=0
 if(f*dir>top)f=approach(f,dir*top,5.3*h)
 const acc=(f-v)/h
 const limit=Math.sqrt(Math.max(.28,grip**2-Math.min(abs(acc),grip)**2))
 let wanted=f*Math.tan(g.steer)/wheelbase
 wanted=clamp(wanted,-limit/Math.max(.24,speed),limit/Math.max(.24,speed))
 if(parking)wanted*=1.3
 b.w=approach(b.w,wanted,(parking?2.15:4.75)*h)
 let lateral=approach(u,rear*b.w,(parking?3.17:limit)*h)
 const da=b.w*h
 pose(b,b.a+da)
 if(speed>5){
  const residual=clamp(f*da,-limit*h,limit*h)
  lateral+=residual-f*da
 }
 b.vx=b.c*f-b.s*lateral;b.vy=b.s*f+b.c*lateral
 b.x+=b.vx*h;b.y+=b.vy*h
 driveTraffic(g,h);resolve(g,h)
 const q=tag(r,b,g.s)
 if(abs(delta(g.s,q.s))>100&&g.time-g.lastTurn>1){
  g.turns++;g.lastTurn=g.time;g.events.push(['uturn',q.s>2000])
 }
 g.s=q.s;g.d=q.d;g.yaw=angle(b.a-q.p.a)
 g.v=b.c*b.vx+b.s*b.vy;g.lat=b.c*b.vy-b.s*b.vx
 g.target=clamp(g.d,-2.87,2.87)
 g.braking=stop>.05||parking||acc<-2.3
 g.dv=smooth(g.dv,clamp((g.v-v)/h,-13,9),10,h)
 g.lean=smooth(g.lean,clamp(g.v*b.w*.005,-.051,.051),7,h)
 g.peak=Math.max(g.peak,g.v);g.moving=g.moving||abs(g.v)>.22
 g.wheelTravel+=g.v*h;g.travel+=hyp(b.vx,b.vy)*h
 g.travelLap+=Math.max(0,g.v*cos(g.yaw))*h
 if(g.travelLap>=L){g.lap++;g.travelLap-=L;g.events.push(['lap',g.time-g.lapStart]);g.lapStart=g.time}
 const drift=angle(b.a-g.cameraHeading)
 g.cameraHeading=angle(g.cameraHeading+drift*(1-Math.exp(-8.9*h)))
 if(Math.floor(g.time*30)!==Math.floor((g.time-h)*30))g.updateNearest()
}

