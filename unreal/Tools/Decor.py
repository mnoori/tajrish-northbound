"""Shaders for the skyline, the authored atlases and the 20:17 phenomenon."""
def sky_shader():
    begin('Sky',two=True,lit=False,sky=True,ism=False)
    day=use(texDir+'/T_Afternoon')
    emit('Sky type '+str(day.get_class().get_name()))
    V=node('CameraVectorWS')
    spin=param('Spin',.405);rise=param('Altitude',.30);sec=param('WindTime',0.)
    def direction(ra,elev,control,alt,seconds,push):
        return hlsl("""float3 v=-ViewRay;
        float a=Offset+Turn;
        float ca=cos(a),sa=sin(a);
        float scale=Elev/tan(max(.036,Elevation));
        float3 ray=float3(v.x*ca-v.y*sa,v.x*sa+v.y*ca,v.z*scale);
        ray.xy+=Velocity*Clock*ray.z*float2(.536,.844);
        return normalize(ray);""",ViewRay=V,Offset=const(ra),Turn=control,Elev=const(elev),Elevation=alt,Clock=seconds,Velocity=const(push))
    uv=direction(.0,.3475,spin,rise,sec,0.)
    uv2=direction(.7251,.10624,const(.0),const(.2618),sec,0.)
    uv3=direction(-.03224,1.10674,spin,rise,sec,.000143)
    uv4=direction(-.46,1.,const(0.),const(.8154),sec,.00026)
    source=hlsl('float a=-.94195-Turn;return float3(cos(a),sin(a),tan(Elev));',Turn=spin,Elev=rise)
    a=sample('Afternoon','LINEAR_COLOR',uv)
    b=sample('Apricot','LINEAR_COLOR',uv2)
    d=sample('Clouds','LINEAR_COLOR',uv3)
    e=sample('Twilight','LINEAR_COLOR',uv4)
    out=hlsl((root/'Tools'/'Atmosphere.ush').read_text(),A=a,B=b,C=d,D=e,Eye=V,Source=source,Sec=sec,Wonder=param('Wonder',0.),Gain=param('Gain',1.15),Cloud=param('CloudCover',.782),Flight=param('Flight',0.),Blue=param('Blue',0.),Dawn=param('Dawn',0.))
    pin(out,'EMISSIVE_COLOR')
    finish()
if run('weather'):
    for k in ('Clouds','Twilight'):imp(art/'Scans'/(k+'.hdr'),'T_'+k,'sky')
if run('sky') or run('weather'):sky_shader()

def pavement():
    begin('Stripe',two=True)
    d=sample('Dust_D');arm=sample('Tar_A','MASKS')
    pin(mul(c,add(.34,mul(d,1.16))),'BASE_COLOR')
    pin((arm,'G'),'ROUGHNESS')
    pin(sample('Tar_N','NORMAL'),'NORMAL')
    finish()
    begin('Water',two=True)
    t=node('Time');tc=node('TextureCoordinate')
    uv=hlsl('return tc*float2(1.1,1.6)+float2(0.0,s*.14);',2,tc=tc,s=t)
    uv2=hlsl('return tc*float2(1.6,1.3)+float2(-s*.10,s*.08);',2,tc=tc,s=t)
    a=sample('Dust_N','NORMAL',uv)
    b=sample('Tar_N','NORMAL',uv2)
    mixed=hlsl('return normalize(float3((A.xy+B.xy)*.34,1.));',A=a,B=b)
    pin(mixed,'NORMAL');pin(c,'BASE_COLOR')
    pin(const(.085),'ROUGHNESS');pin(const(.97),'SPECULAR');pin(const(.38),'METALLIC')
    finish()
    begin('Rain',two=True)
    n=sample('Tar_N','NORMAL')
    pin(hlsl('return normalize(float3(N.xy*.2,1.));',N=n),'NORMAL');pin(c,'BASE_COLOR')
    pin(const(.068),'ROUGHNESS');pin(const(.87),'SPECULAR');pin(const(.28),'METALLIC')
    finish()
    begin('Pool',two=True,lit=False,glass=True)
    props(mat,blend_mode=u.BlendMode.BLEND_ADDITIVE)
    pin(mul(c,alpha),'EMISSIVE_COLOR')
    pin(hlsl('float2 p=TC*2.-1.; return pow(saturate(1.-dot(p,p)),3.5);',1,TC=node('TextureCoordinate')),'OPACITY')
    finish()
if run('street'):pavement()

def summits():
    begin('Mountain',ism=False)
    t=node('TextureCoordinate')
    bias=hlsl('return float2(.348*TC.x+1.824*TC.y,-1.726*TC.x+.574*TC.y);',2,TC=t)
    a=sample('Hills_D')
    b=sample('Hills_D',uv=mul(bias,1.68))
    d=sample('Stone_D',uv=mul(t,7.71))
    n=sample('Hills_N','NORMAL',uv=mul(bias,1.32))
    base=hlsl('''// R snow retention, G direct visibility, B sky exposure
float grit=dot(B,float3(.27,.64,.09))-.198;
float grain=dot(T,float3(.31,.57,.12))-.214;
float snow=smoothstep(.283,.693,C.r+grit*.861+(D.g-.25)*.76+grain*.536);
float3 body=lerp(float3(.076,.064,.064),float3(.318,.228,.162),saturate(1.4*Soil));
float3 soil=body*(.737+grain*1.628)*(1.+grit*1.14)*(.894+D*.64);
float3 frost=float3(.682,.786,.896)*(.848+.226*D+.164*B);
float leafBelt=1.-smoothstep(132.,364.,WP.z*.01+177.*grit+91.*grain);
float3 green=(.302+.736*B+.57*D)*float3(.091,.104,.065);
soil=lerp(soil,green,leafBelt*(.59+.31*C.b));
float3 cloud=float3(.283,.422,.655);
float3 layer=lerp(cloud,1.,C.g)*(.37+.786*C.b);
return lerp(min(soil,.34),frost,snow)*layer;''',C=c,T=a,B=b,D=d,Soil=alpha,WP=node('WorldPosition'))
    pin(base,'BASE_COLOR')
    pin(hlsl('return normalize(float3((2.31*G.xy+1.09*A.xy)*(1.-.526*C.r),1.));',G=n,A=sample('Hills_N','NORMAL'),C=c),'NORMAL')
    pin(const(.841),'ROUGHNESS');pin(const(.183),'SPECULAR')
    finish()
if run('ridge') or run('skyline'):summits()
def on_the_slopes():
    begin('Uplands',ism=False)
    tc=node('TextureCoordinate')
    grain=sample('Cement_D',uv=mul(tc,.63))
    core=(root/'Tools'/'Upland.ush').read_text()
    rgb=hlsl(core,Col=c,Kind=alpha,TC=tc,Grain=grain)
    pin(rgb,'BASE_COLOR')
    glow=core.replace('return body;', '''float closeUp=1.-smoothstep(.253,.976,max(rate.x,rate.y));
float open=step(.60+.088*row+.036*seed,rnd);
float3 lamp=lerp(float3(.382,.553,.746),float3(1.172,.584,.201),step(.31,frac(bar+row*.931)));
float level=.18+.51*frac(rnd*11.31+seed*.76);
float area=window*(1.-.94*slab)*(1.-.81*pixel)*(1.-.76*sail)*(1.-crownBand)*open*level;
return id>253.5 ? float3(0,0,0) : Night*lerp(float3(.058,.036,.018),lamp*area,closeUp);''')
    pin(hlsl(glow,Col=c,Kind=alpha,TC=tc,Grain=grain,Night=city_value('BlueHour')),'EMISSIVE_COLOR')
    pin(const(.684),'ROUGHNESS')
    pin(const(.276),'SPECULAR')
    finish()
    imp(art/'Original'/'Bagh.png','T_Bagh','foliage')
    begin('Thicket',ism=False,mask=True,two=True)
    a=sample('Bagh')
    rgb=hlsl('''float3 leaf=T*C;
    float grey=dot(leaf,float3(.28,.59,.13));
    return lerp(leaf,grey.xxx,.194)*float3(1.07,.926,1.21);''',C=c,T=a)
    pin(rgb,'BASE_COLOR')
    pin((a,'A'),'OPACITY_MASK')
    props(mat,opacity_mask_clip_value=.243)
    pin(const(.806),'ROUGHNESS')
    pin(const(.119),'SPECULAR')
    finish()
if run('upland'):on_the_slopes()
def vistas():
    imp(art/'Original'/'Apartments.png','T_Apartments','label')
    imp(art/'Original'/'Bam.png','T_Bam','label')
    begin('Far')
    uv=node('TextureCoordinate')
    # Alpha 1 is used by the original street kit. The middle distance can choose a theme explicitly.
    code=hlsl('''float z=saturate(H);
float hash=frac(dot(Color,float3(4.79,7.11,16.51)));
return floor(min(9.99,z>.976 ? hash*9.997 : z*10.));''',1,H=alpha,Color=c)
    old=hlsl('''float2 cell=UV/float2(13.6,12.61);float id=min(3.,K);
return .5*float2(fmod(id,2.),floor(id/2.))+.005+.49*frac(cell);''',2,UV=uv,K=code)
    fresh=hlsl('''float2 cell=UV/float2(13.6,12.61);float id=max(0.,K-4.);
float2 scale=float2(1./3.,.5);
return scale*(float2(fmod(id,3.),floor(id/3.))+.013+.974*frac(cell));''',2,UV=uv,K=code)
    a=sample('Apartments',uv=old)
    b=sample('Bam',uv=fresh)
    q=sample('Cement_D',uv=mul(uv,.261))
    nw=node('PixelNormalWS')
    rgb=hlsl('''float3 pane=(K>=3.5?B:A);
float2 cell=floor(UV*float2(.245,.314));
float key=frac(52.982*frac(dot(cell,float2(.06711,.00583))));
float variance=lerp(.92,1.085,key);
float lum=dot(pane,float3(.3,.57,.13));
float3 glass=pane*variance*float3(.823,.919,1.035);
float old=1.-smoothstep(.063,.36,lum);
float3 face=lerp(pane,glass,old)*(.337+.88*Col)*(.821+.338*Q);
float3 slab=(.207+Q*.48)*(.51+.36*Col);
return lerp(face,slab,smoothstep(.415,.714,abs(N.z)));''',UV=uv,A=a,B=b,Q=q,K=code,Col=c,N=nw)
    pin(rgb,'BASE_COLOR')
    pin(hlsl('return lerp(.283,.716,smoothstep(.033,.245,dot(C,float3(.27,.63,.10)))+.0);',1,C=rgb),'ROUGHNESS')
    pin(hlsl('return .037*C+.245*max(C.r-.14,0.)*smoothstep(.087,.207,C.r-C.b)*C;',C=rgb),'EMISSIVE_COLOR')
    finish()
if run('skyline'):vistas()

def letters():
    imp(art/'Type'/'Calligraphy.png','T_Calligraphy','label')
    imp(art/'Original'/'Shops.png','T_Shops','label')
    for name,power in [('Ink',.035),('Signs',.84),('Room',1.35)]:
        begin(name,two=True)
        a=sample('Shops' if name=='Room' else 'Calligraphy')
        rgb=mul(a,c)
        pin(mul(.82 if name=='Ink' else .46,rgb),'BASE_COLOR')
        pin(const(.49 if name=='Ink' else .28),'ROUGHNESS')
        pin(mul(power,mul(rgb,alpha)),'EMISSIVE_COLOR')
        finish()
if run('signs'):letters()

def clockface():
    imp(art/'Type'/'Timepiece.png','T_Timepiece','label')
    begin('Timepiece',two=True,lit=False,ism=False)
    row=custom('DialHour',6,1.)
    q=hlsl('return float2(U.x,(U.y+clamp(floor(Z+.5),.0,3.))*.25);',2,U=node('TextureCoordinate'),Z=row)
    pin(mul(sample('Timepiece',uv=q),1.36),'EMISSIVE_COLOR')
    finish()

def cabin():
    imp(art/'Type'/'Dials.png','T_Dials','label')
    imp(art/'Type'/'Silver.png','T_Silver','linear')
    begin('Dial',two=True,lit=False,ism=False)
    pin(mul(1.49,mul(c,sample('Dials'))),'EMISSIVE_COLOR')
    finish()
    begin('Mirror',two=True,lit=False,ism=False)
    src=node('TextureSampleParameter2D',texture=use(texDir+'/T_Silver'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR,parameter_name='Rear')
    pin(mul(1.24,mul(vec(.9,1.,1.04),src)),'EMISSIVE_COLOR')
    finish()
if run('interior'):cabin()
def custom(k,i,d=0.):
    return node('ScalarParameter',parameter_name=k,default_value=d,use_custom_primitive_data=True,primitive_data_index=i)
if run('meter') or run('interior'):clockface()
def localToWorld(offset):
    return link(offset,node('Transform',transform_source_type=u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,transform_type=u.MaterialVectorCoordTransform.TRANSFORM_WORLD))
def rigShader(locks=False,face=False):
    inp={name:node('TextureCoordinate',coordinate_index=i+1) for i,name in enumerate(['Arm','Leg','Extra','J0','J1','J2','Neck'])}
    inp.update({name:custom(name,i) for i,name in enumerate(['Phase','Walk','Breath','Gaze','Nod','Gesture','Blink','Speak','RoundLips','Smile'])})
    inp.update({name:custom(name,i+16) for i,name in enumerate(['Lean','Reading','Carrying','Elbow'])})
    # Position from the last submitted gait solves the rendered limb velocity.
    # Read the same slots as Facial.ush so lowered sleeves and hands coincide.
    for i,name in enumerate(('Phase','Walk','Breath','Gaze','Nod','Gesture','Blink','Speak','RoundLips','Smile')):
        switch=node('PreviousFrameSwitch')
        link(inp[name],switch,'Current Frame')
        link(custom('Last'+name,24+i),switch,'Previous Frame')
        inp[name]=switch
    inp.update(Lip=(vc,'G') if face else const(0.))
    inp.update(Grade=custom('Grade',22),Bank=custom('Bank',23))
    offset=hlsl((root/'Tools/Stride.ush').read_text()+(root/'Tools/Walk.ush').read_text(),Rest=node('PreSkinnedPosition'),**inp)
    if locks:
        offset=add(offset,hlsl('float h=Strand.y; return h*float3(.54*sin(Sec*2.+P.z*.15),.63*sin(Sec*1.5+P.z*.12+P.y*.07)+.22*sin(Sec*3.41+P.y*1.5),.089*sin(P.z*.1+Sec));',Strand=node('TextureCoordinate',coordinate_index=5),Sec=node('Time'),P=node('PreSkinnedPosition')))
    pin(localToWorld(offset),'WORLD_POSITION_OFFSET')
def soleContact():
    begin('SoleContact',two=True,lit=False,glass=True,ism=False)
    # The translucent surface is a shadow. Draw it before depth of field
    # so it goes in and out of focus with the actual soles.
    props(mat,translucency_pass=u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    params={name:custom(name,i) for i,name in enumerate(['Phase','Walk'])}
    # The local patch follows the measured tangent plane in both directions.
    q=node('PreSkinnedPosition')
    dh=hlsl('return float3(0.,0.,Rise+Grade*P.x+Bank*P.y);',
            Rise=custom('Rise',2,.174),Grade=custom('Grade',22),Bank=custom('Bank',23),P=q)
    pin(localToWorld(dh),'WORLD_POSITION_OFFSET')
    body=(root/'Tools'/'Stride.ush').read_text()+(root/'Tools'/'Sole.ush').read_text()
    local=hlsl('return (T-float2(.5,.5))*float2(157.,-106.);',2,T=node('TextureCoordinate'))
    pin(hlsl(body,1,Local=local,**params),'OPACITY')
    pin(vec(.0019,.0022,.0034),'EMISSIVE_COLOR')
    finish()
if run('sole'):soleContact()
def dye(rgb):
    data={name:custom(name,i+12) for i,name in enumerate(['ThreadR','ThreadG','ThreadB','Weave'])}
    return hlsl('''float3 yarn=float3(ThreadR,ThreadG,ThreadB);
float light=dot(C,float3(.26,.61,.13));
float3 recolor=yarn*pow(max(1.e-5,light),.65)*1.94;
return lerp(C,clamp(recolor, .002, .91),Weave);''',C=rgb,**data)
def cast():
    L=art/'Cast'/'Library'
    items=[('Iris','eyes/materials/brown_eye.png','eye')]
    for sex in ['male','female']:
        for prefix,age in [('Young','young'),('Adult','middleage')]:
            items.append((prefix+sex,'skins/'+age+'_caucasian_'+sex+'/'+age+'_lightskinned_'+sex+'_diffuse.png','skin'))
    for folder,names in [
        ('eyebrows',['eyebrow001','eyebrow002','eyebrow004']),
        ('hair',['short01','short02','short03','short04','bob01','bob02','ponytail01']),
        ('clothes',['male_casualsuit0'+str(i) for i in [1,3,5]]+['female_casualsuit01','male_elegantsuit01','female_elegantsuit01']+['shoes0'+str(j) for j in [1,2,3,4,5]])]:
        for name in names:
            items.append((name,folder+'/'+name+'/'+name+('.png' if folder=='eyebrows' else '_diffuse.png'),folder))
    items.append(('Shawl','','clothes'))
    for key,path,group in items:
        if path:imp(L/path,'T_'+key)
        hair=group in ['hair','eyebrows']
        begin(key,two=hair or group=='clothes',mask=hair,ism=False)
        rigShader()
        if path:
            a=sample(key)
            rgb=mul(a,c)
        else:rgb=c
        if hair:
            pin((a,'A'),'OPACITY_MASK')
            props(mat,opacity_mask_clip_value=.24)
        if group=='clothes' and path:
            rgb=hlsl('float g=dot(A,float3(.27,.61,.12));return lerp(Color*clamp(2.85*pow(max(g,.00005),.46),.03,1.4),Color*A,smoothstep(0.,1.,Opacity));',Color=c,A=a,Opacity=alpha)
        if group=='clothes' and not key.startswith('shoes'):
            rgb=dye(rgb)
            n=sample('Leather_N','NORMAL',mul(node('TextureCoordinate'),4.236))
            pin(hlsl('return normalize(float3(N.xy*.316,1.));',N=n),'NORMAL')
            rgb=hlsl('float s=dot(C,float3(.263,.613,.124));return lerp(C,s,.098)*(.883+N.y*.241);',C=rgb,N=n)
        if group=='skin':
            # Both sources already contain warm skin pigment. Preserve the
            # per-character hue without applying its full absorption twice.
            rgb=hlsl('''float3 fair=float3(.95,.941,.923);
                float3 scatter=lerp(fair,Color,.547);
                return min(.877,Skin*scatter*float3(.958,1.051,1.112));''',Skin=a,Color=c)
            pin(rgb,'BASE_COLOR');pin(mul(rgb,vec(.114,.111,.106)),'EMISSIVE_COLOR')
            micro=sample('PerformerSkinMicro3_N','NORMAL',mul(node('TextureCoordinate'),5.681))
            pin(hlsl('return normalize(float3(N.xy*.303,N.z));',N=micro),'NORMAL')
            pin(const(.563),'ROUGHNESS');pin(const(.286),'SPECULAR')
        else:
            if group=='eye':pin(mul(rgb,.16),'EMISSIVE_COLOR')
            if group=='clothes':pin(mul(rgb,.03),'EMISSIVE_COLOR')
            if hair:rgb=mul(rgb,2.1)
            pin(rgb,'BASE_COLOR');pin(const(.18 if group=='eye' else .52 if hair else .69),'ROUGHNESS')
            pin(const(.85 if group=='eye' else .28),'SPECULAR')
        finish()
if run('cast'):cast()
def castLeads(name,src,body='Youngfemale'):
    imp(art/'Original'/(src+'.png'),'T_'+src,'label')
    begin('Portrait'+name,ism=False)
    rigShader(face=True)
    aux=node('TextureCoordinate',coordinate_index=5)
    aux2=node('TextureCoordinate',coordinate_index=6)
    skinUV=hlsl('return float2(C1.y,C2.x);',2,C1=aux,C2=aux2)
    portrait=sample(src)
    natural=sample(body,uv=skinUV)
    uv=node('TextureCoordinate')
    shade=hlsl("""
    float3 tone=lerp(N*float3(.99,.86,.79),Albedo*float3(.92,.955,1.025),Color.r);
    float warmth=dot(tone,float3(.53,.41,.06));
    return lerp(tone,tone*float3(1.08,1.02,.987)+warmth*.03,Color.g);
    """,N=natural,Albedo=portrait,Color=vc)
    if name.startswith('Locals'):
        shade=hlsl('return lerp(float3(.032,.02,.018),Face,Mask);',Face=shade,Mask=alpha)
    shade=hlsl("""
    float mouth=saturate(Mark.y);
    float3 color=lerp(Albedo,Albedo*float3(.76,.38,.34),mouth);
    return lerp(color,float3(.012,.0025,.0045),mouth*mouth);
    """,Albedo=shade,Mark=aux2)
    pin(shade,'BASE_COLOR')
    pin(mul(shade,vec(.295,.245,.228)),'EMISSIVE_COLOR')
    pin(hlsl('return .525-.15*Color.g-.073*Color.b;',1,Color=vc),'ROUGHNESS')
    pin(hlsl('return .29+.087*Color.g;',1,Color=vc),'SPECULAR')
    pore=sample('Leather_N','NORMAL',mul(uv,4.6))
    pin(hlsl('return normalize(float3(A.xy*.13,1.));',A=pore),'NORMAL')
    finish()
    begin('Cornea'+name,ism=False)
    rigShader()
    uv=node('TextureCoordinate')
    uv=hlsl('return Q+float2(.044*Look,.035*Vertical);',2,Q=uv,Look=custom('EyeX',10),Vertical=custom('EyeZ',11))
    ceye=hlsl("""
        float2 xy=UV-.5;
        float r=length(xy);
        float az=atan2(xy.y,xy.x);
        float rays=sin(az*121.+r*8.)*.035 + sin(az*75.+r*18.)*.018;
        float3 iris=float3(.148,.071,.022)*(1.12+.32*sin(18.*r)+.13*sin(az*27.))+rays;
        iris*=1.-smoothstep(.087,.155,.344-r);
        iris*=1.-.92*smoothstep(.401,.48,r);
        float3 sclera=lerp(float3(.445,.395,.355),float3(.207,.111,.104),smoothstep(.363,1.067,r));
        float3 base=lerp(iris+.012,sclera,smoothstep(.48,.513,r));
        return base*(1.-.78*smoothstep(-.05,.295,-xy.y))*(1.-.46*smoothstep(.186,.49,xy.y));
    """,UV=uv)
    glint=hlsl("""
        float2 xy=UV-.5;
        float catchLight=pow(saturate(1.-length((xy-float2(-.087,-.136))*float2(11.4,12.7))),2.)*6.2;
        catchLight+=smoothstep(.032,.013,length(xy-float2(.047,-.117)))*1.53;
        return C*.146+float3(1.,.936,.833)*catchLight;
    """,UV=uv,C=ceye)
    pin(ceye,'BASE_COLOR');pin(glint,'EMISSIVE_COLOR')
    pin(const(.238),'ROUGHNESS');pin(const(.235),'SPECULAR')
    finish()
def hairShaders():
    imp(art/'Original'/'Silk.png','T_SilkCards','foliage')
    for name in ['Locks','FineHair','Earring','GazeLine','Woven','Jacket','Pearl','Tailor','Inner','Shoe','Cardinal','Enamel']:
        card=name=='Locks'
        begin(name,two=True,mask=card,ism=False)
        rigShader(name in ('Locks','FineHair'))
        rgb=c
        if card:
            a=sample('SilkCards')
            rgb=mul(mul(c,a),1.56)
            edge=hlsl('float band=frac(UV.x*4.);float w=min(band,1.-band);return A*smoothstep(.018,.225,w)*smoothstep(.002,.034,UV.y)*(1.-smoothstep(.87,1.,UV.y));',1,A=(a,'A'),UV=node('TextureCoordinate'))
            pin(edge,'OPACITY_MASK');props(mat,opacity_mask_clip_value=.345)
        if name=='Jacket' or name=='Shoe':
            uv=mul(node('TextureCoordinate'),2.8)
            pin(sample('Leather_N','NORMAL',uv),'NORMAL')
            rgb=mul(c,add(.4,mul(.72,sample('Leather_D',uv=uv))))
        if name=='Woven' or name=='Tailor':
            uv=mul(node('TextureCoordinate'),1.78)
            normal=sample('Leather_N','NORMAL',uv)
            pin(hlsl('return normalize(float3(N.xy*.43,1.));',N=normal),'NORMAL')
        pin(rgb,'BASE_COLOR')
        pin(const(dict(Locks=.458,FineHair=.36,Earring=.20,GazeLine=.51,Woven=.61,Jacket=.43,Pearl=.18,Tailor=.659,Shoe=.42).get(name,.56)),'ROUGHNESS')
        pin(const(.245 if card else .32),'SPECULAR')
        if name=='Earring':pin(const(.83),'METALLIC')
        if name in ('Pearl','Earring'):pin(mul(rgb,.105),'EMISSIVE_COLOR')
        if name=='Cardinal':pin(mul(rgb,.68),'EMISSIVE_COLOR')
        if name=='Enamel':pin(mul(rgb,.102),'EMISSIVE_COLOR')
        if card:pin(mul(rgb,.178),'EMISSIVE_COLOR')
        finish()
if run('faces'):
    castLeads('Laleh','LalehPortrait')
if run('faces') or run('trims'):hairShaders()
if run('brother'):
    castLeads('Roham','RohamPortrait','Youngmale')
if run('people'):
    for name,prop,k in [('Parcel','BagVisible',18),('Handset','PhoneVisible',17)]:
        begin(name,two=True,mask=True,ism=False)
        rigShader()
        pin(custom(prop,k),'OPACITY_MASK')
        rgb=mul(c,add(.797,mul(.53,sample('Dust_D')))) if k==18 else c
        pin(rgb,'BASE_COLOR')
        pin(const(.57 if k==18 else .162),'ROUGHNESS')
        if k==17:
            pin(mul(c,.43),'EMISSIVE_COLOR')
            pin(const(.56),'METALLIC')
        finish()
    castLeads('LocalsF','NeighborsF','Youngfemale')
    castLeads('LocalsM','NeighborsM','Youngmale')

if run('maps'):
    for pattern in ('Chart*.png','Postcard*.png'):
        for f in sorted((art/'Type').glob(pattern)):
            imp(f,'T_'+f.stem,'ui')
if run('ui'):
    for f in sorted((art/'Type').glob('Atlas*.png')):
        imp(f,'T_'+f.stem,'ui')

def robo():
    imp(art/'Type'/'Inspection.png','T_Inspection','label')
    begin('Repair',ism=False)
    uv=mul(node('TextureCoordinate'),2.7)
    dust=sample('Dust_D',uv=uv)
    patina=hlsl("""
        float coat=smoothstep(.061,.34,A.r);
        float3 paint=Tint*lerp(.64,1.1,coat);
        return lerp(float3(.153,.121,.085),paint,1.-smoothstep(.04,.142,.14-A.g));
    """,Tint=c,A=dust)
    pin(patina,'BASE_COLOR')
    pin(hlsl('return normalize(float3(N.xy*.251,1.));',N=sample('Tar_N','NORMAL',uv)),'NORMAL')
    pin(const(.254),'ROUGHNESS');pin(const(.19),'METALLIC')
    finish()
    begin('Inspection',ism=False)
    rgb=sample('Inspection')
    pin(rgb,'BASE_COLOR');pin(mul(rgb,.224),'EMISSIVE_COLOR');pin(const(.334),'ROUGHNESS')
    finish()
    begin('Echo',lit=False,ism=False)
    glow=hlsl("""
    float2 p=TC-.5;
    float x=round(p.x*23.)/23.;
    float slide=Step*15.;
    float band=(.14+.49*Speech)*(.56+.29*cos(17.23*x+slide)+.19*cos(x*65.-slide*.68)+.18*cos(x*96.+slide*.61));
    float envelope=(.3+.7*pow(saturate(1.-2.*abs(x)),.81));
    float hit=smoothstep(-.006,.007,band*envelope-abs(p.y))*smoothstep(.00,.13,.368-abs((p.x-x)*23.));
    float3 t=lerp(float3(.073,1.48,1.39),float3(2.11,1.05,.045),Speech*.95);
    return hit*t+float3(.002,.019,.027);
    """,TC=node('TextureCoordinate'),Step=custom('Seconds',0),Speech=custom('Speaking',1))
    pin(glow,'EMISSIVE_COLOR');finish()
if run('robot'):robo()
if run('solar'):exec((root/'Tools'/'Skywork.py').read_text(encoding='utf8'),globals())
def isfahan():
    # Hand-painted ceramic, varied roughness and fine glaze relief.
    imp(art/'Original'/'Kashi.png','T_Kashi','label')
    imp(art/'Original'/'Petunias.png','T_Petunias','foliage')
    begin('Blossoms',two=True,mask=True,foliage=True)
    a=sample('Petunias')
    life=mul(mul(c,a),1.118)
    pin(life,'BASE_COLOR')
    pin(mul(life,.773),'SUBSURFACE_COLOR')
    pin(mul(life,.092),'EMISSIVE_COLOR')
    pin((a,'A'),'OPACITY_MASK')
    pin(const(.4),'OPACITY')
    pin(const(.532),'ROUGHNESS')
    pin(const(.24),'SPECULAR')
    pin(hlsl('float t=sin(2.55*T+P.y*.029+P.z*.06)+.42*sin(P.x*.017-4.62*T);return float3(.95,.33,.11)*t*H;',P=node('WorldPosition'),T=node('Time'),H=alpha),'WORLD_POSITION_OFFSET')
    finish()
    begin('Glaze',two=True)
    tc=node('TextureCoordinate')
    a=sample('Kashi')
    tex=sample('Plaster_N','NORMAL',uv=mul(tc,.60))
    al=mul(c,a)
    pin(mul(al,1.055),'BASE_COLOR')
    pin(hlsl('return .205 + .21*(1.-max(T.r,max(T.g,T.b))) + .06*N.r;',1,T=a,N=tex),'ROUGHNESS')
    pin(hlsl('return normalize(float3(n.xy*.146,1));',n=tex),'NORMAL')
    pin(mul(.084,al),'EMISSIVE_COLOR')
    pin(const(.64),'SPECULAR')
    finish()
    # Hydraulic surface. Pattern under ripples, crossing travelling waves and breaking jets.
    begin('Hoz',two=True)
    tc=node('TextureCoordinate')
    t=node('Time')
    d1=sample('Dust_N','NORMAL',uv=hlsl('return U*.81+float2(.043,-.095)*T;',2,U=tc,T=t))
    d2=sample('Tar_N','NORMAL',uv=hlsl('return U.yx*1.04+float2(.14,.114)*T;',2,U=tc,T=t))
    ripple=hlsl('''float2 p=U;float r=length(p);
float2 waves=.084*normalize(p+.0001)*sin(r*26.-8.24*T +.5*sin(p.x*6.0+T));
return (N1.xy+N2.yx)*.47+waves;''',2,U=tc,T=t,N1=d1,N2=d2)
    pin(hlsl('return normalize(float3(R,1.));',R=ripple),'NORMAL')
    subTile=sample('Kashi',uv=hlsl('return U*.913+R*.13;',2,U=tc,R=ripple))
    h=hlsl('''float light=pow(saturate(.43+R.x*.78+R.y*.8),3.5);
float flare=pow(saturate(dot(R,R)*2.21),2.);
return float3(.011,.104,.129)+float3(.053,.173,.189)*Tile+float3(.097,.44,.49)*(light+.35*flare);''',Tile=subTile,R=ripple)
    pin(mul(h,c),'BASE_COLOR')
    pin(mul(mul(h,c),.35),'EMISSIVE_COLOR')
    pin(const(.075),'ROUGHNESS');pin(const(.84),'SPECULAR');pin(const(.21),'METALLIC')
    finish()
    begin('Spray',two=True,glass=True,lit=False)
    tc=node('TextureCoordinate')
    t=node('Time')
    tn=sample('Tar_N','NORMAL',uv=hlsl('return float2(U.x*1.7,U.y*2.93-3.3*T);',2,U=tc,T=t))
    col=hlsl('''float f=abs(dot(E,N));float edge=1.-f;
float k=pow(saturate(.58+R.y*.95+.28*sin(U.y*68.-79.*T)+.15*sin(16.3*T+9.4*U.y)),4.);
return C*float3(.39,.57,.64)+float3(.43,.56,.62)*edge*edge+float3(3.65,3.5,3.15)*k;''',C=c,E=node('CameraVectorWS'),N=node('PixelNormalWS'),U=tc,T=t,R=tn)
    pin(col,'EMISSIVE_COLOR')
    pin(hlsl('return saturate(A*(.19+.48*R.x+.14*sin(U.y*38.-44.*T)));',1,A=alpha,U=tc,T=t,R=tn),'OPACITY')
    finish()
    # Analytic GPU particles with a ground-impact phase and staggered time offset.
    begin('Pearls',two=True,lit=False)
    t=node('Time')
    tc=node('TextureCoordinate')
    shift=hlsl('''float life=V.x;
float p=frac(T/life+V.y);
float2 offset=(Velocity.rg-.5)*410.;
return float3(p*offset,490.3325*p*(1.-p)*life*life);''',V=tc,T=t,Velocity=vc)
    pin(shift,'WORLD_POSITION_OFFSET')
    pin(hlsl('return float3(.76,1.13,1.25)*(.67+pow(saturate(sin(V.y*307.+T*16.)),8.)*1.97)*F;',V=tc,T=t,F=alpha),'EMISSIVE_COLOR')
    finish()
    begin('Lustre',two=True)
    up=node('TextureCoordinate')
    f=sample('Dust_D',uv=mul(up,.67))
    h=sample('Stone_N','NORMAL',uv=mul(up,.93))
    light=hlsl('return C*(.78+L*.61);',L=f,C=c)
    pin(light,'BASE_COLOR')
    pin(hlsl('return normalize(float3(H.xy*.102,1.0));',H=h),'NORMAL')
    pin(hlsl('return .30+T.r*.21;',1,T=f),'ROUGHNESS')
    pin(const(.49),'METALLIC')
    pin(mul(light,.131),'EMISSIVE_COLOR')
    finish()
if run('square'):isfahan()
def tehran_glass():
    # The projection belongs to a single recessed room. Reflections move independently of the back wall.
    imp(art/'Original'/'Panjere.png','T_Panjere','label')
    begin('InteriorGlass',two=True)
    v=node('CameraVectorWS')
    n=node('PixelNormalWS')
    uv=node('TextureCoordinate')
    fres=node('Fresnel',exponent=3.5,base_reflect_fraction=.017)
    shifted=hlsl('''float2 size=float2(.25,.25);
float2 sector=floor(P*4.)*size;
float2 view=float2(dot(cross(float3(0,0,1),N),V),V.z);
float2 inside=clamp(P-sector-float2(.016,-.012)*view, .004, .246);
return sector+inside;''',2,P=uv,V=v,N=n)
    a=sample('Panjere',uv=shifted)
    detail=sample('Dust_D',uv=mul(uv,2.35))
    albedo=mul(a,c)
    pin(mul(.46,albedo),'BASE_COLOR')
    pin(hlsl('''float power=lerp(.66,2.8,Brightness);
float3 behind=Interior*power;
// Each parallax room uses one sector of the 4x4 atlas. Keep light states
// constant on an entire room, including its left and right panes.
float seed=frac(dot(floor(P*4.),float2(.3527,.5716))+floor(Brightness*13.)*.733);
float3 warm=lerp(float3(.753,.943,1.087),float3(1.34,.818,.564),smoothstep(.26,.79,seed));
behind*=lerp(float3(1.,1.,1.),warm*lerp(.31,1.86,step(.265,seed)),Night);
float3 sheen=float3(.057,.109,.137)*(.17+.52*Dust);
return lerp(behind,sheen,saturate(.53*F));''',Interior=albedo,Dust=detail,F=fres,Brightness=alpha,P=uv,Night=city_value('BlueHour')),'EMISSIVE_COLOR')
    pin(hlsl('return .106+.179*D.r;',1,D=detail),'ROUGHNESS')
    pin(const(.305),'METALLIC')
    pin(const(.854),'SPECULAR')
    finish()
    begin('ShowWindow',two=True,lit=False,glass=True)
    # Delicate reflection and changing contrast on each pane preserve sightlines into real shop recesses.
    v=node('CameraVectorWS');n=node('PixelNormalWS')
    w=node('WorldPosition');tc=node('TextureCoordinate')
    fres=node('Fresnel',exponent=3.7,base_reflect_fraction=.05)
    ray=hlsl('return reflect(-V,N);',V=v,N=n)
    projected=hlsl('''float2 t=float2(dot(R,normalize(cross(N,float3(0,0,1)))),R.z);
float z=max(.315,abs(dot(R,N)));
float2 b=P.xy*.00035;
return float2(.017,.514)+.464*frac(float2(.81*t.x/z+dot(b,N.yx*float2(-1,1)),.5-.42*t.y/z-P.z*.00059));''',2,R=ray,N=n,P=w)
    world=sample('Apartments',uv=projected)
    dirt=sample('Dust_D',uv=mul(tc,.91))
    sheen=hlsl('''float horizon=smoothstep(.25,.57,R.z);
float3 block=A*float3(.58,.78,.88);
float3 forest=lerp(block,block*float3(.23,.49,.13),smoothstep(.16,.31,Q.x));
float3 day=lerp(forest,float3(.396,.56,.758),horizon)+.054*Q;
return day*lerp(float3(1.,1.,1.),float3(.172,.275,.51),Night);''',A=world,Q=dirt,R=ray,Night=city_value('BlueHour'))
    pin(sheen,'EMISSIVE_COLOR')
    pin(hlsl('return saturate(Alpha+.44*F+.077*Q.r);',1,F=fres,Alpha=alpha,Q=dirt),'OPACITY')
    finish()
    begin('PaleStone')
    tc=node('TextureCoordinate')
    dust=sample('Dust_D',uv=mul(tc,.22))
    grains=sample('Stone_D')
    pin(hlsl('return C*(.56+.54*G)*(.72+.72*D);',C=c,D=dust,G=grains),'BASE_COLOR')
    pin(hlsl('return normalize(float3(N.xy*.32,1));',N=sample('Stone_N','NORMAL')),'NORMAL')
    pin(hlsl('return A*(.432+.29*D.r);',1,A=alpha,D=dust),'ROUGHNESS')
    finish()
if run('panes'):tehran_glass()
def retail():
    imp(art/'Original'/'Meyveh.png','T_Meyveh','label')
    imp(art/'Original'/'Rasteh.png','T_Rasteh','label')
    begin('Harvest',two=True)
    tc=node('TextureCoordinate')
    a=sample('Meyveh')
    pin(mul(c,a),'BASE_COLOR')
    pin(mul(.116,mul(c,a)),'EMISSIVE_COLOR')
    pin(hlsl('return clamp(.603-.211*max(F.r,max(F.b,F.g))+.1*D.g,.21,.72);',1,F=a,D=sample('Dust_D',uv=mul(tc,2.98))),'ROUGHNESS')
    pin(hlsl('return normalize(float3(N.xy*.44,1));',N=sample('Leather_N','NORMAL',uv=mul(tc,2.78))),'NORMAL')
    pin(const(.49),'SPECULAR')
    finish()
    begin('Stall',two=True)
    a=sample('Rasteh')
    rgb=mul(a,c)
    pin(mul(.43,rgb),'BASE_COLOR')
    pin(mul(rgb,hlsl('return lerp(.34,2.53,V);',1,V=alpha)),'EMISSIVE_COLOR')
    pin(const(.548),'ROUGHNESS')
    finish()
    for key in ['Canvas','EnamelPaint','Timber']:
        begin(key,two=key=='Canvas')
        tc=node('TextureCoordinate')
        co=mul(tc,.497)
        base=sample('Wood_D',uv=tc) if key=='Timber' else sample('Plaster_D',uv=tc)
        dust=sample('Dust_D',uv=co)
        rgb=hlsl('''float g=dot(Base,float3(.24,.67,.09));float q=dot(D,float3(.26,.68,.06));
return C*lerp(float3(.67,.66,.69)+.99*g,.17+Base*2.23,B)*(.727+q*.726);''',C=c,D=dust,Base=base,B=const(1 if key=='Timber' else .0))
        if key=='Canvas':
            n=sample('Leather_N','NORMAL',mul(tc,1.14))
            pin(hlsl('return normalize(float3(A.xy*.315,1));',A=n),'NORMAL')
            pin(mul(rgb,.155),'EMISSIVE_COLOR');pin(const(.644),'ROUGHNESS')
        elif key=='EnamelPaint':
            pin(hlsl('return normalize(float3(A.xy*.18,1));',A=sample('Dust_N','NORMAL',uv=co)),'NORMAL')
            pin(hlsl('return .253+.135*T.r;',1,T=dust),'ROUGHNESS')
            pin(const(.224),'METALLIC')
        else:
            pin(sample('Wood_N','NORMAL'),'NORMAL')
            pin(const(.598),'ROUGHNESS')
        pin(rgb,'BASE_COLOR')
        finish()
if run('market'):retail()
def valiasr():
    imp(art/'Original'/'Valiasr.png','T_Valiasr','label')
    begin('PastryShop',two=True)
    a=sample('Valiasr')
    co=mul(c,a)
    pin(mul(.397,co),'BASE_COLOR')
    pin(mul(co,hlsl('return lerp(.24,2.77,V);',1,V=alpha)),'EMISSIVE_COLOR')
    pin(const(.644),'ROUGHNESS')
    finish()
if run('valiasr'):valiasr()
if run('confection'):
    for tag,source in (('Pastry','Shirini'),('Lithograph','Golestan')):
        imp(art/'Original'/(source+'.png'),'T_'+source,'label')
        begin(tag,two=True)
        base=sample(source)
        if tag=='Pastry':
            albedo=hlsl('return C*Color*float3(1.03,.978,.941);',C=base,Color=c)
            pin(albedo,'BASE_COLOR')
            pin(mul(albedo,vec(.196,.177,.165)),'EMISSIVE_COLOR')
            pin(hlsl('return clamp(.755-.451*abs(F.r-F.b)-.147*F.g,.348,.718);',1,F=base),'ROUGHNESS')
            pin(const(.31),'SPECULAR')
        else:
            albedo=mul(base,c)
            pin(albedo,'BASE_COLOR')
            pin(mul(albedo,vec(.163,.154,.139)),'EMISSIVE_COLOR')
            pin(hlsl('return .59-.317*smoothstep(.11,.68,F.r-F.b);',1,F=base),'ROUGHNESS')
            pin(hlsl('return .12+.337*smoothstep(.17,.52,F.r-F.g*.73-F.b);',1,F=base),'METALLIC')
        finish()
def arg():
    begin('Spandrel')
    tc=node('TextureCoordinate')
    dust=sample('Plaster_D',uv=mul(tc,.26))
    # Recessed perforated alloy across a silver low-E curtain wall. Fade the fine grid before aliasing.
    rgb=hlsl('''float2 pitch=T*float2(39.,27.);
float2 st=frac(pitch)-.5;
float fw=max(length(ddx(pitch)),length(ddy(pitch)));
float dark=smoothstep(.235,.289,length(st));
float drill=lerp(dark,.827,smoothstep(.15,.82,fw));
float2 uv=abs(frac(T)-.5);
float rim=smoothstep(.479,.5,max(uv.x,uv.y));
float3 sky=lerp(float3(.071,.116,.142),float3(.261,.451,.578),smoothstep(-.23,.35,R.z));
float3 wall=lerp(W*.982*drill,sky,.67*Cut);
return lerp(wall*float3(.83,.87,.86)*(D*.27+.91),W*.176,rim);''',T=tc,R=node('ReflectionVectorWS'),D=dust,W=c,Cut=alpha)
    pin(rgb,'BASE_COLOR')
    pin(hlsl('return lerp(.39,.203,A);',1,A=alpha),'ROUGHNESS')
    pin(hlsl('return lerp(.509,.331,A);',1,A=alpha),'METALLIC')
    pin(const(.814),'SPECULAR')
    pin(mul(.105,rgb),'EMISSIVE_COLOR')
    finish()
if run('arg'):arg()
def tile():
    imp(art/'Original'/'Minakari.png','T_Minakari','label')
    begin('Mosaic',two=False)
    tc=node('TextureCoordinate')
    dust=sample('Plaster_D',uv=mul(tc,4.255))
    tile=sample('Minakari')
    shade=hlsl('''float3 q=C*A*(.877+.358*D)*float3(.96,1.06,1.13);
return q+float3(.002,.016,.018);''',C=c,A=tile,D=dust)
    pin(shade,'BASE_COLOR')
    pin(hlsl('return lerp(.116,.259,saturate(1.52*D.r+.45*(1.-A.g)));',1,D=dust,A=tile),'ROUGHNESS')
    pin(hlsl('float2 dir=sin(6.283185*T*float2(29.,58.));float lim=saturate(1.-fwidth(T.x)*27.-fwidth(T.y)*47.);return normalize(float3(N.xy*.087+dir*lim*.071,1.));',N=sample('Plaster_N','NORMAL',uv=mul(tc,2.84)),T=tc),'NORMAL')
    pin(hlsl('return M*(.126+.12*(1.-M.r));',M=shade),'EMISSIVE_COLOR')
    pin(const(.69),'SPECULAR')
    finish()
if run('tile'):tile()
def ceramics():
    imp(art/'Original'/'Kashi.png','T_Kashi','label')
    begin('Frieze',two=True)
    t=node('TextureCoordinate')
    col=sample('Kashi')
    base=sample('Stone_D',uv=mul(t,.663))
    q=hlsl('return C*A*(.882+.39*D);',A=col,C=c,D=base)
    pin(q,'BASE_COLOR')
    pin(hlsl('return C*.182;',C=q),'EMISSIVE_COLOR')
    pin(hlsl('return .168+.146*D.r+.095*(1.-A.b);',1,D=base,A=col),'ROUGHNESS')
    pin(hlsl('return normalize(float3(N.xy*.142+sin(T.xy*50.265)*.018,1.));',T=t,N=sample('Plaster_N','NORMAL',uv=mul(t,3.66))),'NORMAL')
    pin(const(.593),'SPECULAR')
    finish()
    begin('Granite')
    t=node('TextureCoordinate')
    base=sample('Stone_D',uv=t)
    dust=sample('Dust_D',uv=mul(t,.411))
    q=hlsl('''float2 g=abs(frac(T.xy*4.)-.5);float f=max(g.x,g.y);
float br=1.-.51*smoothstep(.491,.499,f);float d=.51+D.r;
return C*br*d*(.216+A*.927)*(.963+.051*sin(dot(floor(T.xy*4.),float2(7.21,1.87))));''',T=t,A=base,C=c,D=dust)
    pin(q,'BASE_COLOR')
    pin(hlsl('return .172+.42*D.b+.09*A.b;',1,D=dust,A=base),'ROUGHNESS')
    pin(hlsl('float2 g=frac(T.xy*4.)-.5;return normalize(float3(N.xy*.083+.293*sign(g)*smoothstep(.48,.498,abs(g)),1.));',T=t,N=sample('Stone_N','NORMAL',uv=t)),'NORMAL')
    pin(const(.467),'SPECULAR')
    finish()
if run('ceramics'):ceramics()

def coatFiber(who):
    key='Chestnut'+who
    begin(key,ism=False)
    props(mat,shading_model=u.MaterialShadingModel.MSM_HAIR)
    ml.set_material_usage(mat,next(getattr(u.MaterialUsage,a) for a in dir(u.MaterialUsage) if a.startswith('MATUSAGE_HAIR')))
    h=node('HairAttributes')
    # Measured in linear RGB. Warm sienna in the tips, dark melanin at the part.
    base=vec(.0294,.0107,.00576) if who=='Laleh' else vec(.014,.008,.006)
    if who.startswith('Local'):
        swatches=[(.061,.047,.033),(.023,.012,.008),(.009,.007,.006),(.026,.012,.007),(.011,.008,.005),
                  (.074,.032,.015),(.146,.131,.108),(.043,.026,.013),(.024,.014,.009),(.038,.021,.013),(.016,.012,.009),(.029,.014,.008)]
        base=vec(*swatches[int(who[-2:])])
    tint=hlsl("""
        float v=frac(Rnd*78.12926);
        float k=smoothstep(.37,.91,L);
        float highlights=pow(saturate(v),8.);
        float3 root=Tint*float3(.65,.78,.83);
        float3 bronze=Tint*float3(2.15,1.606,1.471);
        return lerp(root,bronze,.54*k+.366*highlights+.19*Rnd)*(.81+.52*v);
    """,Tint=base,Rnd=(h,'Seed'),L=(h,'U'))
    if who=='Laleh':
        tint=hlsl("""float q=frac(Seed*7.7123);
            float phase=33.5*Root.x+4.126*sin(9.4*Root.y+.93)+2.17*sin(12.56*Root.x+5.32*Root.y);
            float streak=pow(saturate(.46+.45*sin(phase)+.09*cos(13.7*Root.y-5.3*Root.x)),2.);
            float3 warm=float3(1.399,1.195,.991);
            float k=streak*smoothstep(.084,.61,U);
            return T*lerp(float3(.692,.717,.706),warm,.243*q+.618*k);""",T=tint,Seed=(h,'Seed'),U=(h,'U'),Root=(h,'Root UV'))
    pin(tint,'BASE_COLOR')
    pin(hlsl("return .359+.113*R;" if who=='Laleh' else "return .427+.112*R;",1,R=(h,'Seed')),'ROUGHNESS')
    pin(const(.284 if who=='Laleh' else .139 if who=='Roham' else .237),'SPECULAR')
    pin(hlsl("return .047+ .043*L;",1,L=(h,'U')),'METALLIC')
    pin(mul(tint,.076 if who=='Laleh' else .148),'EMISSIVE_COLOR')
    finish()
    return key
for who in ('Laleh','Roham'):
    if run('groom') or run('groom'+who) or run('weave'):
        material=coatFiber(who)
        if 'weave' not in jobs:
            filename=root/'_work'/'Characters'/(who+'.locks')
            if not u.StreetBaker.make_coiffure(str(filename),who,material):raise RuntimeError('Groom import failed '+who)

speechFile=root/'_work'/'Articulation'/'Cadence.tga'
if run('speech') and speechFile.is_file():imp(speechFile,'T_Cadence','table')
def expression(recording=False):
    limbs=['Jaw','Lids','Lips','Cheek','Arch','Marker','Neck']
    inp={name:node('TextureCoordinate',coordinate_index=i+1) for i,name in enumerate(limbs)}
    inp.update({name:custom(name,i) for i,name in enumerate(['Phase','Walk','Breath','Gaze','Nod','Gesture','Blink','Speak','RoundLips','Smile','EyeX','EyeZ'])})
    inp.update(Lean=custom('Lean',16),Reading=custom('Reading',17))
    motion=inp.copy()
    for i,name in enumerate(['Phase','Walk','Breath','Gaze','Nod','Gesture','Blink','Speak','RoundLips','Smile','EyeX','EyeZ']):
        switch=node('PreviousFrameSwitch')
        link(inp[name],switch,'Current Frame')
        link(custom('Last'+name,24+i),switch,'Previous Frame')
        motion[name]=switch
    code=(root/'Tools'/'Facial.ush').read_text()
    if recording and ed.does_asset_exist(texDir+'/T_Cadence'):
        data=vparam('DialogueFrame',(0.,0.,0.,0.))
        when=node('PreviousFrameSwitch')
        link((data,'R'),when,'Current Frame')
        link((data,'G'),when,'Previous Frame')
        motion.update(Cadence=sample('Cadence','LINEAR_COLOR',obj=True),RecordAt=when)
        code=code.replace('/*BAKED_SOUND*/',(root/'Tools'/'Dialogue.ush').read_text())
    offset=hlsl(code,Rest=node('PreSkinnedPosition'),**motion)
    pin(localToWorld(offset),'WORLD_POSITION_OFFSET')
    return inp
def cosmetics(who):
    dir=root/'_work'/'Characters'
    for tag,config in [('Basecolor','label'),('Normal','normal')]:
        folder=dir/'Performances'/who
        if (who in ('Laleh','Roham') or (folder/'seal.pose').is_file()) and (folder/(who+'_'+tag+'.png')).is_file():
            imp(folder/(who+'_'+tag+'.png'),'T_Derm'+who+tag,'complexion' if tag=='Basecolor' else 'dermis')
        else:imp(dir/(who+'_'+tag+'.png'),'T_Derm'+who+tag,config)
    begin('Portraiture'+who,ism=False)
    props(mat,shading_model=u.MaterialShadingModel.MSM_SUBSURFACE_PROFILE)
    expression(True)
    uv=node('TextureCoordinate')
    skin=sample('Derm'+who+'Basecolor')
    normal=sample('Derm'+who+'Normal','NORMAL')
    if who=='Roham':
        # The scan UVs compress under the mandible in the fitted, turned collar.
        # Use the colour from the next few mip levels on that patch of neck.
        coarse=node('TextureSample',texture=use(texDir+'/T_Derm'+who+'Basecolor'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR,
                    mip_value_mode=u.TextureMipValueMode.TMVM_MIP_LEVEL,const_mip_value=5)
        skin=hlsl('return lerp(A,B,smoothstep(.759,.854,UV.y)*.69);',A=skin,B=coarse,UV=uv)
        normal=hlsl('return normalize(float3(N.xy*(1.-.622*smoothstep(.75,.88,UV.y)),N.z));',N=normal,UV=uv)
    pores=sample('PerformerSkinMicro3_N','NORMAL',mul(uv,6.813))
    lightmask=vec(0,0,0)
    primary=who in ('Laleh','Roham')
    if primary or (dir/(who+'Follicles.png')).is_file():
        imp(dir/(who+'Follicles.png'),'T_Follicles'+who,'masks')
        coords=hlsl('return clamp((UV-float2(.25,.23))*float2(2.,5.),.004,.996);',2,UV=uv)
        lightmask=sample('Follicles'+who,'MASKS',coords)
        if not primary:lightmask=mul(lightmask,vec(.67,.63,.41) if who in ('Kamran','Ahmad') else vec(.749,.724,.68))
    cavity=vec(.21,.195,.326)
    if primary and (folder/(who+'_Cavity.png')).is_file():
        imp(folder/(who+'_Cavity.png'),'T_Recess'+who,'masks')
        cavity=sample('Recess'+who,'MASKS',uv)
    albedo=hlsl((root/'Tools'/('LalehSkin.ush' if who=='Laleh' else 'Beauty.ush')).read_text(),Relief=cavity,Skin=skin,Color=vc,UV=uv,AO=alpha,Fibers=lightmask,Cosmetics=const({'Laleh':1.,'Darya':.578,'Yas':.746,'Zahra':.271,'Simin':.231,'Farnaz':.471,'Niki':.781,'Roham':-1.}.get(who,.03)))
    pin(albedo,'BASE_COLOR')
    pin(mul(albedo,vec(.114,.102,.094)),'EMISSIVE_COLOR')
    pin(hlsl('return clamp(.421-.157*Color.r+.011*Color.b+.033*N.y+.025*(1.-A)+.199*F.r+.083*F.g+.101*(CQ.b-.31)+.077*(CQ.r-CQ.g),.249,.671);',1,Color=vc,N=normal,A=alpha,F=lightmask,CQ=cavity),'ROUGHNESS')
    pin(hlsl('return .401+.137*Color.r-.153*F.r;',1,Color=vc,F=lightmask),'SPECULAR')
    pin(hlsl('return normalize(float3(N.xy*.926+P.xy*.331, max(.6,N.z)));',N=normal,P=pores),'NORMAL')
    pin(hlsl('return saturate(.24+.74*A);',1,A=alpha),'AMBIENT_OCCLUSION')
    pin(const(.797),'OPACITY')
    finish()
if run('roses'):
    begin('Petal',two=True)
    pin(c,'BASE_COLOR')
    pin(mul(c,.135),'EMISSIVE_COLOR')
    pin(const(.56),'ROUGHNESS')
    pin(const(.334),'SPECULAR')
    finish()
if run('tea'):
    begin('Vapour',two=True,glass=True,lit=False)
    props(mat,blend_mode=u.BlendMode.BLEND_ADDITIVE)
    a=hlsl("""
        float h=1.-UV.y;
        float a=frac(UV.x)-.5;
        float turn=T*2.83-floor(UV.x)*.95;
        float ring=h*12.-turn;
        float drift=.117*sin(.65*ring)+.074*sin(1.49*ring+2.3);
        float x=a-h*drift;
        float curl=.069*sin(ring*.82+.327*turn)+.048*sin(h*26.-turn*2.3);
        float k=exp2(-abs(x+curl)*17.)+.47*exp2(-abs(x-curl*1.46)*19.);
        float fade=smoothstep(.0,.113,h)*pow(saturate(1.-h),1.56);
        return saturate(k*fade*(.14+.031*sin(ring+.17*turn)));
    """,1,UV=node('TextureCoordinate'),T=node('Time'))
    pin(vec(.86,.799,.722),'EMISSIVE_COLOR');pin(a,'OPACITY')
    finish()
def lenses():
    begin('IrisGlass',ism=False)
    p=expression()
    sclera=sample('PerformerEyeSclera_D')
    # Resolve the camera ray in the animated eye frame. The tear film and
    # corneal highlight move over the iris instead of being attached to it.
    sight=hlsl("""
        float2 x=float2(dot(V,FX),dot(V,FY));
        float2 z=float2(dot(V,FZ),0.);
        float cs=cos(Bearing),sn=sin(Bearing);
        float2 h=float2(dot(x,float2(cs,sn)),dot(x,float2(-sn,cs)));
        float2 v=float2(h.x,z.x);
        return normalize(float3(dot(v,float2(cos(Tilt),sin(Tilt))),h.y,dot(v,float2(-sin(Tilt),cos(Tilt)))));
    """,V=node('CameraVectorWS'),FX=localToWorld(vec(1,0,0)),FY=localToWorld(vec(0,1,0)),
        FZ=localToWorld(vec(0,0,1)),Bearing=p['Gaze'],Tilt=p['Nod'])
    hour=city_value('BlueHour')
    melanin=custom('IrisTone',21,.417)
    coords=hlsl("""
        // Each marker is a cornea-relative distance in cm. Both eyes share
        // a distant fixation direction. For direct glances use the individual
        // eye rays to converge, preserving a deliberate look off camera.
        float2 angles=float2(Glance/4.34,-Pitch/5.93);
        float theta=max(.0001,length(angles));
        float2 normal=angles*sin(theta)/theta;
        float2 view=Ray.yz*float2(1.,-1.);
        float2 residual=view-normal;
        float link=(1.-smoothstep(.061,.143,length(residual)))*smoothstep(.58,.9,Ray.x);
        normal+=.786*link*residual;
        float2 centre=normal*1.347+float2(0.,.027);
        float2 v=Position-centre;
        // A shallow refractive depth and foreshortening off the optical axis.
        float2 angle=view-normal;
        v-=angle*(.066*(1.-smoothstep(.272,.7,length(v))));
        v+=angle*(dot(v,angle)*.226);
        // Constriction in sunlight and a wider pupil at blue hour.
        float pressure=lerp(-.103,-.249,Night);
        v*=1.+pressure*(1.-smoothstep(.172,.414,length(v)));
        return v/1.344+.5;
    """,2,Position=p['Marker'],Glance=p['EyeX'],Pitch=p['EyeZ'],Ray=sight,Night=hour)
    iris=sample('PerformerIris001_01_D',uv=coords)
    tone=hlsl("""
        float r=length(UV-.5);
        float2 xy=LocalPos;
        float3 white=lerp(float3(.535,.516,.482),S,.291)*float3(.861,.853,.848);
        white*=lerp(1.,float3(.761,.52,.482),smoothstep(.56,1.183,abs(xy.x)));
        float3 pigment=lerp(float3(.823,.612,.467),float3(1.316,.996,.711),smoothstep(.04,.6,Tint));
        pigment=lerp(pigment,float3(1.254,1.367,1.159),smoothstep(.52,.831,Tint)*smoothstep(.207,.396,r));
        float3 iris=I*pigment*lerp(1.,.203,smoothstep(.383,.451,r));
        iris*=lerp(.324,1.064,smoothstep(.142,.187,r));
        iris*=1.-.62*smoothstep(-.025,.461,-xy.y);
        float3 c=lerp(iris,white,smoothstep(.436,.494,r));
        c*=.92+.098*smoothstep(.091,.347,xy.y);
        float shadow=smoothstep(-.083,.344,-xy.y)+.53*smoothstep(.116,.532,xy.y);
        return max(.00023,c)*(1.-.504*saturate(shadow))*clamp(A*1.291,.353,1.);
    """,I=iris,S=sclera,UV=coords,LocalPos=p['Marker'],A=alpha,Tint=melanin)
    pin(tone,'BASE_COLOR')
    light=hlsl("""
        float2 d=Position-float2(Eye*.073,-Pitch*.052);
        float2 v=Ray.yz*float2(1.,-1.);
        float2 pole=d-.395*v;
        // Lateral source, bounced sky and the warm ground in the lower arc.
        float2 h=pole+float2(.192,.154);
        float aperture=max(abs(h.x-.27*h.y)*.81,abs(h.y)*1.31);
        float lobe=exp2(-dot(h,h)*61.);
        float spec=1.-smoothstep(.031,.077,aperture);
        spec*=.48+.52*smoothstep(.003,.011,abs(h.x-.29*h.y+.016));
        float2 gl=pole-float2(.207,-.081);
        float dim=1.-smoothstep(.013,.044,length(gl));
        float arc=exp2(-dot(pole*float2(1.8,3.9)+float2(.0,1.09),pole*float2(1.8,3.9)+float2(.0,1.09)));
        float ribbon=exp2(-pow(abs((length((pole+float2(.17,-.068))*float2(.61,1.57))-.41)*24.),1.94))*smoothstep(.051,.24,pole.y);
        float fade=saturate(1.-.35*abs(v.x)-.24*abs(v.y));
        float3 sky=lerp(float3(.891,.951,1.),float3(.457,.546,.723),Night);
        float lower=exp2(-pow(abs((d.y-.273+.146*d.x*d.x-.062*d.x)*33.),2.))*exp2(-6.*d.x*d.x);
        return C*.093+fade*(sky*(2.36*spec+.083*lobe+.025*arc+.058*lower)+float3(1.,.781,.486)*(.618*dim+.079*ribbon));
    """,C=tone,Position=p['Marker'],Eye=p['EyeX'],Pitch=p['EyeZ'],Ray=sight,Night=hour)
    pin(light,'EMISSIVE_COLOR')
    pin(const(.219),'ROUGHNESS')
    pin(const(.273),'SPECULAR')
    finish()
    begin('Waterline',ism=False)
    expression()
    rgb=hlsl('return float3(.38,.133,.101)*(.34+.47*A)*(.92-.21*Color.r);',A=alpha,Color=vc)
    pin(rgb,'BASE_COLOR')
    pin(mul(rgb,.109),'EMISSIVE_COLOR')
    pin(const(.176),'ROUGHNESS')
    pin(const(.463),'SPECULAR')
    finish()
    begin('Dentine',ism=False)
    expression(True)
    teeth=sample('PerformerTeeth_BaseColor')
    light=hlsl("""
        float exposure=clamp((.671+.584*Mask.g)*(.278+.881*Mask.b),.176,1.);
        float3 tooth=lerp(lerp(Color*float3(.998,1.032,1.049),float3(.689,.654,.611),.233),float3(.16,.037,.038),Mask.r);
        return tooth*(.493+.445*A)*exposure*lerp(.831,1.,saturate(Talk));
    """,Color=teeth,Mask=vc,A=alpha,Talk=custom('Speak',7))
    pin(light,'BASE_COLOR')
    pin(mul(light,.187),'EMISSIVE_COLOR')
    pin(const(.321),'ROUGHNESS');pin(const(.204),'SPECULAR')
    pin(sample('PerformerTeeth_Normal','NORMAL'),'NORMAL')
    finish()
    begin('Silhouette',two=True,ism=False)
    expression(True)
    pin(c,'BASE_COLOR')
    pin(const(.527),'ROUGHNESS');pin(const(.184),'SPECULAR')
    pin(mul(c,.082),'EMISSIVE_COLOR')
    finish()
if run('focus'):
    cosmetics('Laleh');lenses()
if run('sculpts'):
    cosmetics('Laleh');cosmetics('Roham')
    lenses()
elif run('eyes'):lenses()
def billboards():
    imp(art/'Original'/'Shahrdari.png','T_Shahrdari','label')
    begin('ScreenPrint',two=True)
    tc=node('TextureCoordinate')
    dust=sample('Plaster_D',uv=mul(tc,3.11))
    a=sample('Shahrdari')
    rgb=hlsl('return C*P*(.831+.286*D);',P=a,C=c,D=dust)
    pin(mul(rgb,.932),'BASE_COLOR')
    pin(hlsl('return .361+.161*D.g;',1,D=dust),'ROUGHNESS')
    pin(hlsl('return normalize(float3(N.xy*.113,1));',N=sample('Plaster_N','NORMAL',uv=mul(tc,3.14))),'NORMAL')
    pin(mul(.425,mul(rgb,alpha)),'EMISSIVE_COLOR')
    finish()
if run('billboards'):billboards()
if run('counters'):
    imp(art/'Original'/'Daroogerie.png','T_Daroogerie','label')
    begin('Counter',two=True)
    a=sample('Daroogerie')
    rgb=mul(a,c)
    pin(mul(.472,rgb),'BASE_COLOR')
    pin(mul(rgb,hlsl('return lerp(.235,1.815,V);',1,V=alpha)),'EMISSIVE_COLOR')
    pin(const(.567),'ROUGHNESS')
    finish()
for k in 'Kamran Darya Arvin Zahra Hamed Niki Ahmad Simin Pouya Farnaz Kaveh Yas'.split():
    if run('residents') or run('actor'+k):cosmetics(k)
def cardStock(name):
    begin('Fibre_'+name,two=True,mask=True,ism=False)
    p=expression()
    sample0=sample('Satin_'+name,'MASKS')
    uv=node('TextureCoordinate')
    strand=hlsl("""float density=.784+.61*D.b;
    float3 tip=lerp(float3(.78,.68,.592),float3(1.48,1.38,1.24),saturate(Cut));
    return max(.000579,C*density*tip);""",C=c,D=sample0,Cut=alpha)
    pin(strand,'BASE_COLOR')
    pin(mul(strand,.114),'EMISSIVE_COLOR')
    pin(hlsl('return lerp(.328,.552,M.b);',1,M=sample0),'ROUGHNESS')
    pin(hlsl('return lerp(.157,.319,saturate(O));',1,O=alpha),'SPECULAR')
    coverage=hlsl("""float f=max(length(ddx(U)),length(ddy(U)));
     return (K+smoothstep(.02,.183,f)*.084)*(1.-Groom);""",1,K=(sample0,'A'),U=uv,Groom=custom('GroomActive',20))
    pin(coverage,'OPACITY_MASK')
    props(mat,opacity_mask_clip_value=.324)
    finish()
for k in 'Hair_S_RecedeMessy Hair_M_Layered Hair_S_SweptUp Hair_S_PulledBack Hair_S_CurlyFade Hair_M_BobCurly Hair_S_HairLoss Hair_S_LowPonytail Hair_S_Casual Hair_S_Updo Hair_S_Messy Hair_L_StraightBangs Beard_S_Full Beard_M_Curly Mustache_S_Full'.split():
    if (run('cardstock') or run('card'+k)) and (root/'Content'/'Tehran'/'Textures'/('T_Satin_'+k+'.uasset')).is_file():cardStock(k)
for i in range(12):
    who='Local%02d'%i
    if run('crowngroom') or run('groom'+who) or run('crownyarn'):
        material=coatFiber(who)
        if 'crownyarn' not in jobs:
            filename=root/'_work'/'Characters'/(who+'.locks')
            if not u.StreetBaker.make_coiffure(str(filename),who,material):raise RuntimeError('Groom import failed '+who)
if run('drape'):
    imp(art/'Original'/'Termeh.png','T_Termeh','label')
    for name in ['Pashmina','Termeh']:
        begin(name,two=True,ism=False)
        rigShader()
        uv=node('TextureCoordinate')
        printed=name=='Termeh'
        textile=mul(c,sample('Termeh')) if printed else c
        normal=sample('Leather_N','NORMAL',mul(uv,3.675))
        thread=hlsl((root/'Tools'/'Weft.ush').read_text(),UV=uv,T=textile,N=normal,Plain=const(0. if printed else 1.))
        thread=hlsl('return Silk*lerp(.29+.38*A,1.,saturate(.5+.5*Outside));',Silk=thread,A=alpha,Outside=node('TwoSidedSign'))
        pin(thread,'BASE_COLOR')
        pin(hlsl('return normalize(float3(N.xy*.58,1.));',N=normal),'NORMAL')
        pin(hlsl('return lerp(.512,.731,saturate(.488+N.y));',1,N=normal),'ROUGHNESS')
        pin(const(.375 if printed else .298),'SPECULAR')
        pin(mul(thread,.054),'EMISSIVE_COLOR')
        finish()
if run('chatr'):
    for frame in [False,True]:
        begin('ChatrRib' if frame else 'ChatrSilk',two=True,ism=False)
        tc=node('TextureCoordinate')
        xyz=node('PreSkinnedPosition')
        opened=custom('Petals',0)
        prev=custom('PreviousPetals',8)
        delta=node('PreviousFrameSwitch')
        link(opened,delta,'Current Frame')
        link(prev,delta,'Previous Frame')
        unfold=hlsl("""
            // Preserve distance from the apex hinge as ribs are raised. Scallops
            // lie close to the shaft when folded, like pleats around the runner.
            float u=1.-smoothstep(.025,1.,K);
            float r=max(length(P.xy),.0001);
            float h=78.7-P.z;
            float len=sqrt(h*h+r*r);
            float theta=lerp(atan2(r,max(.0,h)),.051+.021*sin(10.*atan2(P.y,P.x)),u);
            float2 v=P.xy/r;
            float3 Q=float3(v*(len*sin(theta)+u*min(.95,r)),78.7-len*cos(theta));
            return (Q-P)*step(.29,F);
        """,K=delta,P=xyz,F=alpha if frame else const(1.))
        pin(localToWorld(unfold),'WORLD_POSITION_OFFSET')
        if frame:
            pin(c,'BASE_COLOR')
            pin(hlsl('return .23+.16*saturate(.76-C.r);',1,C=c),'ROUGHNESS')
            pin(const(.53),'METALLIC')
        else:
            material0=hlsl('return float3(R,G,B);',R=custom('DyeA',1),G=custom('DyeB',2),B=custom('DyeC',3))
            material1=hlsl('return float3(R,G,B);',R=custom('DyeD',4),G=custom('DyeE',5),B=custom('DyeF',6))
            printuv=hlsl('float a=U.x*.62831853;return .5+.463*U.y*float2(cos(a),sin(a));',2,U=tc)
            print1=sample('Termeh',uv=printuv)
            wave=sample('Leather_N','NORMAL',mul(tc,1.27))
            colour=hlsl("""
              float3 ink=lerp(A,B,step(.82,O));
              float border=1.-smoothstep(.004,.007,abs(U.y-.938));
              float edge=1.-smoothstep(.0009,.0038,abs(U.y-.913));
              float hem=(1.-smoothstep(.025,.048,min(frac(U.x),1.-frac(U.x))));
              float3 fabric=lerp(ink,Print*(.79+.28*ink),Style*.896);
              float3 gilt=float3(.794,.443,.138);
              float3 C=lerp(fabric,gilt,.934*border+.71*edge);
              C*=1.-hem*.29;
              float shade=.891+.123*sign(S);
              return C*(shade+.058*N.x+.075*saturate(.69-U.y));
            """,A=material0,B=material1,O=alpha,U=tc,Print=print1,Style=custom('TermehPrint',7),N=wave,S=node('TwoSidedSign'))
            pin(colour,'BASE_COLOR')
            pin(mul(colour,.153),'EMISSIVE_COLOR')
            pin(hlsl('return normalize(float3(N.xy*.227,1.));',N=wave),'NORMAL')
            pin(hlsl('return clamp(.376+.17*N.x,.229,.59);',1,N=wave),'ROUGHNESS')
            pin(const(.432),'SPECULAR')
        finish()

def driver_materials():
    # Approximate a thin blue-green solar film. Near-normal transmission and a
    # Schlick angular reflection. A black ceramic bead runs inside the gasket.
    begin('Windscreen',two=False,glass=True,lit=False)
    reflection=node('ReflectionVectorWS')
    sky=sample('Afternoon','LINEAR_COLOR',reflection)
    fres=node('Fresnel',exponent=4.64,base_reflect_fraction=.046)
    tint=hlsl("""float3 r=normalize(R);
        float3 env=clamp(D,.0,3.41);
        float warm=smoothstep(-.08,.33,r.z);
        float3 horizon=lerp(float3(.046,.044,.043),float3(.212,.278,.3),warm);
        float3 sheen=env*.251+horizon;
        float3 c=C*float3(.151,.21,.242);
        float3 g=lerp(c,sheen,.263+.581*F);
        float3 indirect=g*float3(.161,.27,.52);
        return lerp(g,indirect,Twilight)*(.81+.27*T.r);""",R=reflection,D=sky,C=c,F=fres,T=sample('Dust_D'),Twilight=city_value('BlueHour'))
    opacity=hlsl("""float2 border=min(UV,1.-UV);
        float w=min(border.x,border.y);
        float ceramic=.543*(1.-smoothstep(.005,.019,w));
        return saturate(A+.073+ceramic+F*.786);""",1,F=fres,UV=node('TextureCoordinate'),A=alpha)
    pin(tint,'EMISSIVE_COLOR')
    pin(opacity,'OPACITY')
    finish()
    for name in ['StopStrip','TurnStrip']:
        begin(name,two=False)
        b=custom('Brakes',3)
        a=custom('Left',4)
        d=custom('Right',5)
        glow=add(add(.618,mul(1.6,city_value('BlueHour'))),mul(b,5.3)) if name=='StopStrip' else hlsl('return .033+lerp(L,R,Side)*5.29;',1,L=a,R=d,Side=alpha)
        pin(mul(c,.218),'BASE_COLOR')
        pin(mul(c,glow),'EMISSIVE_COLOR')
        pin(const(.268),'ROUGHNESS')
        pin(const(.714),'SPECULAR')
        finish()
    # A physically separate clear varnish on automotive panels.
    begin('Car')
    props(mat,shading_model=u.MaterialShadingModel.MSM_CLEAR_COAT)
    d=sample('Dust_D')
    n=sample('Plaster_N','NORMAL',mul(node('TextureCoordinate'),7.3))
    tint=hlsl("""float3 pos=P*.01;
        float sill=1.-smoothstep(.19,.53,pos.z);
        float swirl=clamp(.846+.336*D.r,.791,1.04);
        float3 k=max(.00148,C*lerp(.894,1.028,swirl));
        return lerp(k,float3(.147,.117,.085),sill*(.117+.261*D.r));""",P=link(node('PreSkinnedPosition'),node('VertexInterpolator')),C=c,D=d)
    pin(tint,'BASE_COLOR')
    pin(const(.33),'METALLIC')
    pin(const(.537),'SPECULAR')
    pin(hlsl('return .312+.221*D.g;',1,D=d),'ROUGHNESS')
    pin(hlsl('return normalize(float3(N.xy*.023,1.));',N=n),'NORMAL')
    # Unreal exposes the clear coat channels as custom data inputs.
    clear=next(k[3:] for k in dir(u.MaterialProperty) if k.startswith('MP_CUSTOM_DATA') and k.endswith('0'))
    pin(const(.881),clear)
    pin(hlsl('return .107+.141*D.r;',1,D=d),clear[:-1]+'1')
    finish()
if run('auto'):driver_materials()
if run('auto'):
    begin('TaxiDoor')
    props(mat,shading_model=u.MaterialShadingModel.MSM_CLEAR_COAT)
    enamel=hlsl("""
        float2 tile=UV*float2(16.,18.);
        float2 fw=max(.0001,fwidth(tile));
        float2 d=frac(tile*.5);
        float2 s=(abs(d-.5)-.25)*2.;
        float2 f=smoothstep(-fw*.45,fw*.45,s);
        float band=1.-smoothstep(.919,1.022,abs(tile.y-2.));
        band*=1.-smoothstep(1.2,1.23,abs(UV.x));
        float k=lerp(f.x,1.-f.x,f.y)*band;
        return lerp(C*.961,float3(.0088,.011,.014),k);
    """,UV=node('TextureCoordinate'),C=c)
    pin(enamel,'BASE_COLOR')
    pin(const(.321),'METALLIC')
    pin(const(.549),'SPECULAR')
    pin(const(.39),'ROUGHNESS')
    clear=next(k[3:] for k in dir(u.MaterialProperty) if k.startswith('MP_CUSTOM_DATA') and k.endswith('0'))
    pin(const(.876),clear)
    pin(const(.158),clear[:-1]+'1')
    finish()
    begin('Sidewalls')
    uv=node('TextureCoordinate')
    rubber=hlsl("""
        float2 p=UV;
        float2 a=abs(p);
        float s=smoothstep(.217,.236,a.y)*(1.-smoothstep(.379,.392,a.y));
        float angular=abs(frac(p.x*33.+(a.y-.32)*9.81)-.5);
        float grooves=1.-smoothstep(.003,.009,abs(frac(p.y*27.)-.5));
        float tread=(1.-smoothstep(.077,.15,angular)+grooves)*s;
        float side=abs(frac(a.y*46.+.17)-.5);
        float beading=1.-smoothstep(.036,.131,side);
        float rubber=1.-.633*tread-.187*beading;
        return C*(.783+D*.97)*rubber;
    """,UV=uv,C=c,D=sample('Dust_D',uv=mul(uv,2.786)))
    pin(rubber,'BASE_COLOR');pin(const(.736),'ROUGHNESS')
    pin(const(.258),'SPECULAR');pin(mul(rubber,.136),'EMISSIVE_COLOR')
    n=sample('Leather_N','NORMAL',mul(uv,2.613))
    pin(hlsl('return normalize(float3(N.xy*.284,1.));',N=n),'NORMAL')
    finish()
if run('vanet'):
    begin('HaulerEnamel')
    props(mat,shading_model=u.MaterialShadingModel.MSM_CLEAR_COAT)
    p=link(node('PreSkinnedPosition'),node('VertexInterpolator'))
    uv=hlsl("return float2(P.x*.0117+P.y*.0097,P.z*.0141+P.x*.00171);",2,P=p)
    dust=sample('Dust_D',uv=uv)
    scuff=sample('Plaster_D',uv=mul(uv,2.743))
    scratch=sample('Leather_N','NORMAL',mul(uv,2.18))
    color=hlsl("""
        float3 a=P*.01;
        float splash=1.-smoothstep(.36,.814,a.z-.271*(D.r-.33));
        float track=exp(-abs(abs(a.x-.151)-1.432)*3.41);
        float tail=1.-smoothstep(-2.28,-1.876,a.x);
        float ribs=.63*exp(-abs(a.z-.868)*68.)+.78*exp(-abs(a.z-1.303)*46.);
        float dust=saturate(.641*splash*(.46+.72*track)+.076*tail+.22*ribs);
        float scrape=smoothstep(.14,.31,N.y+N.x*.63)*(.73*ribs+track*splash);
        float shade=clamp(.782+.61*D.r+.177*(S.r-.4),.67,1.17);
        float3 paint=C*float3(1.,1.031,.903)*shade;
        paint+=float3(.016,.023,.034)*(.44+tail+.322*track)*S.r;
        paint=lerp(paint,float3(.211,.159,.112)*shade,dust*(.34+.826*D.r));
        return lerp(paint,float3(.116,.073,.035),scrape*.891);
    """,C=c,D=dust,S=scuff,N=scratch,P=p)
    pin(color,'BASE_COLOR')
    pin(hlsl("return normalize(float3(.113*N.xy,1.));",N=scratch),'NORMAL')
    pin(const(.37),'METALLIC')
    pin(hlsl("return .345+.31*S.r;",1,S=dust),'ROUGHNESS')
    clear=next(k[3:] for k in dir(u.MaterialProperty) if k.startswith('MP_CUSTOM_DATA') and k.endswith('0'))
    pin(const(.644),clear)
    pin(hlsl("return .192+.361*S.r;",1,S=dust),clear[:-1]+'1')
    finish()
    begin('Melon')
    uv=node('TextureCoordinate')
    dust=sample('Dust_D',uv=mul(uv,1.317))
    col=hlsl("""float2 ring=(UV-float2(.25,.5))*6.283185;
        float u=sin(ring.x)*cos(ring.y*.5);
        float a=atan2(sin(ring.y*.5),u);
        float z=cos(ring.x)*cos(ring.y*.5);
        float vein=sin(a*15.+sin(z*9.)*.814+2.43*D.g)+sin(a*51.+z*4.)*.415;
        float blend=smoothstep(-.53,.711,vein);
        return lerp(float3(.017,.057,.022),float3(.211,.31,.082),blend)*(.563+D.r*1.773);
    """,D=dust,UV=uv)
    pin(col,'BASE_COLOR');pin(const(.415),'ROUGHNESS')
    finish()

# Distance along the stream in metres. S increases upstream.
if run('stream'):
    begin('Darband',ism=False,two=True)
    t=node('Time');uv=node('TextureCoordinate')
    a=sample('Dust_N','NORMAL',hlsl('return float2((Q.x+1.84*T)*.48,Q.y*.966+sin(Q.x*.523)*.075);',2,Q=uv,T=t))
    b=sample('Tar_N','NORMAL',hlsl('return float2((Q.x+1.196*T)*.77,Q.y*.641+.046*sin(4.*Q.y+3.6*T));',2,Q=uv,T=t))
    bed=sample('Stone_D',uv=hlsl('return Q*.72+(A.xy+B.xy)*.043;',2,Q=uv,A=a,B=b))
    args=dict(A=a,B=b,H=alpha,Q=uv,T=t)
    pin(hlsl('return normalize(float3((A.xy*.61+B.xy*.72)*(1.+H*.84),1.));',**args),'NORMAL')
    foam=hlsl("""
float waves=cos(18.32*Q.x+22.41*T+3.08*A.x+sin(Q.y*3.43)*2.1+1.62*B.y);
float slower=sin(5.76*Q.x+8.235*T+sin(7.16*Q.y)+A.x*6.9);
float broken=saturate((A.x*B.y+.76*B.x+.124*waves+.155*slower)*3.+.481);
return saturate(pow(broken,2.)*(H*.913+.029)+.29*H*H);""",1,**args)
    pin(hlsl('return lerp(C*(.37+1.618*Stone)+float3(.008,.017,.021),float3(.58,.708,.732),F);',C=c,Stone=bed,F=foam),'BASE_COLOR')
    pin(hlsl('return .055+.319*F;',1,F=foam),'ROUGHNESS')
    pin(hlsl('return float3(.003,.005,.007)+float3(.24,.253,.255)*F;',F=foam),'EMISSIVE_COLOR')
    pin(const(.891),'SPECULAR');pin(const(.227),'METALLIC')
    finish()
    begin('RiverRock')
    tc=node('TextureCoordinate')
    xyz=node('WorldPosition')
    mapped=hlsl('return float2((P.x+P.z)*.009,(P.y-.436*P.z)*.01);',2,P=xyz)
    rock=sample('Hills_D',uv=mapped)
    pin(mul(mul(rock,c),.694),'BASE_COLOR')
    pin(sample('Hills_N','NORMAL',mapped),'NORMAL')
    pin(const(.201),'ROUGHNESS')
    pin(const(.815),'SPECULAR')
    finish()

if run('books'):
    imp(art/'Original'/'Ketaab.png','T_Ketaab','label')
    begin('ArtPrint',two=True)
    uv=node('TextureCoordinate')
    pulp=sample('Dust_D',uv=mul(uv,4.013))
    col=sample('Ketaab')
    ink=hlsl('return C*A*(.944+.281*Grain);',A=col,C=c,Grain=pulp)
    pin(ink,'BASE_COLOR')
    pin(mul(ink,alpha),'EMISSIVE_COLOR')
    pin(hlsl('return normalize(float3(N.xy*.113,1.));',N=sample('Dust_N','NORMAL',mul(uv,3.14))),'NORMAL')
    pin(const(.43),'ROUGHNESS')
    pin(const(.356),'SPECULAR')
    finish()

if run('forest'):
    imp(art/'Original'/'Sayeh.png','T_Sayeh','foliage')
    imp(art/'Original'/'Platanus.png','T_Platanus','label')
    begin('PlaneBark')
    uv=node('TextureCoordinate')
    plate=sample('Platanus')
    base=sample('Bark_D',uv=mul(uv,1.62))
    wood=sample('Bark_N','NORMAL',mul(uv,1.62))
    rough=sample('Bark_A','MASKS')
    dirt=sample('Dust_D',uv=mul(uv,.344))
    rgb=hlsl("""
float3 tree=lerp(B,A*float3(.681,.789,.879),smoothstep(.08,.51,D.g));
float luma=dot(tree,float3(.22,.71,.07));
return C*lerp(tree,luma.xxx,.231)*lerp(1.03,1.49,A.r)*float3(.874,.981,1.178);""",A=plate,B=base,C=c,D=dirt)
    pin(rgb,'BASE_COLOR')
    pin((rough,'G'),'ROUGHNESS')
    pin(wood,'NORMAL')
    pin((rough,'R'),'AMBIENT_OCCLUSION')
    finish()
if run('golge'):
    imp(art/'Original'/'Golge.png','T_Golge','foliage')
if run('forest') or run('golge'):
    canopies=[('Sycamore','Plane'),('Tracery','Sayeh')] if run('forest') else []
    if run('golge'):canopies.append(('Golge','Golge'))
    for name,source in canopies:
        begin(name,two=True,mask=True,foliage=True)
        leaf=sample(source)
        props(mat,opacity_mask_clip_value=.283 if name=='Tracery' else .395)
        rgb=hlsl("""
float3 base=T*C;
float y=dot(base,float3(.21,.71,.08));
float3 low=lerp(base,y.xxx,.278)*float3(1.25,.895,1.237);
float3 high=lerp(base,y.xxx,.205)*float3(1.536,.983,1.058);
return max(0.,lerp(low,high,Weight))*(.91+.19*Weight);""",T=leaf,C=c,Weight=alpha)
        pin(rgb,'BASE_COLOR')
        pin(mul(rgb,.696),'SUBSURFACE_COLOR')
        pin((leaf,'A'),'OPACITY_MASK')
        pin(const(.476),'OPACITY')
        pin(const(.571),'ROUGHNESS')
        pin(const(.186),'SPECULAR')
        pin(hlsl("""
float3 p=WP*.01;
float spd=sin(.624*p.x+.16*p.y-.942*Sec);
float gust=.745+.385*sin(.14*p.y+.04*p.z+1.27*Sec);
float sway=2.637*sin(-1.272*Sec+.75*p.x+.271*p.z);
float flutter=1.31*sin(3.171*Sec+.61*p.y+.544*p.z+spd);
float tremor=.616*sin(-6.27*Sec+p.z*3.51+p.x*-1.711);
return float3(.627*sway+.273*flutter,sway+flutter+tremor,-flutter*.64-tremor*.92)*gust*Weight;""",WP=node('WorldPosition'),Sec=node('Time'),Weight=alpha),'WORLD_POSITION_OFFSET')
        finish()

if run('aftab'):
    imp(art/'Original'/'Parvaz.png','T_Parvaz','label')
    imp(art/'Original'/'KolahFarangi.png','T_KolahFarangi','label')
    begin('JuiceBar',two=True)
    t=mul(sample('KolahFarangi'),c)
    pin(mul(.551,t),'BASE_COLOR')
    pin(mul(t,.859),'EMISSIVE_COLOR')
    pin(const(.409),'ROUGHNESS')
    finish()
    begin('Parvaz',two=True)
    uv=node('TextureCoordinate')
    t=sample('Parvaz')
    screen=hlsl('return p*float2(8.63,2.877);',2,p=uv)
    grout=sample('Plaster_D',uv=screen)
    displacement=sample('Stone_N','NORMAL',screen)
    albedo=hlsl('return C*(.88+G*.204)*P;',C=c,G=grout,P=t)
    pin(albedo,'BASE_COLOR')
    pin(mul(.126,albedo),'EMISSIVE_COLOR')
    pin(hlsl('return .235+.173*G.r+.187*smoothstep(.65,.91,P.g);',1,P=t,G=grout),'ROUGHNESS')
    pin(hlsl('return normalize(float3(N.xy*.146,1.));',N=displacement),'NORMAL')
    pin(const(.628),'SPECULAR')
    finish()
if run('cut'):
    begin('Brushed',two=True,mask=True,ism=False)
    uv=node('TextureCoordinate')
    shape=hlsl("""
        float u=UV.x;
        float stray=sin(u*29.+Hash*44.17+.39*sin(UV.y*19.));
        float band=min(u,1.-u);
        return .18+.82*smoothstep(.0,.275,band+.063*stray);
    """,1,UV=uv,Hash=alpha)
    pin(shape,'OPACITY_MASK')
    props(mat,opacity_mask_clip_value=.371)
    base=hlsl("""
        float u=UV.x;
        float s=sin(21.9*u+Hash*77.1+sin(UV.y*5.13));
        float t=sin(45.2*u+7.17*Hash);
        float m=max(fwidth(u),.0);
        return max(.00001,C*(.951+.074*Hash+(.134*s+.076*t)*(1.-smoothstep(.0,.22,m))));
    """,C=c,UV=uv,Hash=alpha)
    pin(base,'BASE_COLOR')
    pin(mul(base,.117),'EMISSIVE_COLOR')
    pin(const(.52),'ROUGHNESS');pin(const(.169),'SPECULAR')
    finish()
def steering_grip():
    for label in ('Grip','Cuff'):
        begin(label,ism=False)
        # Local cm. Move progressively along the forearm toward the elbow.
        # Lift and uncurl each finger on the upstroke, retain its natural spread.
        wpo=hlsl('''float b=saturate((-P.x-8.0)/24.9);
float3 turn=float3(ElbowX,ElbowY,ElbowZ)*b*(.45+.55*b);
float2 section=float2(P.x,P.y*SignY-17.8);
float arc=saturate(1.-(section.y+2.95)/5.85);
float knuckle=smoothstep(-3.4,1.42,P.x);
float2 shift=float2(1.93,2.16)*arc*knuckle;
shift.y*=SignY;
return turn+float3(shift,0.)*Release;''',P=node('PreSkinnedPosition'),ElbowX=custom('ElbowX',0),ElbowY=custom('ElbowY',1),ElbowZ=custom('ElbowZ',2),Release=custom('Release',3),SignY=custom('SignY',4,1.))
        pin(localToWorld(wpo),'WORLD_POSITION_OFFSET')
        t=node('TextureCoordinate')
        if label=='Grip':
            a=sample('Adultmale')
            b=sample('Leather_N','NORMAL',mul(t,33.3))
            q=sample('Stone_A','MASKS',mul(t,9.3))
            shade=hlsl('''float3 Tint=Skin*float3(.841,.817,.796);
float k=dot(Tint,float3(.28,.61,.11));
float3 tea=lerp(k.xxx*float3(1.12,.845,.755),Tint,.744);
return tea*Occ*(.81+.218*Cloth.g);''',Skin=a,Occ=c,Cloth=q)
            pin(shade,'BASE_COLOR')
            pin(hlsl('return normalize(float3(B.xy*.165,1.));',B=b),'NORMAL')
            pin(hlsl('return .39+.11*Mask.g;',1,Mask=q),'ROUGHNESS')
            pin(const(.281),'SPECULAR')
        else:
            uv=mul(t,3.14)
            pin(hlsl('''float3 dye=C*(.772+.383*W.g);
return dye;''',C=c,W=sample('Leather_D',uv=uv)),'BASE_COLOR')
            pin(hlsl('return normalize(float3(B.xy*.397,1.));',B=sample('Leather_N','NORMAL',uv)),'NORMAL')
            pin(const(.631),'ROUGHNESS')
        finish()
if run('grip'):steering_grip()
# Screen-space detail bands. Preserve signal timing on distant vehicles
# while folding trim, brake, brightwork, paint and secondary lamps into one draw.
if run('bands'):
    begin('Varnish',two=True)
    coat=node('TextureCoordinate')
    pin(hlsl('return A>.4?C*.218:C;',C=c,A=alpha),'BASE_COLOR')
    pin(hlsl('return saturate(U.x);',1,U=coat),'ROUGHNESS')
    pin(hlsl('return saturate(U.y);',1,U=coat),'METALLIC')
    pin(hlsl('''float glow=A<.11?.0:A<.34?.561:A<.57?.618+Brake*5.3:.033+(A<.76?Left:Right)*5.29;
return C*glow;''',C=c,A=alpha,Brake=custom('Brakes',3),Left=custom('Left',4),Right=custom('Right',5)),'EMISSIVE_COLOR')
    finish()
    begin('DistanceWardrobe',two=True,ism=False)
    rigShader()
    pin(c,'BASE_COLOR')
    pin(const(.68),'ROUGHNESS');pin(const(.183),'SPECULAR')
    finish()

# Surfaces shared by the palace, lane and little gallery in the trees.
if run('qajar'):
    imp(art/'Original'/'Gach.png','T_Gach','label')
    imp(art/'Original'/'Cinema.png','T_Cinema','label')
    begin('Gach')
    tc=node('TextureCoordinate')
    relief=sample('Gach')
    fine=sample('Plaster_N','NORMAL',uv=mul(tc,1.46))
    mixture=hlsl('''float ao=dot(F,float3(.244,.646,.11));
return C*(.246+.822*sqrt(ao)*smoothstep(.0,.298,ao))*float3(.926,.887,.827);''',C=c,F=relief)
    pin(mixture,'BASE_COLOR')
    pin(mul(.039,mixture),'EMISSIVE_COLOR')
    pin(hlsl('return .786-.14*F.g;',1,F=relief),'ROUGHNESS')
    pin(const(.217),'SPECULAR')
    pin(hlsl('''float2 e=float2(1.37/1254.,.0);
float2 gg=float2(Texture2DSample(F,FSampler,U-e.xy).g-Texture2DSample(F,FSampler,U+e.xy).g,
                 Texture2DSample(F,FSampler,U-e.yx).g-Texture2DSample(F,FSampler,U+e.yx).g);
return normalize(float3(gg*1.36+N.xy*.252,1.));''',F=sample('Gach',obj=True),U=tc,N=fine),'NORMAL')
    finish()
    begin('Cinema',two=True)
    paper=sample('Cinema')
    pin(mul(.959,mul(c,paper)),'BASE_COLOR')
    pin(mul(.511,mul(c,paper)),'EMISSIVE_COLOR')
    pin(const(.284),'ROUGHNESS')
    pin(const(.55),'SPECULAR')
    finish()
    # Imperfect reflection in the orosi windows. Lower panes are backed with dark linen.
    begin('Orsi',two=True)
    tc=node('TextureCoordinate')
    fine=sample('Plaster_N','NORMAL',uv=mul(tc,1.23))
    poster=hlsl('''float3 E=normalize(Eye);
float fr=pow(1.-abs(dot(E,normalize(N))),3.2);
float3 cloud=lerp(float3(.069,.103,.079),float3(.214,.281,.343),smoothstep(-.37,-.13,E.z));
return C*(1.-fr*.31)+cloud*(.069+fr*.74);''',C=c,Eye=node('CameraVectorWS'),N=node('PixelNormalWS'))
    pin(poster,'BASE_COLOR')
    pin(mul(alpha,poster),'EMISSIVE_COLOR')
    pin(const(.133),'ROUGHNESS');pin(const(.695),'SPECULAR')
    pin(hlsl('return normalize(float3(N.xy*.084,1.));',N=fine),'NORMAL')
    finish()

# A shallow tiled rill with moving caustics and square turquoise slip tiles.
if run('rill'):
    begin('Rill',two=True)
    tc=node('TextureCoordinate')
    sec=node('Time')
    nA=sample('Dust_N','NORMAL',uv=hlsl('return float2(U.x-T*.163,U.y+T*.087)*1.441;',2,U=tc,T=sec))
    nB=sample('Tar_N','NORMAL',uv=hlsl('return float2(U.y+T*.037,U.x-T*.082)*1.667;',2,U=tc,T=sec))
    wave=hlsl('''float2 d=float2(.262,.157);
float2 dir=normalize(float2(d.y,-d.x));
float w=dot(U,d)*105.-T*4.02;
float v=dot(U,dir)*30.+T*5.74;
return .39*float2(A.x+B.y,A.y+B.x)+.024*float2(sin(w),sin(v));''',A=nA,B=nB,U=tc,T=sec, num=2)
    pin(hlsl('return normalize(float3(V,1.));',V=wave),'NORMAL')
    mosaic=hlsl('''float2 p=(U+W*.104)/.071;
float2 s=abs(frac(p)-.5);
float edge=max(s.x,s.y);
float blend=1.-saturate(max(fwidth(p.x),fwidth(p.y))*1.08);
float seam=1.-smoothstep(.428,.5,edge);
float2 tile=floor(p);
float noise=frac(sin(dot(tile,float2(13.82,65.31)))*9512.);
float caustic=pow(saturate(1.-abs(.75*sin(U.x*12.5+W.x*6.4+T*1.58)+sin(U.y*9.42+T*2.02+W.y*11.))),6.);
float3 body=lerp(float3(.011,.185,.28),float3(.017,.331,.414),noise*.43+.32);
float3 col=lerp(float3(.028,.079,.086),body,lerp(.923,seam,blend));
float3 rim=float3(.395,.65,.678)*caustic*.59;
float fresnel=pow(1.-abs(E.z),4.);
return C*lerp(col+rim+(W.x+W.y)*.155,float3(.152,.338,.405),fresnel*.78);''',W=wave,U=tc,E=node('CameraVectorWS'),T=sec,C=c)
    pin(mosaic,'BASE_COLOR')
    pin(mul(.207,mosaic),'EMISSIVE_COLOR')
    pin(const(.089),'ROUGHNESS')
    pin(const(.92),'SPECULAR')
    pin(const(.14),'METALLIC')
    finish()

if run('labels'):
    imp(art/'Original'/'Lithographs.png','T_Lithographs','label')
    begin('ApricotInk',two=True)
    board=mul(c,sample('Lithographs'))
    pin(board,'BASE_COLOR')
    pin(mul(board,.149),'EMISSIVE_COLOR')
    pin(const(.701),'ROUGHNESS')
    pin(const(.218),'SPECULAR')
    finish()
if run('orchard'):
    imp(art/'Original'/'Shemshad.png','T_Shemshad','foliage')
    begin('Boxwood',two=True,mask=True,foliage=True)
    pot=sample('Shemshad')
    color=hlsl('''float3 b=C*G;
float y=dot(b,float3(.212,.715,.073));
return lerp(b,y.xxx,.147)*float3(.814,.754,1.209);''',C=c,G=pot)
    pin(color,'BASE_COLOR')
    pin(mul(color,.767),'SUBSURFACE_COLOR')
    pin(mul(.137,color),'EMISSIVE_COLOR')
    pin((pot,'A'),'OPACITY_MASK');pin(const(.44),'OPACITY')
    pin(const(.58),'ROUGHNESS');pin(const(.22),'SPECULAR')
    props(mat,opacity_mask_clip_value=.22)
    pin(hlsl('''float k=sin(P.x*.023+P.y*.027+S*3.21)+sin(P.y*.015+P.z*.094+S*1.463);
return float3(.52,-.72,.221)*k*A;''',A=alpha,P=node('WorldPosition'),S=node('Time')),'WORLD_POSITION_OFFSET')
    finish()
    scans=json.loads((art/'Scans'/'source.json').read_text(encoding='utf8'))
    for name in ['Bed','Verge']:
        for label,entry in scans[name]['maps'].items():
            imp(art/'Scans'/entry['file'],'T_'+name+'_'+label,dict(A='masks',N='normal',D='base')[label])
    begin('Turf')
    tc=node('TextureCoordinate')
    body=sample('Bed_D')
    low=sample('Verge_D',uv=mul(tc,.761))
    fine=sample('Bed_N','NORMAL')
    rough=sample('Verge_N','NORMAL',uv=mul(tc,.761))
    grass=hlsl('''float3 detail=.72*B+.45*V;
float g=dot(detail,float3(.27,.65,.08));
float3 green=lerp(detail,g.xxx,.377)*float3(.288,.745,.392);
return C*green;''',C=c,B=body,V=low)
    pin(grass,'BASE_COLOR')
    pin(mul(grass,.112),'EMISSIVE_COLOR')
    pin(hlsl('return normalize(float3(N.xy*.541+H.xy*.318,1.));',N=fine,H=rough),'NORMAL')
    pin(const(.847),'ROUGHNESS');pin(const(.137),'SPECULAR')
    finish()
    begin('TurfBlade')
    pin(c,'BASE_COLOR');pin(mul(c,.114),'EMISSIVE_COLOR')
    pin(const(.839),'ROUGHNESS');pin(const(.18),'SPECULAR')
    finish()

if run('pale'):
    # Subtle, warm bounce from the sky at the top of the garden.
    begin('Limewash')
    uv=node('TextureCoordinate')
    spec=sample('Stucco_D',uv=uv)
    detail=sample('Stucco_N','NORMAL',uv=mul(uv,1.659))
    wear=sample('Dust_D',uv=mul(uv,.237))
    finishcoat=hlsl('return C*(.753+S*.292)*(.963+W*.147);',C=c,S=spec,W=wear)
    pin(finishcoat,'BASE_COLOR')
    pin(mul(finishcoat,.135),'EMISSIVE_COLOR')
    pin(hlsl('return normalize(float3(N.xy*.38,1.));',N=detail),'NORMAL')
    pin(const(.733),'ROUGHNESS');pin(const(.218),'SPECULAR')
    finish()

if run('pardis'):
    imp(art/'Original'/'Pardis.png','T_Pardis','label')
    begin('Pardis',two=True)
    t=mul(sample('Pardis'),c)
    pin(mul(.48,t),'BASE_COLOR')
    pin(mul(t,.788),'EMISSIVE_COLOR')
    pin(const(.473),'ROUGHNESS');pin(const(.16),'SPECULAR')
    finish()

if run('haft'):exec((root/'Tools'/'Upholstery.py').read_text(encoding='utf8'),globals())
if run('pilot'):exec((root/'Tools'/'Pilot.py').read_text(encoding='utf8'),globals())

def bazaarWindows():
    # Thin ground-glass letters and taped notices. The display cases are real
    # geometry. One non-interactive back wall per trade closes the 1.2 m reveal.
    imp(art/'Type'/'TradeSigns.png','T_TradeSigns','label')
    for num,src in enumerate(('Shops','ChaharSu','Shishe','Toranj')):
        imp(art/'Original'/(src+'.png'),'T_'+src,'label')
        begin('Vitrine%d'%num,two=True)
        uv=node('TextureCoordinate')
        rgb=hlsl("""float2 t=frac(2.*UV);
            float2 edge=min(t,1.-t);
            float aperture=smoothstep(.008,.157,edge.x)*smoothstep(.003,.118,edge.y);
            float beam=.8+.21*aperture+.082*cos(18.86*t.x)*(1.-smoothstep(.14,.79,t.y));
            return max(.0,C*Wall*(beam*(.743+.332*A))*(1.-.094*Night));""",
            3,UV=uv,Wall=sample(src),A=alpha,C=c,Night=city_value('BlueHour'))
        pin(mul(rgb,.266),'BASE_COLOR')
        pin(mul(rgb,hlsl('return lerp(.765,.589,Night)*(.68+.39*A);',1,A=alpha,Night=city_value('BlueHour'))),'EMISSIVE_COLOR')
        pin(const(.596),'ROUGHNESS');pin(const(.214),'SPECULAR')
        finish()
    begin('RangeLight',two=True)
    uv=node('TextureCoordinate')
    rgb=mul(sample('TradeSigns'),c)
    wear=sample('Dust_D',uv=mul(uv,23.7))
    glaze=hlsl('return C*(.886+.189*D);',C=rgb,D=wear)
    pin(glaze,'BASE_COLOR')
    glow=hlsl("""float g=dot(C,float3(.247,.662,.091));
        float n=lerp(1.,1.21,B);
        return C*n*(.113+1.524*pow(saturate(A),1.53))*(.59+1.24*g);""",C=glaze,A=alpha,B=city_value('BlueHour'))
    pin(glow,'EMISSIVE_COLOR')
    pin(hlsl('return .241+.284*D.r;',1,D=wear),'ROUGHNESS')
    pin(const(.41),'SPECULAR')
    finish()
    begin('Cabinet',two=True)
    tc=node('TextureCoordinate')
    grain=sample('Dust_D',uv=mul(tc,1.722))
    normal=sample('Leather_N','NORMAL',mul(tc,1.715))
    # RGB already carries a hemispherical visibility estimate evaluated
    # against the actual shelving. Alpha denotes the local roughness.
    glaze=hlsl("""float k=lerp(.412,.193,A);
        return C*(1.+k*(D-.536))*float3(1.017,.995,.949);""",C=c,D=grain,A=alpha)
    pin(glaze,'BASE_COLOR')
    pin(mul(glaze,vec(.286,.247,.188)),'EMISSIVE_COLOR')
    pin(hlsl('return normalize(float3(N.xy*(.094+.426*R),1.));',N=normal,R=alpha),'NORMAL')
    pin(hlsl('return clamp(A*.822+.182*D.r,.163,.889);',1,A=alpha,D=grain),'ROUGHNESS')
    pin(hlsl('return .492-.249*A;',1,A=alpha),'SPECULAR')
    finish()
    begin('Ledger',two=True)
    tc=node('TextureCoordinate')
    dye=hlsl('return Paint*(.836+.317*D);',Paint=c,D=sample('Dust_D',uv=mul(tc,2.78)))
    pin(dye,'BASE_COLOR');pin(mul(dye,vec(.058,.052,.049)),'EMISSIVE_COLOR')
    pin(hlsl('return .26+.249*P.r;',1,P=sample('Dust_D',uv=mul(tc,2.117))),'ROUGHNESS')
    pin(const(.571),'METALLIC')
    pin(hlsl('return normalize(float3(N.xy*.142,1.));',N=sample('Leather_N','NORMAL',mul(tc,2.14))),'NORMAL')
    finish()
    begin('ShopGlass',two=True,lit=False,glass=True)
    props(mat,translucency_pass=u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    # The upward part of the reflection picks up the scattered plane-tree canopy.
    tc=node('TextureCoordinate')
    v=node('CameraVectorWS');n=node('PixelNormalWS')
    direction=hlsl('return reflect(-Eye,N);',Eye=v,N=n)
    edge=node('Fresnel',exponent=4.72,base_reflect_fraction=.042)
    grime=sample('Dust_D',uv=mul(tc,1.94))
    world=node('WorldPosition')
    uv=hlsl("""float h=max(.356,abs(dot(N,D)));
        float2 k=float2(dot(D,normalize(cross(N,float3(0,0,1)))),D.z);
        float2 o=float2(.054*dot(P.xy,N.yx*float2(-1,1)),-P.z*.031);
        float2 p=.5+float2(.364,-.494)*k/h+o*.0064;
        float2 r=abs(frac(p*.5)*2.-1.);
        return float2(.012,.51)+.471*r;""",2,N=n,P=world,D=direction)
    city=sample('Apartments',uv=uv)
    hedge=sample('Dust_D',uv=mul(uv,5.341))
    lighting=hlsl("""float t=.076*saturate(D.z*4.);
        float canopy=smoothstep(.152,.389,M.g)*smoothstep(-.14,.297,D.z);
        float3 reflection=lerp(C*float3(.549,.761,.979),float3(.062,.106,.056)*(1.+M),canopy);
        float3 sky=float3(.519,.681,.891);
        reflection=lerp(reflection,sky,smoothstep(.328,.789,D.z));
        reflection+=.041*Dust+.013;
        return reflection*lerp(float3(1.103,1.143,1.151),float3(.129,.218,.348),Night);""",
        C=city,M=hedge,D=direction,Dust=grime,Night=city_value('BlueHour'))
    pin(lighting,'EMISSIVE_COLOR')
    pin(hlsl('return clamp(.036+.22*A+.718*F+.062*D.g,.064,.839);',1,A=alpha,F=edge,D=grime),'OPACITY')
    finish()
if run('retailglass'):bazaarWindows()
if run('paper'):imp(art/'Type'/'TradeSigns.png','T_TradeSigns','label')



def motorcyclists():
    import json
    scans=json.loads((art/'Scans'/'source.json').read_text(encoding='utf8'))
    for name,scan,average,rough in [('MotoDenim','Twill',.095,.73),('MotoShell','Jersey',.428,.591),('MotoCuff','Nap',.085,.497)]:
        begin(name,two=True,ism=False)
        kinematics={}
        for i,key in enumerate(('Plant','Bar')):
            t=node('PreviousFrameSwitch')
            link(custom(key,i),t,'Current Frame')
            link(custom('Former'+key,i+2),t,'Previous Frame')
            kinematics[key]=t
        value=hlsl((root/'Tools'/'Saddle.ush').read_text(),P=node('PreSkinnedPosition'),Tag=alpha,Small=custom('StepThrough',4),**kinematics)
        pin(localToWorld(value),'WORLD_POSITION_OFFSET')
        a,b=scans[scan]['meters']
        field=hlsl('return P/float2(%f,%f);'%(a,b),2,P=node('TextureCoordinate'))
        diffuse=sample(scan+'_D','COLOR',field)
        normal=sample(scan+'_N','NORMAL',field)
        detail=sample(scan+'_A','MASKS',field)
        albedo=hlsl("""float l=dot(T,float3(.283,.588,.129))/Avg;
            float v=clamp(.56*(l-1.)+1.,.53,1.58);
            return C*v*(.86+.14*D.r)*lerp(.52,1.,saturate(Face));""",T=diffuse,C=c,D=detail,Avg=const(average),Face=node('TwoSidedSign'))
        pin(albedo,'BASE_COLOR')
        pin(mul(albedo,.036),'EMISSIVE_COLOR')
        pin(hlsl('return normalize(float3(N.xy*.862,max(.48,N.z)));',N=normal),'NORMAL')
        pin(hlsl('return clamp(R+.26*(D.g-.58),.28,.89);',1,R=const(rough),D=detail),'ROUGHNESS')
        pin(const(.261),'SPECULAR')
        finish()
if run('courier'):motorcyclists()


if run('bazaarSilk'):
    # Shadowed cotton, woven edge brocade and navy umbrella cloth share
    # the vendor's layout. Attribute A is free length squared at every point.
    import json
    units=json.loads((art/'Scans'/'source.json').read_text(encoding='utf8'))['Jersey']['meters']
    begin('SilkRack',two=True)
    props(mat,shading_model=u.MaterialShadingModel.MSM_CLOTH)
    tc=node('TextureCoordinate')
    uv=hlsl('return P/float2(%f,%f);'%tuple(units),2,P=tc)
    grain=sample('Jersey_D',uv=uv)
    occ=sample('Jersey_A','MASKS',uv)
    n=sample('Jersey_N','NORMAL',uv)
    dye=hlsl("""float w=dot(D,float3(.29,.58,.13))/.41;
        float3 colour=clamp(.494+.506*w,.473,1.526)*C*(.71+.31*AO.r);
        if(p.x>3.98){
            float kind=floor(.5*p.x)-2.;
            float u=p.x-4.-kind*2.,v=p.y;
            float2 st=float2(u*2.+.11*sin(v*19.),v*14.+.17*sin(u*5.));
            float2 q=frac(st)-.5;
            float px=max(.003,max(fwidth(st.x),fwidth(st.y)));
            float diamond=abs(q.x)+abs(q.y);
            float angle=atan2(q.x,q.y);
            float petals=length(q)*(.804+.19*cos(angle*8.));
            float strip=abs(frac(v*15.)-.5);
            float ring=kind<.5?diamond:kind<1.5?petals:kind<2.5?strip:kind<3.5?length(q):.0;
            float figure=1.-smoothstep(.027,.027+px,abs(ring-.248));
            if(kind<1.5)figure+=.714*(1.-smoothstep(.117,.117+px,diamond));
            if(kind>3.5)figure=0.;
            float border=1.-smoothstep(.021,.055,min(u,1.-u));
            border+=1.-smoothstep(.018,.029,abs(v-.904));
            float fade=1.-smoothstep(.28,.9,px);
            float3 glint=lerp(float3(.674,.441,.186),float3(.197,.071,.037),step(.51,colour.r));
            colour=lerp(colour,glint,saturate(.48*figure*fade+.556*border));
        }
        return colour*(1.+.027*cos(p.x*1724.)+.019*sin(p.y*1370.));""",D=grain,C=c,AO=occ,p=tc)
    pin(dye,'BASE_COLOR')
    pin(mul(dye,vec(.049,.043,.041)),'EMISSIVE_COLOR')
    pin(hlsl('return normalize(float3(N.xy*.82,max(.47,N.z)));',N=n),'NORMAL')
    pin(hlsl('return clamp(.401+.341*D.g,.41,.82);',1,D=occ),'ROUGHNESS')
    pin(const(.29),'SPECULAR')
    pin(hlsl('return pow(C,.718)*float3(.68,.629,.588);',C=dye),'SUBSURFACE_COLOR')
    mask=next(k[3:] for k in dir(u.MaterialProperty) if k.startswith('MP_CUSTOM_DATA') and k.endswith('0'))
    pin(const(.19),mask)
    pin(hlsl("""float3 p=P*.01;
        float q=sin(p.y*3.11-.89*T);
        float a=1.84*sin(3.17*p.z+.767*p.x-2.87*T+.31*q);
        float b=.433*sin(4.86*T+p.z*6.14-.89*p.y);
        float d=sin(p.z*11.7+.94*p.x-6.21*T);
        return float3(a+b+.216*d,1.3+.684*a+.315*b,.084*a*a+.156*d)*W;""",W=alpha,P=node('WorldPosition'),T=node('Time')),'WORLD_POSITION_OFFSET')
    finish()


# A little orange-peel texture in a cut ceramic mural. The ceramic
# joints, broken glints, tile faces and grout are modelled in Rezvan.py.
if run('merchant'):
    imp(art/'Original'/'Lahijan.png','T_Lahijan','label')
    begin('Lahijan',two=False)
    uv=node('TextureCoordinate')
    pic=sample('Lahijan',uv=uv)
    grain=sample('Jersey_A','MASKS',mul(uv,2.1))
    pigment=hlsl('return min(.85,P)*(.733+.19*F.r);',P=pic,F=grain)
    gild=hlsl('return smoothstep(.08,.59,P.r)*smoothstep(.07,.392,P.g)*(1.-smoothstep(.046,.19,P.b));',1,P=pic)
    pin(pigment,'BASE_COLOR')
    pin(mul(pigment,.057),'EMISSIVE_COLOR')
    pin(hlsl('return .36+.186*(1.-P.b)-.218*G;',1,P=pic,G=gild),'ROUGHNESS')
    pin(mul(gild,.39),'METALLIC')
    pin(const(.397),'SPECULAR')
    finish()

if run('tiles'):
    imp(art/'Original'/'Cheshmeh.png','T_Cheshmeh','label')
    begin('Cheshmeh',two=False)
    uv=node('TextureCoordinate')
    printcol=sample('Cheshmeh',uv=uv)
    surface=hlsl("return clamp(U*float2(4.33,2.887),-10.,10.);",2,U=uv)
    grain=sample('Jersey_A','MASKS',surface)
    colour=hlsl("return C*P*(.846+.191*G.r);",C=c,P=printcol,G=grain)
    pin(colour,'BASE_COLOR')
    pin(mul(colour,.037),'EMISSIVE_COLOR')
    pin(hlsl("""float2 t=U*float2(48.,32.);
        float2 a=frac(t)-.5;
        float2 bevel=a*smoothstep(.37,.506,abs(a));
        float2 b=frac(sin(floor(t)*float2(13.11,22.61)) * float2(17293.171,26539.554))-.5;
        float2 q=float2(sin(t.y*8.02+t.x*1.615),cos(t.x*7.3-t.y*.966));
        float2 u=bevel*.222+.045*a+.029*b+.01*q;
        return normalize(float3(u,1.));""",U=uv),'NORMAL')
    pin(hlsl("return .183+.168*(1.-G.g)+.084*P.r;",1,P=printcol,G=grain),'ROUGHNESS')
    pin(const(.408),'SPECULAR')
    finish()



if run('stamp'):
    imp(art/'Original'/'Namak.png','T_Namak','label')
    begin('Namak',two=False)
    uv=node('TextureCoordinate')
    safe=hlsl("return clamp(T,.002,.998);",2,T=uv)
    source=sample('Namak',uv=safe)
    p=hlsl("return T*float2(2.83,1.89);",2,T=uv)
    grain=sample('Dust_D',uv=p)
    diffuse=hlsl("""float2 t=abs(UV-.5);
        float edge=smoothstep(.496,.50,max(t.x,t.y));
        float3 c=lerp(P,float3(.81,.714,.546),edge);
        return c*C*clamp(.777+.684*dot(G,float3(.32,.47,.21)),.713,1.241);""",UV=uv,G=grain,P=source,C=c)
    pin(diffuse,'BASE_COLOR')
    pin(mul(diffuse,.035),'EMISSIVE_COLOR')
    pin(hlsl('return normalize(float3(N.xy*.474,1.));',N=sample('Dust_N','NORMAL',p)),'NORMAL')
    pin(const(.73),'ROUGHNESS')
    finish()



# The local photo selected at the letterbox is bound to a dynamic instance.
# Maintain its aspect ratio. The physical stock always stays 184 mm wide.
if run('printkit'):
    begin('CardImage',ism=False)
    t=hlsl("""float aspect=R*(9./16.);
        float2 extent=float2(min(1.,1./max(.01,aspect)),min(1.,aspect));
        return .5+(UV-.5)*extent;""",2,R=param('FrameRatio',16./9.),UV=node('TextureCoordinate'))
    film=node('TextureSampleParameter2D',texture=use(texDir+'/T_Namak'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR,parameter_name='Souvenir')
    link(t,film,'UVs')
    ink=hlsl('return max(float3(.005,.006,.008),P*float3(.887,.86,.811));',P=film)
    pin(ink,'BASE_COLOR')
    pin(mul(ink,.314),'EMISSIVE_COLOR')
    pin(const(.359),'ROUGHNESS')
    pin(const(.266),'SPECULAR')
    finish()


if run('shower'):exec((root/'Tools'/'BaranShader.py').read_text(encoding='utf8'),globals())

damage_job='paneldamage' in jobs or ('all' in jobs and (root/'_work'/'Crush'/'manifest.json').is_file())
cedar_job='cedarfinish' in jobs or ('all' in jobs and (root/'_work'/'CedarCoach'/'manifest.json').is_file())
cabin_job='cedarcabin' in jobs or ('all' in jobs and (root/'_work'/'CedarCoach'/'cabin.json').is_file())
if damage_job or cedar_job or cabin_job:
    exec((root/'Tools'/'PanelDamage.py').read_text(encoding='utf8'),globals())
    if damage_job:panel_bake()
    if cedar_job:
        exec((root/'Tools'/'CedarFinish.py').read_text(encoding='utf8'),globals())
        cedar_bake()
    if cabin_job:
        exec((root/'Tools'/'CedarCabinShader.py').read_text(encoding='utf8'),globals())
        cedar_cabin_bake()

if run('folio'):
    begin('LeavesOfPaper',two=True)
    wp=node('WorldPosition')
    g=sample('Dust_D',uv=hlsl("return float2(A.x-.27*A.y,A.z+.82*A.y)*.081;",2,A=wp))
    rgb=hlsl("""float w=dot(G,float3(.2126,.7152,.0722));
return C*(.891+.312*w);""",C=c,G=g)
    pin(rgb,'BASE_COLOR')
    pin(mul(rgb,.276),'EMISSIVE_COLOR')
    pin(const(.794),'ROUGHNESS')
    pin(const(.207),'SPECULAR')
    finish()
