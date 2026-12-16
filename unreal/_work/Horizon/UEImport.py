"""Staged importer. Run only from the Studio editor after reviewing Author.py outputs."""
from pathlib import Path
import os,json,hashlib
import unreal as u

root=next(d for d in Path(__file__).resolve().parents if (d/'Tajrish.uproject').is_file())
out=root/'_work'/'Horizon'
ed=u.EditorAssetLibrary
ml=u.MaterialEditingLibrary
materials='/Game/Tehran/Materials'
meshdir='/Game/Tehran/Objects'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def material():
    # RGB, alpha and UV packing mirror the simple street surface graphs.
    # The far masonry material reads zero textures and has no static switches.
    name='M_HorizonMasonry'
    path=materials+'/'+name
    if ed.does_asset_exist(path):
        mat=ed.load_asset(path)
        ml.delete_all_material_expressions(mat)
    else:
        factory=u.MaterialFactoryNew()
        mat=u.AssetToolsHelpers.get_asset_tools().create_asset(name,materials,u.Material,factory)
    if not mat:raise RuntimeError('Could not prepare '+path)
    mat.set_editor_property('two_sided',True)
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_OPAQUE)
    mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_DEFAULT_LIT)
    ml.set_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    def node(kind,**props):
        expr=ml.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),-400,0)
        for key,value in props.items():expr.set_editor_property(key,value)
        return expr
    def attach(src,dest,pin,channel=''):
        if not ml.connect_material_expressions(src,channel,dest,pin):
            raise RuntimeError('Link failed on '+pin)
    def pin(expr,kind):
        if not ml.connect_material_property(expr,'',getattr(u.MaterialProperty,'MP_'+kind)):
            raise RuntimeError('Output failed on '+kind)
    vc=node('VertexColor')
    rgb=node('Power',const_exponent=2.2)
    attach(vc,rgb,'Base')
    pin(rgb,'BASE_COLOR')
    emission=node('Multiply')
    attach(rgb,emission,'A')
    attach(vc,emission,'B','A')
    pin(emission,'EMISSIVE_COLOR')
    uv=node('TextureCoordinate')
    for key,first in [('ROUGHNESS',True),('METALLIC',False)]:
        channel=node('ComponentMask',r=first,g=not first,b=False,a=False)
        attach(uv,channel,'')
        pin(channel,key)
    ml.layout_material_expressions(mat)
    if not ed.save_loaded_asset(mat,False):raise RuntimeError('Could not save '+path)

def main():
    pilot=os.getenv('TAJRISH_JOB','').lower()=='pilot'
    index=json.loads((out/('pilot.json' if pilot else 'manifest.json')).read_text(encoding='utf8'))
    if len(index)!=(4 if pilot else 55):raise RuntimeError('Incomplete facade manifest.')
    for alias,row in index.items():
        if alias!='Horizon'+row['original'] or not alias.startswith(('HorizonDokan','HorizonImarat')):
            raise RuntimeError('Unexpected facade name '+alias)
        source=root/row['source']
        if digest(source)!=row['input'] or digest(out/'Meshes'/(alias+'.tj'))!=row['output']:
            raise RuntimeError('Rebuild stale derivative '+alias)
        if not ed.does_asset_exist(meshdir+'/'+row['original']):
            raise RuntimeError('Missing stock asset '+row['original'])
        for name in row['materials']:
            if name!='HorizonMasonry' and not ed.does_asset_exist(materials+'/M_'+name):
                raise RuntimeError('Missing material '+name)
    material()
    for i,(alias,row) in enumerate(index.items()):
        u.log('TJ >> '+alias+' sections/triangles '+str(row['lods']))
        if not u.StreetBaker.import_street_mesh(str(out/'Meshes'/(alias+'.tj')),alias):
            raise RuntimeError('Could not import '+alias)
        if i%4==3:u.SystemLibrary.collect_garbage()
    u.SystemLibrary.collect_garbage()
    u.log('TJ >> Imported '+str(len(index))+' Horizon facades')

main()
