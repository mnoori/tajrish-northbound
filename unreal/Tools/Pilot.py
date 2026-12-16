def driverMotion():
    turn=custom('Turn',20)
    last=custom('PrevTurn',21)
    sw=node('PreviousFrameSwitch')
    link(turn,sw,'Current Frame');link(last,sw,'Previous Frame')
    info={key:node('TextureCoordinate',coordinate_index=i+1) for i,key in enumerate(['Mix','A','B','C','D','F'])}
    result=hlsl((root/'Tools/CoachArm.ush').read_text(),P=node('PreSkinnedPosition'),Theta=sw,**info)
    pin(localToWorld(result),'WORLD_POSITION_OFFSET')
begin('PilotSkin',two=True,ism=False)
driverMotion()
skin=sample('Adultmale')
rgb=hlsl('return min(.896,Skin*lerp(float3(.95,.94,.92),Color,.51)*float3(.984,1.067,1.11));',Skin=skin,Color=c)
pin(rgb,'BASE_COLOR');pin(mul(rgb,.096),'EMISSIVE_COLOR')
n=sample('PerformerSkinMicro3_N','NORMAL',mul(node('TextureCoordinate'),5.681))
pin(hlsl('return normalize(float3(N.xy*.364,N.z));',N=n),'NORMAL')
pin(const(.529),'ROUGHNESS');pin(const(.291),'SPECULAR');finish()
begin('PilotCloth',two=True,ism=False)
driverMotion()
uv=node('TextureCoordinate')
tex=sample('male_casualsuit03')
pin(hlsl("""
    float light=dot(A,float3(.27,.61,.12));
    float2 count=U*623.;
    float weave=1.+.081*cos(6.283185*count.x)*cos(6.283185*count.y)*(1.-smoothstep(.12,.72,length(fwidth(count))));
    return Color*clamp(1.82*pow(max(light,.001),.318),.36,1.142)*weave;
""",Color=c,A=tex,U=uv),'BASE_COLOR')
n=sample('Leather_N','NORMAL',mul(uv,4.547))
pin(hlsl('return normalize(float3(N.xy*.29,N.z));',N=n),'NORMAL')
pin(const(.762),'ROUGHNESS');pin(const(.21),'SPECULAR')
finish()
