# Evaluated by Bake.py inside Unreal's asset registry.
def solar_materials():
    begin('Gilded',two=False,ism=False)
    pin(mul(c,.844),'BASE_COLOR');pin(const(.64),'METALLIC');pin(const(.252),'ROUGHNESS')
    pin(hlsl('''float rim=1.-saturate(dot(N,E));
return C*(.153+.437*rim*rim)+float3(.012,.002,.0);''',N=node('PixelNormalWS'),E=node('CameraVectorWS'),C=c),'EMISSIVE_COLOR')
    finish()
    begin('Plume',two=True,ism=False)
    pin(const(.358),'ROUGHNESS');pin(const(.21),'METALLIC')
    pin(mul(c,.827),'BASE_COLOR')
    pin(hlsl("""
    float x=abs(U.x);
    float rim=1.-saturate(abs(dot(N,E)));
    float feather=U.y-.138*x-.061*x*x;
    float quill=1.-smoothstep(.007,.036,x);
    float edge=smoothstep(.862,.919,x)+smoothstep(.945,.982,U.y);
    float barbs=sin(490.*feather+3.*sin(feather*129.))*saturate(1.-65.*fwidth(feather));
    float fill=smoothstep(.00,.55,U.y);
    float3 fire=float3(1.85,.952,.26);
    float3 pearl=float3(1.5,1.04,.592);
    float sw=sin(11.*U.y+2.7*x-3.3*Sec);
    float iris=1.-smoothstep(.009,.051,abs(length(float2(x,(U.y-.752)*6.9))-.66));
    float3 lit=C*(.178+.353*rim*rim+.153*fill+.086*barbs+.093*sw);
    float3 glow=fire*(quill*.78+.23*iris)*fill+pearl*saturate(edge)*(.53+1.72*smoothstep(.756,.998,sw));
    return A*lit+(.714+.482*rim)*glow*A;
    """,N=node('PixelNormalWS'),E=node('CameraVectorWS'),U=node('TextureCoordinate'),C=c,A=alpha,Sec=node('Time')),'EMISSIVE_COLOR')
    finish()
if run('solar'):solar_materials()
def dew():
    begin('Firefly',lit=False,two=True,ism=False)
    u=node('TextureCoordinate')
    sec=custom('FlightTime',0)
    shift=hlsl("""
float t=max(0.,Sec-4.98);
float p=frac(t*(.196+V.x*.221)+V.y);
float sweep=1.-smoothstep(8.2,12.7,Sec);
float launch=saturate((t-.1)/3.3);
float arc=V.x*381.31+V.y*47.+t*.016;
float circle=6.2831853*(Col.r);
float a=arc+1.647*p+.179*t;
float scale=(.23+smoothstep(0.,.18,p))*smoothstep(0.,.27,1.-p);
float h=p*(1122.+706.*Col.y);
float radius=(116.+360.*Col.x)+p*854.*V.x+33.*sin(t+arc);
float height=lerp(-197.,h,launch)+26.*sin(4.*p+t+arc);
float3 wild=float3(cos(a)*radius,sin(a)*radius,height);
float phase=Col.g*5.4;
float sw=5.23*p+.725*t+5.41*V.y;
float R=(465.+448.*V.x)*(.24+smoothstep(.0,.53,p));
float3 vortex=float3(cos(sw)*R,sin(sw)*R,167.+1103.*p+75.*sin(sw*3.)+138.*Col.g);
float3 q=lerp(wild,vortex,Set);
float h0=saturate((Sec-5.02)/1.512);
float v=sin(arc*3.281+Sec*3.311);
q*=float3(h0,h0,h0);
q.z+=lerp(-310.,.0,smoothstep(4.921,5.811,Sec));
return q;
""",V=u,Col=vc,Set=alpha,Sec=sec)
    pin(localToWorld(shift),'WORLD_POSITION_OFFSET')
    radiance=hlsl("""
float t=max(0.,Sec-4.98);
float p=frac(t*(.196+V.x*.221)+V.y);
float scale=smoothstep(0.,.18,p)*smoothstep(0.,.21,1.-p);
float sparkle=pow(saturate(.5+.5*sin(302.*V.y+t*(2.87+3.829*Col.y))),4.);
float3 amber=lerp(float3(1.,.32,.043),float3(1.,.91,.493),V.x);
float3 azure=lerp(float3(.09,1.,.941),float3(.321,.63,1.),V.y);
float3 tone=lerp(amber,azure,step(.784,Col.z));
return tone*((2.22+sparkle*18.26)*scale+.399);
""",V=u,Col=vc,Sec=sec)
    pin(radiance,'EMISSIVE_COLOR')
    finish()
if run('solar'):dew()
