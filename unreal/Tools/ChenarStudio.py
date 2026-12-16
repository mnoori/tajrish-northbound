"""Radio Chenar's offline sample players, synthesis and stereo mix.

Source recordings and licenses live under Art/Chenar. The score has its own
timeline in eighths, independent of Unreal's variable refresh and game clocks.
"""
from ChenarLab import *
from scipy.ndimage import maximum_filter1d
import os,hashlib
tau=math.tau
def db(level):return 10**(level/20.)
def secs(t):return round(t*sr)
def timebase(t):return np.arange(secs(t),dtype=F)/sr
def sbend(t):
    z=np.clip(t,0.,1.)
    return z*z*(3.-2.*z)
def filt(x,lo=0,hi=0,order=2):
    if not lo and not hi:return x
    mode='bandpass' if lo and hi else 'highpass' if lo else 'lowpass'
    sos=signal.butter(order,[lo,hi] if lo and hi else lo or hi,btype=mode,fs=sr,output='sos').astype(F)
    return signal.sosfilt(sos,x,axis=0).astype(F,copy=False)
def fade(x,a=.002,r=.04):
    n=min(len(x),secs(a));m=min(len(x),secs(r))
    if n:x[:n]*=np.linspace(0.,1.,n,dtype=F).reshape((-1,)+(1,)*(x.ndim-1))
    if m:x[-m:]*=np.linspace(1.,0.,m,dtype=F).reshape((-1,)+(1,)*(x.ndim-1))
    return x
def energy(x):
    return float(np.sqrt((x*x).mean()+1e-12))
def norm(x,goal=.242,limit=.91):
    # Keep inherent dynamics and attack. No upward gain on a decaying note.
    frames=len(x)//880
    y=x if x.ndim==1 else x.mean(axis=1)
    e=energy(y)
    if frames:e=float(np.sqrt(np.max(np.mean(y[:frames*880].reshape(frames,-1)**2,axis=1))))
    return np.asarray(x,dtype=F)*min(goal/max(.0001,e),limit/max(.001,np.max(np.abs(x))))
def panadd(dest,x,t,v,p=0.):
    b=secs(t);offset=max(0,-b);b=max(0,b)
    size=min(len(dest)-b,len(x)-offset)
    if size<=0 or abs(v)<1e-6:return
    x=x[offset:offset+size]
    if dest.ndim==1:
        dest[b:b+size]+=x*v
    elif x.ndim==1:
        dest[b:b+size,0]+=x*(v*math.sqrt(1.-p))
        dest[b:b+size,1]+=x*(v*math.sqrt(1.+p))
    else:dest[b:b+size]+=x*np.array([v*math.sqrt(1.-p),v*math.sqrt(1.+p)],dtype=F)
def shifted(x,semi,length=None,shape=0.):
    rate=2.**(semi/12)
    n=int(len(x)/rate)-2
    if length is not None:n=min(n,secs(length))
    if n<1:return x[:0]
    if rate>1.18:x=filt(x,hi=min(19200,19400/rate),order=4)
    t=np.arange(n,dtype=F)*rate
    if shape:t-=rate*(1.-np.exp(-t/(sr*.053)))*(sr*.053*shape/17.31)
    a=np.arange(len(x),dtype=F)
    if x.ndim==1:return np.interp(t,a,x).astype(F)
    return np.column_stack([np.interp(t,a,y).astype(F) for y in x.T])

# The approved note boundaries are part of the performance. Re-detection
# in ChenarLab writes a scratch index so it cannot alter a fresh render.
keys=json.loads((art/'PlayerIndex.json').read_text(encoding='utf8'))
def midi(k):
    s=k.split('_')[1]
    return 12*(int(s[-1])+(1 if k.startswith(('gtr','piano')) else 2))+('C C# D D# E F F# G G# A A# B'.split().index(s[:-1]))
bank={}
for k,(n,on,duration) in [(k,v) for k,v in keys.items() if not isinstance(v[0],list)]:
    tag=k.split('_')[0]
    # Some orchestral recordings play louder partials than fundamentals.
    intended=n if tag in ('finger','pick') else midi(k)
    if abs(n-intended)>1.:n=intended
    bank.setdefault(tag,[]).append((k,on,n,min(duration,6.6)))

for group,notes in {
    'mahur_notes':[47.95,49.88,51.89,52.96,55.,56.96,59.,59.9,61.89,63.8,65.15,67.,68.95,71.12,72.23],
    'shur_notes':[55.,56.36,57.94,59.96,61.94,63.44,65.,67.06],
    'segah_notes':[56.29,57.94,59.9,61.32,63.17,64.96,66.85,68.27],
}.items():
    for i,n in enumerate(notes+notes[::-1]):
        t,d,_,_=keys[group][i]
        # The upper and lower courses have different decay and resonances.
        if i in (14,15,29) and group=='mahur_notes':d=1.67
        if i in (7,15) and group=='shur_notes':d=1.52
        bank.setdefault('tar',[]).append((group,t,n,d-.010))
for n,at,d in [(68.88,108.255,.801),(70.92,109.255,.785),(68.90,112.32,.267),(67.6,118.71,.297),
               (68.84,120.06,.592),(66.09,131.859,.489),(63.79,135.029,.50),(63.64,136.675,.74)]:
    bank.setdefault('setar',[]).append(('setar',at,n,d))
for n,at,d in [(74.3,4.264,.80),(75.15,6.596,.286),(77.13,7.075,.347),(71.97,15.10,.872),
               (70.08,20.17,.32),(67.25,25.3,1.11)]:
    bank.setdefault('kaman',[]).append(('kamancheh',at,n,d))

@lru_cache(136)
def source(k,on,length):
    y=sample(k)[secs(max(0,on-.005)):secs(on+length)].copy()
    return fade(filt(y,lo=29),.00082,.029)
@lru_cache(420)
def instrument(kind,key,rr):
    # A little pitch movement on each attack survives in the musician's take.
    choices=sorted(bank[kind],key=lambda a:abs(key-a[2]))
    best=abs(key-choices[0][2])
    options=[a for a in choices if abs(key-a[2])<best+.23]
    name,on,base,d=options[rr%len(options)]
    y=source(name,on,d)
    y=shifted(y,key-base,4.85)
    if kind in ('finger','pick'):
        y=filt(y,lo=31,hi=4700)
        y=.78*np.tanh(norm(y,.281)*1.88)
    elif kind=='gtr':y=filt(y,lo=119,hi=6990)
    elif kind in ('tar','setar'):y=filt(y,lo=102,hi=10110)
    elif kind=='kaman':y=filt(y,lo=165,hi=6200)
    elif kind in ('horn','brass'):y=filt(y,lo=95,hi=8730)
    return norm(y)
@lru_cache(280)
def synth(kind,key):
    # Stereo width is added later. Monophonic patches retain a defined centre.
    t=timebase({'chime':2.32,'sub':1.98,'pluck':1.08,'mallet':1.39,'lead':1.84,'pad':3.98,'keys':3.83,'organ':1.82,'spark':.58,'santur':1.92}[kind])
    f=hz(key);ph=t*tau*f
    if kind=='keys':
        # A decaying tine strikes the pickup; sustained notes lose upper partials.
        bend=ph+.49*np.sin(30.8*t)*t
        y=np.sin(bend+(.056+.742*np.exp(-7.6*t))*np.sin(2.002*ph))
        y+=.164*np.sin(2.006*ph+.21)*np.exp(-1.88*t)+.073*np.sin(ph*6.93)*np.exp(-14.2*t)
        y*=np.exp(-t*.94)*(.74+.26*np.cos(2*t))
        y*=.935+.065*np.sin(22.3*t)
    elif kind=='pad':
        y=np.zeros_like(t)
        for shift,width in [(.995,.59),(1.,1.),(1.0035,.69)]:
            a=shift*ph+.07*np.sin((11.3+width)*t)
            for j,v in enumerate([1.,.466,.174,.124,.105,.055,.031],1):y+=width*v*np.sin(a*j+v)
        y*=.81+.12*np.sin(2.87*t)
        y*=sbend(t/.234)
    elif kind in ('pluck','lead','spark'):
        p=ph+.16*np.sin(31.*t)*sbend(t/.24)
        y=np.zeros_like(t)
        for i in range(1,10):
            j=(i-1)/9
            y+=np.sin(p*i+.59)*((1.-j)**2)*np.exp(-j*14*t)
        y+=.43*np.sin(.996*ph)+.26*np.sin(ph*1.994)
        y=np.tanh(.95*y)*np.exp(-t*{'lead':.32,'spark':8.6,'pluck':3.7}[kind])
    elif kind=='organ':
        p=ph+.187*np.sin(29*t)
        y=np.sin(p)+.582*np.sin(p*2)+.39*np.sin(p*3.002)+.246*np.sin(.5*p)
        y=(y+.115*np.sin(p*6)*np.exp(-t*20))*(.86+.106*np.sin(33.*t))
    elif kind=='sub':
        p=ph+.179*(1.-np.exp(-43*t))
        y=np.tanh(1.21*np.sin(p)+.286*np.sin(2*p)+.256*np.sin(3*p)*np.exp(-5.1*t))*np.exp(-.58*t)
    else:
        y=np.zeros_like(t)
        if kind=='santur':
            # Four strings, imperfect unison and a felt-covered hammer.
            for det in (.9964,.9993,1.0012,1.004):
                for j,amount in enumerate((1.,.79,.286,.46,.258,.063,.18,.062,.079),1):
                    y+=amount*np.sin(j*ph*det*(1.+.00028*j*j)+j*det*28)*np.exp(-t*(1.85+j*.89))
            y+=.074*np.random.default_rng(round(100*key)).standard_normal(len(t))*np.exp(-146*t)
        else:
            for j,a,k in [(1.,1.,2.89),(2.001,.41,3.8),(3.976,.29,6.9),(7.116,.092,11.),(9.70,.154,19.)]:
                y+=a*np.sin(ph*j)*np.exp(-t*k)
            if kind=='mallet':y*=np.exp(-4.59*t)
    return norm(fade(y,.002,.12))

def play(kind,key,duration,rr=0,bend=0.):
    n=round(key*100)/100.
    v=instrument(kind,n,rr%2 if kind=='tar' else 0) if kind in bank else synth(kind,n)
    tail={'finger':.052,'pick':.046,'keys':.156,'piano':.385,'violin':.27,'cello':.235,'pad':.36,
          'santur':.49,'tar':.18,'setar':.163,'sub':.053,'gtr':.058,'chime':.803,'mallet':.274,
          'brass':.188,'horn':.151,'spic':.2,'mute':.126,'flute':.116,'kaman':.086}.get(kind,.108)
    length=secs(duration+tail)
    y=v[:length].copy()
    if bend:y=shifted(y,0,shape=bend)
    return fade(y,.00165 if kind not in ('violin','pad','flute','cello') else .027,min(tail,.41*len(y)/sr))

def rngseed(name):
    return int.from_bytes(hashlib.sha256(name.encode()).digest()[:4],'big')
@lru_cache(90)
def beat(kind,variation):
    rng=np.random.default_rng(rngseed(kind+str(variation)))
    def noise(t,lo,hi):return norm(filt(rng.standard_normal(len(t),dtype=F),lo,hi),.187)
    def sweep(t,a,b,d):return np.sin(tau*(b*t+(a-b)/d*(1.-np.exp(-d*t))))
    if kind in ('tom','bak','roll','daf','frame','tap'):
        filename={'tom':'tombak','bak':'tombak','roll':'tombak','daf':'daf5','frame':'daf','tap':'daf5'}[kind]
        candidates={'tom':[38,44,49],'bak':[28,31,35],'roll':[9,15,13],'daf':[0,2,0],'frame':[0,1,3],'tap':[1,3,1]}[kind]
        a,d,*_=keys[filename][candidates[variation%3]]
        y=sample(filename)[secs(max(0,a-.009)):secs(a+d-.008)]
        y=filt(y,lo=39 if kind not in ('bak','roll') else 217)
        y=shifted(y,([-.1,.07,.24][variation%3])-(1.3 if kind=='tom' else 0.))
        return norm(fade(y,.0009,.041))
    if kind in ('snare','stick','snrsoft','rings','tings','ringroll','clave','bell','quinto','crash','splash','ride','boom','swell'):
        x=sample(kind);start=0 if kind in ('ringroll','swell') else max(0,np.argmax(np.abs(x)>np.max(np.abs(x))*.041)-185)
        y=shifted(x[start:],[0.,-.58,.43][variation%3],3.33)
        return norm(fade(y,.0007,.038))
    if kind in ('kick','deep','heel'):
        t=timebase(.614)
        f={'kick':56.,'deep':45.,'heel':77.}[kind]
        y=sweep(t,176.,f,47.)*np.exp(-t*(11.2 if kind=='kick' else 7.6))
        y+=.37*sweep(t,353.,f*2.,61.)*np.exp(-t*24.7)
        y+=.31*noise(t,1450,4903)*np.exp(-107*t)
        y=filt(np.tanh(1.58*y),lo=27.,hi=9500.)
    elif kind in ('hat','open','sand','zh'):
        t=timebase(.53 if kind=='open' else .23)
        f0=np.array([313,372,474,619,791,850,1114.])*rng.uniform(.961,1.04)
        y=np.zeros_like(t)
        for f in f0:y+=np.sign(np.sin(t*f*tau))
        y=norm(filt(y,6100,14800))*.59+noise(t,7530,15780)
        y*=np.exp(-t*{'hat':53.,'open':9.5,'sand':36.,'zh':24.}[kind])
        if kind=='sand':y*=sbend(t/.028)
    elif kind=='clap':
        t=timebase(.47);y=np.zeros_like(t)
        for a in (0.,.008,.019,.031):
            at=a*rng.uniform(.93,1.2)
            y+=noise(t,760,8900)*np.exp(-112.*np.abs(t-at))
        y+=.49*noise(t,1020,4630)*np.exp(-23.*np.abs(t-.035))
    elif kind=='back':
        t=timebase(.421)
        y=.34*sweep(t,325.,186.,76.)*np.exp(-t*27.)
        y+=noise(t,1100.,10123)*np.exp(-t*19.8)+.73*noise(t,253.,2300.)*np.exp(-t*34.)
        y=np.tanh(y*2.17)
    elif kind=='snap':
        t=timebase(.236)
        y=noise(t,2700,6410)*np.exp(-102.*t)+.34*sweep(t,703.,512.,152.)*np.exp(-117*t)
    else:raise ValueError(kind)
    return norm(fade(y,.0007,.049))
def write(fn,x):
    tmp=cache/('publishing_'+fn.stem+'.wav')
    sf.write(tmp,x,sr,subtype='PCM_16')
    os.replace(tmp,fn)
def envelope(x,stride=220):
    n=len(x)//stride
    a=x[:n*stride].reshape(n,-1)
    return np.sqrt(np.mean(a*a,axis=1)+1e-10)
def weight(x,v,stride):
    # Process small slabs to avoid temporary float64 curves on long songs.
    idx=np.arange(len(v))*stride
    for i in range(0,len(x),sr*5):
        y=x[i:i+sr*5]
        s=np.interp(np.arange(i,i+len(y)),idx,v).astype(F)
        y*=s[:,None] if x.ndim==2 else s
def echo(x,delay,amount,hi,lo=92,offset=.011,feedback=.42):
    # A filtered two-tap, alternating stereo echo.
    for sign in (-1,1):
        for repeat in (1,2):
            n=secs(delay*repeat+sign*offset)
            if n>=len(x):continue
            src=0 if sign>0 else 1
            x[n:,src]+=filt(x[:-n,1-src],lo,hi)*(amount*feedback**(repeat-1))
def room(x,decay=.79,mix=.21):
    # Distinct early reflections and diffuse late field, short FFT partitions.
    t=timebase(decay)
    rng=np.random.default_rng(int(decay*125))
    for j in range(2):
        body=rng.standard_normal(len(t),dtype=F)*np.exp(-t*6.1/decay)*sbend((t-.012)/.034)
        h=body/math.sqrt(np.sum(body*body))
        for k,dt in enumerate((.021,.039,.063,.087)):h[secs(dt+rng.random()*.011)]+=(.41-.067*k)*(-1)**k
        wet=signal.oaconvolve(filt(x[:,j],215.,8090),h)[:len(x)]
        x[:,j]+=wet*mix
def limit(x,ceiling=.874):
    frame=88
    blocks=len(x)//frame
    peaks=np.max(np.abs(x[:blocks*frame].reshape(blocks,-1)),axis=1)
    peak=np.append(peaks,np.max(np.abs(x[blocks*frame:])) if blocks*frame<len(x) else peaks[-1])
    loud=maximum_filter1d(peak,13)
    gain=np.minimum(1.,ceiling/np.maximum(.001,loud))
    gain=gaussian_filter1d(gain,1.72)
    weight(x,gain,frame)
    np.clip(x,-ceiling,ceiling,out=x)
def master(x,target=-16.7):
    x=filt(x,28,18400)
    env=envelope(x)
    avg=gaussian_filter1d(env,22.)
    g=np.clip((.28/np.maximum(avg,.017))**.236,.59,1.27)
    weight(x,g,220)
    # Match mean energy only across the active programme.
    env=envelope(x)
    x*=db(target)/energy(env[env>np.percentile(env,83)*.132])
    for i in range(0,len(x),sr*4):
        y=x[i:i+sr*4]
        y[:]=np.tanh(1.32*y)/1.32
    limit(x,.847)
    return fade(x,.018,.76)
def clean():
    sample.cache_clear()
    source.cache_clear()
    instrument.cache_clear()
    synth.cache_clear()
    beat.cache_clear()
