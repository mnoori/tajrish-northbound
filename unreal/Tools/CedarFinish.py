"""Dedicated finish for the close chase camera. Loaded by Decor.py."""

def cedar_shader(key):
    return (root/'Tools'/'Cedar'/('Cedar'+key+'.ush')).read_text(encoding='utf8')

class CedarSurface(PanelSurface):
    def __init__(self,key,damaged,**options):
        self.damaged=damaged
        if damaged:
            super().__init__('Cedar'+key,**options)
        else:
            begin('Cedar'+key,ism=False,**options)
            self.p=link(node('PreSkinnedPosition'),node('VertexInterpolator'))
            self.uv=node('TextureCoordinate')
            self.n=None

    def polish(self,base,rough,metal,spec,coat=None,glow=None,micro=None):
        if self.damaged:
            self.finish_paint(base,rough,metal,spec,coat=coat,glow=glow,micro=micro)
            return
        pin(base,'BASE_COLOR')
        pin(hlsl('return max(.094,R*(1.-.226*Wet));',1,R=rough,Wet=city_value('Wetness')),'ROUGHNESS')
        pin(metal,'METALLIC')
        pin(spec,'SPECULAR')
        if coat is not None:
            clear=next(k[3:] for k in dir(u.MaterialProperty) if k.startswith('MP_CUSTOM_DATA') and k.endswith('0'))
            pin(coat[0],clear)
            pin(hlsl('return R*(1.-.251*Wet);',1,R=coat[1],Wet=city_value('Wetness')),clear[:-1]+'1')
        if glow is not None:pin(glow,'EMISSIVE_COLOR')
        if micro is not None:self.shading_pristine(micro)
        finish()

    def shading_pristine(self,height):
        props(mat,tangent_space_normal=False)
        normal=hlsl(panel_shader('Normal'),P=self.p,N=self.normal(),Height=height,Move=vec(0.,0.,0.))
        pin(localToWorld(normal),'NORMAL')

def cedar_materials():
    for damaged in (False,True):
        paint=CedarSurface('Coat',damaged)
        props(mat,shading_model=u.MaterialShadingModel.MSM_CLEAR_COAT)
        q=hlsl('return float2(P.x+.87*P.y,P.z+.323*P.y)*.0064;',2,P=paint.p)
        dust=sample('Dust_D',uv=q)
        grain=sample('Dust_D',uv=mul(q,11.29))
        fres=node('Fresnel',exponent=3.94,base_reflect_fraction=.052)
        tint=hlsl(cedar_shader('Coat'),P=paint.p,C=c,F=fres,D=dust,Grain=grain,Wet=city_value('Wetness'))
        rough=hlsl('return .267+.129*D.g+.041*G.r;',1,D=dust,G=grain)
        coat=hlsl('return .091+.077*D.r+.036*G.g;',1,D=dust,G=grain)
        micro=hlsl('return .0041*D.r+.0017*G.r;',1,D=dust,G=grain)
        paint.polish(tint,rough,const(.417),const(.532),coat=(const(.893),coat),micro=micro)

        frame=CedarSurface('Bright',damaged,two=True)
        # Die-cast emblems retain a fine satin highlight in deep shade.
        r=node('ReflectionVectorWS')
        sky=sample('Afternoon','LINEAR_COLOR',r)
        gleam=hlsl('''float edge=.032+.061*smoothstep(-.23,.482,R.z);
return C*(edge+.052*min(1.993,Sky))*(1.-.75*Night);''',C=c,R=r,Sky=sky,Night=city_value('BlueHour'))
        frame.polish(c,const(.212),const(.815),const(.532),glow=gleam)

        lamp=CedarSurface('Optic',damaged)
        props(mat,shading_model=u.MaterialShadingModel.MSM_CLEAR_COAT)
        f=node('Fresnel',exponent=3.61,base_reflect_fraction=.053)
        optics=hlsl(cedar_shader('Optic'),4,P=lamp.p,F=f,A=alpha,Brake=custom('Brakes',3),
                    Left=custom('Left',4),Right=custom('Right',5),Reverse=custom('ReverseLamp',17),
                    Night=city_value('BlueHour'))
        lens=hlsl('return C*K.x+float3(.004,.002,.002)*K.w;',C=c,K=optics)
        glow=hlsl('return C*K.y;',C=c,K=optics)
        rough=hlsl('return K.z;',1,K=optics)
        lamp.polish(lens,rough,const(.143),const(.655),coat=(const(.814),const(.127)),glow=glow)

        solar=CedarSurface('Solar',damaged,glass=True,lit=False)
        star=solar.fracture(window=True) if damaged else vec(0.,0.,0.)
        r=node('ReflectionVectorWS')
        fres=node('Fresnel',exponent=4.03,base_reflect_fraction=.048)
        sky=sample('Afternoon','LINEAR_COLOR',r)
        pane=hlsl(cedar_shader('Solar'),4,N=solar.normal(),C=c,UV=solar.uv,R=r,F=fres,Sky=sky,
                  Night=city_value('BlueHour'),Wet=city_value('Wetness'),D=sample('Dust_D'),
                  G=sample('Dust_D',uv=mul(solar.uv,5.18)),Star=star)
        pin(hlsl('return Film.xyz;',Film=pane),'EMISSIVE_COLOR')
        pin(hlsl('return Film.w;',1,Film=pane),'OPACITY')
        finish()

def cedar_bake():
    directory=root/'_work'/'CedarCoach'
    data=json.loads((directory/'manifest.json').read_text(encoding='utf8'))
    if set(data)!={'CedarRoadBody','CrushCedarRoadBody'}:raise ValueError('Run CedarCoach.py.')
    original=root/'_work'/'Levels'/'CedarBody.tj'
    if digest(root/'_work'/'Objects'/'CedarBody.tj')!=original.with_suffix('.sha').read_text().strip():
        raise ValueError('Stale Cedar master. Run Levels.py motor, PanelMeshes.py and CedarCoach.py.')
    for key,row in data.items():
        if row['input']!=digest(original) or row['mesh']!=digest(directory/(key+'.tj')):
            raise ValueError('Stale hero coach. Run CedarCoach.py.')
    cedar_materials()
    for key,row in data.items():
        for name in row['materials']:
            if not ed.does_asset_exist(matDir+'/M_'+name):
                raise RuntimeError('Missing '+name+'. Bake paneldamage first.')
        emit('Coach '+key+' '+str(row['triangles']))
        if not u.StreetBaker.import_street_mesh(str(directory/(key+'.tj')),key):raise RuntimeError(key)
        u.SystemLibrary.collect_garbage()
    emit('Cedar chase and impact shells ready')
