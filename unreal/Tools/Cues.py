"""Action and interface sounds for Second Sun. No external recordings.
Sub-second sounds preserve the transient. Loops have a short equal-power crossfade.
"""
from Resonance import *
def wipe(t,rise=.41):
    f=np.exp(-np.abs(t-rise)*5.75)
    return f*(.31*air(t,141,861)+.061*air(t,2601,8341)+.121*air(t,792,3361))
def fall(t,start,end,d=24.):
    return np.sin(oscillator(end+(start-end)*np.exp(-t*d),t))
def thump(f,d=9.):
    t=clock(.76)
    return env(t,.002,.037)*(fall(t,f*2.177,f,d*3.)*np.exp(-d*t)+.341*air(t,94,570)*np.exp(-t*d*3.42))
def tamp(f=490.):
    t=clock(.253)
    y=.44*fall(t,f*2.,f,251)*np.exp(-71.*t)
    y+=.36*air(t,1090.,8164.)*np.exp(-142.*t)
    y+=.47*sine(f*.362,t)*np.exp(-61.*t)
    return fade(y,.0011,.02)
def ui():
    for j,note in enumerate([69,71,73,76]):
        tone0=glass(note)
        y=tone0*.81
        mix(y,course(note+12,3)*.52)
        mix(y,course(note-12,0)*.21)
        master('N%d'%(j+1),room(y,.87,.102),-24.21)
    y=tamp(1107.)
    mix(y,glass(85),k=.18,at=.011)
    master('Tick',y,-26.8)
    t=clock(.611);y=wipe(t,.076)*.42
    for i,n in enumerate([64,76,81]):
        mix(y,glass(n),k=.27-.06*i,at=i*.054)
    master('Open',y,-25.4,off=.086)
    for name,seq in [('Go',[64,69,73,76]),('Gate',[76,81]),('Proof',[69,73,76,81,83,88]),('Resolve',[57,61,64,69,73,76,81,83,88])]:
        t=clock(.955+.134*len(seq))
        y=wipe(t,.155)*.213
        for i,k in enumerate(seq):
            mix(y,course(k,0,1),.062*i,.58)
            mix(y,glass(k),.051*i,.36 if i else .631)
        mix(y,thump(76.),.07,.338)
        master(name,room(y,1.04,.218),-22.43 if name=='Resolve' else -24.3)
    t=clock(.447)
    y=.274*air(t,897.,6373.)*np.exp(-31.*np.abs(t-.129))
    y+=.48*fall(t,338.,119.,12.)*np.exp(-14.*np.abs(t-.103))
    for at,f,k in [(0.,2187.,.41),(.017,624.,.8),(.072,342.,.59),(.113,785.,.783),(.15,1249.,.31)]:
        mix(y,tamp(f),at,k)
    master('Shutter',room(y,.325,.164),-22.3)
    t=clock(.963)
    feed=(.81+.19*sine(35,t)+.142*sine(78,t))
    motor=150.+100.*shape(t/.187)-159.*shape((t-.47)/.243)
    p=oscillator(motor,t)
    y=(.177*np.sin(p*2.)+.139*np.sin(4*p)+.066*np.sin(6*p)+.053*np.sin(8*p))
    y+=.28*air(t,690,2421)*feed
    y+=.35*air(t,3319,12389)*feed
    y*=env(t,.062,.163,.709)*(.354+.322*sine(7.,t))
    for at in [.012,.117,.334,.718,.749]:mix(y,tamp(1402),at,.397)
    y+=.18*air(t,942.,9618.)*np.exp(-34.*np.abs(t-.715))
    master('Paper',y,-24.7)
    t=clock(1.614)
    y=wipe(t,.268)*.63
    mix(y,glass(93)[::-1].copy()[-int(rate*.27):])
    mix(y,thump(64.),.256,.78)
    mix(y,glass(76),.25,.396)
    mix(y,glass(81),.272,.396)
    master('Blink',room(y,1.531,.263),-23.1)
    t=clock(5.82)
    y=np.zeros((len(t),2),dtype=F)
    for i,n in enumerate([57,64,73,76,81,83,88,92,97,100,102,104,109]):
        early=.77-.0391*i
        late=.796+.0296*i+.00361*i*i
        mix(y,glass(n)[::-1][-round(rate*early):],.771-early,.22/(1.+.15*i),-.89+.131*i)
        mix(y,glass(n),late,.37/(1.+.123*i),.84-i*.142)
    mix(y,thump(51.,5.38),.756,.783)
    air0=wipe(t,.789)
    under=fall(t,236.,54.,2.)*np.exp(-np.abs(t-.878)*1.673)
    for k in (0,1):
        y[:,k]+=.59*air0+.37*under+.192*wipe(t,.699)*np.exp(-.13*t)
        for i,q in enumerate([45,52,57,61,68,71]):
            mix(y[:,k],string(q,2.37),.633+i*.126,.113)
    master('Surge',room(y,3.716,.532),-23.8,off=.871)
    t=clock(.691)
    y=wipe(t,.223)*.494
    y+=env(t,.21,.34)*(.43*air(t,219.,954.)+.6*sine(82.,t)+.41*fall(t,328.,73.,7.31))
    master('Wing',room(y,.563,.241),-19.4)
def landing():
    for i in range(6):
        t=clock(.456)
        kind=i%3
        y=np.zeros_like(t)
        u=rng.uniform(.89,1.1)
        for x in [0.,.073*u]:
            mix(y,thump([136.,92.,176.][kind]*u,30.1*u),x,.428 if x==0 else .67)
            mix(y,tamp([328.,268.,561.][kind]*u),x,.464 if kind==0 else .25)
        y+=air(t,437.,1741.)*np.exp(-27.*np.abs(t-.083*u))*.15
        y+=air(t,2491.,7123.)*np.exp(-29.*np.abs(t-.091*u))*(.05+.117*(kind==1))
        master('Foot%d'%i,room(y,.291,.117 if kind!=2 else .241),-22.77)
    t=clock(.785);y=wipe(t,.241)
    for x,f,k in [(0.,1137.,.28),(.031,2297.,.23),(.313,631.,.794),(.35,347.,.87),(.391,1346.,.349)]:mix(y,tamp(f),x,k)
    mix(y,thump(64.,12.),.334,1.13)
    mix(y,thump(183.,22.),.34,.427)
    master('Door',room(y,.617,.174),-20.41)
    y=clock(.853)*0.
    for j in range(5):
        mix(y,thump(rng.uniform(39.,148.),rng.uniform(8.,16.)),j*.023,rng.uniform(.3,.77))
        mix(y,tamp(rng.uniform(156.,658.)),j*.055,.44)
    t=clock(.853)
    y+=.414*air(t,78,1219)*np.exp(-19.*t)
    master('Bump',room(y,.671,.156),-20.63)
    t=clock(.311)
    y=.28*air(t,522.,1477.)*np.exp(-np.abs(t-.04)*25.)
    mix(y,tamp(575.),.07,.386)
    mix(y,thump(117.,21.),.013,.478)
    master('Shift',y,-23.7)
    t=clock(.525)
    y=env(t,.019,.123)*(.6+.041*sine(27.,t))*np.sin(oscillator(731.+231.*sine(1.4,t)+34.*sine(6.37,t),t))
    y+=.056*air(t,1981.,5278.)*env(t,.067,.18)
    master('Brake',y,-27.37)
    for j in range(3):
        t=clock(.364+.043*j)
        pitch=392.+j*29.
        y=env(t,.047,.087)*(np.sin(t*tau*pitch)+.873*np.sin(t*tau*pitch*1.195)+.331*sine(pitch*2,t))
        y+=env(t,.083,.075)*.183*air(t,531.,2618.)
        master('Taxi%d'%j,room(np.tanh(y),.316,.277),-21.74)
def engine():
    for name,rpm,power0 in [('Low',1200,.519),('Rev',2880,1.),('Pull',4080,1.197)]:
        # Four-cylinder four-stroke. Twenty-five complete pairs of revolutions per second
        # at 3000 rpm. The piston order is audible through a filtered exhaust pulse.
        f=rpm/120.
        t=clock(4.)
        tick=t*f
        delta=.0087*sine(.75,t)+.0153*sine(1.5,t)+.0061*sine(4.,t)
        angle=(tick+delta)*tau
        pressure=np.zeros_like(t)
        for j,weight in enumerate([1.,.918,.937,.976]):
            x=np.mod(tick+delta-.25*j-.00091*j*j+1.,1.)
            pressure+=weight*np.exp(-x*29.)*shape(x/.011)
        noise=air(t,87.,1253.)
        flow=filter(pressure,31.,1490.)*3.6
        y=.423*flow+(.26+.19*pressure)*noise*power0
        y+=.53*power(filter(flow,110.,173.))+.22*power(filter(flow,222.,349.))
        for j,w in [(1,.075),(2,.341),(3,.129),(4,.792),(5,.132),(6,.183),(8,.291),(10,.17),(12,.164),(16,.094),(20,.063),(24,.049),(32,.031)]:
            y+=w*np.sin(j*angle+.348*j)
        y+=.057*air(t,2540.,7741.)*(.58+pressure)
        y=filter(np.tanh(.639*y),29,3623)
        master(name,y,-18.3,loop=True)
    t=clock(9.57)
    for key,band in [('Tires',[(51,172,.86),(306,749,.43),(1075,2419,.152),(2413,8003,.102)]),
                     ('Wind',[(110,640,.6),(618,1930,.36),(1910,5324,.21),(4521,8921,.067)]),
                     ('Friction',[(867,1136,.456),(1023,1429,.67),(2133,3619,.61),(4189,9912,.51)])]:
        tracks=[sum(air(t,lo,hi)*amp for lo,hi,amp in band) for _ in range(2)]
        y=np.stack([tracks[0]*.81+.19*tracks[1],tracks[0]*.44+.732*tracks[1]],1)
        y*=((.8+.129*sine(.51,t)+.08*sine(1.43,t))[:,None])
        master(key,loopify(y,.57),-21.,loop=True)
if __name__=='__main__':ui();landing();engine()
