# Called by Bake.py. Arm poses and hand surfaces use the same key ticker.
def baghSkin(detail,skin):
    source=(root/'Tools'/'Cups.ush').read_text().replace('%1040u','%960u')
    # A negative code cannot inadvertently enable footfall corrections on
    # the static clothing slots. Motion time and previous time never alias gaze.
    current=mul(custom('BasketKey',22),-1.)
    clock=node('PreviousFrameSwitch')
    link(current,clock,'Current Frame')
    link(mul(custom('PreviousBasketKey',23),-1.),clock,'Previous Frame')
    args=dict(Arm=node('TextureCoordinate',coordinate_index=1),Palm=node('TextureCoordinate',coordinate_index=2),
              Motion=sample('BaghArms','LINEAR_COLOR',obj=True))
    affine="""d=(gains.x*solve.key(Motion,baseIndex+2u,TimeKey)
                  +gains.y*solve.key(Motion,baseIndex+6u,TimeKey)
                  +gains.z*solve.key(Motion,baseIndex+10u,TimeKey))*(192.*inv);"""
    finger="""
        TArm solver;
        uint pocket=(uint)floor(TimeKey/120.);
        float activeHand=1.-abs(step(1.5,Palm.y)-step((float)pocket,3.5));
        float lift=clamp(solver.key(Motion,24u,TimeKey).x*10.,0.,10.);
        float phase=activeHand*(pocket*11.+lift);
        uint i=(uint)round(Identity.x);
        uint k=(uint)phase*4u+ROW;
        float3 M=lerp(solver.load(Shape,i,k).xyz,solver.load(Shape,i,min(k+4u,348u+ROW)).xyz,frac(phase));
        M.y*=Palm.y>1.5?1.:-1.;
    """
    if skin:
        args.update(Identity=node('TextureCoordinate',coordinate_index=3),Shape=sample('BaghGrip','LINEAR_COLOR',obj=True))
    position=(finger.replace('ROW','0u')+'float3 rel=M*16.;' if skin else 'float3 rel=0.;')+"""
       float3 move=d.xyz*q.w-d.w*q.xyz+cross(q.xyz,d.xyz);
       float3 dst=P+rel;
       return rel+2.*(cross(q.xyz,cross(q.xyz,dst)+q.w*dst)+move);"""
    offset=hlsl(source.replace('/*POSE*/',affine).replace('/*RESULT*/',position),3,**args,TimeKey=clock,P=node('PreSkinnedPosition'))
    pin(localToWorld(offset),'WORLD_POSITION_OFFSET')
    props(mat,tangent_space_normal=False)
    if skin:
        direction=finger.replace('ROW','2u')+'return normalize(M+2.*cross(q.xyz,cross(q.xyz,M)+q.w*M));'
        n=hlsl(source.replace('/*RESULT*/',direction),3,**args,TimeKey=current)
        mapped=link(n,node('VertexInterpolator'))
        norm=hlsl("""float3 unitN=normalize(G);
            float3 T=normalize(cross(abs(unitN.z)<.87?float3(0.,0.,1.):float3(0.,1.,0.),unitN));
            return normalize(unitN*N.z+T*N.x+cross(unitN,T)*N.y);""",N=detail,G=mapped)
    else:
        t=node('Transform',transform_source_type=u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,
                   transform_type=u.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
        A=link(detail,t)
        turn=hlsl(source.replace('/*RESULT*/','return q;'),4,**args,TimeKey=current)
        orient=link(turn,node('VertexInterpolator'))
        norm=hlsl("""float4 r=normalize(R);
            return normalize(N+2.*cross(r.xyz,cross(r.xyz,N)+r.w*N));""",R=orient,N=A)
    pin(localToWorld(norm),'NORMAL')

def baghWear():
    for k in ['BaghArms','BaghGrip']:
        imp(root/'_work'/'Bar'/(k+'.tga'),'T_'+k,'table')
    begin('BaghHands',ism=False)
    props(mat,shading_model=u.MaterialShadingModel.MSM_SUBSURFACE_PROFILE)
    pigment=hlsl('''float3 m=C*Skin;
        float a=dot(m,float3(.22,.66,.12));
        return lerp(m,float3(1.162,1.,.862)*a,.189);''',C=c,Skin=sample('Youngmale'))
    grain=sample('PerformerSkinMicro3_N','NORMAL',mul(node('TextureCoordinate'),7.965))
    pigment,detail=naturalNails(pigment,grain)
    pin(pigment,'BASE_COLOR')
    pin(mul(pigment,vec(.073,.068,.059)),'EMISSIVE_COLOR')
    baghSkin(detail,True)
    pin(mul(pigment,.779),'SUBSURFACE_COLOR')
    pin(const(.86),'OPACITY')
    finish()
    clothpanels(bagh=True)

def peels():
    imp(art/'Original'/'Orchard.png','T_Orchard','label')
    begin('HarvestSkin')
    uv=node('TextureCoordinate')
    tex=sample('Orchard','COLOR',uv)
    tint=hlsl("""float3 col=pow(saturate(T*C),.954);
        float velvet=1.-smoothstep(.23,.41,Id);
        float bloom=1.-smoothstep(.03,.121,abs(Id-.443));
        float edge=pow(1.-saturate(dot(N,V)),3.);
        return col+edge*(velvet*float3(.121,.069,.037)+bloom*float3(.053,.066,.092))
                    +bloom*(1.-col)*.012;""",T=tex,C=c,Id=alpha,V=node('CameraVectorWS'),N=node('PixelNormalWS'))
    pin(tint,'BASE_COLOR')
    pin(mul(mul(c,tex),vec(.137,.115,.08)),'EMISSIVE_COLOR')
    # Derivative of the colour microstructure lights lenticels. Orient in
    # world space via position derivatives rather than assuming metric UVs.
    props(mat,tangent_space_normal=False)
    pert=hlsl("""float Y=dot(T,float3(.38,.54,.08));
        float3 A=ddx(P), B=ddy(P), U=cross(B,N), V=cross(N,A);
        float D=dot(A,U);
        float3 g=(ddx(Y)*U+ddy(Y)*V)*sign(D)/max(abs(D),1.e-6);
        float amount=lerp(.012,.021,smoothstep(.22,.76,Id));
        return normalize(N-clamp(g*amount,-.096,.096));""",
        T=tex,N=link(node('VertexNormalWS'),node('VertexInterpolator')),P=node('WorldPosition'),Id=alpha)
    pin(pert,'NORMAL')
    rough=hlsl("""float Y=dot(T,float3(.38,.54,.08));
        return clamp(.654-.414*Id-.104*Y+.081*(1.-smoothstep(.0,.07,abs(Id-.443))),.237,.67);""",1,T=tex,Id=alpha)
    pin(rough,'ROUGHNESS')
    pin(const(.385),'SPECULAR')
    finish()
    begin('GrocerLED',lit=False,ism=False)
    pin(mul(c,3.26),'EMISSIVE_COLOR')
    finish()
    begin('MarketCloth',two=True)
    # The produce is laid out on an embossed red vinyl table covering.
    st=node('TextureCoordinate')
    sheen=hlsl("""float x=sin(UV.x*1372.+.011*sin(UV.y*313.)),y=sin(UV.y*1293.+.02*sin(UV.x*485.));
        float2 p=float2(x,y)*(.11-.11*saturate(length(fwidth(UV))*280.));
        return normalize(float3(p,1.));""",UV=st)
    pin(sheen,'NORMAL')
    pin(c,'BASE_COLOR')
    pin(mul(c,.069),'EMISSIVE_COLOR')
    pin(const(.292),'ROUGHNESS')
    pin(const(.42),'SPECULAR')
    finish()
baghWear()
peels()
