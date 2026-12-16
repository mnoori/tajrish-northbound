"""Unreal Editor authoring session. Native UE5.9 MetaHuman assets live in a separate project.
Only an explicit 'epic' step invokes the authenticated Unreal services for fictional assets."""
import os,json
from pathlib import Path
import unreal as u
base=Path(os.environ['TAJRISH_SRC'])
build=base/'_work'/'Characters';build.mkdir(exist_ok=True)
jobs=os.environ.get('TAJRISH_LAB','').split(',')
assets=u.EditorAssetLibrary
def say(*a):u.log('TJ - '+' '.join(map(str,a)))
say(u.SystemLibrary.get_engine_version())
if not hasattr(u,'MetaHumanCharacterEditorSubsystem'):raise RuntimeError('MetaHuman plugin is unavailable in this editor')
service=u.get_editor_subsystem(u.MetaHumanCharacterEditorSubsystem)
if not service:raise RuntimeError('No MetaHuman editing subsystem')
def source(tag):return '/MetaHumanCharacter/Optional/Presets/'+tag
def inspect():
    t=u.load_asset(source('Jelena'))
    if not t:raise RuntimeError('no preset')
    say('preset',t.get_class().get_name())
    out={}
    for label,x in [('sub',service),('char',t),('library',u.MetaHumanCharacterExportBlueprintLibrary)]:
        out[label]={s:str(getattr(getattr(x,s,None),'__doc__',''))[:860] for s in dir(x) if not s.startswith('_')}
    for name in ['skin_settings','eyes_settings','makeup_settings','body_settings','face_settings','head_model_settings']:
        try: out[name]=str(t.get_editor_property(name))
        except: pass
    (build/'api.json').write_text(json.dumps(out,indent=1))
    say('api written')
    if not service.try_add_object_to_edit(t):
        say('cannot start local edit')
        return
    try:
        landmarks=service.get_face_landmarks(t)
        say('landmarks',len(landmarks))
        (build/'initial.json').write_text(json.dumps([(v.x,v.y,v.z) for v in landmarks]))
    finally:service.remove_object_to_edit(t)
    say('local edit closed')
if 'inspect' in jobs:inspect()
def study(tag):
    file=build/(tag+'.json')
    if file.exists():return json.loads(file.read_text())
    src=u.load_asset(source(tag))
    if not src or not service.try_add_object_to_edit(src):raise RuntimeError('cannot inspect '+tag)
    try:
        params=list(service.get_face_model_coefficients(src))
        lm=[(v.x,v.y,v.z) for v in service.get_face_landmarks(src)]
        data=dict(name=tag,face=params,points=lm,skin=src.skin_settings.export_text(),eyes=src.eyes_settings.export_text(),makeup=src.makeup_settings.export_text(),body=str(src.fixed_body_type),collection=str(src.internal_collection.default_instance))
        say(tag,len(params),'height',round(max(p[2] for p in lm),1),str(src.skin_settings.skin)[:160])
        file.write_text(json.dumps(data,indent=1))
        return data
    finally:service.remove_object_to_edit(src)
if 'study' in jobs:
    for tag in ['Jelena','Asha','Vivian','Ada','Celeste','Dominic','Mateo','Mikel','Lorenzo','Sunita','Grace','Trey','Victor']:
        study(tag)
        u.SystemLibrary.collect_garbage()
    say('studies complete')

# Adult original cast. Use a subspace blend instead of retargeting another actor's likeness.
models={
    'Laleh': ('Jelena', {'Jelena':.38,'Sunita':.248,'Vivian':.135,'Celeste':.157,'Asha':.08}, (.374,.525,.947)),
    'Roham': ('Lorenzo',{'Lorenzo':.431,'Victor':.236,'Jelena':.089,'Sunita':.087,'Dominic':.157},(.447,.526,1.01))}
# Distinct, fictional adult residents. Names are production shorthand.
resident_palette=[
 ('Kamran',{'Walter':.54,'Lorenzo':.31,'Trey':.15},.41,.573,1.042),
 ('Darya',{'Jelena':.43,'Vivian':.29,'Sunita':.22,'Grace':.06},.288,.498,.966),
 ('Arvin',{'Victor':.38,'Lorenzo':.28,'Mateo':.19,'Jorge':.15},.479,.631,.982),
 ('Zahra',{'Sunita':.414,'Grace':.385,'Asha':.201},.528,.594,.982),
 ('Hamed',{'Dominic':.39,'Victor':.246,'Jorge':.234,'Trey':.13},.519,.476,1.041),
 ('Niki',{'Celeste':.53,'Asha':.254,'Vivian':.216},.34,.398,.944),
 ('Ahmad',{'Jorge':.364,'Walter':.29,'Mateo':.211,'Lorenzo':.135},.46,.617,.945),
 ('Simin',{'Grace':.502,'Etta':.289,'Sunita':.209},.37,.474,1.036),
 ('Pouya',{'Mateo':.39,'Trey':.19,'Dominic':.22,'Victor':.2},.541,.714,.981),
 ('Farnaz',{'Vivian':.49,'Jelena':.202,'Asha':.228,'Sunita':.08},.376,.536,1.02),
 ('Kaveh',{'Trey':.449,'Lorenzo':.244,'Jorge':.224,'Dominic':.083},.423,.609,.975),
 ('Yas',{'Asha':.325,'Jelena':.308,'Celeste':.29,'Grace':.077},.407,.342,.968)]
localsInOrder=[s[0] for s in resident_palette]
for alias,expr,U,V,rough in resident_palette:
    models[alias]=(next(iter(expr)),expr,(U,V,rough))
def shape(actor,tag):
    _,blend,palette=models[tag]
    refs={k:study(k) for k in blend}
    n=len(refs[next(iter(refs))]['face'])
    coeffs=[sum(refs[k]['face'][i]*w for k,w in blend.items()) for i in range(n)]
    service.set_face_model_coefficients(actor,coeffs)
    local=tag in localsInOrder
    female=tag=='Laleh' or (local and localsInOrder.index(tag)%2==1)
    # Geometric adjustments given in centimetres. Taper, raised outer canthi, fuller lower lip,
    # siblings share a slight convexity to the bridge. Preserve natural L/R asymmetry.
    targets={18:(.085,.02,.095),22:(-.085,.023,.116),20:(.026,.002,.038),44:(-.026,.002,.044),
        26:(.086,.021,.072),10:(-.086,.021,.061),25:(.018,.047,.08),78:(-.018,.047,.102),
        64:(-.014,.106,-.012),6:(.00,.104,.0),65:(.0,.055,-.008),45:(-.08,.008,.043),67:(.08,.0,.044),
        11:(.097,.013,.053),17:(-.097,.009,.07),5:(0.,.104,-.042),1:(.121,.02,.023),28:(-.121,.018,.035),
        2:(.122,.008,.019),29:(-.122,.017,.019),23:(.012,.073,.089),66:(-.012,.073,.082),62:(0.,.047,.063)} if female else {
        64:(.02,.175,.0),6:(0.,.127,.0),1:(-.085,0.,-.061),28:(.084,.0,-.065),3:(-.076,.04,-.024),30:(.081,.053,-.024),
        41:(.091,.033,.0),58:(-.069,.029,.015),17:(-.05,-.01,.027),11:(.045,-.02,.038),62:(0.,.099,-.05)}
    if local:
        import random
        rng=random.Random(820+localsInOrder.index(tag))
        targets={k:[a*rng.uniform(-.5,1.3) for a in v] for k,v in targets.items()}
        targets[6]=(.0,rng.uniform(.029,.214),rng.uniform(-.066,.052))
    service.translate_face_landmarks(actor,list(targets),[u.Vector(*v) for v in targets.values()])
    service.commit_face_state(actor)
    s=actor.skin_settings
    subskin=s.skin;subskin.u,subskin.v,subskin.roughness=palette;subskin.show_top_underwear=True
    s.skin=subskin
    if female:
        freckles=s.freckles
        freckles.density=.136;freckles.strength=.197;freckles.tone_shift=.389
        s.freckles=freckles
    service.commit_skin_settings(actor,s)
    eyes=actor.eyes_settings
    for side in ['eye_left','eye_right']:
        eye=getattr(eyes,side)
        iris=eye.iris
        iris.primary_color_u=.799 if female else .862
        iris.primary_color_v=.232 if female else .382
        iris.secondary_color_u=.947 if female else .827
        iris.secondary_color_v=.492 if female else .580
        iris.color_blend=.448;iris.limbal_ring_size=.621
        eye.iris=iris
        setattr(eyes,side,eye)
    service.commit_eyes_settings(actor,eyes)
    if female and not local:
        settings=u.MetaHumanCharacterMakeupSettings()
        blush=u.MetaHumanCharacterBlushMakeupProperties()
        blush.type=u.MetaHumanCharacterBlushMakeupType.HIGH_CURVE
        blush.color=u.LinearColor(.571,.085,.056,1.)
        blush.intensity=.072;blush.roughness=.53
        liner=u.MetaHumanCharacterEyeMakeupProperties()
        liner.type=u.MetaHumanCharacterEyeMakeupType.DRAMATIC_SMUDGE
        liner.primary_color=u.LinearColor(.021,.009,.003,1.)
        liner.secondary_color=u.LinearColor(.172,.064,.027,1.)
        liner.opacity=.254;liner.metalness=.01
        lips=u.MetaHumanCharacterLipsMakeupProperties()
        lips.type=u.MetaHumanCharacterLipsMakeupType.HOLLYWOOD
        lips.color=u.LinearColor(.35,.036,.035,1.)
        lips.opacity=.39;lips.metalness=.013;lips.roughness=.304
        settings.lips=lips;settings.eyes=liner;settings.blush=blush
        service.commit_makeup_settings(actor,settings)
    points=[(v.x,v.y,v.z) for v in service.get_face_landmarks(actor)]
    (build/(tag+'.points.json')).write_text(json.dumps(points))
    say('new shape',tag,'highest landmark',round(max(p[2] for p in points),2))
def save(actor):
    if not assets.save_loaded_asset(actor,False):raise RuntimeError('cannot save '+str(actor))
    say('saved',actor.get_path_name())
def cloud(actor):
    param=u.MetaHumanCharacterAutoRiggingRequestParams()
    param.blocking=True;param.report_progress=False
    param.rig_type=u.MetaHumanRigType.JOINTS_AND_BLEND_SHAPES
    say('begin approved rig',actor.get_name())
    service.request_auto_rigging(actor,param)
    say('returned from rig',actor.get_name())
    save(actor)
    texture_sources(actor)
def texture_sources(actor):
    if 'cinema' in jobs:
        skin=actor.skin_settings
        resolutions=skin.desired_texture_sources_resolutions
        enum=type(resolutions.face_albedo)
        choices={name.replace('_','').lower():getattr(enum,name) for name in dir(enum) if name.lower().startswith('res')}
        say('settings',list(choices))
        size='res4k' if 'co-stars' in jobs else 'res8k'
        resolutions.face_albedo=choices[size]
        resolutions.face_normal=choices[size]
        resolutions.face_cavity=choices['res2k' if 'co-stars' in jobs else 'res4k']
        skin.desired_texture_sources_resolutions=resolutions
        service.commit_skin_settings(actor,skin)
    if not actor.has_high_resolution_textures or 'cinema' in jobs:
        param=u.MetaHumanCharacterTextureRequestParams()
        param.blocking=True;param.report_progress=False
        service.request_texture_sources(actor,param)
        save(actor)
    say('ready',actor.has_high_resolution_textures,service.can_build_meta_human(actor))
def preview(actor,tag):
    """Write only the character's already serialized maps through the project editor module."""
    say('maps written',tag,u.PortraitMaps.write_local_skin(actor,str(build)))
def session(tag):
    basis=models[tag][0]
    path='/Game/Characters/'+tag
    if (Path(u.Paths.project_content_dir())/'Characters'/(tag+'.uasset')).is_file() or assets.does_asset_exist(path):
        actor=u.load_asset(path)
    else:
        actor=u.AssetToolsHelpers.get_asset_tools().duplicate_asset(tag,'/Game/Characters',u.load_asset(source(basis)))
    if not actor:raise RuntimeError('no working character')
    if not service.try_add_object_to_edit(actor):raise RuntimeError('cannot start')
    try:
        if 'design' in jobs or ('form' in jobs and not (build/(tag+'.points.json')).is_file()):
            shape(actor,tag)
            save(actor)
        if 'epic' in jobs:cloud(actor)
        elif 'cinema' in jobs:texture_sources(actor)
        if 'preview' in jobs:preview(actor,tag)
        if 'sources' in jobs:
            if not actor.has_high_resolution_textures:raise RuntimeError('need high resolution first')
            directory=build/'Performances'/tag
            directory.mkdir(parents=True,exist_ok=True)
            count=u.PortraitMaps.write_local_skin(actor,str(directory))
            say('skin files',tag,count)
            if not service.can_build_meta_human(actor,True):raise RuntimeError('incomplete rig')
            dna=u.MetaHumanDNAExportParams()
            dna.external_path=str(directory)
            dna.dna_head=True;dna.dna_body=False
            u.MetaHumanCharacterExportBlueprintLibrary.export_dna(actor,dna)
            say('DNA files',tag,[str(f.name) for f in directory.rglob('*.dna')])
        if 'ensemble' in jobs:
            if not service.can_build_meta_human(actor,True):raise RuntimeError('incomplete rig')
            config=u.MetaHumanCharacterEditorBuildParameters()
            config.pipeline_type=u.MetaHumanDefaultPipelineType.OPTIMIZED
            config.pipeline_quality=u.MetaHumanQualityLevel.HIGH
            config.absolute_build_path='/Game/MetaHumans'
            config.common_folder_path='/Game/MetaHumans/Common'
            config.enable_wardrobe_item_validation=False
            say('assembling',tag)
            service.build_meta_human(character=actor,params=config)
            say('assembly done',tag)
        if 'form' in jobs:
            geo=u.MetaHumanGeometryExportParams()
            geo.project_path='/Game/Sculptures'
            geo.head_skeletal_mesh=True
            geo.body_skeletal_mesh=tag not in localsInOrder
            geo.full_body_skeletal_mesh=False
            geo.overwrite_existing_assets=True
            u.MetaHumanCharacterExportBlueprintLibrary.export_geometry(actor,geo)
            for postfix in ('_Head','_Body'):
                mesh=u.load_asset(geo.project_path+'/'+tag+postfix)
                if mesh:
                    save(mesh)
                    say('parts',[(str(m.material_slot_name),str(m.material_interface.get_name()) if m.material_interface else '') for m in mesh.materials][:15])
            (build/(tag+'.wardrobe.txt')).write_text(str([k for k in dir(actor.internal_collection.default_instance) if k[0]!='_'])+'\n'+str(actor.synthesized_face_textures)[:1210]+'\n'+str(actor.synthesized_face_textures_info)[:1100])
            say('sculpture complete')
    finally:service.remove_object_to_edit(actor)
for who in models:
    if who in jobs and who not in localsInOrder:session(who)

# Only specifically named members of the fictional cast may go to the rig service.
# This path never creates a likeness, re-designs a character or exports body geometry.
if 'co-stars' in jobs:
    assert not {'design','form','residents','everyone','ensemble'}.intersection(jobs)
    selected=[who for who in localsInOrder if who in jobs]
    assert len(selected)==1
    assert (Path(u.Paths.project_content_dir())/'Characters'/(selected[0]+'.uasset')).is_file()
    session(selected[0])

def topology():
    x=u.DynamicMesh()
    out={}
    for k in ['DynamicMesh','GeometryScriptLibrary_StaticMeshFunctions','GeometryScript_CopyMeshFromAssetOptions','GeometryScriptMeshReadLOD','GeometryScriptLODType','AssetExportTask','FbxExportOption']:
        z=getattr(u,k,None)
        out[k]={m:str(getattr(getattr(z,m,None),'__doc__',''))[:1200] for m in dir(z) if not m.startswith('_')}
    out['u']=[s for s in dir(u) if 'GeometryScript' in s or 'ExporterFBX' in s]
    (build/'geometry.json').write_text(json.dumps(out))
    say('topology library loaded')
def fbx(tag):
    for kind in (('Head',) if tag in localsInOrder else ('Head','Body')):
        mesh=u.load_asset('/Game/Sculptures/'+tag+'_'+kind)
        assert mesh
        out=build/(tag+'_'+kind+'.fbx')
        ex=u.AssetExportTask()
        ex.object=mesh
        ex.filename=str(out)
        ex.automated=True;ex.prompt=False
        ex.replace_identical=True
        ex.exporter=u.SkeletalMeshExporterFBX()
        options=u.FbxExportOption()
        for name,value in [('ascii',True),('level_of_detail',False),('collision',False),('export_morph_targets',False),('export_preview_mesh',False)]:
            try:options.set_editor_property(name,value)
            except:pass
        ex.options=options
        done=u.Exporter.run_asset_export_task(ex)
        say('fbx',kind,done,out.stat().st_size if out.is_file() else 'missing')
if 'topology' in jobs:topology()
if 'plates' in jobs:
    for char in ('Laleh','Roham'):fbx(char)
def curves(package):
    family=package.split('_')[0]
    if family=='Beard':family='Beards'
    if family=='Mustache':family='Mustaches'
    src='/MetaHumanCharacter/Optional/Grooms/GroomAssets/'+family+'/'+package+'/'
    for tail in ('','_baked'):
        name=src+package+tail
        mesh=u.load_asset(name)
        if mesh:
            say('hair',package,mesh.get_name(),u.PortraitMaps.read_groom_curves(mesh,str(build)))
            return
    say('no groom',src)
if 'cuts' in jobs:
    for name in jobs:
        if '_' in name:curves(name)

def appearanceMap(slot,name):
    src=u.load_asset('/MetaHumanCharacter/Lookdev_UHM/'+slot+'/Textures/T_'+name)
    if not src:raise RuntimeError('No map '+name)
    folder='/Game/Tehran/Textures'
    key='T_Performer'+name
    assets.make_directory(folder)
    path=folder+'/'+key
    already=Path(u.Paths.project_content_dir())/'Tehran'/'Textures'/(key+'.uasset')
    texture=u.load_asset(path) if already.is_file() else u.AssetToolsHelpers.get_asset_tools().duplicate_asset(key,folder,src)
    if not texture:raise RuntimeError('Duplicate failed '+name)
    save(texture)
    say('map',key,texture.blueprint_get_size_x(),texture.get_editor_property('srgb'),texture.get_editor_property('compression_settings'))
    if name in ('Iris001_01_D','Teeth_BaseColor'):
        output=build/(name+'.png')
        export=u.AssetExportTask()
        export.object=texture;export.filename=str(output)
        export.automated=True;export.prompt=False;export.replace_identical=True
        if hasattr(u,'TextureExporterPNG'):export.exporter=u.TextureExporterPNG()
        say('appearance',name,u.Exporter.run_asset_export_task(export))
if 'appearance' in jobs:
    for key in ['Eye.Iris001_01_D','Eye.EyeSclera_D','Teeth.Teeth_BaseColor','Teeth.Teeth_Normal','Skin.SkinMicro3_N']:
        appearanceMap(*key.split('.'))
if 'residents' in jobs:
    assert 'epic' not in jobs
    for who in localsInOrder:
        if 'everyone' not in jobs and who not in jobs:continue
        if (build/(who+'_Head.fbx')).exists() and (build/(who+'_Basecolor.png')).exists() and 'design' not in jobs:continue
        say('working on',who)
        session(who)
        fbx(who)
        u.SystemLibrary.collect_garbage()
    say('locals complete')

# For efficient real-time close and middle distance silhouettes.
def print_cards(package):
    family={'Beard':'Beards','Mustache':'Mustaches'}.get(package.split('_')[0],package.split('_')[0])
    src='/MetaHumanCharacter/Optional/Grooms/GroomAssets/'+family+'/'+package+'/'
    path=src+package
    deck=build/'Cards'
    deck.mkdir(exist_ok=True)
    def existing(opts):
        for suffix in opts:
            disk=Path(os.environ['TAJRISH_ENGINE'])/'Engine/Plugins/MetaHuman/MetaHumanCharacter/Content/Optional/Grooms/GroomAssets'/family/package/(package+suffix+'.uasset')
            if disk.is_file():return u.load_asset(path+suffix)
        return None
    source=existing(['_RootUVSeedCoverage','_RooUVSeedCoverage'])
    if not source:
        say('Coverage missing',package,family)
        return
    target='/Game/Tehran/Textures'
    name='T_Satin_'+package
    storage=Path(u.Paths.project_content_dir())/'Tehran'/'Textures'/(name+'.uasset')
    tex=u.load_asset(target+'/'+name) if storage.is_file() else u.AssetToolsHelpers.get_asset_tools().duplicate_asset(name,target,source)
    tex.set_editor_property('max_texture_size',2048)
    tex.set_editor_property('srgb',False)
    tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
    tex.set_editor_property('compression_no_alpha',False)
    save(tex)
    say('card stock',package,tex.blueprint_get_size_x())
    for i in range(8):
        opt=lambda n:'_CardsMesh_Group%d_LOD%d'%(i,n)
        coarse=existing([opt(k) for k in (3,4,2,1,0)])
        if not coarse:break
        for slot,mesh in [('Med',coarse),('Full',existing([opt(k) for k in (0,1,2,3,4)]))]:
            out=deck/(package+'_'+slot+'_%d.fbx'%i)
            if out.is_file() and 'again' not in jobs:continue
            ex=u.AssetExportTask()
            ex.object=mesh
            ex.filename=str(out)
            ex.automated=True;ex.prompt=False;ex.replace_identical=True
            ex.exporter=u.StaticMeshExporterFBX()
            options=u.FbxExportOption()
            for label,value in [('ascii',True),('level_of_detail',False),('collision',False),('vertex_color',True)]:
                try:options.set_editor_property(label,value)
                except:pass
            ex.options=options
            ok=u.Exporter.run_asset_export_task(ex)
            say('surface',out.name,ok,out.stat().st_size if ok else 0)
    if 'guide' in jobs and not (build/(package+'.curves')).is_file():curves(package)
if 'stock' in jobs:
    for name in jobs:
        if '_' in name:
            print_cards(name)
            u.SystemLibrary.collect_garbage()
    say('all cards complete')

if 'expression' in jobs:
    for role in ('Laleh','Roham',*localsInOrder):
        if role.lower() not in jobs:continue
        output=build/'Performances'/role
        n=u.PortraitMaps.bake_expressions(str(output),role)
        say('expression count',role,n)
        if n<=0:raise ValueError('expression bake '+role+' '+str(n))
