"""Retrieve only CC0 MakeHuman mesh, rig, head and clothing data. Art tooling only."""
from pathlib import Path
import urllib.request,os,hashlib,json,zipfile,re
from Surfaces import fetch
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parents[1]
A=root/'Art'/'Cast'
B=Path(os.environ['LOCALAPPDATA'])/'Tajrish'/'Work'/'makehuman_system_assets_cc0.zip'
URL='https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip'
BASE='https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/'
def save(file,folder,raw,link):
    t=A/folder/file;t.parent.mkdir(exist_ok=True,parents=True)
    t.write_bytes(raw)
    return dict(file=t.relative_to(A).as_posix(),license='CC0-1.0',sha256=hashlib.sha256(raw).hexdigest(),source=link)
def core(n):
    dst=A/'Core'/n.split('/')[-1]
    raw=dst.read_bytes() if dst.exists() else fetch(BASE+n)
    if n.endswith(('.obj','.target')):assert b'CC0' in raw[:580]
    print(n,len(raw),flush=True)
    return save(n.split('/')[-1],'Core',raw,BASE+n)
if __name__=='__main__':
    A.mkdir(exist_ok=True,parents=True)
    if not B.exists():B.write_bytes(fetch(URL))
    paths=['3dobjs/base.obj','rigs/default.mhskel','rigs/default_weights.mhw']
    for sex in ('male','female'):
        for mod in [f'caucasian-{sex}-young',f'asian-{sex}-young',f'african-{sex}-young',f'universal-{sex}-young-averagemuscle-averageweight',f'caucasian-{sex}-old',f'universal-{sex}-old-averagemuscle-averageweight']:
            paths.append('targets/macrodetails/'+mod+'.target')
    rec=[]
    with ThreadPoolExecutor(3) as pool:
        for path,f in [(x,pool.submit(core,x)) for x in paths]:
            try:rec.append(f.result())
            except Exception as e:print(str(e)[:140],path)
    with zipfile.ZipFile(B) as z:
        for n in z.namelist():
            if n.endswith('/'):continue
            ok=(re.search(r'^(hair/(short01|short02|short03|short04|bob01|bob02|ponytail01)|clothes/((fe)?male_(casualsuit0[12345]|elegantsuit01)|shoes0[12345])|eyes/(low-poly|brown|green)|eyebrows/eyebrow00[124]|skins/(young|middleage)_caucasian_(fe)?male)/',n) or n.endswith(('/brown.png','/brown_eye.png')))
            if not ok:continue
            if any(s in n for s in ('_norm','_disp','_ao.','_bump','_opacity','_spec','_gloss','.thumb')):continue
            if not n.endswith(('.obj','.mhclo','.mhmat','.png','.jpg')):continue
            raw=z.read(n)
            if n.endswith(('.obj','.mhclo')):assert b'CC0' in raw[:600],n
            rec.append(save(n,'Library',raw,URL+'#'+n))
    (A/'credits.json').write_text(json.dumps(rec,indent=1))
    print(len(rec),'files')
