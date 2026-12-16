// Later passes use two texture slots and restore the city's bindings.
// The alpha channel on this intermediate target carries the asphalt mask.
// All ray travel is measured in camera-space metres, independent of zoom.
const vertex=`#version 300 es
out vec2 uv;
void main(){
 uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 gl_Position=vec4(uv*2.-1.,0.,1.);
}`
const fragment=`#version 300 es
precision highp float;
precision highp sampler2D;
uniform sampler2D colour,zMap;
uniform vec2 lens;
uniform vec3 vertical;
uniform float clockTime,wet,velocity,fall,beauty,turn;
in vec2 uv;
out vec4 Frag;
float hash(vec2 p){
 vec3 h=fract(p.xyx*vec3(.1031,.103,.0973));
 h+=dot(h,h.yzx+33.33);
 return fract((h.x+h.y)*h.z);
}
float depthAt(vec2 q){
 // D24 inverse of the same perspective projection as the street pass.
 float d=texture(zMap,q).r;
 return .105/max(.000003281,1.-d*(1.-.105/32000.));
}
float streak(vec2 v,vec2 rate,float density,float offset,float drops){
 vec2 p=v-.5;
 p.x+=p.y*rate.x/rate.y;
 p.x-=turn*.016;
 p.x*=density;
 p.y=p.y*8.+clockTime*rate.y+offset;
 p.y+=hash(vec2(floor(p.x),offset))*16.;
 vec2 id=floor(p);
 float dice=hash(id+offset);
 vec2 q=fract(p)-.5;
 q.x-=(dice-.5)*.76;
 q.y-=(hash(id.yx+offset)-.5)*.35;
 float width=clamp(fwidth(p.x)*.65,.017,.168);
 return (1.-smoothstep(.02,width+.032,abs(q.x)))*(1.-smoothstep(.015,.18,abs(q.y)))*step(1.-drops,dice);
}
vec3 skyRef(vec2 q){
 return texture(colour,clamp(vec2(q.x,.84+.08*q.y),.01,.99)).rgb;
}
void main(){
 vec4 pic=texture(colour,uv);
 float z=depthAt(uv);
 vec3 eyeRay=vec3((uv*2.-1.)*lens,1.);
 vec3 p=eyeRay*z;
 vec3 dp=cross(dFdx(p),dFdy(p));
 vec3 n=normalize(dp+vec3(0.,1.e-9,0.));
 if(dot(n,vertical)<0.)n=-n;
 n=dot(n,vertical)>.962?n:vertical;
 vec3 c=pic.rgb;
 // March into the current colour and depth buffers. Offscreen reflections
 // lose contrast gradually, while painted lane markings stay readable.
 if(pic.a<.94&&z<80.&&beauty>.5){
  float micro=pic.a-.47;
  vec3 d=normalize(reflect(normalize(p),n));
  d.y+=micro*.109;
  d.x+=micro*.029;
  vec3 refl=skyRef(uv);
  float valid=.0;
  float base=.31+min(30.,z)*.025;
  float travel=base;
  float prev=.12;
  int count=beauty>1.5?18:12;
  for(int i=0;i<18;i++){
   if(i>=count)break;
   vec3 q=p+d*travel;
   if(q.z<.12)break;
   vec2 tc=.5+.5*(q.xy/q.z)/lens;
   if(any(lessThan(tc,vec2(0.)))||any(greaterThan(tc,vec2(1.))))break;
   float h=depthAt(tc)-q.z;
   if(h<-.026){
    float lo=prev,hi=travel;
    for(int j=0;j<3;j++){
     float mid=(lo+hi)*.5;
     vec3 s=p+d*mid;
     vec2 m=.5+.5*(s.xy/s.z)/lens;
     if(depthAt(m)<s.z)hi=mid;
     else lo=mid;
    }
    vec3 b=p+d*hi;
    tc=.5+.5*(b.xy/b.z)/lens;
    vec4 sampleTex=texture(colour,tc);
    if(sampleTex.a>.93&&b.z-depthAt(tc)<.78+.083*hi){
     vec2 bounds=min(tc,1.-tc);
     valid=smoothstep(.0,.085,min(bounds.x,bounds.y));
     refl=mix(refl,sampleTex.rgb,valid);
    }
    break;
   }
   prev=travel;travel=travel*1.24+base;
  }
  float facing=clamp(1.-abs(dot(normalize(eyeRay),n)),0.,1.);
  float gloss=clamp(.116+.613*facing*facing+.26*micro,0.,.66);
  c=mix(c,refl,wet*gloss*(.28+.72*valid)*(1.-smoothstep(39.,78.,z)));
 }
 // Sunshower. Two depths of motion streaks diverge from the vanishing
 // point with speed. Rain is suspended while paused with the game clock.
 if(fall>.001){
  float speed=clamp(velocity/29.,0.,1.);
  vec2 q=uv;
  q.x=(q.x-.5)*lens.x/lens.y+.5;
  q.x= .5+(q.x-.5)/(1.+speed*.32*(.87-uv.y));
  float a=streak(q,vec2(-1.2,6.1),78.,3.,.054);
  float b=streak(q,vec2(-1.7,10.5),58.,67.,.049);
  float l=mix(.18,.084,clamp(dot(c,vec3(.206,.707,.087)),0.,1.));
  c+=(a+b*1.22)*vec3(.83,.942,1.)*l*fall;
 }
 Frag=vec4(c,1.);
}`
export class Sunshower{
 constructor(gl,program){
  this.g=gl;this.p=program(gl,vertex,fragment)
  gl.uniform1i(this.p.colour,13);gl.uniform1i(this.p.zMap,14)
  this.fb=gl.createFramebuffer()
  this.colour=gl.createTexture();this.depth=gl.createTexture()
 }
 begin(w,h){
  const g=this.g
  if(this.failed)return false
  g.bindFramebuffer(g.FRAMEBUFFER,this.fb)
  if(this.w===w&&this.h===h)return true
  this.w=w;this.h=h
  const where=g.getParameter(g.ACTIVE_TEXTURE)
  g.activeTexture(g.TEXTURE13)
  const before=g.getParameter(g.TEXTURE_BINDING_2D)
  for(const depth of [false,true]){
   const t=depth?this.depth:this.colour
   g.bindTexture(g.TEXTURE_2D,t)
   g.texImage2D(g.TEXTURE_2D,0,depth?g.DEPTH_COMPONENT24:g.RGBA8,w,h,0,depth?g.DEPTH_COMPONENT:g.RGBA,depth?g.UNSIGNED_INT:g.UNSIGNED_BYTE,null)
   g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,depth?g.NEAREST:g.LINEAR)
   g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,depth?g.NEAREST:g.LINEAR)
   g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE)
   g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE)
   g.framebufferTexture2D(g.FRAMEBUFFER,depth?g.DEPTH_ATTACHMENT:g.COLOR_ATTACHMENT0,g.TEXTURE_2D,t,0)
  }
  g.bindTexture(g.TEXTURE_2D,before);g.activeTexture(where)
  if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE){
   g.bindFramebuffer(g.FRAMEBUFFER,null);this.failed=true
   return false
  }
  return true
 }
 finish(cam,sim,level,bindings){
  const g=this.g,p=this.p
  g.bindFramebuffer(g.FRAMEBUFFER,null)
  g.disable(g.DEPTH_TEST)
  g.activeTexture(g.TEXTURE13);g.bindTexture(g.TEXTURE_2D,this.colour)
  g.activeTexture(g.TEXTURE14);g.bindTexture(g.TEXTURE_2D,this.depth)
  g.useProgram(p.p)
  g.uniform2f(p.lens,cam.tx,cam.ty)
  g.uniform3f(p.vertical,cam.rt[2],cam.up[2],cam.fw[2])
  g.uniform1f(p.clockTime,sim.time%1024)
  g.uniform1f(p.wet,sim.wet)
  g.uniform1f(p.fall,sim.rain?Math.min(1,sim.wet*2):0)
  g.uniform1f(p.velocity,Math.abs(sim.v));g.uniform1f(p.turn,sim.steer||0)
  g.uniform1f(p.beauty,level)
  g.drawArrays(g.TRIANGLES,0,3)
  g.activeTexture(g.TEXTURE13);g.bindTexture(g.TEXTURE_2D,bindings[13])
  g.activeTexture(g.TEXTURE14);g.bindTexture(g.TEXTURE_2D,bindings[14])
  g.enable(g.DEPTH_TEST)
 }
}
