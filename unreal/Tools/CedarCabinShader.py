"""Cook the cockpit impact shell and fracture laminate via Decor.py."""

def cedar_cabin_material():
    # Preserve the stock Persian clock. Only the radio pane uses the
    # Chenar receiver state. Zero means off, 1..10 select the live track.
    begin('CedarReceiver',two=True,lit=False,ism=False)
    uv=node('TextureCoordinate')
    clock_uv=hlsl('''float x=.344+.654*saturate((U.x-.418)/.582);
return float2(x,(U.y+clamp(floor(Z+.5),.0,3.))*.25);''',2,U=uv,Z=custom('DialHour',6,1.))
    radio_uv=hlsl('''return float2(clamp(U.x/.418,.002,.998),
    (U.y+clamp(floor(Station+.5),.0,10.))*.0625);''',2,U=uv,Station=custom('ChenarPreset',18))
    clock=sample('Timepiece',uv=clock_uv)
    tuner=sample('CedarReceiver',uv=radio_uv)
    pin(hlsl('return 1.36*lerp(Tuner,Clock,smoothstep(.401,.424,U.x));',
             Tuner=tuner,Clock=clock,U=uv),'EMISSIVE_COLOR')
    finish()

    begin('CedarCabinStar',two=True,glass=True,lit=False,ism=False)
    keys=('CrushFront','CrushRight','CrushRear','CrushLeft',
          'StrikeFront','StrikeRight','StrikeRear','StrikeLeft')
    inputs={k:custom(k,i+8) for i,k in enumerate(keys)}
    # Separate pane IDs keep the cracked glass on the struck side even
    # where the interior rake differs from the exterior greenhouse.
    p=link(node('PreSkinnedPosition'),node('VertexInterpolator'))
    n=hlsl('''return A<.16?float3(1,0,0):A<.50?float3(0,1,0):
              A<.84?float3(-1,0,0):float3(0,-1,0);''',A=alpha)
    plane=hlsl(panel_shader('Window'),4,P=p,N=n,Profile=const(0.),**inputs)
    star=hlsl(panel_shader('Fracture'),Q=hlsl('return L.xy;',2,L=plane),
              Strength=hlsl('return L.z;',1,L=plane),Seed=hlsl('return L.w;',1,L=plane),
              Radius=const(.242))
    # Keep the horizon clear. Only the reflective edges of the laminate
    # are visible from the inside, with no second tinted layer over rain.
    opacity=hlsl('''float fade=A<.16 ? 1.-smoothstep(108.3,113.9,P.z) : 1.;
return saturate(.66*S.x+.042*S.y)*fade;''',1,A=alpha,P=p,S=star)
    pin(opacity,'OPACITY')
    pin(hlsl('''return lerp(float3(.069,.072,.077),float3(.61,.66,.695),S.x)
    *(1.-.65*Night);''',S=star,Night=city_value('BlueHour')),'EMISSIVE_COLOR')
    finish()

def cedar_cabin_bake():
    directory=root/'_work'/'CedarCoach'
    source=root/'_work'/'Objects'/'Cabin.tj'
    receiver=directory/'CedarReceiver.png'
    data=json.loads((directory/'cabin.json').read_text(encoding='utf8'))
    keys=('CedarCabin','CrushCedarCabin')
    if data['exterior']!=digest(directory/'CedarRoadBody.tj') or data['input']!=digest(source) or data['receiver']!=digest(receiver) or any(
            data[k]['mesh']!=digest(directory/(k+'.tj')) for k in keys):
        raise ValueError('Stale cockpit derivative. Run CedarCabin.py.')
    imp(receiver,'T_CedarReceiver','label')
    cedar_cabin_material()
    for key in keys:
        for name in data[key]['materials']:
            if not ed.does_asset_exist(matDir+'/M_'+name):
                raise RuntimeError('Missing '+name+'. Bake cedarfinish and the default cockpit first.')
        emit('Cockpit '+key+' '+str(data[key]['triangles']))
        if not u.StreetBaker.import_street_mesh(str(directory/(key+'.tj')),key):raise RuntimeError(key)
        u.SystemLibrary.collect_garbage()
    emit('Cedar cockpit and impact shell ready')
