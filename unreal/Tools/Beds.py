"""One evening in Tajrish. Stereo beds and moving vehicles.
The ambient voices are extracts from the game's own fictional performances.
"""
from Resonance import *
def softness(t,dt=1.):
    r=np.arange(0.,t[-1]+dt,dt)
    return np.interp(t,r,rng.uniform(.49,1.05,len(r))).astype(F)
def canopy():
    t=clock(28.5)
    tones=[]
    wind=softness(t,2.16)*.887
    for j in range(2):
        own=softness(t,.479)
        base=air(t,495.,1123.)*.199+air(t,1713.,7805.)*.251+air(t,85.,335.)*.518
        y=base*own*wind*(.89+.16*sine(.377,t))
        for k in range(157):
            i=rng.uniform(.2,t[-1]-.42)
            u=clock(rng.uniform(.075,.69))
            mix(y,air(u,831,7891)*env(u,.062,.196)*softness(u,.062),i,rng.uniform(.008,.121))
        tones.append(y)
    b=np.stack(tones,1)
    def call(start,end,length,vibrato):
        v=clock(length)
        slope=v/length
        core=oscillator(start+(end-start)*slope+vibrato*np.sin(42.*slope),v)
        shape0=env(v,.018,.053)
        return (.58*np.sin(core)+.126*np.sin(core*2)+.048*air(v,2900.,4783.))*shape0
    for s in [1.91,3.13,8.16,12.87,19.82,25.17]:
        pan=rng.uniform(-.75,.8)
        k=rng.uniform(.116,.461)
        which=s>7.2 and s<17.
        freq=rng.uniform(2190.,3410.)
        for j in range(3 if which else 2):
            f=freq*(.761 if j==0 else 1.077)
            mix(b,call(f,f*.826,.19,.041*f),s,k,pan)
            if which or j==1:mix(b,call(f*.756,f*.91,.128,.026*f),s+.166,k*.757,pan+.042)
            s+=rng.uniform(.371,.639)
    master('Chenar',loopify(room(b,1.32,.131),.5),-23.4,loop=True)
def water():
    t=clock(13.49)
    b=[]
    for j in range(2):
        y=air(t,86.,833.)*.481+air(t,522.,3941.)*.493+air(t,3851.,10853.)*.317
        y*=softness(t,.31)*.671+.327
        for k in range(473):
            f=rng.uniform(471,4104)
            u=clock(rng.uniform(.034,.098))
            y1=np.sin(oscillator(f*(1.-.65*np.exp(-97.*u)),u))*np.exp(-67.*u)
            mix(y,fade(y1,.001,.013),rng.uniform(0.,t[-1]),rng.uniform(.061,.871))
        b.append(y)
    master('Fountain',loopify(np.stack(b,axis=1),.49),-22.,loop=True)
def engine_by(duration,k,lo=77.):
    t=clock(duration)
    s=t/(duration*.5)-1.
    shift=.47-s*.5
    dop=1.-k*s/np.sqrt(s*s+.06)
    f=oscillator((lo+7.*np.sin(t*1.86))*dop,t)
    piston=.73*np.sin(f)+.34*np.sin(f*2)+.13*np.sin(f*4)
    b=(.456*piston+air(t,68.,487.)*.561+air(t,372,1661.)*.464+air(t,2433.,8188.)*.187)
    b*=env(t,.234,.389)*(.36/(.081+s*s)**.621)
    return b
def passing():
    for j,speed in enumerate([8.7,14.64]):
        x=engine_by(2.4,speed/343.,lo=72+39*j)
        master('DriveBy%d'%j,x,-22.1)
    t=clock(41.)
    b=[]
    for j in range(2):
        y=air(t,43.,163.)*.66+air(t,171.,626.)*.289+air(t,614.,1925.)*.123+air(t,1896.,7394.)*.064
        y*=softness(t,2.73)+.14
        b.append(y)
    z=np.stack(b,1)
    for j in range(19):
        pan=rng.uniform(-.761,.736);delta=.245 if j%2 else -.249
        sec=rng.uniform(2.74,6.94)
        x=engine_by(sec,rng.uniform(.024,.047),rng.uniform(68.,163.))
        v=np.linspace(pan-delta,pan+delta,len(x),dtype=F)
        y=np.stack([x*(1.-v),x*(1.+v)],1)
        mix(z,y,rng.uniform(1.,35.14),rng.uniform(.149,.626))
    for i,p in enumerate([2.94,3.476,15.791,34.391]):
        _,a=wav.read(folder/('Taxi%d.wav'%(2 if i<2 else i%3)))
        x=a.astype(F)/32768.
        mix(z,filter(x,95.,1570.),p,1.76 if i<3 else 1.122,[-.573,-.562,.409,.109][i])
    master('Valiasr',loopify(room(z,1.731,.211),1.),-22.81,loop=True)
def market():
    t=clock(28.18)
    z=np.zeros((len(t),2),dtype=F)
    q=[f for f in (folder.glob('VO_*.wav')) if f.stem[3:].startswith(('local','glow'))]
    assert len(q)>6
    for j in range(224):
        fs,x=wav.read(rng.choice(q))
        raw=x.astype(F)/32768.
        if x.ndim>1:raw=raw.mean(axis=1)
        n=int(fs*rng.uniform(.74,1.56))
        if len(x)>n:
            i=int(rng.uniform(0,len(x)-n));raw=raw[i:i+n]
        out=ss.resample(raw,int(len(raw)*rate/fs*rng.uniform(.826,1.131)))
        y=filter(fade(out,.117,.241),118.,rng.uniform(597.,2108.))
        mix(z,power(y),rng.uniform(0.,t[-1]),rng.uniform(.069,.439),rng.uniform(-.836,.836),True)
    for j in range(18):
        s=rng.uniform(.5,t[-1]-.2)
        f=rng.uniform(2039,3987)
        u=clock(.419)
        a=.648*sine(f,u)+.389*sine(f*1.733,u)+air(u,6521,11274)*.34
        mix(z,a*np.exp(-u*21.),s,rng.uniform(.128,.671),rng.uniform(-.72,.75))
    master('Bazaar',loopify(room(z,1.647,.457),.18),-23.67,loop=True)
if __name__=='__main__':
    import sys
    for f in [canopy,water,passing,market]:
        if len(sys.argv)==1 or f.__name__ in sys.argv:f()
