"""Run with Tools/Editor.ps1 Bake [all|textures|surfaces|signs|objects|audio|obj_...]."""
from pathlib import Path
import sys, os, unreal as u, json, hashlib
root=Path(__file__).resolve().parents[1]; art=root/'Art'
tools=u.AssetToolsHelpers.get_asset_tools()
ed=u.EditorAssetLibrary
ml=u.MaterialEditingLibrary
jobs=os.getenv('TAJRISH_JOB','all').split(',')
if jobs==['']:jobs=['all']
def run(k):return k in jobs or 'all' in jobs
def use(path):
    a=ed.load_asset(path)
    if not a:raise ValueError(f'Missing {path}')
    return a
texDir='/Game/Tehran/Textures'
matDir='/Game/Tehran/Materials'
songDir='/Game/Tehran/Audio'
pathcache=root/'_work'/'asset-stamps.json'
pathcache.parent.mkdir(exist_ok=True)
cache=json.loads(pathcache.read_text()) if pathcache.is_file() else {}
def stamp():
    pathcache.write_text(json.dumps(cache,indent=1))
def digest(file):return hashlib.sha256(file.read_bytes()).hexdigest()
def emit(tag):u.log('TJ >> '+str(tag))
def props(o,**p):
    for k,v in p.items():o.set_editor_property(k,v)
    return o
def imp(file,name,config='base',force=False):
    is_audio=config=='audio'
    folder=songDir if is_audio else texDir
    path=folder+'/'+name
    mipped=config in ('label','foliage')
    h=digest(file)+config+('_stream2' if mipped else '')+('_swatch2' if config=='loomD' and name=='T_Summer_D' else '')
    if not force and cache.get(path)==h and ed.does_asset_exist(path):return
    emit('Import '+name)
    t=props(u.AssetImportTask(),filename=str(file),destination_path=folder,destination_name=name,
        automated=True,replace_existing=True,replace_existing_settings=True,save=False)
    if not is_audio:props(t,factory=u.TextureFactory())
    tools.import_asset_tasks([t])
    objs=t.get_objects()
    if len(objs)<1:raise ValueError(str(file))
    obj=objs[0]
    if obj.get_name()!=name:
        if not ed.rename_loaded_asset(obj,path):raise ValueError('rename failed: '+name+' '+obj.get_path_name())
    if not is_audio:
        TC=u.TextureCompressionSettings
        if config=='table':
            raw=next(getattr(TC,t) for t in dir(TC) if t.lower().replace('_','')=='tcvectordisplacementmap')
            props(obj,srgb=False,compression_settings=raw,never_stream=True,
                mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,filter=u.TextureFilter.TF_NEAREST,
                max_texture_size=4096)
        elif config.startswith('loom'):
            mode=config[-1]
            enum={ 'A':TC.TC_MASKS, 'N':TC.TC_NORMALMAP, 'D':TC.TC_BC7 }[mode]
            props(obj,compression_settings=enum,flip_green_channel=False,never_stream=False,
                  power_of_two_mode=u.TexturePowerOfTwoSetting.RESIZE_TO_SPECIFIC_RESOLUTION,
                  resize_during_build_x=1024,resize_during_build_y=1024,
                  mip_gen_settings=u.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP)
            # UE may detect a blue-grey linen scan as a normal map at import.
            # Apply sRGB after that compression mode has been replaced.
            props(obj,srgb=mode=='D')
            if bool(obj.get_editor_property('srgb'))!=(mode=='D'):raise ValueError('Colour space for '+name)
        elif config in ('complexion','dermis'):
            id='character' if config=='complexion' else 'characternormalmap'
            group=next(getattr(u.TextureGroup,x) for x in dir(u.TextureGroup) if x.lower().replace('_','').replace('texturegroup','')==id)
            props(obj,srgb=config=='complexion',compression_settings=TC.TC_BC7 if config=='complexion' else TC.TC_NORMALMAP,
                flip_green_channel=False,never_stream=False,max_texture_size=8192,
                lod_group=group,
                mip_gen_settings=u.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP)
        elif config=='normal':props(obj,srgb=False,compression_settings=TC.TC_NORMALMAP,flip_green_channel=False)
        elif config=='masks':props(obj,srgb=False,compression_settings=TC.TC_MASKS)
        elif config=='sky':
            props(obj,srgb=False,compression_settings=TC.TC_HDR_COMPRESSED,max_texture_size=1024)
        elif config=='linear':props(obj,srgb=False,compression_settings=TC.TC_DEFAULT)
        elif config=='ui':
            props(obj,srgb=True,compression_settings=TC.TC_EDITOR_ICON,never_stream=True,mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        else:
            props(obj,srgb=True,compression_settings=TC.TC_DEFAULT)
            if mipped:
                # Preserve UV extents and use Unreal's regular texture build path for non-power-of-two art.
                props(obj,never_stream=True,power_of_two_mode=u.TexturePowerOfTwoSetting.STRETCH_TO_POWER_OF_TWO,
                    mip_gen_settings=u.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP)
    if not ed.save_loaded_asset(obj,False):raise ValueError('could not save '+name)
    cache[path]=h;stamp()
def node(kind,x=-650,y=0,**pr):return props(ml.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y),**pr)
def link(a,b,iname='',oname=''):
    if isinstance(a,tuple):a,oname=a
    if not ml.connect_material_expressions(a,oname,b,iname):raise ValueError('Link '+a.get_name()+' '+oname+' to '+b.get_name()+' '+iname)
    return b
def pin(a,name,out=''):
    if isinstance(a,tuple):a,out=a
    if not ml.connect_material_property(a,out,getattr(u.MaterialProperty,'MP_'+name)):raise ValueError('Output '+a.get_name()+' '+name)
def param(k,d):return node('ScalarParameter',parameter_name=k,default_value=d)
def vparam(k,t):return node('VectorParameter',parameter_name=k,default_value=u.LinearColor(*t))
def calc(kind,a,b):
    out=node(kind)
    link(const(a) if isinstance(a,(float,int)) else a,out,'A')
    link(const(b) if isinstance(b,(float,int)) else b,out,'B')
    return out
def const(v):return node('Constant',r=float(v))
def mul(a,b):return calc('Multiply',a,b)
def add(a,b):return calc('Add',a,b)
def sub(a,b):return calc('Subtract',a,b)
def vec(r,g,b):return node('Constant3Vector',constant=u.LinearColor(r,g,b,1.))
def hlsl(code,num=3,**params):
    expr=node('Custom',code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(num)),inputs=[props(u.CustomInput(),input_name=k) for k in params])
    for k,v in params.items():link(v,expr,k)
    return expr
def sample(k,mode='COLOR',uv=None,obj=False):
    s=node('TextureObject' if obj else 'TextureSample',texture=use(texDir+'/T_'+k),sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+mode))
    if uv is not None:link(uv,s,'UVs')
    return s
def begin(name,two=False,lit=True,mask=False,glass=False,sky=False,foliage=False,ism=True):
    global mat,vc,c,alpha
    emit('Material '+name)
    path=matDir+'/M_'+name
    if ed.does_asset_exist(path):
        mat=use(path); ml.delete_all_material_expressions(mat)
    else:mat=tools.create_asset('M_'+name,matDir,u.Material,u.MaterialFactoryNew())
    modes=u.MaterialShadingModel
    props(mat,two_sided=two,blend_mode=(u.BlendMode.BLEND_MASKED if mask else u.BlendMode.BLEND_TRANSLUCENT if glass else u.BlendMode.BLEND_OPAQUE),
        shading_model=(modes.MSM_TWO_SIDED_FOLIAGE if foliage else modes.MSM_DEFAULT_LIT if lit else modes.MSM_UNLIT))
    if mask:props(mat,opacity_mask_clip_value=.35)
    if sky:props(mat,is_sky=True)
    if ism:ml.set_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    vc=node('VertexColor'); alpha=(vc,'A')
    c=link(vc,node('Power',const_exponent=2.2),'Base')
def finish():
    ml.layout_material_expressions(mat)
    if 'render' in jobs:ml.recompile_material(mat)
    if not ed.save_loaded_asset(mat,False):raise ValueError(mat.get_name())
def city_value(k):
    """One world-instance clock for the road, the shops and the hillside."""
    path=matDir+'/TehranLight'
    if ed.does_asset_exist(path):
        clock=use(path)
    else:
        factory=u.MaterialParameterCollectionFactoryNew()
        clock=tools.create_asset('TehranLight',matDir,u.MaterialParameterCollection,factory)
    wanted=('BlueHour','Wetness','Sunrise')
    actual=[str(v.get_editor_property('parameter_name')) for v in clock.get_editor_property('scalar_parameters')]
    if actual!=list(wanted):
        if actual:raise ValueError('Unknown collection layout '+str(actual))
        vals=[props(u.CollectionScalarParameter(),parameter_name=t,default_value=0.) for t in wanted]
        props(clock,scalar_parameters=vals)
        if not ed.save_loaded_asset(clock,False):raise ValueError('Cannot save illumination collection')
    assert k in wanted
    return node('CollectionParameter',collection=clock,parameter_name=k)
def pbr(name):
    begin(name)
    base=sample(name+'_D')
    normal=sample(name+'_N','NORMAL')
    arm=sample(name+'_A','MASKS')
    ao,rough=(arm,'R'),(arm,'G')
    k=1.05 if name not in ['Road','Tar','Walk','Hills','Soil'] else .80
    if name=='Bark':k=1.44
    if name in ['Road','Tar']:
        # Slightly rain polished. Larger scale patchiness softens repetition of a three metre scan.
        coord=node('TextureCoordinate')
        d=sample('Dust_D',uv=mul(coord,.34))
        variation=add(.70,mul(d,1.08))
        shade=mul(variation,mul(c,base))
        wet=add(.16,mul((d,'R'),.92))
        # The water film sits in broad low sections. The two sampling grids are
        # aligned to city coordinates across cracks, separate objects and LODs.
        position=node('WorldPosition')
        puddle=sample('Dust_D',uv=hlsl('return P.xy*float2(.00042,.00051);',2,P=position))
        ripple=sample('Dust_D',uv=hlsl('return float2(P.y+.61*P.x,P.x-.61*P.y)*.00211;',2,P=position))
        rain=hlsl('''float level=.809*G.r+.191*R.g;
float low=1.-smoothstep(.151,.272,level);
return saturate(W)*(.39+.61*low);''',1,G=puddle,R=ripple,W=city_value('Wetness'))
        untreated=mul(wet,add(.6,mul(rough,.40)))
        pin(hlsl('return lerp(R,.078+.026*G.r,W);',1,R=untreated,G=ripple,W=rain),'ROUGHNESS')
        pin(mul(mul(shade,k),sub(1.,mul(rain,.44))),'BASE_COLOR')
        pin(sub(.68,mul(rain,.26)),'SPECULAR')
        normal=hlsl('return normalize(lerp(N,float3(.0,.0,1.),.936*W*W));',N=normal,W=rain)
    else:
        pin(mul(k,mul(c,base)),'BASE_COLOR')
        pin(mul(rough,alpha),'ROUGHNESS')
    pin(ao,'AMBIENT_OCCLUSION')
    pin(normal,'NORMAL')
    finish()
def basic():
    for key,rough,metal in (('Solid',.68,0),('Chrome',.22,.86),('Metal',.4,.65),('Car',.185,.32),('Rubber',.84,.04),('DarkGlass',.125,.56),('Wet',.105,.30),('Skin',.70,.0),('Silk',.48,.05)):
        begin(key,two=key in ['Silk','Solid'])
        pin(c,'BASE_COLOR')
        pin(mul(rough,alpha),'ROUGHNESS')
        if metal:pin(const(metal),'METALLIC')
        if key=='Car':pin(const(.72),'SPECULAR')
        if key=='DarkGlass':
            pin(mul(c,.09),'EMISSIVE_COLOR')
        finish()
    for name,bright in (('Light',3.7),('Sign',1.25),('Fire',15),('White',.75)):
        begin(name,two=True,lit=False)
        pin(mul(bright,mul(c,alpha)),'EMISSIVE_COLOR')
        finish()
    begin('Glass',two=True,glass=True)
    pin(c,'BASE_COLOR'); pin(const(.075),'ROUGHNESS'); pin(mul(c,.24),'EMISSIVE_COLOR')
    fres=node('Fresnel',exponent=3.4,base_reflect_fraction=.01)
    pin(add(mul(fres,.42),alpha),'OPACITY')
    finish()
    begin('Shadow',two=True,lit=False,glass=True)
    pin(c,'EMISSIVE_COLOR')
    pin(mul(alpha,hlsl('float2 p = 2*TC-1; float a=saturate(1-dot(p,p)); return pow(a,2.0);',1,TC=node('TextureCoordinate'))),'OPACITY')
    finish()
def foliage():
    begin('Leaves',two=True,mask=True,foliage=True)
    sampleLeaf=sample('Plane')
    leaf=hlsl('''float3 b=Leaf*Tint;
    float grey=dot(b,float3(.3,.58,.12));
    float3 toned=lerp(b,grey.xxx,.34)*float3(.946,.782,.947);
    return toned*(1.-.248*smoothstep(.03,.213,grey));''',Leaf=sampleLeaf,Tint=c)
    pin(leaf,'BASE_COLOR')
    pin(mul(leaf,.428),'SUBSURFACE_COLOR')
    pin((sampleLeaf,'A'),'OPACITY_MASK')
    pin(const(.39),'OPACITY')
    pin(const(.58),'ROUGHNESS')
    pin(const(.24),'SPECULAR')
    pin(hlsl('float wave = 1.65*sin(WP.x*.0072+WP.z*.0055+Sec*1.8)+.85*sin(WP.y*.012+Sec*3.7); return float3(.42,1.,.36)*wave*saturate(1.-TC.y);',WP=node('WorldPosition'),Sec=node('Time'),TC=node('TextureCoordinate')),'WORLD_POSITION_OFFSET')
    finish()
def bake_objects():
    P=root/'_work'/'Objects'
    table=P.glob('*.tj')
    for i,f in enumerate(sorted(table)):
        key='obj_'+f.stem
        if not run('objects') and key not in jobs:continue
        # A level stack stays valid only for the exact detailed input mesh.
        # A fresh authoring pass falls back to full geometry until Levels.py runs again.
        sha=digest(f)
        bands=P.parent/'Levels'/f.name
        if bands.exists() and bands.with_suffix('.sha').is_file() and bands.with_suffix('.sha').read_text().strip()==hashlib.sha256(f.read_bytes()).hexdigest():
            f=bands
            sha=digest(f)+'_bands2'
        # Shoes are cut on a true plane, independent of the source last.
        shell=P.parent/'Fitted'/f.name
        if shell.is_file() and shell.with_suffix('.sha').is_file():
            if shell.with_suffix('.sha').read_text().strip()==hashlib.sha256(f.read_bytes()).hexdigest():
                f=shell
                sha=digest(f)+'_finish'
            else:emit('Stale wardrobe fit for '+f.stem+' - rerun Tailor.py')
        atelier=P.parent/'Wardrobe'/f.name
        if atelier.is_file() and atelier.with_suffix('.sha').is_file():
            if atelier.with_suffix('.sha').read_text().strip()==digest(f):
                f=atelier
                sha=digest(f)+'_cloth'
            else:emit('Stale costume for '+f.stem+' - rerun Dressmaker.py')
        couture=P.parent/'Couture'/f.name
        if couture.is_file() and couture.with_suffix('.sha').is_file():
            if couture.with_suffix('.sha').read_text().strip()==digest(f):
                f=couture
                sha=digest(f)+'_embroidered'
            else:emit('Outdated sleeve for '+f.stem+' - rerun Shamseh.py')
        talking=P.parent/'Oratory'/f.name
        if talking.is_file() and talking.with_suffix('.sha').is_file():
            if talking.with_suffix('.sha').read_text().strip()==digest(f):
                f=talking
                sha=digest(f)+'_spoken'
            else:emit('Stale speech mesh for '+f.stem+' - rerun Syllables.py fits')
        grasp=P.parent/'RainGloves'/f.name
        if grasp.is_file() and grasp.with_suffix('.sha').is_file():
            if grasp.with_suffix('.sha').read_text().strip()==digest(f):
                f=grasp
                sha=digest(f)+'_hinge'
            else:emit('Stale grip for '+f.stem+' - rerun Chatr.py')
        if f.stem.startswith('Local'):sha+='_manual_v1'
        if cache.get(key)==sha and (root/'Content'/'Tehran'/'Objects'/(f.stem+'.uasset')).is_file():continue
        emit('Building '+f.stem+' '+str(f.stat().st_size))
        if not u.StreetBaker.import_street_mesh(str(f),f.stem):raise RuntimeError('Could not bake '+str(f))
        cache[key]=sha;stamp()
        if i%14==13:u.SystemLibrary.collect_garbage()
def main():
    scans=json.loads((art/'Scans'/'source.json').read_text(encoding='utf8'))
    if run('textures'):
        for k,rec in scans.items():
            for j,m in rec['maps'].items():
                imp(art/'Scans'/m['file'],'T_'+k+'_'+j,dict(A='masks',N='normal',D='base')[j])
        imp(art/'Original'/'Plane.png','T_Plane','foliage')
        for sk in ('Afternoon','Apricot'):
            imp(art/'Scans'/(sk+'.hdr'),'T_'+sk,'sky')
    if run('surfaces'):
        for m in scans:
            if m not in ('Twill','Loop','Summer','Jersey','Nap','Marl','Pique'):pbr(m)
    if run('pools') and not run('surfaces'):
        for m in ('Road','Tar'):pbr(m)
    if run('basic'):basic()
    if run('basic') or run('treevalue'):foliage()
    if (root/'Tools'/'Decor.py').is_file():
        exec((root/'Tools'/'Decor.py').read_text(encoding='utf8'),globals())
    if run('loom') or run('eyewear') or run('cups') or run('scale'):
        exec((root/'Tools'/'FabricLab.py').read_text(encoding='utf8'),globals())
    if run('cups'):
        exec((root/'Tools'/'Saucers.py').read_text(encoding='utf8'),globals())
    if run('scale'):
        exec((root/'Tools'/'Greengrocer.py').read_text(encoding='utf8'),globals())
    if run('contact'):
        exec((root/'Tools'/'CloseShade.py').read_text(encoding='utf8'),globals())
    if run('audio'):
        for f in sorted((art/'Audio').glob('*.wav')):imp(f,f.stem,'audio')
    if run('objects') or any(j.startswith('obj_') for j in jobs):bake_objects()
    emit('DONE')
main()
