"""Offline instruments and spatial mixing for Tajrish. No sample libraries.
Modal banks represent the strings, membranes and resonating chambers. Audio is returned
as float32, written once as PCM16, then cooked by Unreal. Frequency inputs use hertz.
"""
from pathlib import Path
import numpy as np,scipy.signal as ss,scipy.io.wavfile as wav
from scipy.ndimage import gaussian_filter1d
from functools import lru_cache
import math,time
from math import pi,tau
import os
root=Path(__file__).resolve().parents[1]
folder=root/'Art'/'Audio';folder.mkdir(exist_ok=True)
rate=36000
rng=np.random.default_rng(201701405)
F=np.float32
def clock(sec):return np.arange(round(sec*rate),dtype=F)/rate
def db(level):return 10.**(level/20.)
def raw(N):return rng.standard_normal(N,dtype=F)
def rms(a):return float(np.sqrt(np.mean(a*a)))
def power(a,k=1.):return a*(k/max(rms(a),1.e-7))
def peak(a,k=1.):return a*(k/max(np.max(np.abs(a)),.0000001))
def shape(x):
    t=x.clip(0.,1.)
    return t*t*(3.-2.*t)
def tone(f):return 440.*np.exp2((f-69.)/12.)
def ratio(cents):return np.exp2(cents/1200.)
def sine(hz,t,phase=0.):return np.sin((tau*hz)*t+phase)
def oscillator(f,t):return (np.cumsum(np.broadcast_to(f,t.shape),dtype=float)*(tau/rate)).astype(F)
def env(t,a=.005,r=.05,hold=None):
    return shape(t/a)*shape(((hold if hold is not None else t[-1])-t)/r)
def filter(x,lo=0,hi=0,order=2):
    if lo or hi:
        sos=ss.butter(order,[lo,hi] if lo and hi else lo or hi,btype='bandpass' if lo and hi else 'highpass' if lo else 'lowpass',fs=rate,output='sos')
        x=ss.sosfilt(sos,x,axis=0).astype(F)
    return x
def air(t,lo,hi):return power(filter(raw(len(t)),lo,hi))
def echo(t,cycles,seconds=5,spread=.91):
    # Slowly varying pitch, with controlled edge velocity at the loop.
    return np.sin(tau*cycles*t/seconds+spread*np.sin(tau*t/seconds))
def slap(x,delay=.23,fall=.36,N=5):
    out=x.copy()
    for j in range(1,N):
        k=int(j*delay*rate)
        if k>=len(x):break
        out[k:]+=x[:-k]*fall**j
    return out
def fade(x,a=.008,b=.035):
    j=min(int(a*rate),len(x));k=min(int(b*rate),len(x))
    if j:x[:j]*=np.linspace(0,1,j,dtype=F).reshape((j,)+(1,)*(x.ndim-1))
    if k:x[-k:]*=np.linspace(1,0,k,dtype=F).reshape((k,)+(1,)*(x.ndim-1))
    return x
def mix(y,x,at=0,k=1.,pan=0.,loop=False):
    i=round(at*rate)
    if y.ndim==2:
        if x.ndim==1:x=x[:,None]
        p=(pan+1.)*(pi/4.)
        x=x*(k*np.array([math.cos(p),math.sin(p)],dtype=F))
    else:x=x*k
    if loop:
        i%=len(y)
        j=min(len(y)-i,len(x))
        y[i:i+j]+=x[:j]
        if j<len(x):y[:len(x)-j]+=x[j:]
    else:
        j=max(-i,0)
        stop=min(len(y)-i,len(x))
        if stop>j:y[i+j:i+stop]+=x[j:stop]
def room(x,duration=2.,amount=.181,loop=False):
    y=x if x.ndim==2 else np.stack([x,x],1)
    dry=y.mean(axis=1)
    colors=np.zeros_like(y)
    t=clock(duration)
    for side in range(2):
        a=filter(raw(len(t)),173,7320)*np.exp(-7.*t/duration)*shape((t-.014)/.021)
        b=filter(raw(len(t)),230,3176)*np.exp(-4.*t/duration)*shape((t-.023)/.053)
        a=power(a+.645*b)
        for z,g in [(.017,.13),(.039,.09),(.073,.08),(.099,.052),(.127,.067)]:
            a[int(rate*(z+rng.uniform(-.006,.006)))]+=g*np.sqrt(len(t))
        ir=a/np.sqrt(np.sum(a*a))
        echo=ss.oaconvolve(dry,ir)
        colors[:,side]=echo[:len(y)]
        if loop:colors[:len(echo)-len(y),side]+=echo[len(y):]
    return y+colors*amount
def loopify(x,sec=.29):
    # Blend two segments of a long sound. The trimmed endpoint now leads into its start.
    n=min(round(rate*sec),len(x)//3)
    out=x[n:].copy()
    a=np.linspace(0,1,n,dtype=F).reshape((n,)+(1,)*(x.ndim-1))
    out[-n:]=np.cos(a*pi/2)*out[-n:]+np.sin(a*pi/2)*x[:n]
    return out
def master(name,x,loud=-21.,maxpeak=.912,loop=False,off=.033):
    y=filter(np.nan_to_num(x),26)
    y=power(y,db(loud))
    y=maxpeak*np.tanh(y/maxpeak)
    if not loop:y=fade(y,.0025,off)
    else:
        # Small symmetric taper at the wrap avoids codec transients.
        n=int(.004*rate)
        blend=np.linspace(0.,1.,n,dtype=F).reshape((n,)+(1,)*(y.ndim-1))
        a=(y[0]+y[-1])*.5
        y[:n]=a+(y[:n]-a)*blend
        y[-n:]=a+(y[-n:]-a)*(1.-blend)
    assert np.isfinite(y).all()
    pcm=np.round(np.clip(y,-1.,.999969)*32767.+.4*(rng.random(y.shape,dtype=F)-rng.random(y.shape,dtype=F))).astype('<i2')
    wav.write(folder/(name+'.wav'),rate,pcm)
    print(name,'%.3fs, %.1f dB, peak %.1f'%(len(y)/rate,20*math.log10(rms(y)+1.e-7),20*math.log10(np.max(np.abs(y))+1.e-7)),flush=True)
    return y
@lru_cache(maxsize=230)
def course(note,kind=0,articulation=0):
    # Several close strings share the bridge of a hammered zither. Slightly uneven
    # tension and stiffness introduce real beating and partial-dependent decay.
    hz=tone(note)
    sustain=[1.58,1.0,2.48,.697][kind]
    t=clock(sustain*1.74)
    v=t*hz
    d=np.zeros_like(t)
    decay=4.13/(sustain*(1.42/(.55+(hz/430.)**.52)))
    pos=[.293,.217,.439,.187][kind]+.006*articulation
    bright=[.493,.851,.438,.622][kind]
    for fil,amp in [(-2.137,.61),(1.346,.58),(4.4,.17),(-.236,.27)][:4 if kind==0 else 2]:
        b=hz*ratio(fil)*tau
        for j in range(1,min(23 if kind==1 else 15,int(14700./hz)+1)):
            mag=np.sin(j*pi*pos)*(1./j)**bright
            damper=np.exp(-t*decay*(.758+.144*j+.069*(j**1.21)))
            freqs=j*np.sqrt(1.+[.000132,.000022,.000079,.000039][kind]*j*j)
            phase=t*(b*freqs)+.089*j*(1.-np.exp(-58*t))+.32*fil*j
            d+=np.sin(phase)*damper*(amp*mag)
    # Add wood and felt attack from a short filtered impulse.
    d*=shape(t/(.00165 if kind==1 else .0028))
    short=t[:int(.159*rate)]
    d[:len(short)]+=(air(short,1470,6129)*.153+.37*sine(877.,short))*np.exp(-short*89.)*shape(short/.0013)
    grain=filter(d,303.,893.,1)*.26+filter(d,1433.,2602.,2)*.107
    return peak(fade(d+grain,.0011,.101))
@lru_cache(maxsize=84)
def glass(note,ring=0):
    t=clock(2.12)
    hz=tone(note)
    a=np.zeros_like(t)
    for p,k,g in [(1.,1.,3.51),(2.014,.54,6.86),(2.954,.146,5.02),(4.096,.271,10.5),(5.602,.228,15.91),(8.218,.042,17.31)]:
        a+=k*np.exp(-g*t)*sine(hz*p,t,.32*p+.3*np.cos(t*11.))
    a=fade(a,.004,.087)
    return peak(a)
@lru_cache(maxsize=84)
def bow(note,length,touch=0):
    t=clock(length+.34);f=tone(note)
    hz=f*ratio(np.sin(tau*5.63*t+.22*np.sin(9.*t))*(10.+13.*shape(t/.24))+touch*33.*np.exp(-17.*t)-6.*np.exp(-6.*t))
    wind=air(t,1990,6719)
    ph=oscillator(hz,t)+wind*.006
    a=.647*np.sin(ph)+.391*np.sin(ph*2)+.217*np.sin(ph*3)+.268*np.sin(ph*4)+.143*np.sin(ph*6)+.079*np.sin(ph*7)
    a+=.044*wind+.052*air(t,619,1781)
    a*=env(t,.095,.325)*(.97+.055*sine(5.63,t))
    return peak(filter(a,75,4511))
@lru_cache(maxsize=92)
def reed(note,length,source=0):
    t=clock(length+.282);hz=tone(note)
    start=source-note if source else -.23
    cents=100*start*np.exp(-t*39.)+14.89*np.sin(31.*t+.47*np.sin(8.17*t))*shape(t/.29)-23.*(1.-shape((t[-1]-t)/.219))
    breath=air(t,387,7317);puff=air(t,812.,2590)
    ph=oscillator(hz*ratio(cents),t)
    a=np.sin(ph+.017*breath)+.249*np.sin(2.*ph+.036*puff)+.174*np.sin(3.*ph)+.057*np.sin(4.*ph)+.098*np.sin(5.*ph)
    a=a*(.82+.073*np.sin(2.37*t+.32)+.044*sine(5.37,t))*env(t,.041,.247)
    a+=(.091*breath+.084*puff)*env(t,.02,.231)*(.33+.67*np.exp(-7.33*t))
    return peak(filter(a,142.,7500))
@lru_cache(maxsize=128)
def string(note,beats,breath=1):
    t=clock(beats+1.27)
    f=tone(note)
    a=np.zeros_like(t)
    for k,(d,g) in enumerate([(-7.,.46),(1.,.67),(5.7,.426),(12.,.163)]):
        phi=oscillator(f*ratio(d+2.4*np.cos(t*2.31+k*.316)),t)+k*2.73
        for j in range(1,9):
            a+=np.sin(j*phi+.015*j*np.cos(t*9.11))*((.743**j)/j**.546)*g
    a*=.844+.14*np.sin(t*4.61)
    a*=env(t,min(.39,.39*beats),1.16)
    return peak(a)
@lru_cache(maxsize=128)
def bass(note,length):
    t=clock(length+.159)
    f=tone(note)
    ph=oscillator(f*ratio(18.*np.exp(-t*38.)),t)
    core=np.sin(ph)+.31*np.sin(2*ph)+.161*np.sin(3*ph)+.068*np.sin(4*ph)
    tone1=core+.187*np.sin(5*ph)*np.exp(-t*24.)
    tone1*=env(t,.008,.155)*(.66+.47*np.exp(-t*8.6))
    return peak(np.tanh(tone1*1.61))
@lru_cache(maxsize=60)
def hand(name,index=0):
    t=clock(.63)
    f=rng.uniform(.965,1.037)
    def bell(fhz,drop=0.,speed=61.):
        return np.sin(f*(fhz*t+(drop/speed)*(1.-np.exp(-speed*t)))*tau)
    def decay(k):return np.exp(-k*t)
    high=air(t,5279,12760);mid=air(t,972,4919)
    if name=='tom':
        a=bell(128,58)*decay(12.4)+.451*bell(255,59)*decay(17.)+.332*bell(337)*decay(22.)+.119*bell(571)*decay(27.)
        a+=(high*.146+mid*.638+air(t,102,489)*.83)*decay(98.)
    elif name=='skin':
        a=.73*bell(278,104)*decay(18.)+.55*bell(492,51)*decay(27.)+.242*bell(758)*decay(31.)
        a+=(.546*mid+.224*high)*decay(53.)
    elif name=='ring':
        a=.231*mid*decay(42.)+.52*high*decay(28.)
        for h in [3655,7839,8153,9327,11761]:a+=.227*bell(h,225)*decay(28.+.00239*h)
    elif name=='snap':
        a=mid*decay(44.)+.57*bell(746,185)*decay(62.)+.25*high*decay(56.)
    elif name=='kick':
        a=bell(57,84,58.)*decay(9.24)+.32*bell(109,96,63.)*decay(17.)+(mid+high)*.133*decay(143.)
    elif name=='clap':
        a=(.86*mid+.23*high)*decay(23.)
        for x in [.012,.027,.042]:a+=.51*air(t,1083,8246)*np.exp(-56.*np.abs(t-x))*shape((t-x)/.0019)
    elif name=='sand':
        a=(.83*high+mid*.123)*env(t,.022,.01)*decay(36.)
    elif name=='wood':
        a=bell(418.,133)*decay(39.)+.41*bell(2184.)*decay(67.)+.666*mid*decay(109.)
    elif name=='frame':
        a=bell(181,37)*decay(13.5)+.511*bell(243)*decay(21.3)+.31*bell(409)*decay(34.)+mid*.356*decay(71.)+high*.146*decay(9.57)
    return peak(fade(a,.001,.034))
