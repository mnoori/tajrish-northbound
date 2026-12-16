"""All geometry stays in the local Unreal authoring project. Track IDs are language independent."""
from pathlib import Path
import os,json,hashlib
repo=Path(__file__).resolve().parents[1]
work=repo/'_work'
takepath=work/'DialoguePoses'
rig=work/'Characters'/'Performances'
source=work/'Diction'
drive=repo/'Content'/'Drive'
letters='LRBAC EFGHIJKMN'.replace(' ','')
# The time-shifted voice in the rear mirror is an additional take on Roham.
roles=['Laleh','Roham']+'Kamran Darya Arvin Zahra Hamed Niki Ahmad Simin Pouya Farnaz Kaveh Yas'.split()
assert len(letters)==len(roles)==14
models=['Laleh','Roham']+['Local%02d'%i for i in range(12)]
def rows():
    for line in (drive/'lines.tsv').read_text(encoding='utf-8').splitlines():
        k,s,t=line.split('\t')[:3]
        if s=='X':s='R'
        if s not in letters:continue
        yield k,letters.index(s),float(t)
def load(key):
    item=json.loads((takepath/(key+'.json')).read_text(encoding='utf-8'))
    wav=repo/'Art'/'Audio'/('VO_'+key+'.wav')
    assert hashlib.sha256(wav.read_bytes()).hexdigest()==item['wave'],key
    return item
def files():
    for i,role in enumerate(roles):
        for key,num,t in rows():
            if i==num:yield role,key,t
def clips(role):
    folder=source/role
    return json.loads((folder/'TakeList.json').read_text(encoding='utf-8'))
def select_tracks(mode='all'):
    if mode=='all':return list(range(len(roles)))
    return [int(i) for i in mode.split(',')]
