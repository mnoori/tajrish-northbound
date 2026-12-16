"""Fetch only the CC0 instrument notes used to build the Chenar backline.

These are pinned audio data blobs. No repositories, macros or plugins are run.
"""
from pathlib import Path
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import hashlib,json,re,time
import requests

base=Path(__file__).resolve().parents[1]
out=base/'Art'/'Chenar'/'Players'
scratch=base/'_work'/'Chenar'
repos={
 'bass':('freepats/electric-bass-YR','8dcb7ea9116f417273ef8c030d15e7b3aa654301'),
 'guitar':('freepats/electric-guitar-FSBS-clean','192cf0d9bf2c4ba6ead8e3524ba3f78818e4fe91'),
 'vsco':('sgossner/VSCO-2-CE','440300901dfe9275fd84e0b7763af1f8443ae62e')}
@lru_cache(None)
def listing(repo):
    slug,sha=repos[repo]
    path=scratch/(slug.split('/')[1]+'.json')
    if not path.is_file():
        r=requests.get('https://api.github.com/repos/'+slug+'/git/trees/'+sha+'?recursive=1',timeout=25)
        r.raise_for_status();path.write_text(r.text,encoding='utf8')
    tree=json.loads(path.read_text(encoding='utf8'))
    if tree['sha']!=sha or tree['truncated']:raise ValueError('Unexpected release for '+slug)
    return {j['path']:j for j in tree['tree'] if j['type']=='blob'}

def bank():
    picks={}
    def choose(name,path,repo='vsco'):
        if path not in listing(repo):print('No match',path);return
        picks[name]=(repo,listing(repo)[path])
    for key in ('bass','guitar','vsco'):
        choose(key+'_CC0','LICENSE' if key=='vsco' else 'LICENSE.txt',key)
    for note in 'E F# A B C# D# G C'.split():
        choose('finger_'+note,'samples/finger/'+note+'.flac','bass')
    for note in 'E F# A C D#'.split():
        choose('pick_'+note,'samples/pick/'+note+'.flac','bass')
    for note in 'A2_s2 C3_s2 E3_s3 G3_s4 B3_s5 C#4_s5 E4_s6 G4_s6 B4_s6 D5_s6'.split():
        choose('gtr_'+note.split('_')[0],'samples/bridge/'+note+'_01.flac','guitar')
    def multi(tag,prefix,notes,suf):
        for n in notes.split():choose(tag+'_'+n,prefix+n+suf+'.wav')
    multi('brass','Brass/Trumpet/stac/Sum_SHTrumpet_stac_','C3 F3 A#3 D4 F4','_v3_rr1')
    multi('mute','Brass/Trumpet/harmonM-sus/Sum_SHTrumpet_harmonM-sus_','C3 D#3 G#3 D4','_v1_rr1')
    multi('horn','Brass/Tenor Trombone/stac/tenortbn_stac_','F1 A#1 F2 A#2 D3','_v2_rr1')
    multi('violin','Strings/Violin Section/susVib/VlnEns_susVib_','G2 D3 F#3 A3 C4 E4 G4 B4','_v2')
    multi('spic','Strings/Violin Section/Spic/VlnEns_Spic_','G2 D3 F#3 A3 C4 E4 G4','_v2_rr1')
    multi('cello','Strings/Cello Section/susvib/susvib_','G1 D2 F2 A2 C3 G3','_v1_1')
    multi('flute','Woodwinds/Flute/susvib/LDFlute_susvib_','C3 E3 A3 C4 E4 A4','_v1_1')
    multi('piano','Keys/Upright Nr1/UR1_','G1 C2 G2 C3 G3 C4 G4 C5 G5 C6','_mf_RR2')
    for name,path in {
        'stick':'Snare2-HitNS_v3_rr2_Sum','snare':'Snare2-HitSN_v5_rr1_Sum','snrsoft':'Snare2-HitSN_v1_rr2_Sum',
        'rings':'Tamb1-Hit_v2_rr2_Sum','tings':'Tamb1-Hit_v1_rr1_Sum','ringroll':'Tamb1-Roll_v3_rr1_Sum',
        'clave':'Claves1_Hit_v2_rr2_Sum','bell':'Cowbell1_Hit_v2_rr2_Sum','quinto':'Quinto-HitN_v2_rr2_Sum',
        'crash':'cymbal-crash1_mf_rr2','splash':'cymbal-crash1_pp_rr1','ride':'susCymb1-hit-bell_pp',
        'boom':'BDrumNewhit_v4_rr1_Sum','swell':'susCymb1-cresc-Short_v1',
    }.items():choose(name,'Percussion/'+path+'.wav')
    return picks

def get(job):
    name,(tag,item)=job
    path=item['path']
    slug,sha=repos[tag]
    href=f'https://raw.githubusercontent.com/{slug}/{sha}/'+quote(path)
    fn=out/(name+('.txt' if 'LICENSE' in path else Path(path).suffix))
    for attempt in range(3):
        try:
            if fn.is_file():data=fn.read_bytes()
            else:
                result=requests.get(href,timeout=55)
                result.raise_for_status();data=result.content
            if len(data)!=item['size'] or hashlib.sha1(('blob '+str(len(data))+'\0').encode()+data).hexdigest()!=item['sha']:
                raise ValueError('Check checksum for '+name)
            if not fn.exists():fn.write_bytes(data)
            return dict(file=fn.name,origin=href,sha256=hashlib.sha256(data).hexdigest())
        except Exception as e:
            if attempt==2:raise
            time.sleep(.5)
if __name__=='__main__':
    scratch.mkdir(parents=True,exist_ok=True)
    out.mkdir(parents=True,exist_ok=True)
    jobs=bank()
    print(len(jobs),'files,',round(sum(x[1]['size'] for x in jobs.values())/1e6,2),'MB',flush=True)
    with ThreadPoolExecutor(4) as workers:
        assets={}
        for key,data in zip(jobs,workers.map(get,jobs.items())):
            assets[key]=data
            if len(assets)%10==0:print(len(assets),data['file'],flush=True)
    (out/'provenance.json').write_text(json.dumps(assets,indent=2)+'\n',encoding='utf8')
