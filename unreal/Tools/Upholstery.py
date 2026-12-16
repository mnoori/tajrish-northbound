"""Ferdows shuttle materials. The woven pattern is in vehicle metres."""
def haft():
    imp(art/'Original'/'Northbound.png','T_Northbound','label')
    begin('BusPrint',two=True)
    t=mul(sample('Northbound'),c)
    pin(t,'BASE_COLOR');pin(mul(t,.157),'EMISSIVE_COLOR')
    pin(const(.311),'ROUGHNESS');pin(const(.36),'SPECULAR')
    finish()
    begin('HaftGlass',two=True,lit=False,glass=True)
    v=node('CameraVectorWS');n=node('PixelNormalWS')
    k=hlsl('return pow(1.-saturate(abs(dot(V,N))),3.25);',1,V=v,N=n)
    reflection=hlsl("""
        float3 ray=reflect(-V,N);
        float3 day=lerp(float3(.011,.041,.056),float3(.36,.56,.72),smoothstep(-.31,.56,ray.z));
        float3 late=float3(.037,.076,.156)+float3(.3,.14,.068)*exp(-11.*abs(ray.z));
        return lerp(day,late,saturate(Hour));
    """,V=v,N=n,Hour=city_value('BlueHour'))
    pin(mul(c,reflection),'EMISSIVE_COLOR')
    pin(add(.039,mul(.396,k)),'OPACITY')
    finish()
    begin('CoachFloor',two=True)
    tc=node('TextureCoordinate')
    speck=hlsl("""
        float2 p=U*476.;
        float noise=frac(sin(dot(floor(p),float2(27.457,56.1873)))*3927.17);
        float k=smoothstep(.27,.88,max(fwidth(p).x,fwidth(p).y));
        float stop=.5+.5*cos(6.283185*U.y*125.);
        return lerp(.75+.24*stop+.6*noise*noise,1.,k);
    """,1,U=tc)
    pin(mul(c,speck),'BASE_COLOR');pin(const(.717),'ROUGHNESS');pin(const(.215),'SPECULAR')
    finish()
    begin('Moquette',two=True)
    tc=node('TextureCoordinate')
    q=hlsl("""
        float2 p=U*float2(8.,11.);
        float2 cap=fwidth(p);
        float d=max(max(cap.x,cap.y),.0001);
        p.x+=.5*fmod(99.+floor(p.y),2.);
        float2 t=frac(p)-.5;
        float2 j=abs(t);
        float az=max(j.x,j.y);
        float diamond=(j.x+j.y)*.7071;
        float star=min(az,diamond);
        float a=saturate(.5+(.161-star)/d);
        float b=saturate(.5+(.028-abs(star-.224))/d);
        float h=abs(abs(frac(p.y+.46)-.5)-.27*abs(t.x));
        float f=saturate(.5+(.026-h)/d);
        float2 thread=cos(U*6.283185*float2(625.,821.));
        float weave=1.+.13*(thread.x+.71*thread.y)*(1.-smoothstep(.003,.011,d));
        float alt=frac(sin(dot(floor(p),float2(427.4,318.3)))*389.124);
        float3 wool=lerp(C*1.2,C*.8,alt);
        float3 inner=lerp(float3(.041,.178,.224),float3(.53,.21,.056),step(.81,alt));
        wool=lerp(wool,inner,a);wool=lerp(wool,float3(.15,.394,.456),b);
        wool=lerp(wool,float3(.033,.057,.082),f*.91);
        return weave*lerp(wool,C*1.16,smoothstep(.10,.49,d));
    """,U=tc,C=c)
    pin(q,'BASE_COLOR');pin(mul(q,.056),'EMISSIVE_COLOR')
    pin(const(.846),'ROUGHNESS');pin(const(.129),'SPECULAR')
    finish()
haft()
