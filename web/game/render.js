import {D,clamp,mix,mod,rad,ahead,models,lane,damp} from './route.js'
import {loadSet,picture,textures,basis,local,camera,project} from './mesh.js'
import {Sunshower} from './sunshower.js'
import {survey,shift} from './layout.js'
import * as S from './shader.js'
const materialNames=['skyMap','asphalt','walkMap','barkMap','planeMap','laceMap','typeMap','rangeMap','windowMap','shop0','shop1','shop2','shop3','blooms','bazar']
const unit=q=>{const l=Math.hypot(...q);return q.map(v=>v/l)}
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
const wait=()=>new Promise(r=>setTimeout(r,0))
function program(gl,vs,fs){
 const create=(type,s)=>{
  const v=gl.createShader(type)
  gl.shaderSource(v,s);gl.compileShader(v)
  if(!gl.getShaderParameter(v,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(v))
  return v
 }
 const p=gl.createProgram()
 for(const sh of [create(gl.VERTEX_SHADER,vs),create(gl.FRAGMENT_SHADER,fs)]){gl.attachShader(p,sh);gl.deleteShader(sh)}
 gl.linkProgram(p)
 if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p))
 gl.useProgram(p)
 const params={p}
 for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){
  const {name}=gl.getActiveUniform(p,i),n=name.split('[')[0]
  params[n]=gl.getUniformLocation(p,name)
 }
 materialNames.forEach((k,i)=>{if(params[k])gl.uniform1i(params[k],i)})
 if(params.shadowMap)gl.uniform1i(params.shadowMap,15)
 return params
}
export class Renderer{
 constructor(canvas,quality='auto'){
  this.canvas=canvas
  const gl=this.gl=canvas.getContext('webgl2',{antialias:!matchMedia('(pointer:coarse)').matches&&quality!=='eco',alpha:false,stencil:false,depth:true,desynchronized:false,powerPreference:'default',preserveDrawingBuffer:false})
  if(!gl||typeof DecompressionStream==='undefined')throw Error('WebGL 2 unavailable')
  this.phone=matchMedia('(pointer:coarse)').matches||Math.min(screen.width,screen.height)<630
  this.large=gl.getParameter(gl.MAX_TEXTURE_SIZE)>=4096
  this.models=new Map();this.batch=[];this.drawn=0
  this.quality=quality;this.day=0;this.wet=0;this.texUnits=[]
  this.setQuality(quality)
  this.shSize=this.phone?1024:2048
  const shadow=gl.createTexture()
  gl.activeTexture(gl.TEXTURE15)
  gl.bindTexture(gl.TEXTURE_2D,shadow)
  gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,this.shSize,this.shSize,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null)
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE)
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL)
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR)
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR)
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE)
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE)
  const fb=this.fb=gl.createFramebuffer()
  gl.bindFramebuffer(gl.FRAMEBUFFER,fb)
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,shadow,0)
  gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE)
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Depth buffer unavailable')
  gl.bindFramebuffer(gl.FRAMEBUFFER,null)
  gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL)
  this.sky=program(gl,S.skyV,S.skyF)
  this.depth=program(gl,S.depthV,S.depthF)
  this.main=program(gl,S.worldV,S.worldF)
  this.texLoaded=false;this.hasCity=false;this.hasGarage=false
  this.anchor=[0,0,0];this.patch=new Float32Array(36);this.casc=-999
  this.qTime=0;this.frames=0;this.penalty=0
 }
 setQuality(q){
  this.quality=q
  this.level=q==='eco'?0:q==='high'?2:this.phone?1:2
  this.factor=q==='eco'?.80:1
  this.budget=q==='high'?(this.phone?1630000:2950000):q==='eco'?620000:this.phone?989000:2090000
  this.frames=0;this.qTime=0;this.casc=-999;this.resize()
 }
 resize(){
  const w=Math.max(1,innerWidth),h=Math.max(1,innerHeight)
  const f=Math.min(devicePixelRatio||1,this.phone?2.29:1.55,this.large?3840/Math.max(w,h):1880/Math.max(w,h),Math.sqrt(this.budget/(w*h)))*this.factor
  const a=Math.round(w*f),b=Math.round(h*f)
  if(a!==this.canvas.width||b!==this.canvas.height){this.canvas.width=a;this.canvas.height=b}
  this.aspect=w/h
 }
 print(sim,day,camera,zoom){
  // One high resolution still, independent of the adaptive driving buffer.
  // Keep the same lens and weather as the preview. Restore the current
  // frame budget before going back to the road.
  const {canvas}=this,w=canvas.width,h=canvas.height
  const f=Math.min(2.9,2048/Math.max(innerWidth,innerHeight),Math.sqrt((this.phone?1690000:2780000)/(innerWidth*innerHeight)))
  try{
   canvas.width=Math.max(1,Math.round(innerWidth*f))
   canvas.height=Math.max(1,Math.round(innerHeight*f))
   this.drive(sim,day,camera,zoom)
   return canvas.toDataURL('image/jpeg',.95)
  }finally{
   canvas.width=w;canvas.height=h
   this.drive(sim,day,camera,zoom)
  }
 }
 adapt(dt){
  if(this.quality!=='auto'||dt>.55||dt<=0)return
  this.frames++;this.qTime+=dt
  if(this.qTime<2||this.frames<12)return
  const rate=this.frames/this.qTime
  if(rate<28&&this.factor>.69){
   this.factor*=.85
   if(rate<23)this.level=Math.min(1,this.level)
   this.resize()
  }else if(rate<22&&this.level>0){this.level=0}
  else if(rate>50&&this.factor<.97){this.factor=Math.min(1,this.factor*1.082);this.resize()}
  this.fps=rate;this.qTime=0;this.frames=0
 }
 async prepare(name,fn=()=>{}){
  if(!this.texLoaded){
   const gl=this.gl
   const images=await Promise.all(textures.map(picture))
   for(let i=0;i<images.length;i++){
    gl.activeTexture(gl.TEXTURE0+i);const tex=gl.createTexture();this.texUnits[i]=tex
    gl.bindTexture(gl.TEXTURE_2D,tex)
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,images[i])
    gl.generateMipmap(gl.TEXTURE_2D)
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR)
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR)
    if(i===1||i===7||i===6){
     const ext=gl.getExtension('EXT_texture_filter_anisotropic')
     if(ext)gl.texParameterf(gl.TEXTURE_2D,ext.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(4,gl.getParameter(ext.MAX_TEXTURE_MAX_ANISOTROPY_EXT)))
    }
    if(i%5===4)await wait()
   }
   this.texLoaded=true
  }
  fn(.15)
  if(!this.hasGarage){await loadSet('garage',this.gl,this.models,this.batch,t=>fn(.15+(name==='garage'?.85:.11)*t));this.hasGarage=true}
  if(name!=='garage'&&!this.hasCity){
   await loadSet(survey?'survey/city':'city',this.gl,this.models,this.batch,t=>fn(.26+.74*t))
   this.hasCity=true
   this.batch.sort((a,b)=>this.priority(a.label)-this.priority(b.label))
   if(survey&&this.models.has('ParkwaySlow')&&this.models.has('ParkwayStop')){
    const lamps=['ParkwayStop','ParkwaySlow','AvenueSignal']
    for(const m of this.batch){
     const phase=lamps.indexOf(m.label)
     if(phase<0)continue
     for(const obj of m.instances){
      const a=obj.a
      const arm=Math.hypot(a[0]+1803.004,a[1]+1103.39)<.65?0:Math.hypot(a[0]+1813.022,a[1]+1093.49)<.65?1:-1
      if(arm>=0){obj.arm=arm;obj.lamp=phase}
     }
    }
   }
  }
  fn(1)
 }
 priority(n){
  if(n.includes('Body')||n.startsWith('Alloy'))return 0
  if(n.startsWith('Alborz'))return 4
  if(n.startsWith('Chenar')||n.startsWith('CourtyardTree'))return 3
  if(n.startsWith('Pavement')||n.startsWith('Valiasr'))return 1
  return 2
 }
 lights(day){
  this.day=day
  this.sun=unit([-.26,-.95,.326+.39*day])
  this.sun2=unit([.086,-.91,.486+.41*day])
  this.lightU=unit(cross([0,0,1],this.sun));this.lightV=cross(this.sun,this.lightU)
 }
 use(p,c,t,mode){
  const g=this.gl;g.useProgram(p.p)
  for(const k of ['eye','fw','rt','up'])if(p[k])g.uniform3fv(p[k],c[k])
  for(const k of ['sun','sun2','lightU','lightV','anchor'])if(p[k])g.uniform3fv(p[k],this[k])
  if(p.clockTime)g.uniform1f(p.clockTime,t)
  if(p.beauty)g.uniform1f(p.beauty,this.level)
  if(p.lens)g.uniform2f(p.lens,c.tx,c.ty)
  if(p.day)g.uniform1f(p.day,this.day)
  if(p.wet)g.uniform1f(p.wet,mode===1?0:this.wet)
  if(p.displayMode)g.uniform1i(p.displayMode,mode)
 }
 add(m,a){
  const o=this.models.get(m)
  if(o&&o.n*16<o.room.length){o.room.set(a,o.n*16);o.n++}
 }
 panel(b,body){
  if(!body||!body.crush.some(v=>v>.002))return b
  const [front,right,back,left]=body.crush
  b[7]=front;b[11]=back;b[15]=-(1+Math.round(right*1000)+Math.round(left*1000)*1024)
  return b
 }
 vehicle(name,p,steer,distance,braking=0,body=null){
  const b=basis(p.x,p.y,p.z,p.a,p.pitch,p.roll,1,1,1,braking)
  this.add(name+'Body',this.panel(b,body))
  const small=name==='Oxblood'
  for(let i of [-1,1])for(let j of [-1,1]){
   const w=local(b,i*(small?1.22:1.327),j*(small?.721:.743),.302,(j===1?0:Math.PI)+(i>0?steer:0),-distance/.302*j)
   this.add(small?'Alloy1':'Alloy0',w)
  }
 }
 ground(p){
  if(this.patchCount>=9)return
  const i=4*this.patchCount++
  this.patch[i]=p.x;this.patch[i+1]=p.y;this.patch[i+2]=Math.cos(p.a);this.patch[i+3]=Math.sin(p.a)
 }
 drawBatch(){
  const g=this.gl
  for(const m of this.batch)if(m.n>0){
   g.bindVertexArray(m.vao)
   g.bindBuffer(g.ARRAY_BUFFER,m.b)
   g.bufferSubData(g.ARRAY_BUFFER,0,m.room,0,m.n*16)
   g.drawElementsInstanced(g.TRIANGLES,m.ni,m.type,0,m.n)
   this.drawn+=m.ni*m.n/3;this.calls++
   m.n=0
  }
  g.bindVertexArray(null)
 }
 staticPass(c,shade,rear=false){
  const eye=shade?this.anchor:c.eye,f=c.fw,right=c.rt,top=c.up,ex=Math.sqrt(1+c.tx*c.tx),ey=Math.sqrt(1+c.ty*c.ty)
  const range=rear?.43:this.level>0?this.phone?.869:1:.697
  for(const m of this.batch){
   if(!m.static||shade&&!m.shadow)continue
   for(const obj of m.instances){
    if(obj.arm!==undefined&&this.phases?.[obj.arm]!==obj.lamp)continue
    const {x,y,z,r,a}=obj
    const dx=x-eye[0],dy=y-eye[1],dz=z-eye[2],l2=dx*dx+dy*dy
    if(shade){
     if(m.label.startsWith("Walker"))continue
     if(l2>(r+69)*(r+69))continue
    }else if(!m.mountain){
     const far=r+(m.label.startsWith('Walker')?37:obj.far)*range
     if(l2>far*far)continue
     const d=f[0]*dx+f[1]*dy+f[2]*dz
     if(d<-r||Math.abs(right[0]*dx+right[1]*dy+right[2]*dz)>c.tx*d+r*ex||Math.abs(top[0]*dx+top[1]*dy+top[2]*dz)>c.ty*d+r*ey)continue
     if(m.isCar&&l2<1100)this.ground({x:a[0],y:a[1],a:Math.atan2(a[5],a[4])})
    }else if(f[0]<-.88&&c.tx<.9)continue
    m.room.set(a,m.n*16);m.n++
   }
  }
 }
 shade(c,s,p,t){
  if(this.level===0||Math.abs(ahead(this.casc,s))<7&&this.oldSun===this.day)return
  const g=this.gl
  this.oldSun=this.day;this.casc=s;this.anchor=[p.x,p.y,p.z+1.2]
  g.bindFramebuffer(g.FRAMEBUFFER,this.fb)
  g.viewport(0,0,this.shSize,this.shSize)
  g.clear(g.DEPTH_BUFFER_BIT)
  g.enable(g.POLYGON_OFFSET_FILL);g.polygonOffset(1.31,1.45)
  this.use(this.depth,c,t,0)
  this.staticPass(c,true);this.drawBatch()
  g.disable(g.POLYGON_OFFSET_FILL);g.bindFramebuffer(g.FRAMEBUFFER,null)
 }
 pass(c,t,mode,w=this.canvas.width,h=this.canvas.height){
  const g=this.gl
  g.viewport(0,0,w,h)
  g.clearColor(.36,.557,.83,1)
  g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT)
  const p=this.main
  this.use(p,c,t,mode)
  g.uniform1i(p.patchCount,this.patchCount)
  g.uniform4fv(p.patches,this.patch)
  g.uniform1f(p.traces,this.signal?1:0)
  if(this.signal){
   g.uniform4fv(p.trace,this.signal)
   g.uniform3fv(p.brass,this.color)
  }
  this.drawBatch()
  this.use(this.sky,c,t,mode);g.drawArrays(g.TRIANGLES,0,3)
  this.cam=c
 }
 garage(car,angle,t=0){
  const dist=Math.max(6.36,4.75/this.aspect)
  const c=camera([Math.cos(angle)*dist,Math.sin(angle)*dist,1.51+.099*dist],angle+Math.PI,-Math.atan2(.98+.099*dist,dist),0,this.aspect,.62,.403)
  this.lights(.45);this.patchCount=0;this.signal=null;this.calls=0;this.drawn=0
  this.vehicle(models[car],{x:0,y:0,z:0,a:0,pitch:0,roll:0},-.26,0,1)
  this.pass(c,t,1)
 }
 walkers(sim){
  const people=['01','02','03','04','05','06','07','08','10','11']
  const sizes=[1.71,1.82,1.65,1.77,1.66,1.85,1.71,1.74,1.87,1.67]
  const r=sim.road,t=sim.time
  for(let n=0;n<(survey?405:108);n++){
   const pace=1.03+.36*(.5+.5*Math.sin(n*86.1))
   const f=n%3===1?1:-1
   const s=mod(31+n*32.69+Math.sin(n*9.23)*11+f*t*pace)
   if(s<28||s>3292+shift||(survey?((s>2358&&s<3453)||(s>10650&&s<10696)||(s>6826&&s<7074)):(s>1600&&s<1720)))continue
   const rel=ahead(sim.s,s)
   if(Math.abs(rel)>72&&Math.abs(sim.s+s-3311-shift)>88)continue
   const p=r.pavement(s,f===1?7.18:8.29)
   const dist=Math.hypot(p.x-this.camPos[0],p.y-this.camPos[1])
   if(dist>(this.level===0?30:52))continue
   const j=(n*7)%10,cycle=(t*pace/(sizes[j]*.80)*6.2831853+n*.68)%6.2831853
   const b=basis(p.x,p.y,p.z,p.a+(f>0?0:Math.PI),0,0,1,1,1,-6.2831853-cycle)
   b[7]=sizes[j]
   this.add('Walker'+people[j],b)
  }
 }
 simorgh(sim){
  const t=sim.time
  const square=sim.s>3200+shift||sim.s<22
  const flight=sim.section===0&&sim.story&&t<12
  if(!flight&&!square)return
  let x=3.22+1.9*Math.cos(.62*t),y=41.8+4*Math.sin(.56*t),z=8.8+.39*Math.sin(.75*t)
  let yaw=(175+20*Math.sin(.47*t))*D
  let scale=.957
  if(flight){
   const q=sim.road.at(113-6.43*t,1.82*(t-6.37),8.38+.22*(t-5.7)**2)
   x=q.x;y=q.y;z=q.z;yaw=q.a+2.91;scale=.69
  }
  const drum=t*2.461+.61*Math.sin(t*.812),bank=.204*Math.sin(t*.83),lift=.174+.084*Math.cos(.71*drum)
  const body=basis(x,y,z-.41*Math.sin(drum-.42),yaw,lift,bank,scale,scale,scale)
  this.add('Simorgh',body)
  this.add('SimorghBrow',local(body,1.606,0,1.71,.26*Math.cos(1.306*t),-lift-.126*Math.cos(drum*.411),-.654*bank))
  for(const side of [-1,1]){
   const a=drum+side*.105
   const main=14.8+23.26*Math.sin(a),tip=-4.7-19.84*Math.cos(a-.225)+14.6*Math.sin(.461*a)
   const arm=local(body,.327,.64*side,.267,side*(3.6-4.5*Math.cos(a))*D,(-3.8+7.13*Math.cos(a))*D-.54*lift,-side*main*D)
   this.add('SimorghWing'+(side<0?'L':'R'),arm)
   this.add('SimorghPalm'+(side<0?'L':'R'),local(arm,.546,2.683*side,0,side*(2.94+12.27*Math.cos(a-.34))*D,7*Math.sin(a-.921)*D,-side*tip*D))
  }
  for(let k=-4;k<=4;k++){
   const lag=drum*.56-.39*k
   this.add('SimorghTrain'+Math.abs(k),local(body,-1.812,.087*k,-.083-Math.abs(k)*.032,
    (k*(6.93+.724*Math.cos(.61*t))+19.41*Math.sin(.841*t+k*.13))*D,
    (7.6+5.44*Math.sin(lag)-1.162*Math.abs(k)+2.136*Math.sin(.93*t+k))*D,
    (k*-7.73+21.84*Math.cos(.79*lag))*D))
  }
 }
 cockpitLoad(){
  if(this.cockpit||this.loadingCabin)return
  this.loadingCabin=import('./cockpit.js').then(module=>module.loadCockpit(this)).then(c=>{this.cockpit=c}).catch(e=>console.warn('Dashboard unavailable',e))
 }
 mirrorSetup(){
  const g=this.gl
  const fb=g.createFramebuffer(),colour=g.createTexture(),z=g.createRenderbuffer()
  g.bindFramebuffer(g.FRAMEBUFFER,fb)
  g.activeTexture(g.TEXTURE14);g.bindTexture(g.TEXTURE_2D,colour)
  g.texImage2D(g.TEXTURE_2D,0,g.RGBA8,384,112,0,g.RGBA,g.UNSIGNED_BYTE,null)
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR)
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR)
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE)
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE)
  g.bindTexture(g.TEXTURE_2D,this.texUnits[14]);g.activeTexture(g.TEXTURE0)
  g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,colour,0)
  g.bindRenderbuffer(g.RENDERBUFFER,z)
  g.renderbufferStorage(g.RENDERBUFFER,g.DEPTH_COMPONENT16,384,112)
  g.framebufferRenderbuffer(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.RENDERBUFFER,z)
  g.bindRenderbuffer(g.RENDERBUFFER,null)
  const ok=g.checkFramebufferStatus(g.FRAMEBUFFER)===g.FRAMEBUFFER_COMPLETE
  g.bindFramebuffer(g.FRAMEBUFFER,null)
  if(ok){this.rearFb=fb;this.rearTexture=colour;this.rearZ=z}
  else{this.noMirror=true;g.deleteTexture(colour);g.deleteRenderbuffer(z);g.deleteFramebuffer(fb)}
 }
 rear(scene,player){
  if(this.noMirror)return
  const dt=scene.time-(this.lastMirror??-1)
  const hz=this.level===0?7.5:this.phone?12:15
  if(dt>=0&&dt<1/hz&&this.rearFb&&this.lastMirrorBody===scene.body)return
  if(!this.rearFb)this.mirrorSetup()
  if(!this.rearFb)return
  this.lastMirror=scene.time;this.lastMirrorBody=scene.body
  const c=this.cockpit.mirrorView(player,384/112)
  this.gl.bindFramebuffer(this.gl.FRAMEBUFFER,this.rearFb)
  this.patchCount=0;this.signal=null
  for(const car of scene.traffic){
   const o=car.body||scene.road.at(car.s,car.d)
   const dx=o.x-c.eye[0],dy=o.y-c.eye[1],f=dx*c.fw[0]+dy*c.fw[1]
   if(f<1||f>85||Math.abs(dx*c.rt[0]+dy*c.rt[1])>3+c.tx*f)continue
   const p=scene.road.pose(car.s,car.d,car.yaw||0)
   this.add(car.model+'Traffic',this.panel(basis(o.x,o.y,p.z,p.a,p.pitch,p.roll,1,1,1,car.braking?1:0),car.body))
   if(f<31)this.ground(p)
  }
  this.staticPass(c,false,true);this.pass(c,scene.time,0,384,112)
  this.gl.bindFramebuffer(this.gl.FRAMEBUFFER,null)
 }
 // The comparison uses the game shaders and traffic at the same station,
 // offset, eye height, pitch, relative heading and horizontal field of view
 // as the unretouched Unreal frames in NorthCards.cameras and Atlas.cameras.
 compare(sim,pose){
  const [s,d,z,yaw,pitch,fov,day]=pose
  const p=sim.road.at(s,d,z)
  // Unreal keeps vertical FOV from a 4:3 FMinimalViewInfo. Convert the
  // authored horizontal angle at 4:3 into the actual width at 16:9.
  const tanX=Math.tan(fov*Math.PI/360)*(16/9)/(4/3)
  const lens=camera([p.x,p.y,p.z],p.a+yaw*Math.PI/180,pitch*Math.PI/180,0,16/9,tanX,.01)
  const {canvas}=this,w=canvas.width,h=canvas.height
  try{
   const size=this.level===0?960:1280
   canvas.width=size;canvas.height=size*9/16
   this.casc=-999
   this.drive(sim,day,0,null,lens)
   return canvas.toDataURL('image/jpeg',.96)
  }finally{
   canvas.width=w;canvas.height=h
   this.casc=-999
  }
 }
 drive(sim,day=0,cameraMode=0,photo=null,lens=null){
  const r=sim.road,s=sim.s,l=sim.d,t=sim.time
  this.wet=sim.wet||0;this.phases=sim.phase
  const player=r.pose(s,l,sim.yaw)
  if(sim.manual){
   player.x=sim.body.x;player.y=sim.body.y
   const bank=player.roll
   player.pitch=Math.atan(Math.tan(player.pitch)*Math.cos(sim.yaw)-bank*Math.sin(sim.yaw))
   player.roll=bank*Math.cos(sim.yaw)+player.grade*Math.sin(sim.yaw)
   if(l< -3.4){
    // The centre of the paved crossover is continuous across both crowns.
    player.z+=Math.min(.038,(-3.4-l)*.022)
   }
  }
  player.roll-=sim.lean;player.pitch-=sim.dv*.0026
  const inside=cameraMode===1&&!photo&&!sim.input.lookBack
  if(inside&&!this.cockpit)this.cockpitLoad()
  const eyeHeight=this.aspect<.93?3.62:2.93
  const look=r.at(s+(cameraMode===1?7.8:13),l*.74)
  let c
  if(lens)c=lens
  else if(photo){
   const a=photo.angle+player.a,dist=Math.max(4.1,photo.radius)*(this.aspect<.74?1.56:1)
   const x=player.x+Math.cos(a)*dist,y=player.y+Math.sin(a)*dist,h=dist*photo.elevation
   c=camera([x,y,player.z+h+.6],a+Math.PI,-Math.atan2(h-.17,dist),0,this.aspect,.72,.414)
  }else if(inside&&this.cockpit){
   c=this.cockpit.view(player,sim,this.aspect)
  }else if(sim.manual&&cameraMode===1){
   const a=player.a+sim.steer*.12+(sim.input.lookBack?Math.PI:0),sn=Math.sin(a),cs=Math.cos(a)
   c=camera([player.x+.28*cs+.29*sn,player.y+.28*sn-.29*cs,player.z+1.33+sim.bump*.065*Math.sin(31*t)],a,player.pitch-.053,player.roll*.68,this.aspect,.87,.568)
  }else if(cameraMode===1){
   const head=r.at(s+.29,l-.28,1.325)
   c=camera([head.x,head.y,head.z],player.a+rad(player.a,look.a)*.227+sim.yaw*.227,Math.atan(head.grade)-.052,player.roll*.69,this.aspect,.865,.559)
  }else if(sim.manual){
   const far=cameraMode===2,back=far?10.85:this.aspect<.93?6.56:6.84
   const a=sim.cameraHeading+(sim.input.lookBack?Math.PI:0),sn=Math.sin(a),cs=Math.cos(a)
   let dist=back+Math.abs(sim.v)*.032
   // Bring the camera between the car and the sidewalk when the car
   // points across traffic. Keep the nearest facade out of the view.
   const side=-Math.sin(a-r.at(s).a)
   if(side>.05)dist=Math.min(dist,Math.max(3.3,(5.28-l)/side))
   if(side<-.05)dist=Math.min(dist,Math.max(3.3,(-14.85-l)/side))
   // Bring the chase camera over the trailing bonnet in close queues.
   // All traffic bodies stay visible, collidable and in their own lanes.
   let squeeze=0
   if(!far&&!sim.input.lookBack){
    for(const car of sim.traffic){
     const dx=player.x-car.body.x,dy=player.y-car.body.y
     const backGap=cs*dx+sn*dy,sideGap=Math.abs(-sn*dx+cs*dy)
     if(backGap>3&&backGap<11&&sideGap<2.1)squeeze=Math.max(squeeze,clamp((11-backGap)*.28)*clamp((2.16-sideGap)*1.48))
    }
   }
   const dt=clamp(t-(this.safetyAt||0),0,.1)
   this.safetyAt=t
   this.squeeze=sim.body!==this.lastSafety?squeeze:damp(this.squeeze,squeeze,5.4,dt)
   this.lastSafety=sim.body
   dist=Math.max(3.36,dist-(far?0:1.26*this.squeeze))
   const pitchGround=player.pitch*(sim.input.lookBack?-1:1)
   const height=(far?4.04:eyeHeight+.24*this.squeeze)*Math.pow(dist/back,.46)
   const y=player.z+height-dist*Math.tan(pitchGround)+sim.bump*.146*Math.sin(t*39)
   const heading=a+.014*sim.bump*Math.sin(t*31)
   const pitch=Math.atan2(.74-height,dist+1.72)+pitchGround+(this.aspect<.93?.084:.005)
   c=camera([player.x-cs*dist,player.y-sn*dist,y],heading,pitch,sim.lean*.38,this.aspect,(far?.81:.861)+Math.abs(sim.v)*.003,.57)
  }else{
   const far=cameraMode===2,back=far?12.5:this.aspect<.93?8.16:8.31
   const dist=back+sim.v*.027
   const head=r.at(s-dist,l*.774,far?4.04:eyeHeight)
   const aim=r.at(s+(far?5.7:2.38),l*.94,far?.43:.92)
   const angle=Math.atan2(aim.y-head.y,aim.x-head.x)+sim.yaw*.092
   const pitch=Math.atan2(aim.z-head.z,Math.hypot(aim.x-head.x,aim.y-head.y))+(this.aspect<.93?.102:.009)
   const wide=(far?.79:.812)+sim.v*.0029
   c=camera([head.x,head.y,head.z+sim.bump*.081*Math.sin(t*38)],angle,pitch,sim.lean*.34,this.aspect,wide,.552+sim.v*.0015)
  }
  this.calls=0;this.drawn=0;this.lights(day)
  this.shade(c,s,r.at(s+18),t)
  if(c.cabin)this.rear(sim,player)
  this.patchCount=0
  if(!lens)this.ground(player)
  if(!lens&&(cameraMode!==1||photo))this.vehicle(models[sim.car],player,sim.manual?sim.steer:sim.yaw*.57+player.k*2.63,sim.manual?sim.wheelTravel:sim.travel,sim.braking?1:0,sim.manual?sim.body:null)
  if(sim.gate){
   const q=r.at(sim.gate[0],sim.gate[1]*lane)
   this.signal=[q.x,q.y,Math.cos(q.a),Math.sin(q.a)]
   this.color=sim.section?[.13,.884,.811]:[1.,.65,.088]
  }else this.signal=null
  for(const car of sim.traffic){
   if(car.body&&(Math.abs(car.body.x-c.eye[0])>140||Math.abs(car.body.y-c.eye[1])>140))continue
   const rel=ahead(s,car.s)
   if(!sim.manual&&rel>=-23&&rel<10&&Math.abs(car.d-l)<1.83&&rel<-.04&&!photo)continue
   if(sim.cab&&Math.abs(ahead(sim.cab.s,car.s))<7&&Math.abs(sim.cab.d-car.d)<2.3)continue
   const p=r.pose(car.s,car.d,car.yaw||0)
   if(car.loose){p.x=car.body.x;p.y=car.body.y}
   const d=Math.hypot(p.x-c.eye[0],p.y-c.eye[1])
   if(d>139||!photo&&((p.x-c.eye[0])*c.fw[0]+(p.y-c.eye[1])*c.fw[1]<-3))continue
   if(d<32)this.ground(p)
   this.add(car.model+'Traffic',this.panel(basis(p.x,p.y,p.z,p.a,p.pitch,p.roll,1,1,1,car.braking||car.v<car.speed-1?1:0),car.body))
  }
  if(sim.cab){
   const p=r.pose(sim.cab.s,sim.cab.d)
   this.add('AftabTraffic',basis(p.x,p.y,p.z,p.a,p.pitch,p.roll,1,1,1,3));this.ground(p)
  }
  for(let u of [34,164,557,1774,2425,2692,3285,3371,3452]){
   if(Math.abs(ahead(s,u))>61)continue
   const p=r.at(u,7.43,.16);const body=basis(p.x,p.y,p.z,p.a-1.31)
   this.add('RoozBot',body);this.add('RoozEye',local(body,0,0,1.092,Math.sin(t)*.29,.03*Math.cos(t*2)))
  }
  this.camPos=c.eye;this.walkers(sim);this.simorgh(sim)
  this.staticPass(c,false)
  let rainPass=false
  if(this.wet>.001&&!this.skipRain){
   try{
    if(!this.rainFX)this.rainFX=new Sunshower(this.gl,program)
    rainPass=this.rainFX.begin(this.canvas.width,this.canvas.height)
   }catch(e){this.gl.bindFramebuffer(this.gl.FRAMEBUFFER,null);console.warn('Sunshower fallback',e);this.skipRain=true}
  }
  this.pass(c,t,0)
  if(rainPass)this.rainFX.finish(c,sim,this.level,this.texUnits)
  if(c.cabin)this.cockpit.draw(this,c,player,sim,sim.preset||0,this.rearTexture)
  return c
 }
}
