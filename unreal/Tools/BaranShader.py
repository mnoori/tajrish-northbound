"""Material graphs for the optional sunshower and paired sweep arms."""
def stormNodes():
    return dict(Observer=vparam('Observer',(0.,0.,1.,0.)),Shift=vparam('Through',(0.,0.,0.,0.)),
        Seconds=param('DropTime',0.),Amount=param('Intensity',1.),
        Seed=vc,TC=node('TextureCoordinate'),Rest=node('PreSkinnedPosition'))

def coverAt(XY):
    center=vparam('Hood',(0.,0.,0.,0.))
    coord=hlsl('return (P.xy-C.xy)/48.+.5;',2,P=XY,C=center)
    cover=node('TextureSampleParameter2D',texture=use(texDir+'/T_Silver'),
        sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR,parameter_name='Catchment',
        mip_value_mode=u.TextureMipValueMode.TMVM_MIP_LEVEL,const_mip_value=0)
    link(coord,cover,'UVs')
    return hlsl('return (M.r*65280.+M.g*255.)*.002-32.;',1,M=cover)

def shower():
    begin('Baarish',two=True,lit=False,glass=True,ism=False)
    props(mat,enable_responsive_aa=True,translucency_pass=next(getattr(u.MaterialTranslucencyPass,k) for k in dir(u.MaterialTranslucencyPass) if k.lower().replace('_','')=='mtpafterdof'))
    common=stormNodes()
    # Physical fall, with view-relative streak length proportional to shutter time.
    offset=hlsl("""
        float3 pad=float3((TC-.5)*.012,0.);
        float3 home=.01*Rest-pad;
        float speed=lerp(4.41,8.92,Seed.r);
        float3 velocity=float3(.647+.21*Seed.b,-.48+.237*Seed.g,-speed);
        float3 extent=float3(34.,34.,16.);
        float3 relative=home+velocity*Seconds-Observer;
        relative=frac((relative+float3(17.,17.,6.))/extent)*extent-float3(17.,17.,6.);
        float distanceM=length(relative);
        float visible=1.-smoothstep(12.,16.24,distanceM);
        float3 motion=velocity-Shift;
        float3 tang=cross(relative,motion);
        float3 side=tang*rsqrt(max(.00000001,dot(tang,tang)));
        float blur=(.012+.008*Seed.g);
        float3 pt=relative+motion*(TC.y-.5)*blur;
        pt+=side*(TC.x-.5)*(.0058+.0041*Seed.b+.00182*distanceM);
        return pt*100.-Rest;
    """,**common)
    pin(offset,'WORLD_POSITION_OFFSET')
    world=mul(node('WorldPosition'),.01)
    top=coverAt(world)
    # Skip the inside of the moving car and the nearest half metre in a
    # walking camera. The CPU also supplies the bus cabin basis.
    mask=hlsl("""
        float3 rel=Point-Observer;
        float dist=length(rel);
        float2 t=abs(TC-.5)*2.;
        float streak=saturate(1.-t.x);
        float fade=smoothstep(.38,1.72,dist)*(1.-smoothstep(11.91,16.47,dist));
        float vertical=1.-t.y*t.y;
        float2 cabin=Point.xy-Cab.xy;
        float2 local=float2(dot(cabin,Basis.xy),dot(cabin,float2(-Basis.y,Basis.x)));
        float3 gap=float3(abs(local),abs(Point.z-Cab.z))-Size;
        float outside=smoothstep(-.02,.027,max(gap.x,max(gap.y,gap.z)));
        float cover=smoothstep(.004,.119,Point.z-Roof);
        float low=1.-.43*smoothstep(3.,15.,dist);
        return Amount*cover*fade*outside*streak*vertical*low*(.139+.337*Seed.g*Seed.r);
    """,1,Point=world,Roof=top,TC=common['TC'],Amount=common['Amount'],Observer=common['Observer'],Seed=vc,
        Cab=vparam('Cabin',(0.,0.,0.,0.)),Basis=vparam('Basis',(1.,0.,0.,0.)),Size=vparam('Half',(-1.,-1.,-1.,0.)))
    pin(mask,'OPACITY')
    h=city_value('BlueHour')
    glint=hlsl("""
        float angle=saturate(dot(V,normalize(float3(.344,-.902,-.26))));
        float spark=smoothstep(.79,1.,Seed.b);
        return lerp(float3(1.32,1.459,1.637),float3(.422,.564,.801),Night)*
               (.843+.894*angle+spark*1.19);
    """,Seed=vc,Night=h,V=node('CameraVectorWS'))
    pin(glint,'EMISSIVE_COLOR');finish()

    begin('Chak',two=True,lit=False,glass=True,ism=False)
    props(mat,enable_responsive_aa=True,translucency_pass=next(getattr(u.MaterialTranslucencyPass,k) for k in dir(u.MaterialTranslucencyPass) if k.lower().replace('_','')=='mtpafterdof'))
    common=stormNodes()
    here=hlsl("""
        float2 t=Rest.xy*.01-(TC-.5)*.012;
        return (frac((t-Observer.xy)/19.+.5)-.5)*19.+Observer.xy;
    """,2,**common)
    ground=coverAt(here)
    offset=hlsl("""
        float age=frac(Seconds*(1.111+.904*Seed.r)+Seed.g);
        float2 pt=Here-Observer.xy;
        float on=(1.-smoothstep(.316,.448,age))*(1.-smoothstep(7.24,9.44,length(pt)));
        float spread=(.029+age*.349)*(.838+.482*Seed.b);
        float2 dest=pt+(TC-.5)*on*spread;
        return float3(dest,FloorZ-Observer.z+.006+Seed.b*.002)*100.-Rest;
    """,Here=here,FloorZ=ground,**common)
    pin(offset,'WORLD_POSITION_OFFSET')
    mask=hlsl("""
        float age=frac(Seconds*(1.111+.904*Seed.r)+Seed.g);
        float2 d=TC*2.-1.;
        float phase=atan2(d.y,d.x);
        float radius=length(d);
        float ring=saturate(1.-abs(radius-.717)*8.81);
        float edge=1.-smoothstep(.013,.079,abs(radius-.45));
        float fringe=.61+.39*sin(phase*6.+Seed.r*83.);
        float spin=1.-smoothstep(.098,.431,age);
        float near=smoothstep(.89,2.11,length(Here.xy-Observer.xy));
        return Amount*near*(ring*.5+edge*.237)*fringe*spin*smoothstep(.0,.014,age);
    """,1,Here=mul(node('WorldPosition'),.01),**{k:a for k,a in common.items() if k not in ['Rest','Shift']})
    pin(mask,'OPACITY')
    pin(hlsl('return lerp(float3(.928,1.21,1.35),float3(.284,.379,.51),Night);',Night=city_value('BlueHour')),'EMISSIVE_COLOR')
    finish()

    # Beads seen from the passenger compartment only. A small, optically
    # displaced scene sample is mixed through the curved surface of each drop.
    begin('Shabnam',two=True,lit=False,glass=True,ism=False)
    knobs=dict(ST=node('TextureCoordinate'),Seconds=param('DropTime',0.),Amount=param('Intensity',1.),
      Phase=param('WipeClock',.0),Flow=param('Flow',.0),Night=city_value('BlueHour'))
    info=hlsl((root/'Tools'/'Beads.ush').read_text(),4,**knobs)
    # A custom expression with a float4 output carries normal XY, opacity,
    # and the reflected sky. Enable offset input on the scene lookup.
    dist=hlsl('return float2(-Rain.x,Rain.y)*float2(.019,.031);',2,Rain=info)
    scene=node('SceneColor',input_mode=u.MaterialSceneAttributeInputMode.OFFSET_FRACTION)
    link(dist,scene,'')
    color=hlsl("""
        float3 sky=lerp(float3(1.562,1.737,2.05),float3(.39,.54,.717),Night);
        float edge=1.-.571*saturate(length(Rain.xy));
        return max(.0,Refract)*edge+sky*Rain.w;
    """,Rain=info,Refract=scene,Night=knobs['Night'])
    pin(color,'EMISSIVE_COLOR')
    pin(hlsl('return saturate(Rain.z);',1,Rain=info),'OPACITY')
    finish()
shower()
