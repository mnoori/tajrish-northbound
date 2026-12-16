"""Only import this second, independent set of original Vanak assets."""
import hashlib,json,re
from pathlib import Path
import unreal as u

folder=Path(__file__).resolve().parent
manifest=json.loads((folder/'manifest.json').read_text(encoding='utf8'))
def digest(file):return hashlib.sha256(file.read_bytes()).hexdigest()
def confirm(value,message):
    if not value:raise RuntimeError(message)
plan=folder/'Vanak.plan'
confirm(digest(plan)==manifest['plan'],'Rebuild Vanak.plan before baking')
models=set(line.split()[0] for line in plan.read_text(encoding='utf8').splitlines() if line.strip())
sources=[]
for name,entry in manifest['meshes'].items():
    confirm(re.fullmatch(r'CornerVanak[A-Za-z0-9_]+',name) and name in models,'Invalid asset '+name)
    f=folder/'Meshes'/(name+'.tj')
    confirm(not (folder.parent/'CornerArt'/'Meshes'/f.name).exists(),'Refuse duplicate '+name)
    confirm(digest(f)==entry['hash'],'Asset has changed since export '+name)
    sources.append(f)
for index,f in enumerate(sources):
    u.log('TJ >> VanakArt %d/%d %s'%(index+1,len(sources),f.stem))
    confirm(u.StreetBaker.import_street_mesh(str(f),f.stem),'Could not bake '+str(f))
u.log('TJ >> Imported %d new VanakArt meshes'%len(sources))
