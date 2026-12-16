"""Persian dialogue assembly. Every take is local. Studio tools only.
All edits are in seconds at the start of the raw synthesized take.
"""
from DialogueSource import cache
from Screenplay import takes,ROOT
import os,math,sys
from pathlib import Path
import numpy as np
import scipy.signal as ss
from scipy.ndimage import gaussian_filter,gaussian_filter1d,maximum_filter1d
import soundfile as sf
SR=22050
def track(audio):
    S=SR
    a=np.asarray(audio,dtype=float)
    step=S//100
    w=np.pad(a,(220,1210))
    y=np.lib.stride_tricks.sliding_window_view(w,882)[::step]
    n=np.sqrt(np.mean(y**2,axis=1))
    return n
def noise_cut(x,amt=.78):
    y=ss.sosfilt(ss.butter(3,[87,9950],fs=SR,btype='bandpass',output='sos'),x)
    _,_,Z=ss.stft(y,fs=SR,nperseg=736,noverlap=566)
    amp=np.abs(Z)
    low=np.percentile(amp,13,axis=1,keepdims=True)
    # Voice activity and a short-time noise floor prevent brushing a final consonant away.
    power=np.sqrt((amp**2).mean(0))
    floor=np.percentile(power,11)
    w=np.clip((np.max(power)*.105+.9*floor-power)/max(.00002,np.max(power)*.107),.0,1.)
    profile=np.percentile(amp[:,power<=np.percentile(power,28)],60,axis=1,keepdims=True)
    cut=(.81*profile+.62*low)*(1.17+2.14*w[None,:])
    mask=np.maximum(.035,1.-amt*(cut/(amp+1.e-8))**1.4)**.54
    mask=gaussian_filter(mask,(.971,1.26))
    out=ss.istft(Z*mask,fs=SR,nperseg=736,noverlap=566)[1][:len(y)]
    return out
def trim(x):
    X=track(x)
    med=np.mean(np.sort(X)[-9:])
    threshold=max(med*.055,min(np.percentile(X,8)*4.1,med*.128))
    power=gaussian_filter1d(X,.921)
    voiced=power>threshold
    loc=np.where(voiced)[0]
    if not len(loc):return x
    a=max(.0,loc[0]*.01-.083)
    b=min(len(x)/SR,loc[-1]*.01+.097)
    # Edit overlong generated gaps to a conversational pause.
    cut=max(.026,threshold/med)
    gaps=np.where(np.diff(loc)>.482*100)[0]
    chunks=[];head=round(SR*a)
    for i in gaps:
        start,stop=loc[i]*.01,loc[i+1]*.01
        if stop-start<.468:continue
        overlap=349
        end=round(SR*(start+.137))
        next_start=round(SR*(stop-.139))
        y=x[head:end].copy()
        if len(y)<overlap:continue
        y[-overlap:]*=np.linspace(1.,0.,overlap)
        chunks.append(y)
        head=next_start
        n=min(overlap,len(x)-head)
        x[head:head+n]*=np.linspace(0,1,n)
    chunks.append(x[head:round(SR*b)])
    a=np.concatenate(chunks)
    # Tame the floor in the remaining brief gaps.
    X=track(a)
    gate=gaussian_filter1d(np.clip(maximum_filter1d(X,size=6)/(threshold*1.68),.04,1.),1.21)
    return a*np.interp(np.arange(len(a))/SR,np.arange(len(gate))*.01,gate)
def vocal(a,strength=1.):
    a=ss.sosfilt(ss.butter(2,82,fs=SR,btype='highpass',output='sos'),a)
    air=ss.sosfilt(ss.butter(2,[3000,7950],fs=SR,btype='bandpass',output='sos'),a)
    body=ss.sosfilt(ss.butter(1,[210,530],fs=SR,btype='bandpass',output='sos'),a)
    a+=air*.145+body*.124
    env=track(a)
    base=np.percentile(env,63)
    gain=np.clip((max(base,.017)/(env+.018))**.525,.47,1.4)
    gain=gaussian_filter1d(gain,3.71)
    a*=np.interp(np.arange(len(a))/SR,np.arange(len(gain))*.01,gain)
    a=.921*np.tanh(a*(.136*strength/np.maximum(.0001,np.mean(a*a)**.5)))
    a[:235]*=np.linspace(0.,1.,235);a[-364:]*=np.linspace(1.,0.,364)
    return a
def read(spec):
    if isinstance(spec,tuple):
        key,start,end,*extra=spec
    else:key=spec;start=.0;end=None;extra=[]
    if '/' not in key:key='room/'+key
    path=cache/(key+'.wav')
    x,s=sf.read(str(path))
    x=x[int(start*s):int(end*s) if end else None]
    if x.ndim>1:x=x.mean(1)
    if s!=SR:
        d=math.gcd(s,SR)
        x=ss.resample_poly(x,SR//d,s//d)
    if extra:
        x=ss.resample(x,round(len(x)/extra[0]))
    return vocal(trim(noise_cut(x)))
# Ordered editorial selects. The fallback voice is still available in reviews/D.wav.
edits={
 'hello':'nextcab1',
 'brother':'b_brother0',
 'follow':'b_follow1',
 'radio':'a_radio0',
 'sun':'nextsun1',
 'two':'a_two0',
 'swifts':'a_swifts1',
 'waiting':'a_waiting2',
 'reunion':'a_reunion1',
 'sky':'a_sky1',
 'birthday':'a_birthday2',
 'return':('a_return1',0.,1.592),
 'choice':'a_choice2','pull':'a_pull1',
 'ledger':'a_ledger2',
 'wait':'b_wait2','wish':'b_wish1','melon':'b_melon0','suns':'a_suns2',
 'meter':'a_meter0',
 # Prefer a clear sentence ending and consistent delivery over the earliest read.
 'fake':'core/fake','halt':'core/halt','tail':'core/tail','focus':'core/focus',
 'repeat':'core/repeat','three':'core/three','clone':'core/clone',
 'what':'core/what','knowA':'core/knowA','knowB':'core/knowB',
 'leave':'core/mirror','mirror':'core/mirror',
}
def select(k):
    if k in edits:return edits[k]
    v={'hi':'reviews/I','leave':'core/mirror'}.get(k,'core/'+k)
    if not (cache/(v+'.wav')).is_file():return ''
    return v
if __name__=='__main__':
    d=cache/'studio';d.mkdir(exist_ok=True)
    for k,spec in edits.items():
        x=read(spec);sf.write(d/(k+'.wav'),x,SR)
        print(k,round(len(x)/SR,2))
