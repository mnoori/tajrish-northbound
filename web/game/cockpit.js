// Optional Cedar interior. Import beside mesh.js and call after the scene and rain.
// Geometry is in camera-relative metres, identical to the Cedar cockpit pivots.
import {basis,camera,inflate,loadSet,transform} from './mesh.js'

const DEG=Math.PI/180
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x))
const dot=(x,y)=>x[0]*y[0]+x[1]*y[1]+x[2]*y[2]
const add=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]]
const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]]
const mul=(a,s)=>[a[0]*s,a[1]*s,a[2]*s]
const unit=a=>mul(a,1/Math.max(1e-8,Math.hypot(...a)))
const rotate=(q,v)=>[0,1,2].map(j=>v[0]*q[j+4]+v[1]*q[j+8]+v[2]*q[j+12])
const inverse=(q,v)=>[4,8,12].map(j=>v[0]*q[j]+v[1]*q[j+1]+v[2]*q[j+2])
const vehicle=p=>basis(p.x,p.y,p.z,p.a,p.pitch||0,p.roll||0)
const identity=basis(0,0,0)
const hub=[.285,-.361,.726]
const finish=[[1,.702,.043],[.137,.224,.259],[.486,.141,.133]]

const vertex=`#version 300 es
precision highp float;
precision highp int;
layout(location=0) in vec3 pos;
layout(location=1) in vec3 normal;
layout(location=2) in float surface;
layout(location=3) in vec3 color;
layout(location=4) in vec2 uv;
uniform mat4 poses[8];
uniform vec4 flex[2];
uniform vec3 eye,fw,rt,up;
uniform vec2 lens;
uniform float crush,wetness;
uniform vec4 wipe;
out vec3 point,norm,paint;
out vec2 tex;
flat out int mode;
void main(){
 int code=int(surface+.5);
 int part=code>>5;
 mode=code&31;
 mat4 bone=poses[part];
 vec3 p=pos,N=normal;
 paint=color;
 if(mode==21||mode==22){
  // The axes are normal to the actual inclined windshield. Both blades
  // share a crank drive and sweep the glass without changing rake.
  vec3 axis=normalize(vec3(.521,0.,.606));
  p=p*wipe.x-cross(axis,p)*wipe.y+axis*dot(axis,p)*(1.-wipe.x);
  N=N*wipe.x-cross(axis,N)*wipe.y+axis*dot(axis,N)*(1.-wipe.x);
  p+=vec3(.946,mode==21?-.061:.657,.872);
 }
 if(mode==23){
  if(wetness<.005){
   gl_Position=vec4(0.,0.,2.,1.);
   return;
  }
  float first=color.r*(.56*255./251.);
  float second=1.12-first;
  float last=wipe.z<first?second-1.62:wipe.z<second?first:second;
  float age=wipe.z-last;
  float returnTime=.41+.69*color.b;
  float film=color.r>.993?1.:smoothstep(.06,returnTime,age);
  float rain=fract(wipe.w*(.35+color.b*.52)+color.g);
  p-=vec3(-.758,0.,.652)*(.006*rain*rain*color.b);
  paint.x=film*smoothstep(0.,.13,rain)*(1.-smoothstep(.84,1.,rain))*wetness;
 }
 if(part==5||part==6){
  vec4 lift=flex[part-5];
  float side=part==5?-1.:1.;
  float weight=clamp((-p.x-.080)/.249,0.,1.);
  p+=lift.xyz*(weight*(.45+.55*weight));
  float bend=clamp(1.-(pos.y*side-.1485)/.0585,0.,1.);
  p.xy+=vec2(.0193,.0216*side)*bend*smoothstep(-.034,.014,pos.x)*lift.w;
 }
 if(mode==12){
  float nose=smoothstep(1.04,2.10,p.x);
  p.x-=.21*crush*nose;
  p.z+=crush*smoothstep(.97,1.32,p.x)*(.048+.102*sin(3.9*(p.x-1.03)))*(1.-.48*abs(p.y));
 }
 mat3 rot=mat3(bone[1].xyz,bone[2].xyz,bone[3].xyz);
 point=bone[0].xyz+rot*p;
 norm=rot*N;
 tex=uv;
 vec3 d=point-eye;
 float z=dot(d,fw);
 gl_Position=vec4(dot(d,rt)/lens.x,dot(d,up)/lens.y,z*1.0120724-.0482897,z);
}
`
const fragment=`#version 300 es
precision highp float;
precision highp int;
precision highp sampler2D;
in vec3 point,norm,paint;
in vec2 tex;
flat in int mode;
uniform sampler2D sheet;
uniform vec3 eye,localSun,coat;
uniform float daylight,wetness;
uniform int radio,mirrorReady;
out vec4 frag;
vec3 material(){
 if(mode==21||mode==22){
  vec3 N=normalize(norm);
  return paint*(.58+.31*abs(N.z))+.095*max(dot(N,localSun),0.);
 }
 if(mode>=18&&mode<=20){
  // The rearview UVs are already horizontally reversed on the glass.
  // An FBO texture starts at its lower-left corner.
  vec2 uv=vec2(tex.x,1.-tex.y);
  float shade=smoothstep(.0,.032,min(min(uv.x,1.-uv.x)*3.42,min(uv.y,1.-uv.y)));
  if(mode==18){
   vec2 frame=max(abs(uv-.5)*vec2(3.74,1.)-vec2(1.72,.35),vec2(0.));
   if(dot(frame,frame)>.0225)discard;
  }else{
   // Each side looks into the corresponding outer region of the same
   // rear camera. Keep the authored convex mirrors without extra renders.
   uv.x=.49*uv.x+(mode==19?.51:.0);
   uv.y=.026+.932*uv.y;
  }
  vec3 scene=mirrorReady==1?texture(sheet,uv).rgb:mix(vec3(.029,.044,.052),vec3(.136,.164,.18),uv.y);
  return mix(vec3(.042,.054,.061),scene*vec3(.893,.955,.966)+vec3(.009,.014,.017),shade);
 }
 if(mode==8){
  vec3 dial=texture(sheet,tex*vec2(1.,.5)).rgb;
  return dial*vec3(1.21,1.155,1.08)+vec3(.008,.012,.012);
 }
 if(mode==11){
  float row=daylight>.5?3.:0.;
  vec2 persianClock=vec2(.344+.654*clamp((tex.x-.418)/.582,.0,1.),row+tex.y);
  vec2 clockUV=vec2(.5*persianClock.x,.5+.125*persianClock.y);
  vec2 radioCell=vec2(float(radio/6)*248.,float(radio%6)*82.);
  vec2 tunerUV=(vec2(524.,520.)+radioCell+vec2(224.,76.)*vec2(clamp(tex.x/.418,0.,1.),tex.y))/1024.;
  vec3 lamp=mix(texture(sheet,tunerUV).rgb,texture(sheet,clockUV).rgb,smoothstep(.401,.424,tex.x));
  return lamp*vec3(1.15,1.12,1.03);
 }
 if(mode==6)return paint*vec3(1.275,1.32,1.24);
 vec3 N=normalize(norm);
 vec3 V=normalize(eye-point);
 N*=dot(N,V)<0.?-1.:1.;
 vec3 R=reflect(-V,N);
 vec3 base=paint;
 float sky=smoothstep(-.45,.86,N.z);
 float rim=1.-clamp(dot(N,V),0.,1.);
 float sun=max(dot(N,localSun),0.);
 vec3 key=mix(vec3(1.,.725,.46),vec3(.964,.985,1.),daylight);
 vec3 ambient=mix(vec3(.489,.447,.423),vec3(.565,.608,.665),sky);
 vec3 shadow=ambient*(.91+.16*daylight)+sun*key*(.11+.13*sky);
 float line=smoothstep(.005,.125,R.z)-smoothstep(.125,.25,R.z);
 float gloss=pow(max(dot(R,localSun),0.),17.);
 float edge=rim*rim;
 if(mode==12){
  vec3 tint=mix(vec3(.225,.254,.275),vec3(.358,.485,.623),daylight);
  vec3 h=coat*(.59+.22*sun)+tint*(.091+.276*edge+.189*line);
  h+=key*pow(max(dot(R,localSun),0.),68.)*.74;
  return h+(.044*wetness+.022)*edge;
 }
 if(mode==2||mode==4||mode==14||mode==15){
  float polish=mode==2?.88:mode==15?.2:.41;
  vec3 metal=mix(vec3(.195,.149,.127),vec3(.512,.599,.685),smoothstep(-.73,.81,R.z));
  return base*shadow+polish*(metal*(.23+.37*line+.16*edge)+.57*gloss*key);
 }
 if(mode==7)base*=1.+.075*sin(1750.*point.z+3.*sin(49.*point.y));
 if(mode==16)return base*(shadow+vec3(.323,.202,.118))+.079*gloss*key+.039*edge;
 if(mode==9||mode==13)return base*vec3(1.06,.984,.873);
 if(mode==10)return vec3(.27,.285,.278);
 float leather=mode==1||mode==17?1.:0.;
 vec3 sheen=vec3(.61,.734,.825)*(.017+.058*edge+.032*line+.038*sky)*(.56+.5*leather);
 return base*shadow+sheen+(.033+.041*leather)*gloss*key;
}
void main(){
 if(mode==23){
  float radius=length(tex);
  float highlight=1.-smoothstep(.04,.43,length(tex-vec2(-.24,.31)));
  float lip=1.-smoothstep(.055,.22,abs(radius-.74));
  float strength=paint.x*(.57*highlight+.28*lip+.064);
  vec3 icy=mix(vec3(.09,.124,.158),vec3(.91,.956,1.),max(highlight,lip*(.55-.50*tex.y)));
  frag=vec4(icy,strength*(1.-smoothstep(.76,1.,radius)));
 }else frag=vec4(material(),1.);
}
`

function compile(g){
 const p=g.createProgram()
 try{
  for(const [type,source] of [[g.VERTEX_SHADER,vertex],[g.FRAGMENT_SHADER,fragment]]){
   const s=g.createShader(type)
   g.shaderSource(s,source)
   g.compileShader(s)
   if(!g.getShaderParameter(s,g.COMPILE_STATUS)){
    const error=g.getShaderInfoLog(s);g.deleteShader(s);throw Error(error)
   }
   g.attachShader(p,s);g.deleteShader(s)
  }
  g.linkProgram(p)
  if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p))
  const loc={p}
  for(const key of ['poses','flex','eye','fw','rt','up','lens','crush','sheet','localSun','coat','daylight','wetness','radio','mirrorReady','wipe']){
   loc[key]=g.getUniformLocation(p,key==='poses'||key==='flex'?key+'[0]':key)
   if(loc[key]===null)throw Error('Cockpit uniform '+key)
  }
  return loc
 }catch(e){g.deleteProgram(p);throw e}
}

// Original printed gauges, clock and receiver. Pack once, then release the
// full-resolution image decoders. No extra sampler in the world shader.
async function fascia(){
 const bytes=await inflate('cedar-fascia'),view=new DataView(bytes)
 const canvas=document.createElement('canvas')
 canvas.width=canvas.height=1024
 const paint=canvas.getContext('2d',{alpha:false})
 if(!paint)throw Error('Cockpit atlas unavailable')
 paint.fillStyle='#141918';paint.fillRect(0,0,1024,1024)
 paint.imageSmoothingEnabled=true;paint.imageSmoothingQuality='high'
 let off=0
 for(let i=0;i<3;i++){
  const size=view.getUint32(off,true);off+=4
  const blob=new Blob([new Uint8Array(bytes,off,size)],{type:'image/png'})
  off+=size
  const url=URL.createObjectURL(blob)
  try{
   const pic=new Image()
   await new Promise((ok,bad)=>{pic.onload=ok;pic.onerror=()=>bad(Error('Missing cockpit print'));pic.src=url})
   if(i===0)paint.drawImage(pic,0,0,1024,512)
   else if(i===1)paint.drawImage(pic,0,512,512,512)
   else for(let j=0;j<=10;j++){
    paint.drawImage(pic,0,j*128,256,128,524+248*Math.floor(j/6),520+82*(j%6),224,76)
   }
  }finally{URL.revokeObjectURL(url)}
 }
 if(off!==bytes.byteLength)throw Error('Invalid cockpit print package')
 return canvas
}

function upload(g,atlas,previous){
 const tex=g.createTexture()
 g.activeTexture(g.TEXTURE14)
 try{
  g.bindTexture(g.TEXTURE_2D,tex)
  g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,atlas)
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR)
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR)
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE)
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE)
  g.generateMipmap(g.TEXTURE_2D)
 }catch(e){g.deleteTexture(tex);throw e}
 finally{
  g.bindTexture(g.TEXTURE_2D,previous)
  g.activeTexture(g.TEXTURE0)
  atlas.width=atlas.height=1
 }
 return tex
}

function place(player,local){
 const b=vehicle(player)
 const fw=rotate(b,local.fw)
 return {eye:transform(b,local.eye),fw,rt:rotate(b,local.rt),up:rotate(b,local.up),
         tx:local.tx,ty:local.ty,angle:Math.atan2(fw[1],fw[0]),pitch:Math.asin(clamp(fw[2],-1,1)),cabin:local}
}

// One hand supports the rim during the other hand's recovery. All pivots
// and link lengths use the driving rig's own local coordinate system.
class Grip{
 reset(wheel){
  this.last=wheel;this.air=-1;this.speed=0
  this.hands=[0,1].map(()=>({hold:Math.abs(wheel)<15?wheel:0,release:0}))
 }
 advance(wheel,dt){
  if(!this.hands||dt<=0||dt>.16||Math.abs(wheel-this.last)>50+dt*1260)return this.reset(wheel)
  const n=clamp(Math.ceil(dt*180),1,32),h=dt/n,delta=(wheel-this.last)/n
  this.last=wheel
  for(let j=0;j<n;j++){
   const angle=wheel-delta*(n-1-j)
   this.speed+=(Math.abs(delta/h)-this.speed)*(1-Math.exp(-39*h))
   const fast=clamp((this.speed-135)/540),limit=(360+70*fast)*h
   let best=0,next=-1
   for(let i=0;i<2;i++){
    const a=this.hands[i],s=i?1:-1
    if(this.air===i){
     a.time+=h
     const q=clamp(a.time/a.duration),k=q*q*(3-2*q),rise=Math.sin(Math.PI*q)**2
     a.hold=a.start+(a.target-a.start)*k
     a.release=rise+(1-rise)*a.open*(1-k)
     if(q>=1)this.air=-1
     continue
    }
    const first=a.hold
    a.hold=s*clamp(s*(a.hold+clamp(delta,-limit,limit)),-31,43)
    const slip=Math.abs(delta-(a.hold-first))/h
    a.release+=(.184*clamp(slip/285)-a.release)*(1-Math.exp(-41*h))
    const home=this.speed<41&&Math.abs(angle)<7&&Math.abs(a.hold-angle)>2
    const pull=delta*a.hold>0&&Math.abs(delta/h)>8
    const value=home?Math.abs(a.hold-angle):pull?Math.abs(a.hold)-(s*a.hold>0?24:28):0
    if(value>best){best=value;next=i}
   }
   if(this.air!==-1||next<0)continue
   const a=this.hands[next],s=next?1:-1,home=this.speed<41&&Math.abs(angle)<7
   this.air=next
   a.start=a.hold;a.open=a.release;a.time=0
   a.target=home?angle:s*(a.hold*s<0?24:-19)
   a.duration=home?.223:.265-.099*fast
  }
 }
 pose(bones,flex){
  for(let i=0;i<2;i++){
   const a=this.hands[i],s=i?1:-1
   const b=basis(...hub,0,-21*DEG,(a.hold-s*34)*DEG)
   const lifted=transform(b,[-.014*a.release,.031*s*a.release,0])
   b[0]=lifted[0];b[1]=lifted[1];b[2]=lifted[2]
   const wrist=transform(b,[-.096,s*.210,-.0055]),shoulder=[-.202,-.361+.1895*s,.972]
   const line=sub(wrist,shoulder),arm=unit(line),span=clamp(Math.hypot(...line),.0431,.5931)
   const along=(.3181**2-.276**2+span*span)/(2*span)
   const down=[0,s*.32,-1],bend=unit(sub(down,mul(arm,dot(arm,down))))
   const elbow=add(shoulder,add(mul(arm,along),mul(bend,Math.sqrt(Math.max(0,.3181**2-along*along)))))
   const offset=sub(inverse(b,sub(elbow,lifted)),[-.329,s*.17239,-.14025])
   bones.set(b,16*(i+5))
   flex.set([...offset,a.release],i*4)
  }
 }
}

class CedarCockpit{
 constructor(gl,loc,batch,atlas,previous){
  this.gl=gl;this.loc=loc;this.batch=batch;this.atlas=atlas;this.previous=previous
  this.bones=new Float32Array(8*16);this.bones.set(identity)
  this.flex=new Float32Array(8);this.grip=new Grip()
  this.gear=0;this.rpm=870;this.lastTime=-1;this.tilt=this.rollRate=this.pitch=this.pitchRate=0
  this.wiper=1.62;this.washing=false
 }
 view(player,sim,aspect){
  const speed=Math.abs(sim.v||0),shift=clamp((1.05-aspect)/.58)
  const load=clamp(sim.dv||0,-9,7),side=clamp(sim.lat||0,-8,8)
  const eye=[-.184-.023*shift-.0028*load,-.356+.044*shift-.0025*side,
             1.161-.014*shift+.018*(sim.bump||0)*Math.sin((sim.time||0)*31)]
  const turn=sim.manual?(sim.steer||0):clamp((sim.yaw||0)*.57+(player.k||0)*2.63,-.56,.56)
  const pitch=-.105-.061*shift
  const local=camera(eye,.027+.074*turn+.014*shift,pitch,0,aspect,.936+.041*clamp((speed-10)/12),.574)
  local.ty-=.076*shift
  local.tx=Math.max(.42,local.ty*aspect)
  local.ty=local.tx/aspect
  local.mount=-.096*shift
  return place(player,local)
 }
 mirrorView(player,aspect=384/112){
  const c=camera([-.13,-.04,1.216],Math.PI-.035,-.047,0,aspect,.754,.16)
  return place(player,c)
 }
 animate(player,sim){
  const speed=Math.abs(sim.v||0),t=sim.time||0
  const changed=this.sim!==sim,dt=changed?0:t-this.lastTime
  if(!changed&&dt===0)return
  this.sim=sim;this.lastTime=t
  const reset=changed||dt<0||dt>.18
  const washing=!!sim.rain
  if(reset)this.wiper=washing?t%1.62:1.62
  else if(washing){
   this.wiper=!this.washing&&this.wiper>=1.12?0:(this.wiper+dt)%1.62
  }else this.wiper=Math.min(1.62,this.wiper+dt)
  this.washing=washing
  const steer=sim.manual?(sim.steer||0):clamp((sim.yaw||0)*.57+(player.k||0)*2.63,-.56,.56)
  const wheel=steer*10.3
  if(reset){
   this.tilt=this.rollRate=this.pitch=this.pitchRate=0
   this.gear=sim.reverse?0:speed>24?3:speed>15.7?2:speed>9.4?1:0
  }
  let g=this.gear
  const shifts=[9.4,15.7,24,40]
  if(sim.reverse)g=0
  else if(g<3&&speed>shifts[g])g++
  else if(g>0&&speed<shifts[g-1]*.76)g--
  this.gear=g
  const load=sim.input?.gas?1:sim.cruise?.5*clamp((sim.dv||0)/3)+.25:.07
  const rpm=sim.rpm>0?sim.rpm:Math.max(870+load*200,speed*[470,291,212,154][g])
  this.rpm=reset?rpm:this.rpm+(rpm-this.rpm)*(1-Math.exp(-18*dt))
  this.bones.set(basis(...hub,0,-21*DEG,wheel),16)
  this.bones.set(basis(.503,-.461,.826,0,-18*DEG,(141+258*clamp(this.rpm/10000))*DEG),32)
  this.bones.set(basis(.503,-.261,.826,0,-18*DEG,(141+258*clamp(speed*.018))*DEG),48)
  if(!reset){
   for(let left=dt;left>1e-6;left-=1/120){
    const h=Math.min(left,1/120)
    this.rollRate+=h*(-64*this.tilt-4.52*this.rollRate-6.1*clamp(sim.lat||0,-10,10))
    this.pitchRate+=h*(-63*this.pitch-4.3*this.pitchRate-4.75*clamp(sim.dv||0,-10,10))
    this.tilt+=h*this.rollRate;this.pitch+=h*this.pitchRate
   }
  }
  this.bones.set(basis(.339,-.110,1.272,0,clamp(this.pitch,-.69,.69),clamp(-this.tilt,-.69,.69)),64)
  this.grip.advance(wheel/DEG,reset?0:dt)
  this.grip.pose(this.bones,this.flex)
 }
 draw(renderer,c,player,sim,preset=0,rearTexture=null){
  if(!c?.cabin||!this.gl)return
  this.animate(player,sim)
  const g=this.gl,u=this.loc,local=c.cabin
  this.bones[65]=-.110+local.mount
  this.bones.set(basis(0,local.mount,0),112)
  g.enable(g.DEPTH_TEST);g.depthMask(true);g.depthFunc(g.LEQUAL)
  g.disable(g.BLEND);g.disable(g.CULL_FACE)
  g.clear(g.DEPTH_BUFFER_BIT)
  g.useProgram(u.p)
  for(const key of ['eye','fw','rt','up'])g.uniform3fv(u[key],local[key])
  g.uniform2f(u.lens,local.tx,local.ty)
  g.uniform3fv(u.localSun,inverse(vehicle(player),renderer.sun||[-.26,-.95,.33]))
  g.uniform3fv(u.coat,finish[sim.car]||finish[1])
  g.uniform1f(u.daylight,renderer.day||0)
  const sweep=.5-.5*Math.cos(2*Math.PI*Math.min(1,this.wiper/1.12))
  const angle=(4+72.5*sweep)*DEG
  g.uniform4fv(u.wipe,[Math.cos(angle),Math.sin(angle),this.wiper,(sim.time||0)%2048])
  const rain=clamp(sim.wet??(sim.rain?1:renderer.wet||0))
  g.uniform1f(u.wetness,rain)
  g.uniform1f(u.crush,clamp(sim.body?.crush?.[0]||0))
  g.uniformMatrix4fv(u.poses,false,this.bones)
  g.uniform4fv(u.flex,this.flex)
  g.uniform1i(u.radio,clamp(Math.round(preset)||0,0,10))
  g.uniform1i(u.sheet,14);g.uniform1i(u.mirrorReady,rearTexture?1:0)
  g.activeTexture(g.TEXTURE14)
  for(const model of this.batch){
   const mirror=model.label==='CedarGlass'
   if(mirror&&rain>.004){
    g.enable(g.BLEND)
    g.blendFuncSeparate(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA,g.ONE,g.ONE_MINUS_SRC_ALPHA)
   }
   g.bindTexture(g.TEXTURE_2D,mirror&&rearTexture?rearTexture:this.atlas)
   g.bindVertexArray(model.vao)
   g.drawElements(g.TRIANGLES,model.ni,model.type,0)
   renderer.calls++;renderer.drawn+=model.ni/3
   if(mirror&&rain>.004)g.disable(g.BLEND)
  }
  g.bindVertexArray(null);g.bindTexture(g.TEXTURE_2D,renderer.texUnits?.[14]||this.previous)
  g.activeTexture(g.TEXTURE0)
 }
 dispose(){
  const g=this.gl
  if(!g)return
  for(const m of this.batch){g.deleteVertexArray(m.vao);g.deleteBuffer(m.b)}
  this.batch.length=0
  g.deleteTexture(this.atlas);g.deleteProgram(this.loc.p);this.gl=null
 }
}

export async function loadCockpit(renderer){
 const gl=renderer.gl
 const previous=renderer.texUnits?.[14]||null
 const loc=compile(gl),batch=[]
 try{
  const atlas=await fascia()
  await loadSet('cedar-cabin',gl,new Map(),batch)
  if(batch.length!==2||batch[0].label!=='CedarCabin'||batch[1].label!=='CedarGlass')throw Error('Unexpected cockpit models')
  return new CedarCockpit(gl,loc,batch,upload(gl,atlas,previous),previous)
 }catch(e){
  gl.deleteProgram(loc.p)
  for(const m of batch){gl.deleteVertexArray(m.vao);gl.deleteBuffer(m.b)}
  throw e
 }
}
