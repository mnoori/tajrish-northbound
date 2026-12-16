"""Author the driving and pedestrian cues. No synthesis or file I/O in the audio callback.

Uses the same CC0 recordings indexed for Radio Chenar. All vehicle and contact
cues except the wet-road wash are mono so the game can place them in space.
"""
from ChenarStudio import *
import argparse

def seed(tag):
    global rng
    rng=np.random.default_rng(rngseed(tag))
def noise(t,lo,hi):
    y=filt(rng.standard_normal(len(t),dtype=F),lo,hi)
    return y/max(.00001,energy(y))
def curve(t,rate):
    n=round(len(t)*rate/sr)+3
    return np.interp(t,np.arange(n)/rate,rng.uniform(-1.,1.,n)).astype(F)
def phase(freq):
    return np.cumsum(freq,dtype=np.float64).astype(F)*(tau/sr)
def match(x,level):
    x*=db(level)/max(1.e-6,energy(x))
    return x
def join(a,b,width):
    count=secs(width)
    x=np.arange(count,dtype=F)/count*tau*.25
    if a.ndim==2:x=x[:,None]
    return np.concatenate([a[:-count],a[-count:]*np.cos(x)+b[:count]*np.sin(x),b[count:]])
def seam(x,width):
    # Return a rotation whose final sample directly precedes its first.
    count=secs(width)
    return join(x[len(x)//2:],x[:len(x)//2],width)
def export(key,x,level,loop=0.,band=(28,16000)):
    x=filt(x,*band)
    if loop:x=seam(x,loop)
    else:fade(x,.0011,.057)
    match(x,level)
    limit(x,.834)
    write(audio/(key+'.wav'),x)
    print('%-15s %7.3f sec, %5.1f dB RMS, peak %.3f'%(key,len(x)/sr,20*np.log10(energy(x)),np.max(np.abs(x))),flush=True)

def street():
    """Navab highway and light rain in Tehran. Leave out the foreground conversation."""
    seed('morning')
    def capture(key,start,end,stereo=True):
        src=cache/(key+'.wav')
        if not src.exists():
            sample(key,False)
            sample.cache_clear()
        with sf.SoundFile(src) as f:
            f.seek(secs(start))
            x=f.read(secs(end-start),dtype=F,always_2d=True)
            if not stereo:return x.mean(axis=1)
            return x
    # Quiet and busy stretches overlap. The specific horn and close pass are
    # excluded here and played at the corresponding traffic actor instead.
    a=match(capture('tehran',93.41,132.84),-21.3)
    b=match(capture('tehran',38.67,55.46),-21.8)
    c=join(a,b,2.24)
    del a,b
    c+=.216*filt(c,285,980)
    export('Navab',c,-22.41,2.277,(36,9770))
    del c
    y=capture('tehran',75.576,75.982,False)
    y=filt(y,386,4890,4)
    y+=1.31*filt(y,410,481,3)
    export('RoadHorn',fade(y,.094,.151),-19.2)
    for key,start,end,shift in [('PassSoft',78.91,82.04,-1.17),('PassFast',53.34,56.23,1.02)]:
        x=capture('tehran',start,end,False)
        x=norm(filt(x,66,8450),.19)
        # A light doppler on the close pass, with a wider street reflection.
        n=secs(2.45)
        t=np.arange(n,dtype=F)/sr
        speed=2.**(shift/12.)*(1.03-.061*np.tanh((t-.947)*4.))
        y=np.interp(np.cumsum(speed),np.arange(len(x)),x).astype(F)
        y+=.241*filt(y,357,1843)+.019*noise(t,2800,7300)
        y*=.076+.944/(1.+((t-.944)*2.16)**2)
        export(key,fade(y,.24,.441),-20.2)
    rain=join(capture('rain',4.,34.52),capture('rain',45.19,81.36),1.42)
    export('Drizzle',rain,-22.5,2.04,(132,14500))
    del rain
    wet=capture('rain',19.7,30.02)
    t=np.arange(len(wet),dtype=F)/sr
    for i in range(2):
        splatter=noise(t,1370.,9770.)*(.91+.217*curve(t,6.3))
        sweep=noise(t,217.,1937.)*(.88+.173*curve(t,.91))
        wet[:,i]=norm(filt(wet[:,i],347,13400),.213)+.104*splatter+.137*sweep
        wet[:,i]*=.881+.084*curve(t,.916)+.142*curve(t,3.31)
    export('TyreWet',wet,-20.7,.677,(124,13400))
    del wet
    for z in range(2):
        x=capture('rain',31.74+z*7,32.142+z*7,False)
        t=np.arange(len(x),dtype=F)/sr
        shift=.071+.012*z
        y=norm(filt(x,1220,13980))*(np.exp(-t*38.)+.94*np.exp(-np.abs(t-shift)*26.))
        for i in range(22):
            when=rng.uniform(.019,.13)
            pitch0=rng.uniform(476.,2569.)
            v=timebase(.026)
            d=np.sin(tau*(v*pitch0+v*v*pitch0*32))*np.exp(-v*196.)
            panadd(y,d,when,rng.uniform(.039,.16))
        export('WetStep%d'%z,y,-29.5,(0.),(420,13690))
    # The second street call, close dashboard horns and padded mobile rain
    # share the same two CC0 field recordings with the ambient mix.
    from ChenarDriver import render
    render(pc=True)

def motor():
    """Four cylinders firing once per two crank rotations, with separate intake rasp."""
    for key,rpm in [('CamIdle',900.),('CamUrban',1680.),('CamPull',3120.),('CamTop',5160.),
                    ('CamOpen',3120.),('CamWear',1680.)]:
        seed(key)
        cam=rpm/120.
        t=timebase(6.+4./cam)
        load=(rpm/6700.)**.67
        variation=curve(t,cam*2)
        turn=cam*t+.0087*curve(t,1.7)+.0039*curve(t,13.)+.0044*np.sin(12.619*t)
        if key=='CamIdle':
            turn+=.022*curve(t,1.21)+.009*curve(t,5.87)
        pressure=np.zeros_like(t);mechanical=np.zeros_like(t)
        for z,w in enumerate((1.,.946,.984,.911)):
            q=(turn-.25*z-[.004,.001,.006,.0][z])%1.
            heat=(.0081+cam*.00071)
            head=sbend(q/(heat*.456))*np.exp(-q/(heat*2.42))
            body=head*(.93+.084*variation+.062*np.sin(tau*(t*5.77+.218*z)))
            if key=='CamWear' and z==1:
                body*=.21+.124*variation
            pressure+=w*body
            valve=(turn+.069-.25*z)%1.
            mechanical+=(1.+.18*variation)*sbend(valve/.0031)*np.exp(-valve/(cam*.00378))
        # An unequal length manifold adds three early reflections.
        source=pressure.copy()
        for delay,level in ((.00253,.42),(.00474,.233),(.009,.124)):
            source+=level*np.roll(pressure,secs(delay))
        hum=source+.186*pressure*noise(t,76.,1140.)
        block=filt(hum,31.,1780.)
        outlet=.596*norm(block)+.436*norm(filt(block,74,116,2))+.409*norm(filt(block,137.,249.))
        outlet+=.284*norm(filt(block,295.,586.))+.147*norm(filt(block,812.,1387.))
        # Smooth combustion and valve motion between pulses. Higher revs bring
        # out wider intake noise and the belt. No pedal input controls pitch.
        cycle=turn*tau
        idle=.117*np.sin(cycle*2.+.522)+.179*np.sin(cycle*4.+.219)+.069*np.sin(cycle*8.+.463)
        hiss=noise(t,395.,3584.)*pressure*(.41+.117*curve(t,12.))
        valve=noise(t,1123.,4811.)*mechanical
        low=.47*noise(t,42.,118.)+.71*noise(t,103.,364.)
        grit=.069*noise(t,95.,2101.)*(.79+pressure)
        mix=.942*outlet+.578*idle+low*.058+.42*grit
        mix+=valve*(.059-.028*load)+hiss*(.152+.107*load)
        mix+=.023*np.sin(cycle*39.+.45*np.sin(t*71.))*mechanical
        if key=='CamOpen':
            intake=norm(filt(pressure,276.,583.))+.793*norm(filt(pressure,489.,934.))
            mix=.71*intake+.397*hiss+.121*noise(t,384.,2051.)*(.55+mechanical)+.086*valve
        elif key=='CamWear':
            metal=filt(mechanical*noise(t,679.,5237.),987.,3302.)
            mix=.293*mix+.61*metal+.215*norm(filt(pressure,177.,263.))
            mix*=.669+.303*curve(t,4.36)+.083*variation
        mix=np.tanh((1.376+load*.84)*mix)
        export(key,mix,-18.59 if key!='CamWear' else -20.69,4./cam,(30,5900))

def tyre():
    # Stick-slip squeals separate into a coupled pair and a coarser tread band.
    seed('dry scrub')
    for key,length in [('TyreDry',5.464),('TyreLash',.53)]:
        t=timebase(length)
        lock=key=='TyreLash'
        f=941.+curve(t,2.7)*83.+curve(t,9.12)*39.+curve(t,73.)*12.
        if lock:f+=261.*np.exp(-t*10.)-247.*t
        low=phase(f*(.842+.038*curve(t,4.3)))
        hi=phase(f*(1.011+.024*curve(t,3.5)))
        q=.473*np.sin(low)+.612*np.sin(hi)+.21*np.sin(2*hi+.48)+.152*np.sin(3.007*low)
        q*=.741+.286*curve(t,5.4)+.136*curve(t,16.)+.081*curve(t,84.)
        q+=.278*noise(t,733.,1375.)+.126*noise(t,1880.,6490.)+.092*noise(t,176.,690.)
        q=np.tanh(.874*q)*(.87+.141*curve(t,6.12))
        if lock:q*=sbend(t/.047)*np.exp(-t*4.27)
        export(key,q,-22.43 if not lock else -24.6,0 if lock else .284,(91,9800))
    t=timebase(4.787)
    q=noise(t,164.,772.)*.279+.243*noise(t,1284.,5300.)
    q*=.737+.385*curve(t,87.)+.156*curve(t,8.)
    angle=phase(631.+138.*curve(t,6.)+74.*curve(t,46.))
    q+=.084*(np.sin(angle)+.317*np.sin(1.436*angle))*(.69+.48*curve(t,12.))
    q+=.153*noise(t,437.,672.)+.084*noise(t,2136.,2358.)
    for j in range(19):
        y=timebase(.136)
        ring=metal(y,rng.uniform(384.,886.),46.,.181)
        panadd(q,ring,rng.uniform(.01,4.52),rng.uniform(.26,.65))
    for j in range(161):
        y=timebase(.087)
        hit=noise(y,249.,6182.)*np.exp(-y*rng.uniform(67.,207.))
        panadd(q,fade(hit,.0007,.017),rng.uniform(.0,4.65),rng.uniform(.171,.71))
    export('Scrub',np.tanh(q*.789),-21.6,.227,(87.,9700.))

def metal(t,base,decay,drag):
    # A buckling panel drops in pitch, with non-harmonic rather than musical modes.
    y=np.zeros_like(t)
    for z,k in enumerate((1.,1.521,2.148,2.711,3.036,4.372,5.831,7.912)):
        freq=base*k*rng.uniform(.952,1.048)
        if freq>15200:continue
        a=phase(freq*(1.+drag*np.exp(-56.*t)))
        y+=np.sin(a+rng.random()*1.7)*np.exp(-decay*t*(1.+.134*z))*(1.-z*.081)
    return norm(fade(y,.00086,.024),.215)

def impacts():
    for grade,tag in enumerate(['BodyTap','BodyHit','BodyCrush']):
        for variant in (0,1):
            key=tag+str(variant)
            seed(key)
            length=[.617,1.139,1.816][grade]+variant*.057
            t=timebase(length)
            # First bumper contact, then the panel folds and the cabin rings.
            q=np.zeros_like(t)
            k=(1.-.073*variant)
            for d,f,v in [(0,99,.918),(.029,58,1.0),(.095,131,.431)]:
                y=timebase(.48)
                a=phase(k*f*(1.+1.43*np.exp(-54.*y)))
                pulse=np.sin(a)*np.exp(-(19.-grade*2.)*y)
                pulse+=noise(y,68.,462.)*.531*np.exp(-y*29.)
                panadd(q,fade(pulse,.0019,.041),d,v)
            low=noise(t,54.,749.)*np.exp(-t*(21.-5.*grade))
            q+=.493*low
            panadd(q,metal(t,k*123.,19.,.606),.012,1.34)
            panadd(q,metal(t,k*227.,14.,.24),.057,.764)
            # Secondary crumple and loose fittings arrive at different times.
            for i in range([4,14,30][grade]):
                u=timebase(.258)
                d=.007+rng.random()**1.47*[.134,.296,.446][grade]
                m=metal(u,rng.uniform(146.,783.),rng.uniform(17.,56.),.41)
                crush=noise(u,rng.uniform(259.,571.),rng.uniform(2920.,7070.))*np.exp(-u*rng.uniform(48.,113.))
                part=fade(.657*m+.294*crush,.00083,.051)
                panadd(q,part,d,(.364+.633*rng.random())*np.exp(-d*1.51))
            if grade:
                # A few staccato fragments from CC0 drum hardware reinforce metal transients.
                for kind,d,pitch0,v in [('stick',.004,-11,.448),('snare',.043,-13,.634),
                                         ('splash',.116,-15,.577),('boom',.03,-3,.737)]:
                    y=shifted(beat(kind,variant),pitch0,.54)
                    u=np.arange(len(y),dtype=F)/sr
                    panadd(q,y*np.exp(-u*5.1),d,v)
            if grade==2:
                ring=noise(t,1990.,6781.)*np.exp(-np.abs(t-.173)*15.)
                q+=.114*ring
                for j in range(37):
                    d=.169+rng.random()**2*.924
                    u=timebase(.176)
                    y=metal(u,rng.uniform(2271.,7084.),rng.uniform(43.,115.),.025)
                    y+=.064*noise(u,1700.,10650.)*np.exp(-u*46.)
                    panadd(q,y,d,rng.uniform(.134,.672)*np.exp(-d*1.47))
            q=fade(np.tanh(q*(.947+.147*grade)),.00075,.131)
            for at,g in [(.031,.193),(.079,.111),(.151,.067),(.303,.038)]:
                sc=secs(at)
                q[sc:]+=filt(q[:-sc],145.,4600.)*g
            export(key,q,[-21.61,-20.17,-19.47][grade])
    clean()

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('categories',nargs='*',help='street, motor, tyre, impacts (default all)')
    args=parser.parse_args()
    cues={'street':street,'motor':motor,'tyre':tyre,'impacts':impacts}
    for item in args.categories or cues:
        if item not in cues:parser.error('choose from '+', '.join(cues))
        cues[item]()
