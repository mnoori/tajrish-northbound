"""Render the player horns, passing traffic horn and optional mobile rain.

Input recordings are verified against the local CC0 source files. A plain
run stages the results in _work/Chenar/Driver. Use --windows for the studio
WAVs or --phone DIST to export the three compact phone cues.
"""
from pathlib import Path
import argparse,json,hashlib,subprocess,os,shutil,tempfile
import numpy as np
from scipy import signal
import soundfile as sf

studio=Path(__file__).resolve().parents[1]
cache=studio/'_work'/'Chenar'
base=cache/'Driver'
sr=44100
rng=np.random.default_rng(21470019)
def n(t):return round(t*sr)
def tbase(seconds):return np.arange(n(seconds),dtype=float)/sr
def ramp(x):
    a=np.clip(x,0.,1.)
    return a*a*(3.-2.*a)
def db(x):return 20*np.log10(max(float(x),1.e-8))
def level(x):return np.sqrt(np.mean(x*x))
def normalize(x,gain):
    return x*(10**(gain/20.)/max(1.e-8,level(x)))
def band(x,lo,hi,k=2):
    return signal.sosfilt(signal.butter(k,(lo,hi),fs=sr,btype='bandpass',output='sos'),x,axis=0)
def take(key,start,length,mono=False):
    with sf.SoundFile(base/(key+'.wav')) as f:
        assert f.samplerate==sr
        f.seek(n(start))
        x=f.read(n(length),dtype='float64',always_2d=True)
    assert len(x)==n(length)
    return x.mean(1) if mono else x
def checked(key):
    d=studio/'Art'/'Chenar'/'Sources'
    j=json.loads((d/(key+'.json')).read_text())
    assert j['license']=='https://creativecommons.org/publicdomain/zero/1.0/'
    assert hashlib.sha256((d/j['file']).read_bytes()).hexdigest()==j['sha256']
    subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-y','-threads','1','-i',str(d/j['file']),
                    '-ar',str(sr),'-ac','2','-c:a','pcm_f32le',str(base/(key+'.wav'))],check=True)
    return {'source':j['source'],'artist':j['credit'],'license':j['license'],'sha256':j['sha256']}


def room(y):
    # A short body reflection and two softer facade returns.
    out=y.copy()
    for delay,amp,low,high in [(.0042,.126,370,4800),(.015,.091,440,3990),(.048,.132,400,4270),(.089,.078,516,3520),(.161,.034,910,3010)]:
        i=n(delay)
        out[i:]+=amp*band(y[:-i],low,high,2)
    return out

def car(take_id):
    # Two coupled diaphragm tones. The recordings supply the imperfect
    # onset and upper harmonics. The nearer reed supplies the low body.
    tail,hold=((.446,.163),(.563,.251))[take_id]
    t=tbase(tail)
    y=np.zeros_like(t)
    field=take('tehran',75.71 if not take_id else 87.856,tail,True)
    focus=band(field,2341,4538,4)+.23*band(field,390,641,3)
    onset=ramp((t-.004)/.019)*ramp((.197-t)/.089)
    focus=normalize(focus*onset,-24.5)
    for j,(pitch,amp,offset) in enumerate([(431.65,.92,.006),(342.1,.83,.011)]):
        u=np.maximum(0.,t-offset)
        freq=pitch*(1.+take_id*.0021-.087*np.exp(-u/.0068)+.0037*np.sin(u*67.+j)-.031*ramp((u-hold)/.031))
        phi=np.cumsum(freq)*(2.*np.pi/sr)
        strength=ramp(u/.012)*np.exp(-np.maximum(u-hold,0.)/(.025 if j==0 else .019))
        strength*=.93+.052*np.cos(u*71.+j*.22)+.025*np.sin(u*139.+.14)
        tone=np.zeros_like(t)
        for i,a in enumerate(([1.,.671,.528,.342,.387,.23,.37,.312,.153,.115,.084,.053],
                              [1.,.434,.567,.383,.315,.329,.244,.253,.316,.247,.151,.083])[j]):
            tone+=a*np.sin((i+1)*phi+rng.uniform(-np.pi,np.pi)+.055*np.cos(i*.5+u*29.))
        y+=amp*np.tanh(tone*.588)*strength
    click=band(rng.standard_normal(len(t)),540,4310,3)
    y=normalize(y,-21.)+focus*.83+normalize(click,-26.)*(np.exp(-t*193.)+.63*np.exp(-abs(t-hold-.013)*179.))
    y=room(band(y,243,7900))
    y*=ramp(t/.003)*ramp((tail-t)/.077)
    return normalize(y,-18.8)

def call():
    t=tbase(.396)
    x=take('tehran',87.801,.396,True)
    x=band(x,320,5120,4)+.911*band(x,2940,4060,3)
    x*=ramp((t-.011)/.079)*ramp((.342-t)/.19)
    return normalize(x,-19.2)

def rain():
    # Avoid the call in the opening seconds and the louder disturbance.
    # Recombine the two close stereo textures under a dark windshield tone.
    total=18.
    fade=1.428
    a=take('rain',51.373,total+fade)
    b=take('rain',13.510,total+fade)
    a=band(a,201,11390,3)
    b=band(b[:,::-1],848,9410,2)
    x=normalize(a,-23.8)+normalize(b,-31.74)
    # Let individual drops breathe while rounding sibilant rain hiss.
    x+=.323*band(a,667,2690)+.194*band(a,2781,4158)
    x=band(x,201,7640)
    # Replace one conspicuous metallic strike with uninterrupted patter.
    # This keeps a short repeating loop from calling attention to itself.
    i=n(13.06)
    m=tbase(2.71)
    alt=band(take('rain',76.18,2.71),201,7640,3)
    alt=normalize(alt,db(level(x[i:i+len(m)])))
    weight=np.minimum(ramp(m/.32),ramp((2.71-m)/.38))[:,None]*np.pi*.5
    x[i:i+len(m)]=np.cos(weight)*x[i:i+len(m)]+np.sin(weight)*alt
    x=.807*x+.193*x.mean(1,keepdims=True)
    cut=n(fade)
    angle=np.linspace(0.,np.pi*.5,cut)[:,None]
    v=x[-cut:]*np.cos(angle)+x[:cut]*np.sin(angle)
    x=np.concatenate((v,x[cut:-cut]))
    assert len(x)==n(total)
    x=normalize(x,-21.9)
    # Put the playback seam inside the decoded audio, away from MP3 padding.
    d=n(.200)
    return np.concatenate((x[-d:],x,x[:d]))

def save(name,x,rate,bitrate):
    assert np.max(np.abs(x))<.96
    wav=base/(name+'.wav');mp3=wav.with_suffix('.mp3')
    sf.write(wav,x,sr,subtype='PCM_16')
    if bitrate:
        subprocess.run(['ffmpeg','-v','error','-y','-nostdin','-i',str(wav),'-threads','1','-map_metadata','-1',
                        '-acodec','libmp3lame','-b:a',str(bitrate)+'k','-ar',str(rate),'-write_xing','1',str(mp3)],check=True)
        path=mp3
    else:path=wav
    out=subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(path),'-ar','44100','-f','f32le','-'],capture_output=True,check=True)
    decoded=np.frombuffer(out.stdout,dtype='<f4').reshape((-1,2) if x.ndim==2 else -1)
    l=min(len(decoded),len(x))
    score=float(np.corrcoef(x[:l].ravel(),decoded[:l].ravel())[0,1])
    info=dict(seconds=round(len(decoded)/sr,6),rms=round(db(level(decoded)),4),peak=round(db(abs(decoded).max()),4),
              source_correlation=round(score,6),bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    if name=='Sprinkle':
        # Match the measured playback offset in Northbound game/audio.js.
        k=n(.28)
        info['start_s']=round(k/sr,3)
        band0=decoded[k:k+n(18.)]
        step=np.abs(band0[-1]-band0[0])
        lim=np.percentile(np.abs(np.diff(band0,axis=0)),99.9,axis=0)
        info['seam_dBFS']=round(db(step.max()),3)
        info['regular_step_99.9_dBFS']=round(db(lim.max()),3)
        assert (step<lim).all()
        sf.write(base/'RainSeam.wav',np.concatenate([band0[-n(3.):],band0[:n(3.)]]),sr,subtype='PCM_16')
    print(name,info,flush=True)
    return info

windows=('DriverHorn0.wav','DriverHorn1.wav','RoadCall.wav')
phones=('DriverHorn0.mp3','DriverHorn1.mp3','Sprinkle.mp3')

def publish(src,dst):
    checksum=hashlib.sha256(src.read_bytes()).hexdigest()
    if dst.is_file() and hashlib.sha256(dst.read_bytes()).hexdigest()==checksum:return False
    handle,tmp=tempfile.mkstemp(dir=dst.parent,prefix='Chenar-',suffix='.pending')
    os.close(handle)
    tmp=Path(tmp)
    try:
        shutil.copyfile(src,tmp)
        if hashlib.sha256(tmp.read_bytes()).hexdigest()!=checksum:raise IOError('Transfer failed '+str(dst))
        os.replace(tmp,dst)
    finally:
        if tmp.is_file():tmp.unlink()
    return True

def render(pc=False,phone=None):
    global rng
    rng=np.random.default_rng(21470019)
    base.mkdir(parents=True,exist_ok=True)
    sources={k:checked(k) for k in ('tehran','rain')}
    stats={}
    for j in range(2):stats['DriverHorn'+str(j)]=save('DriverHorn'+str(j),car(j),44100,112)
    stats['RoadCall']=save('RoadCall',call(),44100,0)
    stats['Sprinkle']=save('Sprinkle',rain(),32000,80)
    for k in (0,1):
        key='DriverHorn'+str(k)
        stats[key]['pcm_sha256']=hashlib.sha256((base/(key+'.wav')).read_bytes()).hexdigest()
    (base/'Report.json').write_text(json.dumps({'inputs':sources,'outputs':stats},indent=2)+'\n')
    if pc:
        for name in windows:publish(base/name,studio/'Art/Audio'/name)
    if phone:
        for name in phones:publish(base/name,phone/'audio'/name)
    return stats

if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--windows',action='store_true')
    args.add_argument('--phone',type=Path)
    opt=args.parse_args()
    render(pc=opt.windows,phone=opt.phone)
