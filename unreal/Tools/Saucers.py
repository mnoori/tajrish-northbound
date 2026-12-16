# Run by Bake.py in the editor. Beverage, folded sleeves and hands.
def cupArt():
    imp(root/'_work'/'Terrace'/'Samovar.tga','T_Samovar','table')
    begin('Tulip',two=False,lit=False,glass=True,ism=False)
    props(mat,translucency_pass=u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    cam=node('CameraVectorWS');normal=node('PixelNormalWS')
    light=hlsl("""float3 R=reflect(-V,N);
        float day=smoothstep(-.14,.48,R.z);
        float3 sky=lerp(float3(.097,.038,.028),float3(.419,.586,.731),day);
        float slats=pow(saturate(.49+.50*cos(R.x*31.+R.y*7.+R.z*.531)),3.);
        float opener=.131*slats*smoothstep(-.32,.066,R.z)*(1.-smoothstep(.21,.446,R.z));
        float3 sunset=sky+opener*float3(2.3,1.69,.981);
        float lamps=saturate(dot(R,normalize(float3(.27,.83,.554))));
        float3 glint=float3(4.821,3.49,2.311)*pow(lamps,104.);
        return sunset*(1.-.73*Night)+glint;""",V=cam,N=normal,Night=city_value('BlueHour'))
    pin(light,'EMISSIVE_COLOR')
    pin(hlsl("""float edge=1.-abs(dot(N,V));
       return saturate(.068+.547*edge*edge*edge+.035*max(.0,D.x-.16));""",1,N=normal,V=cam,D=light),'OPACITY')
    finish()
    begin('Chai',two=True,ism=False)
    attrs={}
    for j,k in enumerate(('Slope','H')):
        a=node('PreviousFrameSwitch')
        link(custom(k,j,0. if j==0 else 3.26),a,'Current Frame')
        link(custom('Past'+k,j+2,0. if j==0 else 3.26),a,'Previous Frame')
        attrs[k]=a
    shape=hlsl((root/'Tools'/'Liquid.ush').read_text(),P=node('PreSkinnedPosition'),
               Gain=hlsl('return UV.x;',1,UV=node('TextureCoordinate')),**attrs)
    pin(localToWorld(shape),'WORLD_POSITION_OFFSET')
    pin(c,'BASE_COLOR')
    pin(mul(c,.16),'EMISSIVE_COLOR')
    pin(const(.172),'ROUGHNESS')
    pin(const(.466),'SPECULAR')
    finish()

def cupSkin(detail):
    code=(root/'Tools'/'Cups.ush').read_text()
    t=node('PreviousFrameSwitch')
    now=custom('TableKey',22)
    link(now,t,'Current Frame')
    link(custom('FormerTableKey',23),t,'Previous Frame')
    args=dict(Arm=node('TextureCoordinate',coordinate_index=1),Palm=node('TextureCoordinate',coordinate_index=2),
              Motion=sample('Samovar','LINEAR_COLOR',obj=True))
    trans="""d=(gains.x*solve.key(Motion,baseIndex+2u,TimeKey)
                  +gains.y*solve.key(Motion,baseIndex+6u,TimeKey)
                  +gains.z*solve.key(Motion,baseIndex+10u,TimeKey))*(96.*inv);"""
    result="""float3 move=d.xyz*q.w-d.w*q.xyz+cross(q.xyz,d.xyz);
       return 2.*(cross(q.xyz,cross(q.xyz,P)+q.w*P)+move);"""
    offset=hlsl(code.replace('/*POSE*/',trans).replace('/*RESULT*/',result),3,**args,TimeKey=t,P=node('PreSkinnedPosition'))
    pin(localToWorld(offset),'WORLD_POSITION_OFFSET')
    # Skin each strand of the sampled normal field. This prevents light
    # sticking to a wrist when a visitor turns it to bring the cup up.
    props(mat,tangent_space_normal=False)
    tanToLocal=node('Transform',transform_source_type=u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,
                     transform_type=u.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
    surface=link(detail,tanToLocal)
    twist=hlsl(code.replace('/*RESULT*/','return q;'),4,**args,TimeKey=now)
    q=link(twist,node('VertexInterpolator'))
    norm=hlsl("""float4 g=normalize(Rotation);
         return normalize(A+2.*cross(g.xyz,cross(g.xyz,A)+g.w*A));""",A=surface,Rotation=q)
    pin(localToWorld(norm),'NORMAL')
def cupHands():
    for name in ['Youngfemale','Youngmale']:
        begin('Cups_'+name,ism=False)
        props(mat,shading_model=u.MaterialShadingModel.MSM_SUBSURFACE_PROFILE)
        pigment=hlsl("""float3 m=C*Skin;
            float a=dot(m,float3(.22,.66,.12));
            return lerp(m,float3(1.19,1.,.892)*a,.216);""",C=c,Skin=sample(name))
        grain=sample('PerformerSkinMicro3_N','NORMAL',mul(node('TextureCoordinate'),7.965))
        pigment,detail=naturalNails(pigment,grain)
        pin(pigment,'BASE_COLOR')
        pin(mul(pigment,vec(.079,.076,.068)),'EMISSIVE_COLOR')
        cupSkin(detail)
        pin(mul(pigment,.779),'SUBSURFACE_COLOR')
        pin(const(.857),'OPACITY')
        finish()
cupArt()
cupHands()
clothpanels(cups=True)
