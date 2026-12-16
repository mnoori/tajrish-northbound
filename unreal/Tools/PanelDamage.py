"""Loaded by Bake.py via Decor.py for the paneldamage job.

Only the impacted vehicle swaps to these materials. The originals stay on
unmarked traffic, the showroom and shared props. CPD 3..5 carry signals,
8..11 crush, 12..15 strike positions in SI units, and 16 the body profile.
"""

def panel_shader(name):
    return (root/'Tools'/'Cedar'/('Panel'+name+'.ush')).read_text(encoding='utf8')

class PanelSurface:
    def __init__(self,name,**options):
        begin('Crush'+name,ism=False,**options)
        keys=('CrushFront','CrushRight','CrushRear','CrushLeft',
              'StrikeFront','StrikeRight','StrikeRear','StrikeLeft','Profile')
        self.inputs={k:custom(k,i+8) for i,k in enumerate(keys)}
        rest=node('PreSkinnedPosition')
        self.move=hlsl(panel_shader('Bend'),P=rest,**self.inputs)
        pin(localToWorld(self.move),'WORLD_POSITION_OFFSET')
        self.p=link(rest,node('VertexInterpolator'))
        self.uv=node('TextureCoordinate')
        self.n=None

    def normal(self):
        if self.n is None:self.n=link(node('PreSkinnedNormal'),node('VertexInterpolator'))
        return self.n

    def shading(self,height):
        props(mat,tangent_space_normal=False)
        normal=hlsl(panel_shader('Normal'),P=self.p,N=self.normal(),Height=height,
                    Move=link(self.move,node('VertexInterpolator')))
        pin(localToWorld(normal),'NORMAL')

    def scuff(self):
        coords=hlsl('return float2(P.x+.89*P.y,.21*P.y+1.8*P.z)*.0113;',2,P=self.p)
        grain=sample('Dust_D',uv=coords)
        fleck=sample('Dust_D',uv=mul(coords,4.75))
        return hlsl(panel_shader('Scuff'),4,P=self.p,Grain=grain,Fleck=fleck,**self.inputs)

    def fracture(self,window=False):
        if window:
            plane=hlsl(panel_shader('Window'),4,P=self.p,N=self.normal(),**self.inputs)
        else:
            plane=hlsl(panel_shader('Lamp'),4,P=self.p,**self.inputs)
        q=hlsl('return L.xy;',2,L=plane)
        score=hlsl('return L.z;',1,L=plane)
        seed=hlsl('return L.w;',1,L=plane)
        return hlsl(panel_shader('Fracture'),Q=q,Strength=score,Seed=seed,Radius=const(.449 if window else .283))

    def indicator(self):
        return hlsl('''float v=A<.11?.0:A<.34?.561:A<.57?.618+1.6*Night+Brake*5.3:.033+(A<.76?Left:Right)*5.29;
return C*v;''',C=c,A=alpha,Brake=custom('Brakes',3),Left=custom('Left',4),
                    Right=custom('Right',5),Night=city_value('BlueHour'))

    def finish_paint(self,tint,rough,metal,spec,coat=None,glow=None,micro=None):
        scratches=self.scuff()
        broken=self.fracture()
        wet=city_value('Wetness')
        # Layered rub transfer, primer, bright exposed alloy and lens shards.
        base=hlsl('''float3 rub=lerp(C*.311,float3(.174,.156,.132),.338);
float3 under=lerp(rub,float3(.284,.297,.302),.54*S.g);
float3 paint=lerp(C,under,saturate(S.r*.93))*(1.-.45*S.b);
float3 metal=lerp(float3(.273,.296,.314),float3(.491,.466,.419),S.r);
paint=lerp(paint,metal,S.g);
paint*=1.-.49*B.y-.33*B.z;
return lerp(paint,float3(.66,.715,.761),B.x*.83);''',C=tint,S=scratches,B=broken)
        pin(base,'BASE_COLOR')
        pin(hlsl('''float rr=lerp(R,.748,S.r);
rr=lerp(rr,.391,S.g);
rr=lerp(rr,.592,saturate(B.y+B.x));
return max(.094,rr*(1.-.226*Wet));''',1,R=rough,S=scratches,B=broken,Wet=wet),'ROUGHNESS')
        pin(hlsl('return lerp(M,.776,S.g)*(1.-.437*B.x);',1,M=metal,S=scratches,B=broken),'METALLIC')
        pin(hlsl('return saturate(V+.175*S.g+.143*B.x-.18*S.r);',1,V=spec,S=scratches,B=broken),'SPECULAR')
        if glow is not None:
            pin(hlsl('return C*(1.-.965*B.z)*(1.-.74*B.y)+float3(.19,.235,.251)*B.x;',
                     C=glow,B=broken),'EMISSIVE_COLOR')
        if coat is not None:
            layer=next(k[3:] for k in dir(u.MaterialProperty) if k.startswith('MP_CUSTOM_DATA') and k.endswith('0'))
            pin(hlsl('return K*(1.-.97*max(S.r,S.g))*(1.-.8*B.x);',1,K=coat[0],S=scratches,B=broken),layer)
            pin(hlsl('return lerp(K,.636,S.r)*(1.-.251*Wet);',1,K=coat[1],S=scratches,Wet=wet),layer[:-1]+'1')
        height=hlsl('return S.a*.103+B.x*.086+B.y*.012;',1,S=scratches,B=broken)
        if micro is not None:height=add(height,micro)
        self.shading(height)
        finish()

def panel_paint():
    shell=PanelSurface('Paint')
    props(mat,shading_model=u.MaterialShadingModel.MSM_CLEAR_COAT)
    d=sample('Dust_D')
    tint=hlsl('''float3 pos=P*.01;
float sill=1.-smoothstep(.19,.53,pos.z);
float swirl=clamp(.846+.336*D.r,.791,1.04);
float3 k=max(.00148,C*lerp(.894,1.028,swirl));
return lerp(k,float3(.147,.117,.085),sill*(.117+.261*D.r));''',P=shell.p,C=c,D=d)
    shell.finish_paint(tint,hlsl('return .312+.221*D.g;',1,D=d),const(.33),const(.537),
                      coat=(const(.881),hlsl('return .107+.141*D.r;',1,D=d)),
                      micro=mul((d,'R'),.008))

    taxi=PanelSurface('Taxi')
    props(mat,shading_model=u.MaterialShadingModel.MSM_CLEAR_COAT)
    tint=hlsl('''float2 tile=UV*float2(16.,18.);
float2 fw=max(.0001,fwidth(tile));
float2 d=frac(tile*.5);
float2 s=(abs(d-.5)-.25)*2.;
float2 f=smoothstep(-fw*.45,fw*.45,s);
float band=1.-smoothstep(.919,1.022,abs(tile.y-2.));
band*=1.-smoothstep(1.2,1.23,abs(UV.x));
float k=lerp(f.x,1.-f.x,f.y)*band;
return lerp(C*.961,float3(.0088,.011,.014),k);''',UV=taxi.uv,C=c)
    taxi.finish_paint(tint,const(.39),const(.321),const(.549),coat=(const(.876),const(.158)))

    truck=PanelSurface('Hauler')
    props(mat,shading_model=u.MaterialShadingModel.MSM_CLEAR_COAT)
    uv=hlsl('return float2(P.x*.0117+P.y*.0097,P.z*.0141+P.x*.00171);',2,P=truck.p)
    dust=sample('Dust_D',uv=uv)
    scuff=sample('Plaster_D',uv=mul(uv,2.743))
    scratch=sample('Leather_N','NORMAL',mul(uv,2.18))
    blue=hlsl('''float3 a=P*.01;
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
return lerp(paint,float3(.116,.073,.035),scrape*.891);''',C=c,D=dust,S=scuff,N=scratch,P=truck.p)
    truck.finish_paint(blue,hlsl('return .345+.31*D.r;',1,D=dust),const(.37),const(.5),
                       coat=(const(.644),hlsl('return .192+.361*D.r;',1,D=dust)),
                       micro=mul((dust,'R'),.033))

def panel_hardware():
    trim=PanelSurface('Trim',two=True)
    base=hlsl('return A>.4?C*.218:C;',C=c,A=alpha)
    spec=hlsl('return A>.4?.714:.5;',1,A=alpha)
    trim.finish_paint(base,hlsl('return saturate(U.x);',1,U=trim.uv),
                      hlsl('return saturate(U.y);',1,U=trim.uv),spec,glow=trim.indicator())

    # Reduced bands keep the displaced silhouettes and broken lamps. Fine
    # grooves and the radial glass pattern are subpixel at this distance.
    far=PanelSurface('Band',two=True)
    lamp=hlsl(panel_shader('Lamp'),4,P=far.p,**far.inputs)
    pin(hlsl('return (A>.4?C*.218:C)*(1.-.59*L.z);',C=c,A=alpha,L=lamp),'BASE_COLOR')
    pin(hlsl('return saturate(U.x);',1,U=far.uv),'ROUGHNESS')
    pin(hlsl('return saturate(U.y);',1,U=far.uv),'METALLIC')
    pin(hlsl('return C*(1.-.965*smoothstep(.24,.71,L.z));',C=far.indicator(),L=lamp),'EMISSIVE_COLOR')
    far.shading(const(0.))
    finish()

    for label,amount,power,rough in [('Ink',.82,.035,.49),('Signs',.46,.84,.28)]:
        ink=PanelSurface(label,two=True)
        rgb=mul(c,sample('Calligraphy'))
        scar=ink.scuff()
        pin(hlsl('return C*(1.-.74*S.r)+float3(.22,.23,.24)*S.g;',C=mul(rgb,amount),S=scar),'BASE_COLOR')
        pin(mul(power,mul(rgb,alpha)),'EMISSIVE_COLOR')
        pin(const(rough),'ROUGHNESS')
        ink.shading(hlsl('return S.a*.093;',1,S=scar))
        finish()

    light=PanelSurface('Light',two=True,lit=False)
    broken=light.fracture()
    pin(hlsl('return C*3.7*A*(1.-.975*B.z)*(1.-.68*B.y)+B.x*float3(.22,.247,.259);',
             C=c,A=alpha,B=broken),'EMISSIVE_COLOR')
    finish()

def panel_glass():
    lens=PanelSurface('Lens',two=True,glass=True)
    broken=lens.fracture()
    fres=node('Fresnel',exponent=3.4,base_reflect_fraction=.01)
    pin(hlsl('return lerp(C*(1.-.89*B.y),float3(.741,.794,.827),B.x);',C=c,B=broken),'BASE_COLOR')
    pin(hlsl('return .075+.434*B.x+.226*B.y;',1,B=broken),'ROUGHNESS')
    pin(hlsl('return C*.24*(1.-.85*B.z)+B.x*float3(.28,.33,.361);',C=c,B=broken),'EMISSIVE_COLOR')
    pin(hlsl('return saturate(A+.42*F+.823*B.x+.63*B.y);',1,A=alpha,F=fres,B=broken),'OPACITY')
    finish()

    window=PanelSurface('Window',glass=True,lit=False)
    star=window.fracture(window=True)
    reflection=node('ReflectionVectorWS')
    sky=sample('Afternoon','LINEAR_COLOR',reflection)
    fres=node('Fresnel',exponent=4.64,base_reflect_fraction=.046)
    tint=hlsl('''float3 r=normalize(R);
float3 env=clamp(D,.0,3.41);
float warm=smoothstep(-.08,.33,r.z);
float3 horizon=lerp(float3(.046,.044,.043),float3(.212,.278,.3),warm);
float3 sheen=env*.251+horizon;
float3 g=lerp(C*float3(.151,.21,.242),sheen,.263+.581*F);
float3 indirect=g*float3(.161,.27,.52);
float3 pane=lerp(g,indirect,Twilight)*(.81+.27*T.r);
return lerp(pane*(1.-.247*B.y),float3(.462,.514,.572)*(1.-.53*Twilight),B.x);''',
              R=reflection,D=sky,C=c,F=fres,T=sample('Dust_D'),Twilight=city_value('BlueHour'),B=star)
    opacity=hlsl('''float2 border=min(UV,1.-UV);
float w=min(border.x,border.y);
float ceramic=.543*(1.-smoothstep(.005,.019,w));
return saturate(A+.073+ceramic+F*.786+.67*B.x+.09*B.y);''',1,F=fres,UV=window.uv,A=alpha,B=star)
    pin(tint,'EMISSIVE_COLOR')
    pin(opacity,'OPACITY')
    finish()

def panel_bake():
    folder=root/'_work'/'Crush'
    manifest=json.loads((folder/'manifest.json').read_text(encoding='utf8'))
    if len(manifest)!=18:raise ValueError('Incomplete damage manifest. Run PanelMeshes.py.')
    for key,data in manifest.items():
        if not key.startswith('Crush') or not key.isalnum():raise ValueError(key)
        name=key[5:]+'.tj'
        source=root/'_work'/'Levels'/name
        if digest(source)!=data['input'] or digest(folder/(key+'.tj'))!=data['mesh']:
            raise ValueError('Stale deformable mesh '+key+'. Run PanelMeshes.py.')
        if digest(root/'_work'/'Objects'/name)!=source.with_suffix('.sha').read_text().strip():
            raise ValueError('Stale LOD stack '+key+'. Run Levels.py motor and PanelMeshes.py.')
    panel_paint()
    panel_hardware()
    panel_glass()
    # Keep the panel stamps local. A parallel world bake may be updating
    # Bake.py's general cache. Never write the shared cache from this job.
    stampfile=folder/'baked.json'
    stamps=json.loads(stampfile.read_text()) if stampfile.exists() else {}
    for i,(key,data) in enumerate(manifest.items()):
        for matname in data['materials']:
            if not ed.does_asset_exist(matDir+'/M_'+matname):raise ValueError('Missing '+matname)
        if stamps.get(key)==data['mesh'] and ed.does_asset_exist('/Game/Tehran/Objects/'+key):continue
        emit('Building '+key+' '+str(data['triangles']))
        if not u.StreetBaker.import_street_mesh(str(folder/(key+'.tj')),key):raise RuntimeError(key)
        stamps[key]=data['mesh']
        stampfile.write_text(json.dumps(stamps,indent=1))
        if i%3==2:u.SystemLibrary.collect_garbage()
    emit('Deformable vehicle meshes ready '+str(len(manifest)))
