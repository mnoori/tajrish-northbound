// Forward renderer, directional light / depth cache, procedural atmosphere.
// The colour textures are authored for a filmic sRGB workflow.
const head = `#version 300 es
precision highp float;
precision highp int;
precision highp sampler2D;
precision highp sampler2DShadow;
`
const bindings=`
uniform vec3 eye,fw,rt,up,sun,anchor,lightU,lightV;
uniform vec2 lens;
uniform float clockTime,day,beauty,wet;
uniform int displayMode;
`
const inputs=`
layout(location=0) in vec3 pos;
layout(location=1) in vec3 normal;
layout(location=2) in float surface;
layout(location=3) in vec3 paint;
layout(location=4) in vec2 tex;
layout(location=5) in vec4 origin;
layout(location=6) in vec4 axisX;
layout(location=7) in vec4 axisY;
layout(location=8) in vec4 axisZ;
`
const skyFns=`
uniform sampler2D skyMap;
uniform vec3 sun2;
const float Pi=3.14159265359;
vec3 skySample(vec3 d,float mip){
 vec2 uv=vec2(atan(d.y,d.x)/6.2831853+.21,.5-asin(clamp(d.z,-1.,1.))/Pi);
 return textureLod(skyMap,uv,mip).rgb;
}
vec3 haze(float theta){
 return mix(vec3(.88,.715,.616)+vec3(.22,.118,.043)*theta,
  vec3(.82,.858,.89)+vec3(.149,.073,.036)*theta,day);
}
vec3 env(vec3 d,float mip){
 float h=clamp(d.z,0.,1.);
 float side=max(0.,dot(d,sun));
 float a=side*side*side;
 vec3 cloud=skySample(d,mip);
 float brightness=smoothstep(.50,.88,cloud.g);
 vec3 hi=mix(vec3(.085,.294,.51),vec3(.092,.398,.715),day);
 vec3 lo=mix(haze(a)*vec3(1.064,.875,.682),haze(a),day);
 vec3 sky=mix(lo,hi,smoothstep(.015,.818,h));
 vec3 scatter=mix(vec3(1.18,.559,.162),vec3(.314,.208,.092),day);
 sky+=scatter*(.158*a+.40*pow(side,14.))*(1.-h*.3);
 vec3 tint=mix(mix(vec3(.78,.503,.453),vec3(1.31,.876,.519),a+.27),vec3(.972,.968,1.),day);
 sky=mix(sky,tint*(.63+.52*cloud.r),brightness*smoothstep(.015,.155,h)*.824);
 return mix(mix(vec3(.143,.174,.181),vec3(.29,.31,.32),day),sky,smoothstep(-.17,.015,d.z));
}
vec3 suns(vec3 d){
 vec3 newSun=vec3(1.47,.94,.388);
 float r=length(d-sun),s=length(d-sun2);
 vec3 light=newSun*(.008/(.012+r)+.014/(.035+r))*(1.-.48*day);
 light+=vec3(1.,.89,.559)*(1.-smoothstep(.064,.067,r));
 light+=vec3(.94,.644,.382)*(.012/(.004+s)+.76*(1.-smoothstep(.022,.024,s)));
 vec2 ring=vec2(dot(d-sun2,normalize(vec3(-sun2.y,sun2.x,0.))),d.z-sun2.z);
 float orbit=length(vec2(ring.x,(ring.y-ring.x*.23)*3.95));
 light+=vec3(.96,.608,.21)*(1.-smoothstep(.001,.005,abs(orbit-.083)))*.69;
 return light;
}
`
export const skyV=head+bindings+`
out vec3 ray;
void main(){
 vec2 q=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;
 ray=fw+rt*lens.x*q.x+up*lens.y*q.y;
 gl_Position=vec4(q,1.,1.);
}`
export const skyF=head+bindings+skyFns+`
in vec3 ray;
out vec4 Frag;
void main(){
 vec3 d=normalize(ray);
 vec3 c=env(d,.45)+suns(d)*(1.-wet*.46);
 c=mix(c,vec3(.648,.722,.824)*(.57+.41*skySample(d,1.).g),wet*.31);
 if(displayMode==1){
  float h=d.z;
  c=mix(vec3(.125,.187,.184),vec3(.027,.083,.1),smoothstep(-.58,.16,h));
  c+=vec3(.37,.259,.094)*pow(1.-min(1.,abs(d.x-.266)+abs(h+.22)),3.);
  if(h<-.011){
   vec2 xy=eye.xy+d.xy*(-eye.z/h);
   float dist=length(xy);
   float ring=abs(dist-3.12);
   float line=1.-smoothstep(.006,.023,ring);
   float floorGlow=.157*(1.-smoothstep(.4,5.2,dist));
   c=vec3(.061,.084,.1)+floorGlow+vec3(.19,.22,.204)*pow(.5+.5*sin(xy.y*2.+xy.x),4.)*.24;
   c+=vec3(.878,.576,.142)*line;
   c*=.31+.69*smoothstep(.56,1.18,length(xy*vec2(.44,.898)));
  }
 }
 Frag=vec4(c,1.);
}`
const projection=`
vec3 dent(vec3 q){
 if(axisZ.w>-.99)return q;
 float sides=-axisZ.w-1.;
 float front=axisX.w*smoothstep(1.51,2.26,q.x);
 float rear=axisY.w*smoothstep(1.51,2.26,-q.x);
 float side=mix(floor(sides/1024.),mod(sides,1024.),step(0.,q.y))*.001;
 float door=(1.-smoothstep(.57,1.17,abs(q.x)))*smoothstep(.52,.85,abs(q.y));
 door*=smoothstep(.13,.57,q.z)*(1.-smoothstep(.86,1.47,q.z));
 float fold=(front+rear)*smoothstep(.22,.56,q.z);
 q.x+=(rear-front)*.385*smoothstep(.14,.36,q.z);
 q.y+=-sign(q.y)*.205*side*door+.021*fold*sin(q.x*23.);
 q.z+=fold*(.054+.113*sin(q.x*14.+.91*q.y))-.041*(front+rear);
 return q;
}
vec3 sh(vec3 p){
 vec3 delta=p-anchor;
 return vec3(dot(delta,lightU)/42.,dot(delta,lightV)/40.,-dot(delta,sun)/108.);
}
`
const leaf=`
uniform sampler2D planeMap,laceMap,blooms,bazar;
vec4 branch(int m,vec2 uv){
 if(m==5)return texture(laceMap,uv);
 if(m==40)return texture(blooms,uv);
 return texture(planeMap,uv);
}
`
export const depthV=head+bindings+inputs+projection+`
out vec2 uv;
flat out int mat;
void main(){
 mat=int(surface+.5);
 vec3 p=origin.xyz+mat3(axisX.xyz,axisY.xyz,axisZ.xyz)*dent(pos);
 gl_Position=vec4(sh(p),1.);
 uv=tex;
}`
export const depthF=head+leaf+`
in vec2 uv;
flat in int mat;
void main(){
 if((mat==4||mat==5||mat==29||mat==40)&&branch(mat,uv).a<.353)discard;
}`
export const worldV=head+bindings+inputs+projection+`
out vec3 P,N,C,shadowCoord;
out vec2 uv;
flat out int mat;
flat out float state;
out float depth;
void main(){
 mat=int(surface+.5);
 state=origin.w;
 mat3 rot=mat3(axisX.xyz,axisY.xyz,axisZ.xyz);
 vec3 localPos=dent(pos);
 if(mat==37&&origin.w<-.1){
  float wave=-origin.w*sign(pos.y);
  float side=pos.y<0.?-1.:1.;
  float stride=sin(-origin.w)*side;
  float swing=cos(-origin.w)*side;
  float size=axisX.w;
  float leg=smoothstep(0.,.5,-tex.x);
  float arm=smoothstep(0.,.52,tex.x);
  float fold=max(0.,swing);
  vec2 a=pos.xz-vec2(.016,.274*size);
  float knee=-.16-.758*fold;
  vec2 bent=a.x*vec2(cos(knee),sin(knee))+a.y*vec2(-sin(knee),cos(knee));
  localPos.xz+=(bent-a)*clamp(-tex.y,0.,1.);
  float angle=arm*(-.244*stride)+leg*(.392*stride+.063);
  a=localPos.xz-vec2(.0,mix(.504,.797,arm)*size);
  localPos.xz+=a.x*vec2(cos(angle),sin(angle))+a.y*vec2(-sin(angle),cos(angle))-a;
  localPos.x+=max(tex.y,0.)*(.051+.046*fold);
  localPos.z+=.019*cos(2.*origin.w)-.017;
  localPos.z=max(.0,localPos.z);
  localPos.y+=.017*stride;
 }
 vec3 p=origin.xyz+rot*localPos;
 vec3 n=normalize(rot*normal);
 if(mat==4||mat==5||mat==29||mat==40){
  p.xy+=vec2(.043,.074)*sin(p.x*.42+clockTime*1.53+p.y*.51)*pow(max(0.,1.-tex.y),2.);
 }
 P=p;N=n;C=paint;uv=tex;
 if(axisZ.w<-.99){
  float rubbed=smoothstep(.003,.19,length(localPos-pos));
  C=mix(C,vec3(.19,.182,.17),rubbed*(.44+.25*sin(pos.z*126.)));
 }
 vec3 d=p-eye;
 depth=dot(d,fw);
 float near=.105,far=32000.;
 float z=depth*(far+near)/(far-near)-2.*far*near/(far-near);
 if(mat==2)z-=.0000046*depth+.00045/max(1.,depth);
 gl_Position=vec4(dot(d,rt)/lens.x,dot(d,up)/lens.y,z,depth);
 shadowCoord=.5+.5*sh(p+n*.052);
}`
export const worldF=head+bindings+skyFns+leaf+`
in vec3 P,N,C,shadowCoord;
in vec2 uv;
in float depth;
flat in int mat;
flat in float state;
uniform sampler2DShadow shadowMap;
uniform sampler2D asphalt,walkMap,barkMap,typeMap,rangeMap,windowMap,shop0,shop1,shop2,shop3;
uniform vec4 patches[9];
uniform int patchCount;
uniform vec4 trace;
uniform float traces;
uniform vec3 brass;
out vec4 Frag;
float sat(float x){return clamp(x,0.,1.);}
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
float hash(vec2 p){return fract(52.982*fract(.06711*p.x+.005837*p.y));}
float occlusion(){
 if(beauty<.5||displayMode==1)return 1.;
 vec3 q=shadowCoord;
 float edge=max(abs(q.x-.5),abs(q.y-.5));
 if(edge>=.498)return .82;
 q.z-=.00048;
 float v=texture(shadowMap,q);
 if(beauty>1.5){
  v+=textureOffset(shadowMap,q,ivec2(1,1));
  v+=textureOffset(shadowMap,q,ivec2(-1,1));
  v+=textureOffset(shadowMap,q,ivec2(0,-1));v*=.25;
 }
 return mix(v,.8,smoothstep(.396,.498,edge));
}
vec3 reflected(vec3 r,float blur){
 vec3 sky=env(r,blur);
 float base=smoothstep(.054,.67,r.z);
 float facade=.24+.57*textureLod(windowMap,vec2(atan(r.y,r.x)*1.85,1.-r.z*2.27)+P.xy*.027,blur+1.).r;
 vec3 surroundings=mix(vec3(.052,.085,.099),vec3(.616,.559,.432),facade);
 surroundings+=vec3(1.,.68,.233)*.092*pow(abs(sin(27.*r.y+3.*r.x)),27.);
 vec3 outColor=mix(surroundings,sky,base);
 if(displayMode==1){
  float stripes=smoothstep(.97,.985,cos(r.y*6.4+2.*r.x)*.74+.23*r.z+.16);
  outColor=mix(.61*outColor,vec3(.949,.987,1.),stripes);
 }
 return outColor;
}
void main(){
 vec3 n=normalize(N),v=normalize(eye-P),base=C;
 float d=length(eye-P),sunSide=max(0.,dot(-v,sun));
 if(mat==23){
  float peak=smoothstep(380.,1680.,P.z);
  float snow=sat((C.r-.05)*1.23+.24*peak);
  vec3 c=mix(vec3(.246,.214,.285),vec3(.619,.431,.347),max(0.,dot(sun,n))*.69+.31*C.g);
  c=mix(c,vec3(1.,.929,.834)*(.63+.44*C.g),snow);
  c*=.75+.285*C.b;
  float f=clamp(.28+d*.0000305,.25,.77);
  Frag=vec4(mix(c,haze(sunSide)*vec3(.91,.923,1.06),f),1.);
  return;
 }
 bool tree=mat==4||mat==5||mat==29||mat==40;
 if(tree){
  vec4 a=branch(mat,uv);
  if(a.a<(mat==5?.275:.355))discard;
  base*=a.rgb*vec3(1.48,1.24,1.28);
  base=mix(base,vec3(.91,.52,.105)*a.g,.15*(1.-day));
  if(mat==40)base=a.rgb*vec3(1.28,1.1,1.23);
 }
 vec3 r=reflect(-v,n);
 float lit=occlusion(),nl=max(0.,dot(n,sun));
 float fres=1.-abs(dot(v,n));fres=fres*fres*fres;
 float road=0.,puddle=1.;
 if(mat==1){
  vec3 tex=texture(asphalt,uv).rgb;
  float cracks=texture(asphalt,uv*3.76+.61).r;
  base*=tex*(.97+.52*cracks);
  if(wet>.001){
   float pool=texture(asphalt,P.xy*.096).g;
   puddle=clamp(.428+.56*(tex.r-.42)+.877*(pool-.305),.08,.882);
   base*=mix(vec3(1.),vec3(.601,.697,.787)+vec3(pool*.19),wet);
  }
  float stripe=fract(uv.y*.81+.02);
  base*=vec3(.883,.917,.966);
  road=.77*cracks+.23*tex.r;
 }else if(mat==2){
  base*=.68+.79*texture(asphalt,P.xy*.27).g;
 }else if(mat==3){
  base*=texture(walkMap,uv).rgb*1.52;
 }else if(mat==25){base=mix(base,vec3(.456,.571,.297),.75)*(.79+.536*texture(asphalt,P.xy*.166).r);
 }else if(mat==6){
  base*=texture(barkMap,uv).rgb*1.41;
 }else if(mat==7||mat==13||mat==14){
  vec4 pic=mat==7?texture(rangeMap,uv):texture(typeMap,uv);
  if(pic.a<.42)discard;
  base*=pic.rgb;
 }else if(mat>=41&&mat<=43){
  vec2 j=clamp(uv,.001,.999);
  vec2 pt=mat==43?j*vec2(1.,.5):(j+vec2(float(mat-41),1.))*.5;
  base*=texture(bazar,pt).rgb;
 }else if(mat>=8&&mat<=12){
  vec3 col;
  if(mat==8)col=texture(windowMap,uv).rgb;
  else if(mat==9)col=texture(shop0,uv).rgb;
  else if(mat==10)col=texture(shop1,uv).rgb;
  else if(mat==11)col=texture(shop2,uv).rgb;
  else col=texture(shop3,uv).rgb;
  base*=col;
 }else if(mat==19){
  vec2 q=uv*vec2(16.,18.);
  vec2 dist=abs(fract(q*.5)-.5)-.25;
  vec2 fw0=max(fwidth(q)*.24,.001);
  vec2 z=smoothstep(-fw0,fw0,dist);
  float b=(1.-smoothstep(.90,1.07,abs(q.y-2.)))*(1.-smoothstep(1.2,1.23,abs(uv.x)));
  base=mix(base,vec3(.07,.08,.09),mix(z.x,1.-z.x,z.y)*b);
 }else if(mat==34||mat==26){
  vec2 tc=vec2(dot(P.xy,vec2(-n.y,n.x)),P.z+P.x*abs(n.z))*.33;
  base*=.874+.437*texture(asphalt,tc).r;
 }
 vec3 ambient=mix(vec3(.426,.487,.59),vec3(.579,.635,.721),day)*(.878+.162*n.z);
 vec3 warm=mix(vec3(.918,.593,.33),vec3(.642,.569,.473),day);
 float sunAmount=nl*lit;
 if(tree){
  sunAmount=(.315+.685*abs(dot(n,sun)))*mix(.146,1.,lit);
  warm+=vec3(.395,.297,.031)*pow(sunSide,5.);
  ambient*=1.20;
 }
 vec3 c=base*(ambient+sunAmount*warm);
 if(mat==1||mat==2||mat==3||mat==25){
  if(beauty<.5){
   float canopy=textureLod(planeMap,P.xy*.064,4.).a;
   c*=.935-.462*canopy;
  }
  if(mat==1||mat==2){
   float ao=1.;
   for(int j=0;j<9;j++){
    if(j>=patchCount)break;
    vec4 p=patches[j];
    vec2 q=P.xy-p.xy;
    vec2 a=vec2(dot(q,p.zw),dot(q,vec2(-p.w,p.z)));
    float eyeDist=length(a*vec2(.415,.846));
    ao=min(ao,.215+.785*smoothstep(.52,1.29,eyeDist));
   }
   c*=ao;
   if(wet>.001&&mat==1){
    for(int j=0;j<9;j++){
     if(j>=patchCount)break;
     vec4 car=patches[j];
     vec2 offset=P.xy-car.xy;
     float u=dot(offset,car.zw);
     float l=abs(dot(offset,vec2(-car.w,car.z)));
     float tail=exp(-1.17*abs(u+2.67)-6.3*abs(l-.677));
     float lights=exp(-.47*abs(u-3.45)-4.2*abs(l-.64));
     c+=wet*(vec3(.391,.036,.004)*tail+vec3(.23,.194,.136)*lights);
    }
   }
   if(mat==1){
    float hglow=pow(max(dot(r,sun),0.),10.);
    vec3 streak=vec3(1.,.69,.36)*lit*(.054+.672*hglow);
    c+=ao*fres*(.110*vec3(.73,.825,.94)+streak*(.27+1.373*road+wet*.69));
   }
   if(traces>.5){
    vec2 q=P.xy-trace.xy;
    vec2 a=vec2(dot(q,trace.zw),dot(q,vec2(-trace.w,trace.z)));
    float circle=length(a*vec2(.57,.77));
    c+=brass*(.46*(1.-smoothstep(.98,1.,circle))+.78*(1.-smoothstep(.03,.086,abs(circle-1.))))*ao;
   }
  }
 }else if(mat==22||mat==31){
  c+=base*vec3(1.079,.931,.811)*mix(.921,.427,day);
 }else if(mat==21){
  c=vec3(.658+.65*state,.027+.123*state,.034+.025*state)+base*.298;
 }else if(mat==7||mat==13||mat==14){
  c=mix(c,base*1.13,.82);
 }else if(mat==15||mat==18||mat==8||mat==20||mat==24){
  vec3 ref=reflected(r,mat==20?1.6:3.1);
  if(mat==8)c=mix(base*.886,ref,.21+fres*.44);
  if(mat==15)c=mix(c*.657,ref,.531+fres*.31);
  if(mat==18)c=mix(vec3(.045,.091,.113)+.058*base,ref,.463+.41*fres);
  if(mat==20)c=ref*1.19;
  if(mat==24)c=mix(base,ref,.65);
  c+=vec3(1.,.81,.58)*pow(max(0.,dot(r,sun)),83.)*lit;
 }else if(mat>=41&&mat<=43){
  c=mix(c,base,mat==43?.22:.46);
 }else if(mat>=9&&mat<=12){
  c=mix(c,base*vec3(1.43,1.323,1.172),.87)+vec3(.031,.034,.036);
 }else if(mat==17||mat==19||mat==16||mat==30){
  float coat=mat==16?.087:mat==30?.107:.259;
  if(mat==17||mat==19){
   vec3 ref=reflected(r,2.);
   c=mix(c,ref,coat*(.49+1.50*fres+wet*.27));
   c+=.166*base*pow(max(0.,n.z),2.)+.062*base;
  }
  c+=vec3(1.,.86,.652)*pow(max(dot(r,sun),0.),mat==16?26.:129.)*lit*coat*4.6;
 }
 if(mat==37){
  c+=base*vec3(.156,.127,.104);
 }else if(mat==38){
  c=mix(c,base*vec3(1.546,1.39,1.308),.46);
  c+=vec3(.217,.324,.476)*pow(max(0.,fres),2.4);
  c+=vec3(1.,.843,.398)*pow(max(0.,dot(r,sun)),9.);
 }else if(mat==39){
  c=mix(base*.75,vec3(.94,1.,1.),.21+.124*cos(P.z*16.-clockTime*4.+P.x*15.));
 }
 if(state>2.)c+=vec3(.45,.267,.044)*(.42+fres);
 c=max(vec3(.0),c);
 c=(c-.33)*1.064+.326;
 float mist=1.-exp(-max(0.,d-18.)*(mix(.0059,.0042,day)+.00168*wet));
 mist=clamp(mist+.077*smoothstep(80.,154.,d),0.,1.);
 vec3 fog=haze(pow(sunSide,3.))*vec3(.957,.971,1.047);
 c=mix(c,fog,mist);
 float flare=pow(sunSide,10.)*max(.0,1.-day*.7);
 c+=vec3(1.,.49,.138)*(.074+.14*mist)*flare;
 Frag=vec4(c,puddle);
}`
