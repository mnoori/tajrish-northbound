"""Decode the local Northbound phone catalogue and compare PCM with the studio.

This check reads a local dist directory. It needs no browser, server or network.
"""
from pathlib import Path
import argparse,json,math,hashlib,subprocess,wave
import numpy as np

studio=Path(__file__).resolve().parents[1]
root=studio/'Art'/'Audio'
qa=studio/'_work'/'Chenar'/'PhoneCheck'
music=['FM%02d'%i for i in range(1,11)]
tags=['DJ%02d'%i for i in range(1,11)]
loops=['CamIdle','CamUrban','CamPull','CamTop','CamWear','Navab','Tires','TyreDry','Sprinkle']
effects=['Shift','RoadHorn','Brake','PassFast','PassSoft','CallBell','Proof','Resolve','PickUp','Paper','OnScale','TyreLash','Scrub']
effects+=['DriverHorn0','DriverHorn1']
effects += [f'Body{cue}{i}' for cue in ('Tap','Hit','Crush') for i in (0,1)]
def db(v):return round(20*math.log10(max(1.e-9,v)),3)
def md(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(path):
    cmd=['ffmpeg','-v','error','-xerror','-nostdin','-threads','1','-filter_threads','1','-i',str(path),
         '-ar','44100','-ac','2','-f','f32le','-']
    stream=subprocess.run(cmd,check=True,capture_output=True)
    snd=np.frombuffer(stream.stdout,dtype='<f4').reshape(-1,2)
    assert np.isfinite(snd).all() and len(snd)>100 and np.max(abs(snd))>.0001,path
    stats={'sha256':md(path),'duration':round(len(snd)/44100.,6),'peak_dBFS':db(float(np.max(np.abs(snd)))),
           'rms_dBFS':db(float(np.sqrt(np.mean(snd*snd))))}
    if path.stem in loops:
        if path.stem=='Sprinkle':
            start=round(.28*44100)
            assert len(snd)>=start+18*44100
            stats['loop_seconds']=18
            seam=abs(snd[start]-snd[start+18*44100-1])
        else:seam=abs(snd[0]-snd[-1])
        stats['loop_edge_dBFS']=db(float(seam.max()))
        stats['instant_step_99.99_dBFS']=db(float(np.percentile(abs(np.diff(snd,axis=0)),99.99)))
    mask=np.where(np.max(abs(snd),axis=1)>.002)[0]
    if len(mask):
        stats['head_s']=round(int(mask[0])/44100.,5)
        stats['tail_s']=round((len(snd)-int(mask[-1])-1)/44100.,5)
    reference=root/(path.stem+'.wav')
    if reference.exists():
        with wave.open(str(reference),'rb') as f:
            if f.getsampwidth()==2 and f.getframerate()==44100:
                stats['time_delta_s']=round((len(snd)-f.getnframes())/44100.,5)
                n=min(len(snd),f.getnframes())
                k=min(88200,n)
                ref=[];previous=[]
                for pos in np.linspace(0,n-k,5,dtype=int):
                    f.setpos(int(pos))
                    x=np.frombuffer(f.readframes(k),'<i2').astype('f4').reshape(-1,f.getnchannels())/32768.
                    y=snd[pos:pos+k]
                    ref.append(x.mean(axis=1));previous.append(y.mean(axis=1))
                a,b=np.concatenate(ref),np.concatenate(previous)
                stats['sample_correlation']=round(float(np.corrcoef(a,b)[0,1]),6)
    return stats

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dist',type=Path)
    args=parser.parse_args()
    folder=args.dist/'audio'
    files=sorted(folder.glob('*.mp3'))
    required=set(music+tags+loops+effects)
    assert not required-{p.stem for p in files},required-{p.stem for p in files}
    qa.mkdir(parents=True,exist_ok=True)
    table={}
    for path in files:
        stats=check(path)
        table[path.stem]=stats
        print(path.stem,stats['duration'],stats['peak_dBFS'],stats['rms_dBFS'],stats.get('sample_correlation','-'),stats.get('time_delta_s','-'),flush=True)
    assert len(set(row['sha256'] for row in table.values()))==len(table)
    for key in music+tags:
        assert abs(table[key]['time_delta_s'])<.04 and table[key]['sample_correlation']>.93,key
    credits=[studio/'Art/Chenar/Credits.txt',studio/'Art/Chenar/Credits.md',studio/'Art/Chenar/PhoneCredits.txt',args.dist/'Radio-Chenar-Credits.txt']
    assert md(credits[-1])==md(credits[-2])
    for path in credits:
        text=path.read_text(encoding='utf8')
        for source in (studio/'Art/Chenar/Sources').glob('*.json'):
            # "bowed" is an audition-only alternate. No published cue uses it.
            if source.stem=='bowed':continue
            info=json.loads(source.read_text(encoding='utf8'))
            assert info['source'] in text and info['license'] in text,(source,path)
    (qa/'Decoded.json').write_text(json.dumps(table,indent=2)+'\n',encoding='utf8')
    print('Decoded',len(table),'assets. Music duration',round(sum(table[k]['duration'] for k in music),3))
if __name__=='__main__':main()
