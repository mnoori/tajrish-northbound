# Run by Bake.py inside Unreal. Seven measured woven or knitted material families.
def clothpanels(cups=False,bagh=False):
    # Mean linear scan colour, dye modulation, normal amplitude, fibre coverage.
    swatches={
        'Summer':((.292,.418,.624),.54,1.04,.073),
        'Marl':((.197,.184,.169),.64,.913,.167),
        'Twill':((.042,.100,.19),.61,.874,.078),
        'Nap':((.003,.114,.151),.691,.951,.261),
        'Pique':((.758,.339,.005),.571,.793,.143),
        'Loop':((.093,.072,.049),.611,.988,.256),
        'Jersey':((.549,.413,.344),.892,.91,.146)}
    scans=json.loads((art/'Scans'/'source.json').read_text(encoding='utf8'))
    amount=next(k[3:] for k in dir(u.MaterialProperty) if k.startswith('MP_CUSTOM_DATA') and k.endswith('0'))
    for tag,(mean,strength,height,fluff) in swatches.items():
        if cups and tag not in ('Nap','Twill','Jersey'):continue
        if bagh and tag!='Loop':continue
        rec=scans[tag]
        for j,image in rec['maps'].items():
            imp(art/'Scans'/image['file'],'T_'+tag+'_'+j,'loom'+j)
        begin(('Cups_Thread_' if cups else 'Bagh_Thread_' if bagh else 'Thread_')+tag,two=True,ism=False)
        props(mat,shading_model=u.MaterialShadingModel.MSM_CLOTH)
        if not (cups or bagh):rigShader()
        metric=node('TextureCoordinate')
        du,dv=rec['meters']
        tiled=hlsl('return UV/float2(%.7f,%.7f);'%(du,dv),2,UV=metric)
        arm=sample(tag+'_A','MASKS',tiled)
        base=sample(tag+'_D','COLOR',tiled)
        grain=sample(tag+'_N','NORMAL',tiled)
        albedo=hlsl((root/'Tools'/'ClothColour.ush').read_text(),3,Base=c,Albedo=base,ARM=arm,Average=vec(*mean),
             Avg=const(.277*mean[0]+.593*mean[1]+.13*mean[2]),Strength=const(strength),
             ST=metric,Face=node('TwoSidedSign'),A=alpha,Thread=hlsl('return float3(R,G,B);',
             R=custom('ThreadR',12),G=custom('ThreadG',13),B=custom('ThreadB',14)),Amount=custom('Weave',15))
        pin(albedo,'BASE_COLOR')
        pin(mul(albedo,vec(.041,.039,.034)),'EMISSIVE_COLOR')
        relief=hlsl('return normalize(float3(N.xy*A,max(.37,N.z)));',N=grain,A=const(height))
        if bagh:baghSkin(relief,False)
        elif cups:cupSkin(relief)
        else:pin(relief,'NORMAL')
        pin(hlsl('return clamp(.448+.372*M.g,.453,.841);',1,M=arm),'ROUGHNESS')
        pin(const(.268),'SPECULAR')
        pin(hlsl('return pow(C,.681)*float3(.63,.604,.578);',C=albedo),'SUBSURFACE_COLOR')
        pin(const(fluff),amount)
        finish()
if run('loom'):clothpanels()

def naturalNails(pigment,micro):
    cap=hlsl((root/'Shaders'/'NailBed.ush').read_text(),4,UV=node('TextureCoordinate'))
    base=hlsl("""
        float3 warm=P*(1.-D.b*float3(.042,.142,.139));
        float3 keratin=lerp(P*float3(1.19,1.016,1.11),float3(.832,.389,.326),.183);
        float3 skin=lerp(warm,keratin,.921*D.r);
        skin=lerp(skin,float3(.877,.763,.602),.467*D.g);
        return max(skin*(1.-.488*D.a),.001);""",P=pigment,D=cap)
    pin(hlsl('return .519-.262*D.r+.039*D.a;',1,D=cap),'ROUGHNESS')
    pin(hlsl('return .334+.117*D.r;',1,D=cap),'SPECULAR')
    normal=hlsl('return normalize(float3(N.xy*lerp(.271,.052,D.r),max(.61,N.z)));',N=micro,D=cap)
    return base,normal
def sideDetails():
    for original in ('Youngfemale','Adultfemale','Youngmale','Adultmale'):
        begin('Palm_'+original,ism=False)
        props(mat,shading_model=u.MaterialShadingModel.MSM_SUBSURFACE_PROFILE)
        rigShader()
        uv=node('TextureCoordinate')
        pigment=hlsl("""float3 colour = Skin*C;
            float3 sock = float3(.013,.015,.021);
            return lerp(sock,colour,step(.3,F));""",Skin=sample(original),C=c,F=alpha)
        micro=sample('PerformerSkinMicro3_N','NORMAL',mul(uv,7.965))
        pigment,detail=naturalNails(pigment,micro)
        pin(pigment,'BASE_COLOR')
        pin(mul(pigment,vec(.152,.137,.132)),'EMISSIVE_COLOR')
        pin(detail,'NORMAL')
        pin(mul(pigment,.779),'SUBSURFACE_COLOR')
        pin(hlsl('return .857*step(.3,A);',1,A=alpha),'OPACITY')
        finish()
    begin('Optics',two=True,lit=False,glass=True,ism=False)
    props(mat,translucency_pass=u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    rigShader()
    V=node('CameraVectorWS');N=node('PixelNormalWS')
    D=hlsl('return reflect(-V,N);',V=V,N=N)
    sky=hlsl("""float t=smoothstep(.19,.62,D.z);
        float3 blue=float3(.199,.438,.614);
        float3 land=float3(.057,.052,.049);
        float3 glint=lerp(land,blue,t);
        float a=.5+.5*sin(D.z*24.+D.x*4.47+D.y*7.84);
        float b=pow(a,24.)*.184;
        return (glint+b)*C*(1.-.722*Night);""",D=D,C=c,Night=city_value('BlueHour'))
    pin(sky,'EMISSIVE_COLOR')
    pin(hlsl('return .057+.38*pow(1.-abs(dot(V,N)),4.)+.041*smoothstep(.26,.34,D.z);',1,V=V,N=N,D=D),'OPACITY')
    finish()
if run('eyewear'):sideDetails()
