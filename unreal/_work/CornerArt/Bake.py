"""Run only after generating the CornerArt manifest. Import overlay assets only."""
import hashlib,json,re
from pathlib import Path
import unreal as u

folder=Path(__file__).resolve().parent
manifest=json.loads((folder/'manifest.json').read_text(encoding='utf8'))
def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()
def confirm(value,reason):
    if not value:raise RuntimeError(reason)

plan=folder/'Corners.plan'
confirm(digest(plan)==manifest['plan'],'Rebuild incomplete Corners.plan before baking')
names=set(row.split()[0] for row in plan.read_text(encoding='utf8').splitlines() if row.strip())
sources=[]
for name,obj in manifest['meshes'].items():
    confirm(re.fullmatch(r'Corner[A-Za-z0-9_]+',name) and name in names,'Unexpected mesh '+name)
    f=folder/'Meshes'/(name+'.tj')
    confirm(digest(f)==obj['hash'],'Mesh changed after verification '+name)
    sources.append(f)
for i,f in enumerate(sources):
    u.log('TJ >> CornerArt %d/%d  %s'%(i+1,len(sources),f.stem))
    confirm(u.StreetBaker.import_street_mesh(str(f),f.stem),'Could not bake '+str(f))
    if i%14==13:u.SystemLibrary.collect_garbage()
u.log('TJ >> Imported %d additive CornerArt meshes'%len(sources))
