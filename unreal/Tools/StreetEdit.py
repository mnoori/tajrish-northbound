"""Five shots from the shipping game. 30 FPS, 48 kHz, 1,600 audio samples per frame.
Use the first sixteen and final eight measures of Radio Chenar's opening record.
All foley comes from in-game mixes. Keep raw street recordings for synchronisation.
"""
from pathlib import Path
import argparse,json,math,os,csv,subprocess
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
root=Path(__file__).resolve().parents[1]
work=Path(os.environ['LOCALAPPDATA'])/'Tajrish'/'Work'/'Reels'
audio_rate=48000
fps=30
factor=audio_rate//fps
lead=1.16
bar=120./91
ends=[0]+[round(fps*(lead+bar*n)) for n in [4,8,14,20]]+[1068]
names=['Meydan','Rain','Parkway','Vanak','Return']
skip=[0,37,11,9,6]
def stats(X):
    return (round(20*np.log10(max(.000001,np.abs(X).max())),2),round(10*np.log10(max(.000001,(X*X).mean())),2))
def score():
    a,rate=sf.read(root/'Art/Audio/FM01.wav')
    assert rate==44100
    a=resample_poly(a,160,147,axis=0)
    splice,final=round((lead+bar*16)*audio_rate),round((lead+bar*88)*audio_rate)
    soften=round(.044*audio_rate)
    x=np.arange(soften)[:,None]/soften
    tail=a[final-soften:final]
    intro=a[:splice].copy()
    intro[-soften:]=intro[-soften:]*np.cos(x*np.pi/2)+tail*np.sin(x*np.pi/2)
    out=np.vstack([intro,a[final:]])[:ends[-1]*factor]
    assert len(out)==ends[-1]*factor
    fade=int(.84*audio_rate)
    out[-fade:]*=np.linspace(1.,0.,fade)[:,None]
    sf.write(work/'NorthScore.wav',out,audio_rate,subtype='PCM_24')
    print('Score',len(out),stats(out),'splice',splice/audio_rate,'tail',final/audio_rate)
    return out
def edit():
    song=score()
    road=np.zeros_like(song)
    details=[]
    args=['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-y']
    chain=[]
    for j,name in enumerate(names):
        key='City-'+name
        take=work/key
        n=ends[j+1]-ends[j]
        i=skip[j]
        clips=json.loads((take/'take.json').read_text(encoding='utf-8-sig'))
        assert clips['fileCount']>=i+n
        assert clips['resolution']==[1600,900]
        assert clips['fps']==fps
        with (take/(key+'.street.tsv')).open(encoding='utf-8-sig') as f:
            rows=list(csv.DictReader(f,delimiter='\t'))
        assert all(int(row['impacts'])==0 and int(row['tune'])==-1 and int(row['WAE'])==0 for row in rows)
        per={int(r['frame']):r for r in rows}
        first=clips['first']+i
        section=[per[f] for f in range(first,first+n) if f in per]
        assert len(section)>n-.8*fps
        dr,sr=sf.read(take/(key+'.wav'))
        assert sr==audio_rate and len(dr)>=(i+n)*factor
        x=dr[i*factor:(i+n)*factor].copy()
        peak,rms=stats(x)
        gain=min(1.9,10**((-26-rms)/20),.53/max(1e-5,np.abs(x).max()))
        lead_in=int(sr*(.18 if not j else .052))
        lead_out=int(sr*(.66 if j==len(names)-1 else .072))
        x[:lead_in]*=np.linspace(0.,1.,lead_in)[:,None]
        x[-lead_out:]*=np.linspace(1.,0.,lead_out)[:,None]
        road[ends[j]*factor:ends[j+1]*factor]=x*gain
        args+=['-threads','2','-i',str(work/(key+'.mp4'))]
        chain.append(f'[{j}:v]trim=start_frame={i}:end_frame={i+n},setpts=PTS-STARTPTS[v{j}]')
        details.append(dict(take=key,start=ends[j]/fps,frame=ends[j],length=n,first=first,last=first+n-1,original_level_db=[peak,rms],street_gain=gain,station_start=float(section[0]['station']),station_end=float(section[-1]['station']),wet='-TJRain' in clips['arguments']))
    # A gentle lift for the rain, with the station just behind it.
    level=np.interp(np.arange(len(song))/audio_rate,[0.,5.84,6.4,11.5,12.18,30.8,34.6],[.77,.77,.45,.45,.70,.73,.82])
    mix=song*level[:,None]+road
    ceiling=10**(-2.2/20)
    mix*=min(ceiling/np.abs(mix).max(),1.23)
    print('Music',stats(song),'road',stats(road),'mix',stats(mix))
    wav=work/'NorthEdit.wav'
    sf.write(wav,mix,audio_rate,subtype='PCM_24')
    video=work/'Valiasr-1405.mp4'
    graph=';'.join(chain)+';'+''.join(f'[v{i}]' for i in range(5))+'concat=n=5:v=1:a=0[v]'
    args+=['-i',str(wav),'-filter_complex',graph,'-map','[v]','-map','5:a:0','-c:v','libx264','-preset','medium','-crf','17','-g','60','-threads','6','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','240k','-ar','48000','-movflags','+faststart',str(video)]
    subprocess.run(args,check=True)
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,avg_frame_rate,nb_frames,width,height,duration','-of','json',str(video)]))
    assert int(info['streams'][0]['nb_frames'])==ends[-1]
    assert all(abs(float(s['duration'])-ends[-1]/fps)<.005 for s in info['streams'])
    data=dict(streams=info['streams'],changes=details,score='Chenar, bars 1 to 16 and 89 to 96 with station ident and final chord',rate=audio_rate)
    video.with_suffix('.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    print(video,video.stat().st_size)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--score',action='store_true')
    if ap.parse_args().score:score()
    else:edit()
