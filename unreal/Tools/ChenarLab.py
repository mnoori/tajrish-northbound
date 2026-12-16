"""Index the fixed CC recordings for the offline sampler. Seconds and MIDI semitones."""
import numpy as np
from scipy import signal
from scipy.ndimage import gaussian_filter1d
from pathlib import Path
from functools import lru_cache
import soundfile as sf
import json,sys,subprocess,math

studio=Path(__file__).resolve().parents[1]
art=studio/'Art'/'Chenar'
cache=studio/'_work'/'Chenar'
cache.mkdir(parents=True,exist_ok=True)
sources=art/'Sources'
players=art/'Players'
audio=studio/'Art'/'Audio'
sr=44100
F=np.float32
def toMidi(f):
    return 69+12*np.log2(np.maximum(1,f)/440.)
def hz(n):
    return 440.*2**((n-69.)/12)
def read(fn,mono=True):
    if fn.suffix in ['.aac','.mp3']:
        path=cache/(fn.stem+'.wav')
        if not path.exists() or path.stat().st_mtime<fn.stat().st_mtime:
            subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-y','-i',str(fn),'-ar',str(sr),'-ac','2','-c:a','pcm_f32le',str(path)],check=True)
        fn=path
    x,r=sf.read(fn,always_2d=True,dtype='float32')
    if mono:x=x.mean(axis=1)
    if r!=sr:
        g=math.gcd(sr,r)
        x=signal.resample_poly(x,sr//g,r//g,axis=0)
    return x.astype(F,copy=False)
@lru_cache(24)
def sample(k,mono=True):
    if (sources/(k+'.json')).is_file():
        fn=sources/json.loads((sources/(k+'.json')).read_text(encoding='utf8'))['file']
    else:
        fn=next(players.glob(k+'.*'))
    return read(fn,mono)
def pitch(x,low=52,high=1180):
    y=x[::3][:sr//6].astype(np.float64)
    if len(y)<50:return 0.
    bins=32768
    mags=np.abs(np.fft.rfft(y*np.hanning(len(y)),bins))
    step=sr/3/bins
    minbin,maxbin=round(low/step),round(high/step)
    p=np.arange(minbin,maxbin)
    spectrum=sum(mags[j*p]*(1/j**.73) for j in range(1,5))
    k=p[np.argmax(spectrum)]
    coeff=np.maximum(mags[k-1:k+2],1e-12)
    delta=.5*(coeff[0]-coeff[2])/(coeff[0]-2*coeff[1]+coeff[2]+1e-20)
    return float(toMidi((k+np.clip(delta,-.5,.5))*step))
def hits(x,th=.09,gap=.103):
    w=882;hop=132
    y=signal.sosfilt(signal.butter(2,115,fs=sr,btype='highpass',output='sos'),x).astype(F)
    frames=np.lib.stride_tricks.sliding_window_view(y,w)[::hop]
    flux=[]
    for j in range(0,len(frames),1500):
        f=np.abs(np.fft.rfft(frames[max(0,j-1):j+1500]*np.hanning(w).astype(F),axis=1))
        diff=np.diff(f**.65,axis=0)
        flux.extend(np.sum(np.maximum(diff,0),axis=1))
    flux=gaussian_filter1d(flux,1.33)
    idx=signal.find_peaks(flux,prominence=np.percentile(flux,99.7)*th,distance=round(gap*sr/hop))[0]
    return [round(max(0,(i*hop+.4*w)/sr-.006),4) for i in idx]
def notes():
    keys={}
    for k in json.loads((players/'provenance.json').read_text(encoding='utf8')):
        if k.endswith('_CC0') or '_' not in k:continue
        x=sample(k)
        start=max(0,int(np.argmax(np.abs(x)>np.max(np.abs(x))*.04)) - 220)
        x=x[start:]
        low=33 if k.startswith(('finger','pick')) else 53
        q=pitch(x[int(sr*.055):int(sr*.5)],low=low)
        keys[k]=[round(q,3),round(start/sr,5),round(len(x)/sr,3)]
    for k in ('mahur_notes','segah_notes','shur_notes','tombak','daf','daf5','kamancheh','bowed','mahur','segah','tork','setar'):
        x=sample(k)
        flags=hits(x[:sr*33] if k=='setar' else x,.145 if k.endswith('_notes') else .117,.18 if k.endswith('_notes') else .095)
        if k=='setar':flags+= [round(92+t,4) for t in hits(x[92*sr:137*sr],.13,.12)]
        results=[]
        for n,u in enumerate(flags):
            z=min(u+.95,flags[n+1] if n+1<len(flags) else len(x)/sr)
            y=x[int(u*sr):int(z*sr)]
            if len(y)<.062*sr:continue
            results.append([u,round(z-u,3),round(pitch(y[800:]),2),round(20*np.log10(np.max(np.abs(y))+.0001),1)])
        keys[k]=results
    (cache/'keys.json').write_text(json.dumps(keys,indent=1,default=float),encoding='utf8')
    for k,v in keys.items():
        if not isinstance(v[0],list):print(k,*v)
        else:print(k, len(v),'times',v[:4])
if __name__=='__main__':notes()
