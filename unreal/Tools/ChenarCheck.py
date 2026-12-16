"""Small-memory QA for all 46 local Radio Chenar assets and the optional 90-second edit.

Checks file integrity, duration, loudness, true peaks and exact duplicate
PCM windows. It does not substitute for listening or an Unreal playback test.
"""
from pathlib import Path
from collections import defaultdict
import wave,re,hashlib,subprocess,json,argparse

studio=Path(__file__).resolve().parents[1]
art=studio/'Art'/'Chenar'
audio=studio/'Art'/'Audio'
loops=['Navab','Drizzle','CamIdle','CamUrban','CamPull','CamTop','CamOpen','CamWear','TyreDry','TyreWet','Scrub']
ones=['RoadHorn','RoadCall','WetStep0','WetStep1','PassFast','PassSoft','TyreLash']
ones+=['DriverHorn0','DriverHorn1']
ones += [f'Body{key}{n}' for key in ('Tap','Hit','Crush') for n in (0,1)]
stereo=['Navab','Drizzle','TyreWet']
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for data in iter(lambda:f.read(1024**2),b''):h.update(data)
    return h.hexdigest()
def provenance():
    sources=art/'Sources'
    players=art/'Players'
    programme=json.loads((art/'Station/program.json').read_text(encoding='utf8'))
    copies={n:(art/n).read_text(encoding='utf8') for n in ('Credits.md','Credits.txt','PhoneCredits.txt')}
    for name,text in copies.items():
        for track in programme:
            assert track['short'] in text and track['title'] in text,(name,track['short'])
        for credit in ('Aava Persian TTS','SNAC 24 kHz','FreePats','Versilian Studios',
                       'Erfan Hessampour','Yangyang Hua','Shuyi Xiong','Alireza Farrokhzadi','Iman Hadjar'):
            assert credit in text,(name,credit)
    table=[]
    for fn in sorted(sources.glob('*.json')):
        v=json.loads(fn.read_text(encoding='utf8'))
        path=sources/v['file']
        assert digest(path)==v['sha256'],path
        assert v['license'] in ['https://creativecommons.org/'+suffix for suffix in
                                  ('licenses/by/3.0/','licenses/by/4.0/','publicdomain/zero/1.0/')],fn
        # The alternate bowed take was auditioned and never sequenced.
        if fn.stem!='bowed':
            for name,text in copies.items():
                assert v['source'] in text and v['license'] in text,(fn,name)
                assert v['credit'].split('. ')[0] in text,(fn,name,'credit')
            table.append(fn.stem)
    files=json.loads((players/'provenance.json').read_text(encoding='utf8'))
    for voice in files.values():
        path=players/voice['file']
        assert digest(path)==voice['sha256'],path
    return {'recordings_credited':table,'backline_files':len(files),'instrument_index':digest(art/'PlayerIndex.json'),
            'credits':{name:digest(art/name) for name in copies}}
def measure(path):
    r=subprocess.run(['ffmpeg','-hide_banner','-loglevel','info','-nostats','-threads','1','-filter_threads','1',
        '-nostdin','-i',str(path),'-af','ebur128=peak=true:framelog=verbose,silencedetect=n=-54dB:d=1.4',
        '-f','null','-'],check=True,capture_output=True)
    log=r.stderr.decode('utf8',errors='replace')
    loud=float(re.findall(r'I:\s+([-\d.]+) LUFS',log)[-1])
    peak=float(re.findall(r'Peak:\s+([-\d.]+) dBFS',log)[-1])
    quiet=[float(i) for i in re.findall(r'silence_duration: ([\d.]+)',log)]
    return {'LUFS':loud,'dBTP':peak,'silences_over_1s4':quiet}
def check(output,edit=None):
    details=provenance()
    station=art/'Station'
    info=json.loads((station/'program.json').read_text(encoding='utf8'))
    assert len(info)==10
    library={}
    stamps=studio/'_work'/'asset-stamps.json'
    stamps=json.loads(stamps.read_text(encoding='utf8')) if stamps.is_file() else {}
    seen=defaultdict(list)
    frames=0
    keys=[('FM%02d'%(i+1)) for i in range(len(info))]+['DJ%02d'%(i+1) for i in range(len(info))]+loops+ones
    assert len(set(keys))==46
    for key in keys:
        path=audio/(key+'.wav')
        item={'hash':digest(path)}
        with wave.open(str(path)) as f:
            assert f.getsampwidth()==2 and f.getframerate()==44100,key
            assert f.getnchannels()==(2 if key.startswith('FM') or key in stereo else 1),key
            duration=f.getnframes()/f.getframerate()
            item.update(seconds=round(duration,6),channels=f.getnchannels())
            if key.startswith('FM'):
                i=int(key[2:])-1
                details0=json.loads((station/(key+'.json')).read_text(encoding='utf8'))
                assert abs(details0['duration']-duration)<.00011
                assert details0['song']==info[i]['short']
                for j in range(f.getnframes()//88200):
                    x=f.readframes(88200)
                    if x.count(0)<len(x)*.94:
                        seen[hashlib.sha256(x).digest()].append([key,j*2])
                item.update(measure(path))
                frames+=f.getnframes()
                assert -21.<item['LUFS']<-11.,item
                assert item['dBTP']<=-.45,item
            if key.startswith('DJ'):
                assert abs(duration-info[int(key[2:])-1]['duration'])<.00004
                item.update(measure(path))
                assert item['dBTP']<=-.15,item
        uasset=studio/'Content'/'Tehran'/'Audio'/(key+'.uasset')
        item['bake_current']=uasset.exists() and stamps.get('/Game/Tehran/Audio/'+key)==item['hash']+'audio'
        library[key]=item
        if 'LUFS' in item:print(key,item['seconds'],item['LUFS'],item['dBTP'],item['silences_over_1s4'],flush=True)
    dup=[v for v in seen.values() if len(v)>1]
    details.update(assets=library,analysis_windows=len(seen),identical_active_2s_pcm=dup,programme_seconds=frames/44100)
    assert len({v['hash'] for v in library.values()})==len(keys)
    assert not dup and frames/44100>=1200
    if edit:
        data=measure(edit)
        proc=subprocess.Popen(['ffmpeg','-v','error','-nostdin','-i',str(edit),'-ac','2','-ar','44100','-f','s16le','-'],stdout=subprocess.PIPE)
        n=sum(len(s) for s in iter(lambda:proc.stdout.read(131072),b''))
        assert proc.wait()==0 and n==90*44100*4
        data.update(hash=digest(edit),decoded_seconds=n/176400)
        assert data['dBTP']<=-1. and -18.<data['LUFS']<-13.,data
        details['sampler']=data
        print('Sampler',data)
    output.write_text(json.dumps(details,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print('OK',len(keys),'assets,',len(seen),'unique two-second windows,',round(frames/44100,3),'seconds')
    print('Pending bake',[k for k,v in library.items() if not v['bake_current']])
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--edit',type=Path)
    parser.add_argument('--report',type=Path,default=art/'Review.json')
    args=parser.parse_args()
    check(args.report,args.edit)
