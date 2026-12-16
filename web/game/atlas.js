import {stops,L,clamp,mix,mod,lane,models} from './route.js'
import {south,north,folder,survey,junction} from './layout.js'
let plans,ready=null
export const loadAtlas=()=>ready||(ready=fetch(folder+'plan.json').then(r=>r.json()).then(d=>plans=d).catch(()=>plans=[[],[],[],[],[],[]]))
export function atlas(canvas,road,active,visited,fa,all){
 const w=canvas.clientWidth,h=canvas.clientHeight,c=canvas.getContext('2d')
 const scale=Math.min(window.devicePixelRatio||1,2)
 canvas.width=Math.round(w*scale);canvas.height=Math.round(h*scale);c.scale(scale,scale)
 const focus=road.at(stops[active][0])
 // Keep the map inside the *actual* unobscured viewport. The card height
 // depends on language, phone orientation and the browser's safe area.
 const panel=canvas.parentElement.querySelector('.places').getBoundingClientRect()
 const header=canvas.parentElement.querySelector('.top').getBoundingClientRect()
 const geo=canvas.parentElement.querySelector('.geo').getBoundingClientRect()
 const credit=canvas.parentElement.querySelector('.osm')
 const tall=panel.width>w*.61
 const x0=tall||!fa?15:panel.right+8,x1=tall||fa?w-15:panel.left-8
 credit.style.top=tall?Math.round(panel.top-credit.offsetHeight-9)+'px':'auto'
 credit.style.bottom=tall?'auto':'var(--bottom)'
 const y0=Math.max(header.bottom+5,64,tall&&all?geo.bottom+2:0),y1=credit.getBoundingClientRect().top-5
 const midX=(x0+x1)/2,midY=(y0+y1)/2
 const k=all?Math.max(.01,Math.min((x1-x0-36)/(survey?2080:1140),(y1-y0-45)/(survey?5560:1220))):Math.min((x1-x0)/500,(y1-y0)/510)
 const H=all?(survey?[-2721.803,-807.079]:[-535,-434]):[focus.x,focus.y]
 const xy=(x,y)=>[midX+(y-H[1])*k,midY-(x-H[0])*k]
 const f=c.createRadialGradient(midX,midY,0,midX,midY,Math.max(w,h)*.7)
 f.addColorStop(0,'#173940');f.addColorStop(1,'#071d23');c.fillStyle=f;c.fillRect(0,0,w,h)
 c.lineCap='round';c.lineJoin='round'
 for(const j of [5,1,0,2,3,4]){
  c.beginPath()
  for(const list of plans?.[j]||[]){
   const [x,y]=xy(list[0],list[1])
   if(j===0&&(x< -54||y< -54||x>w+54||y>h+54))continue
   c.moveTo(x,y)
   for(let m=2;m<list.length;m+=2)c.lineTo(...xy(list[m],list[m+1]))
  }
  const col=['#25474a','#2c7980','#295058','#345861','#426169','#244f44'][j]
  if(j===5||j===0){c.fillStyle=col;c.fill()}
  else {c.strokeStyle=col;c.lineWidth=Math.max(.6,k*[0,8,1.6,4,8,0][j]);c.stroke()}
 }
 const blocks=[[geo.left-5,geo.top-4,geo.right+5,geo.bottom+4]]
 const dots=stops.map(([s])=>{const p=road.at(s);return xy(p.x,p.y)})
 for(const [i,[x,y]] of dots.entries()){
  const r=i===active?19:all?9:13
  blocks.push([x-r,y-r,x+r,y+r])
 }
 const fits=(x,y,w,h)=>x>=x0&&x+w<=x1&&y>=y0&&y+h<=y1&&!blocks.some(([l,t,r,b])=>x<r&&x+w>l&&y<b&&y+h>t)
 c.font='600 13px '+(fa?'Vazir':'Manrope');c.fillStyle='#a2c3bf9c';c.textAlign='center'
 for(const [x,y,en,faLabel,a] of [[-442,-585,'Valiasr','ولیعصر',-1.16],[-165,-617,'Ferdows','فردوس',0],[130,-25,'Tajrish','تجریش',0],[-102,-130,'Shemiran','شمیران',0],[-892,-1033,'Mahmoudieh','محمودیه',0],[-966,-781,'Zafaraniyeh','زعفرانیه',0],[-247,93,'Maqsud Beyk','مقصودبیک',0],[115,-263,'Sa’dabad','سعدآباد',0]]){
  const q=xy(x,y)
  if(all||Math.hypot(q[0]-midX,q[1]-midY)<65)continue
  const tw=c.measureText(fa?faLabel:en).width+10
  if(!fits(q[0]-tw/2,q[1]-15,tw,21))continue
  blocks.push([q[0]-tw/2,q[1]-15,q[0]+tw/2,q[1]+6])
  c.save();c.translate(...q);c.rotate(a);c.fillText(fa?faLabel:en,0,0);c.restore()
 }
 c.beginPath()
 for(let s=0;s<L;s+=4){
  const p=road.at(s),q=xy(p.x,p.y)
  if(!s)c.moveTo(...q);else c.lineTo(...q)
 }
 c.closePath()
 c.strokeStyle='#142d33';c.lineWidth=all?7:9;c.stroke()
 c.shadowColor='#ffae36';c.shadowBlur=6;c.strokeStyle='#f3ae38';c.lineWidth=all?2.7:3.4;c.stroke()
 c.shadowBlur=0
 if(survey){
  // The eastern leg returns towards the mountains. Preserve a contrasting
  // rim on the two way section where the map scale is very small.
  c.beginPath()
  for(let s=6980;s<10590;s+=5){
   const p=road.at(s),q=xy(p.x,p.y)
   if(s===6980)c.moveTo(...q);else c.lineTo(...q)
  }
  c.strokeStyle='#81dfc6';c.lineWidth=all?2.7:3.4;c.stroke()
 }
 c.save()
 const q=road.at(stops[active][0])
 c.translate(...xy(q.x,q.y));c.rotate(q.a);c.fillStyle='#fff5d4'
 c.beginPath();c.moveTo(0,-34);c.lineTo(-6.3,-22);c.lineTo(6.3,-22);c.closePath();c.fill()
 c.restore()
 const hot=[]
 for(const i of [...stops.map((v,i)=>i).filter(i=>i!==active),active]){
  const p=road.at(stops[i][0]),pos=xy(p.x,p.y)
  if(pos[0]<0||pos[0]>w||pos[1]<0||pos[1]>h)continue
  const on=active===i,acquired=visited.includes(i)
  hot.push([...pos,i]);c.save();c.translate(...pos)
  c.beginPath();c.arc(0,0,on?15:all?5:8,0,Math.PI*2)
  c.fillStyle=on?'#ffbd39':acquired?'#76edcd':'#133138';c.fill()
  c.strokeStyle=on?'#fff3d7':'#ffc859';c.lineWidth=on?3:2;c.stroke()
  if(on){c.fillStyle='#0c2023';c.beginPath();c.arc(0,0,5,0,Math.PI*2);c.fill()}
  c.restore()
 }
 // Pin captions double as touch targets. Place the selected stop first,
 // then use greedy, collision-free positions for the main intersections.
 c.save()
 c.textAlign='center';c.textBaseline='middle'
 c.direction=fa?'rtl':'ltr'
 const order=survey?[0,13,10,14,12,11,4,3,7,15]:[0,4,7,3,5,1,8,2,6,9]
 const hitLabels=[]
 for(const i of new Set([active,...order])){
  const [x,y]=dots[i]
  if(x<x0||x>x1||y<y0||y>y1)continue
  const on=i===active,txt=stops[i][fa?2:1]
  c.font=(on?'800 ':'700 ')+(fa?'14px Vazir':'12px Manrope')
  const tw=Math.ceil(c.measureText(txt).width)+16,th=fa?25:23,side=on?24:14
  const right=x+side,left=x-side-tw,center=x-tw/2
  const lr=(x<midX||survey&&[0,12,14].includes(i))?[right,left]:[left,right]
  const options=[...lr.map(X=>[X,y-th/2]),[center,y+side],[center,y-side-th],...lr.map(X=>[X,y+side-3]),...lr.map(X=>[X,y-side-th+3])]
  for(const [X,Y] of options){
   if(!fits(X,Y,tw,th))continue
   blocks.push([X-4,Y-3,X+tw+4,Y+th+3])
   c.fillStyle=on?'#ffcb59':'#071f26ee'
   c.beginPath()
   if(c.roundRect)c.roundRect(X,Y,tw,th,7)
   else c.rect(X,Y,tw,th)
   c.fill();c.fillStyle=on?'#092128':'#f3f5ed'
   c.fillText(txt,X+tw/2,Y+th*.54)
   hitLabels.push({x:X,y:Y,w:tw,h:th,i});break
  }
 }
 c.restore();hot.labels=hitLabels
 return hot
}
const hues=['#ffb427','#315260','#9f3337','#e9e2d5','#76919d','#e1c07c']
const chain=(c,ps,col,w)=>{
 c.beginPath()
 for(let i=0;i<ps.length;i++)i?c.lineTo(...ps[i]):c.moveTo(...ps[i])
 c.strokeStyle=col;c.lineWidth=w;c.stroke()
}
function dot(c,x,y,r,col){c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill()}
function box(c,x,y,w,h,r,col){
 c.fillStyle=col;c.beginPath();c.roundRect(x,y,w,h,r);c.fill()
}
function auto(c,hue,brake=0){
 const paint=hues[hue]
 c.save()
 if(hue===2)c.scale(.97,.92)
 box(c,-.79,-2.04,2.21,4.7,.47,'#100e1c65')
 for(const x of [-1.06,.8])for(const y of [-1.74,1])box(c,x,y,.26,.74,.09,'#101617')
 box(c,-.951,-2.32,1.902,4.64,.345,'#18242c')
 box(c,-.89,-2.24,1.78,4.46,.337,paint)
 box(c,-.821,-2.13,1.37,4.32,.309,'#ffefb942')
 box(c,-.945,-.99,1.89,2.63,.45,'#132b36')
 box(c,-.78,-.94,1.56,.8,.222,'#506974')
 box(c,-.655,-.914,1.151,.692,.14,'#a9ccce3b')
 box(c,-.74,.82,1.48,.58,.147,'#3f5059')
 box(c,-.829,-.269,1.66,1.35,.246,paint)
 box(c,-.76,-.204,1.25,1.12,.172,'#f0eac03b')
 if(!hue){box(c,-.44,-.102,.88,.296,.064,'#252625');box(c,-.37,-.093,.74,.206,.04,'#fff1ac')}
 box(c,-.81,2.05,1.62,.127,.03,'#212b2a')
 for(const x of [-1,1]){
  box(c,.63*x-.175,1.949,.36,.14,.042,brake?'#ff7955':'#be3e27')
  box(c,.63*x-.18,-2.18,.352,.144,.042,'#fff4ba')
  box(c,1.018*x-.11,-.707,.23,.2,.081,paint)
 }
 c.restore()
}
export function paintGarage(canvas,index,angle){
 const c=canvas.getContext('2d'),w=innerWidth,h=innerHeight
 c.fillStyle='#0a232a';c.fillRect(0,0,w,h)
 c.save();c.translate(w/2,h*.433);const k=Math.min(w*.107,h*.079);c.scale(k,k)
 dot(c,0,0,3.26,'#13343b');dot(c,0,0,3.08,'#1d434a')
 c.rotate(angle);auto(c,index);c.restore()
}
function tree(c,x,y,size,j){
 dot(c,x+.76,y+.97,size*1.09,'#23261766')
 dot(c,x,y,size,'#2b513f')
 const warm=j%4===0
 dot(c,x-.23,y-.26,size*.94,warm?'#959539':'#5a813b')
 dot(c,x-.64,y-.66,size*.592,warm?'#d7a936':'#94a943')
 dot(c,x+.47,y-.63,size*.43,warm?'#f7bf41':'#c3bd4a')
 dot(c,x-.26,y+.6,size*.491,warm?'#a69a39':'#6e984a')
}
// Draw the same city as the paper map. World coordinates are north, east
// in metres. Tile the paths once, so a slow phone need only draw the blocks
// in view. Large polygons and roads may fall into more than one tile.
let paperTiles=null
const cell=x=>Math.floor(x/80),key=(i,j)=>i*4096+j
function cityUnderlay(c,pos,a,reach,day){
 if(!plans||typeof Path2D==='undefined')return
 if(!paperTiles){
  paperTiles=new Map()
  for(const id of [5,1,2,3,4,0])for(const line of plans[id]){
   if(line.length<4)continue
   let minX=Infinity,minY=Infinity,maxX=-Infinity,maxY=-Infinity
   const path=new Path2D()
   for(let i=0;i<line.length;i+=2){
    const x=line[i],y=line[i+1]
    if(!i)path.moveTo(y,-x);else path.lineTo(y,-x)
    minX=Math.min(minX,x);minY=Math.min(minY,y);maxX=Math.max(maxX,x);maxY=Math.max(maxY,y)
   }
   if(id===5||id===0)path.closePath()
   const item={id,path,minX,minY,maxX,maxY,idx:Math.abs(Math.floor(minX+2*maxY))%4}
   for(let i=cell(minX);i<=cell(maxX);i++)for(let j=cell(minY);j<=cell(maxY);j++){
    const k=key(i,j)
    if(!paperTiles.has(k))paperTiles.set(k,[])
    paperTiles.get(k).push(item)
   }
  }
 }
 const x0=pos.x-reach,x1=pos.x+reach,y0=pos.y-reach,y1=pos.y+reach
 const layers=[[],[],[],[],[],[]],found=new Set()
 for(let i=cell(x0);i<=cell(x1);i++)for(let j=cell(y0);j<=cell(y1);j++){
  const lot=paperTiles.get(key(i,j))
  if(lot)for(const m of lot){
   if(m.minX>x1||m.maxX<x0||m.minY>y1||m.maxY<y0||found.has(m))continue
   found.add(m);layers[m.id].push(m)
  }
 }
 c.save();c.rotate(-a);c.translate(-pos.y,pos.x)
 c.fillStyle=day?'#94a967':'#879654'
 for(const m of layers[5])c.fill(m.path)
 for(const i of [1,2,3,4]){
  c.strokeStyle=i===1?'#56a8a4':day?'#a19a87':'#897d72'
  c.lineWidth=[0,2.4,1.75,4.65,7.1][i]
  for(const m of layers[i])c.stroke(m.path)
 }
 c.save();c.translate(2,1.35);c.fillStyle='#4934286b'
 for(const m of layers[0])c.fill(m.path)
 c.restore();c.lineWidth=.32;c.strokeStyle='#836b50'
 for(const m of layers[0]){
  c.fillStyle=['#e0b588','#f4c999','#cba38b','#e6b9a0'][m.idx]
  c.fill(m.path);c.stroke(m.path)
 }
 c.restore()
}
// Store the centreline in metres once. Even the longest loop then needs
// no curve lookups or allocations for road outside the Light camera.
const planSamples=new WeakMap()
function centreline(road){
 if(planSamples.has(road))return planSamples.get(road)
 const out=new Float64Array(2*Math.ceil(L/4))
 for(let i=0;i<out.length;i+=2){
  const v=road.at(i*2);out[i]=v.x;out[i+1]=v.y
 }
 planSamples.set(road,out)
 return out
}
export function mini(canvas,g,day){
 const c=canvas.getContext('2d'),w=innerWidth,h=innerHeight,r=g.road,pos=r.at(g.s,g.manual?g.d:0),l=g.manual?0:g.d
 const k=Math.min(w/20,h/35),a=g.manual?g.cameraHeading:pos.a
 const wet=clamp(g.wet||0),pavement=wet>.3?(day?'#3d535d':'#364950'):(day?'#50595e':'#4a525b')
 const cosine=Math.cos(a),sine=Math.sin(a)
 c.fillStyle=day?'#dec9af':'#bc9575';c.fillRect(0,0,w,h)
 const xy=(x,y)=>[(y-pos.y)*cosine-(x-pos.x)*sine,-(x-pos.x)*cosine-(y-pos.y)*sine]
 const at=(s,d=0)=>{const v=r.at(s,d);return xy(v.x,v.y)}
 const reach=Math.min(106,Math.hypot(w,h)/k)
 c.save();c.translate(w/2-l*k*.35,h*.68);c.scale(k,k);c.lineJoin='round';c.lineCap='round'
 cityUnderlay(c,pos,a,reach,day)
 const visible=[],curve=centreline(r),rx=reach*.65+12,ry=reach*.77+15
 let was=false,path=[]
 for(let i=0;i<curve.length;i+=2){
  const dx=curve[i]-pos.x,dy=curve[i+1]-pos.y
  if(Math.abs(dy*cosine-dx*sine)<rx&&Math.abs(dx*cosine+dy*sine)<ry){
   if(!was){path=[];visible.push(path)}
   path.push(i*2);was=true
  }else was=false
 }
 if(visible.length>=2&&visible[0][0]===0&&visible.at(-1).at(-1)>L-5){
  const end=visible.pop();visible[0]=end.concat(visible[0].map(s=>s+L))
 }
 const blocks=[]
 for(const pts of visible){
  const mid=pts.map(s=>at(s))
  chain(c,mid,'#a98e75',19.2);chain(c,mid,'#ceb597',18.6)
  // A narrow green verge where Valiasr runs beside a plaza. All dividers
  // are below the road paint, including the turn and both Parkway arms.
  chain(c,pts.map(s=>at(s,-7.18)),'#f2d39f',3.67)
  chain(c,pts.map(s=>at(s,-7.18)),'#6d8b4c',3.31)
  for(let j=0;j<pts.length;j++){
   const s=pts[j],q=at(s,-7.22)
   if(Math.round(s/4)%3===0)tree(c,...q,1.21,Math.round(mod(s,L)/4)+3)
   else {
    dot(c,q[0],q[1],.62,'#416343')
    dot(c,q[0]-.17,q[1]-.18,.49,'#a6b653')
    dot(c,q[0]-.13,q[1]-.2,.21,'#ffcc98')
    dot(c,q[0]+.19,q[1]+.09,.14,'#fa7281')
   }
  }
  // Buildings stay put as the edge of the screen advances. After the
  // seam, their phase is measured relative to station zero again.
  for(let s=Math.ceil(pts[0]/12)*12;s<pts.at(-1);s+=12){
   if(s>=L&&s-12<L)s=L
   if(survey&&junction.some(x=>Math.abs(s-x)<24))continue
   const p=r.at(s,15),v=xy(p.x,p.y);const j=Math.abs(Math.round(s/12))
   c.save();c.translate(...v);c.rotate(p.a-a)
   const paint=['#e6c3a2','#c8b596','#f3d5ab','#ceb592'][j%4]
   box(c,-4.5,-4.6,11,11,.3,'#47353065');box(c,-5.1,-5.8,11,11,.29,'#83705f')
   box(c,-5.3,-6.3,11,10.9,.3,paint);box(c,-4.6,-5.8,9.6,9.7,.08,'#695c4d33')
   box(c,-3.6,-3.3,2,2.54,.2,'#968674')
   for(let j=0;j<4;j++)box(c,-5.15,-4.82+2.32*j,.165,1.47,.032,'#4b5352')
   c.restore();blocks.push(s)
  }
 }
 for(const pts of visible){
  const mid=pts.map(s=>at(s))
  chain(c,mid,'#196353',10.18);chain(c,mid,'#fff2c5',9.74)
  chain(c,mid,pavement,9.35)
  c.setLineDash([2.32,3.88]);c.lineDashOffset=mod(pts[0],6.2)
  for(let d of [-1.45,1.45])chain(c,pts.map(s=>at(s,d)),'#dad4b6b5',.13)
  c.setLineDash([]);chain(c,pts.map(s=>at(s,-4.35)),'#f2ca78',.086)
  chain(c,pts.map(s=>at(s,4.35)),'#ffffff99',.08)
  for(let j=0;j<pts.length;j++){
   const s=pts[j],q=at(s,4.47)
   if(Math.round(mod(s,L)/4)%2===0)dot(c,q[0],q[1],.073,'#ffe0a3')
   if(Math.abs(mod(s,90)-45)<1.99){
    c.save();c.translate(...mid[j]);c.rotate(r.at(s).a-a)
    for(let m=-4;m<=4;m++)box(c,m*.94-.19,-1,.42,2,0,'#e1d6b39c')
    c.restore()
   }
  }
 }
 // A real paved opening connects the two carriageways on this map.
 const cut=at(south,-4.95)
 if(Math.hypot(...cut)<reach+12){
  c.save();c.translate(...cut);c.rotate(r.at(south).a-a)
  c.fillStyle=pavement;c.fillRect(-2.25,-9,4.5,18)
  for(const n of [-1,1]){
   box(c,-.4,9*n-.085,.8,.17,.06,'#fcde89')
   c.save();c.scale(n,n);c.translate(1.91,3.76)
   chain(c,[[0,1],[0,-1],[-.24,-1.44],[-.85,-1.56],[-1.35,-1.4],[-1.51,-.9]],'#ffeeb7',.14)
   chain(c,[[-1.82,-1.2],[-1.51,-.89],[-1.17,-1.2]],'#ffeeb7',.14)
   c.restore()
  }
  c.restore()
 }
 if(survey&&g.phase){
  // Lay the carriageways flat across each other at Parkway. Keep an
  // approach stripe and the three lamps visible at each stop line.
  for(const pivot of junction){
   const q=at(pivot)
   if(Math.hypot(...q)>reach+20)continue
   c.save();c.translate(...q);c.rotate(r.at(pivot).a-a)
   box(c,-4.68,-9.5,9.36,19,0,pavement)
   c.restore()
  }
  for(const [i,pivot] of junction.entries()){
   const q=at(pivot-13.92),color=g.phase[i]
   if(Math.hypot(...q)>reach+20)continue
   c.save();c.translate(...q);c.rotate(r.at(pivot-13.92).a-a)
   for(let m=-5;m<=5;m++)box(c,m*.809-.21,-3.21,.42,1.95,.002,'#f5eddb9e')
   box(c,-4.46,-.05,8.92,.2,.01,color===0?'#ff9b7e':'#fff7df')
   box(c,4.89,-2.1,1.36,3.65,.42,'#0e2028')
   for(let j=0;j<=2;j++){
    const lamp=['#ff5b47','#ffd45a','#79f4b4'][j]
    dot(c,5.57,-1.36+j*1.08,.42,j===color?lamp:'#30444b')
    if(j===color)dot(c,5.57,-1.36+j*1.08,.71,lamp+'55')
   }
   c.restore()
  }
 }
 for(const s of blocks)for(const n of [0,6]){
  const [x,y]=at(s+n,6.77);tree(c,x,y,1.962+Math.sin(s)*.28,Math.round(s+n))
 }
 for(const car of g.cab?[...g.traffic,g.cab]:g.traffic){
  const q=r.at(car.s,car.d),[x,y]=xy(q.x,q.y)
  if(Math.abs(x)>reach||Math.abs(y)>reach)continue
  c.save();c.translate(x,y);c.rotate(q.a-a+(car.yaw||0))
  auto(c,car===g.cab?0:3+car.id%3);c.restore()
 }
 if(g.gate){
  const [x,y]=at(g.gate[0],g.gate[1]*lane)
  const color=g.file.color
  c.save();c.strokeStyle=color;c.lineWidth=.266
  c.beginPath();c.arc(x,y,1.43+.11*Math.sin(5*g.time),0,2*Math.PI);c.stroke()
  dot(c,x,y,1.3,color+'66');dot(c,x,y,.36,'#fff1a1');c.restore()
 }
 c.translate(l,0);c.rotate(g.manual?g.body.a-a:g.yaw)
 auto(c,g.car,g.braking);c.restore()
 if(wet>.004){
  c.save()
  c.globalAlpha=wet*.12;c.fillStyle='#183950';c.fillRect(0,0,w,h)
  c.globalAlpha=wet*.39;c.strokeStyle='#d1f0ff';c.lineWidth=1;c.beginPath()
  const tick=g.time
  for(let i=0,n=Math.min(220,Math.max(75,w*h/2400));i<n;i++){
   const x=mod((i+.15)*186.17-tick*(78+i%7),w+20)-9
   const y=mod((i+.22)*414.77+tick*(328+i%13*15),h+18)-10
   c.moveTo(x,y);c.lineTo(x-1.94,y+7.3+i%4)
  }
  c.stroke();c.restore()
 }
}
