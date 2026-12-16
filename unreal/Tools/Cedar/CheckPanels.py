"""Offline validation for the panel shader snippets. No Unreal editor required.

Checks the dimensions of graph connections and compiles each distinct HLSL
body with the installed Windows DXC. Unreal still owns material translation.
"""
import os, shutil, subprocess, json
from types import SimpleNamespace
from pathlib import Path

root=Path(__file__).resolve().parents[2]
work=root/'_work'/'Cedar'/'ShaderChecks'
work.mkdir(parents=True,exist_ok=True)
u=SimpleNamespace(MaterialShadingModel=SimpleNamespace(MSM_CLEAR_COAT=1),
                  MaterialProperty=SimpleNamespace(MP_CUSTOM_DATA_0=1))
shaders={}
materials={}
def count(v):
    return 1 if isinstance(v,tuple) else v
def const(v):return 1
def vec(x,y,z):return 3
def add(x,y):return max(count(x),count(y))
mul=add
def props(*a,**kw):pass
def node(k,**kw):
    return dict(PreSkinnedPosition=3,PreSkinnedNormal=3,TextureCoordinate=2,
                VertexInterpolator=0,Fresnel=1,ReflectionVectorWS=3)[k]
def sample(k,*args,**kw):
    file=root/'Content'/'Tehran'/'Textures'/('T_'+k+'.uasset')
    if k=='CedarReceiver':file=root/'_work'/'CedarCoach'/'CedarReceiver.png'
    assert file.exists(),file
    return 3
def custom(k,index,default=0.):
    assert 3<=index<=6 or 8<=index<=18
    return 1
def city_value(k):return 1
def link(x,y):return x
def localToWorld(x):
    assert x==3
    return x
def typ(n):return 'float'+(str(n) if n>1 else '')
def hlsl(source,num=3,**params):
    sig=', '.join(typ(count(v))+' '+k for k,v in params.items())
    key=(source,sig,num)
    if key not in shaders:
        label=mat+'_'+str(len(shaders))
        shaders[key]=f'export {typ(num)} {label}({sig}) {{\n{source}\n}}\n'
    return num
def begin(name,**kw):
    global mat,alpha,c
    mat=name;alpha=1;c=3
    materials[name]={}
def pin(n,name):
    size=3 if name in ('BASE_COLOR','NORMAL','EMISSIVE_COLOR','WORLD_POSITION_OFFSET') else 1
    assert count(n)==size,(mat,name,n)
    assert name not in materials[mat]
    materials[mat][name]=size
def finish():
    assert ('WORLD_POSITION_OFFSET' in materials[mat])==mat.startswith('Crush')

if __name__=='__main__':
    path=root/'Tools'/'PanelDamage.py'
    body=path.read_text(encoding='utf8')
    exec(compile(body,str(path),'exec'),globals())
    panel_paint()
    panel_hardware()
    panel_glass()
    entries=json.loads((root/'_work'/'Crush'/'manifest.json').read_text())
    path=root/'Tools'/'CedarFinish.py'
    exec(compile(path.read_text(encoding='utf8'),str(path),'exec'),globals())
    cedar_materials()
    entries.update(json.loads((root/'_work'/'CedarCoach'/'manifest.json').read_text()))
    path=root/'Tools'/'CedarCabinShader.py'
    exec(compile(path.read_text(encoding='utf8'),str(path),'exec'),globals())
    cedar_cabin_material()
    cabin=json.loads((root/'_work'/'CedarCoach'/'cabin.json').read_text())
    for key in ('CedarCabin','CrushCedarCabin'):entries[key]=cabin[key]
    required={key for entry in entries.values() for key in entry['materials'] if key.startswith(('Crush','Cedar'))}
    assert set(materials)==required
    dx=shutil.which('dxc')
    if not dx:
        kits=Path(os.environ['ProgramFiles(x86)'])/'Windows Kits'/'10'/'bin'
        dx=sorted(kits.glob('*/x64/dxc.exe'))[-1]
    source=work/'CedarPanels.hlsl'
    source.write_text('\n'.join(shaders.values()))
    subprocess.run([dx,'-T','lib_6_3','-HV','2021','-Ges','-WX','-Fo',work/'CedarPanels.dxil',source],check=True)
    print(f'{len(materials)} material layouts, {len(shaders)} distinct HLSL routines passed DXC.')
