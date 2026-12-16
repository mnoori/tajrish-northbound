"""Outdoor showers, drops on the sedan roof and a rubber blade on wet glass.
Synthesis only, stereo 36 kHz. The wiper passes run on the game's sweep timer.
"""
from Resonance import *

def shower(roof):
    sec=14.94
    t=clock(sec)
    bed=np.zeros((len(t),2),dtype=F)
    u=air(t,226,1092) if roof else air(t,168,857)
    modulation=.124*sine(.267,t,1.1)+.082*sine(.523,t)+.061*sine(.74,t,.85)
    for j in range(2):
        bed[:,j]=(.438*u+.837*air(t,318 if roof else 291,1247 if roof else 1836)
                    +.477*air(t,1337,3794)+.212*air(t,3819,7361))
    bed*=1.+modulation[:,None]
    if roof:bed=filter(bed,lo=190,hi=3936,order=3)
    clicks=np.zeros_like(bed)
    for n in range(97):
        size=rng.uniform(.34,1.7)
        diameter=rng.uniform(.84,1.33)
        velocity=rng.uniform(.82,1.23)
        time=clock(.081)
        drop=np.zeros_like(time)
        if roof:
            for base in [563.,1178.,2189.,3460.]:
                freq=base*(1.+rng.uniform(-.201,.16))/diameter
                drop+=sine(freq,time,rng.uniform(-pi,pi))*np.exp(-time*(181.+freq/31.))
            drop=drop*shape(time/.0008)+3.47*air(time,918,5189)*np.exp(-time*331.)
        else:
            freq=2534./size
            pop=sine(freq*(1.+time*5.),time)*np.exp(-time*271.)
            wash=air(time,1142,8114)*np.exp(-time*123.)
            drop=(.51*pop+wash+air(time,623,2329)*np.exp(-time*112.))*shape(time/.00037)
        drop=peak(drop,size**1.47)
        for i in range(24 if roof else 49):
            at=rng.uniform(0,sec);pan=rng.uniform(-.944,.944)
            gain=(rng.random()**3+.097)*velocity
            mix(clicks,drop,at,gain,pan,True)
    # Larger individual landings, diffuse air between them.
    mix(bed,power(clicks),0.,.812 if roof else .694)
    # Individual beads landing near the listener. The softer bed is the sum
    # of more distant impacts. Short, off-axis hits give each ear a distance cue.
    for i in range(122 if roof else 81):
        pan=rng.uniform(-1.,1.)
        q=clock(.11)
        size=rng.uniform(.48,1.55)
        splash=(.66*air(q,672,2642)+.43*air(q,3434,6695))*np.exp(-q*159./size)
        tone0=1633. if roof else 2138.
        tap=sine(tone0/size*(1.-q*3.2),q)*np.exp(-q*(176. if roof else 323.)/size)
        if roof:splash+=.96*air(q,328,1184)*np.exp(-q*172./size)
        bead=(.617*tap+splash)*shape(q/.00053)
        at=rng.uniform(.1,sec-.2)
        mix(bed,bead,at,rng.uniform(1.5,5.24)*(size**1.37),pan)
        if i%4==0:
            mix(bed,bead,at+rng.uniform(.014,.047),size*.894,pan*.979)
    if not roof:
        for i in range(34):
            length=rng.uniform(.049,.284)
            q=clock(length)
            mix(bed,air(q,574,3688)*env(q,.006,length*.93),rng.uniform(.05,sec-.5),rng.uniform(.427,1.65),rng.choice([-1,1])*.846)
    return loopify(room(bed,.517 if roof else .752,.071),.94)
def wipe():
    # One complete mechanical sweep, including the compliant stop at park.
    t=clock(1.245)
    signal=np.zeros((len(t),2),dtype=F)
    for j in range(2):
        span=.56
        time=clock(span)
        pulse=np.maximum(.0,np.sin(np.pi*time/span))
        carrier=air(time,164.,1288.)+.218*air(time,2307.,4820.)
        dry=filter(raw(len(time)),448.,621.)
        w=(.173*air(time,147.,503.)+.117*carrier+.174*dry)*pulse**.73
        z=oscillator(91.+32.*pulse+.61*sine(8.1,time),time)
        rubber=(np.sin(z)+.239*np.cos(2*z)+.053*np.sin(z*7.))*.024
        w+=rubber*env(time,.079,.103)
        pan=(.73-.998*time/span)*(-1 if j else 1)
        stereo=(w[:,None]*np.stack([np.cos(pi*.25*(pan+1.)),np.sin(pi*.25*(pan+1.))],-1)).astype(F)
        mix(signal,stereo,span*j)
        tip=clock(.097)
        stop=(.19*sine(91.+j*26.,tip)+.241*air(tip,206.,1104.))*np.exp(-tip*63.)*shape(tip/.0027)
        mix(signal,stop,span*(j+1)-.017,1.,-.317 if j==0 else .099)
    return signal
if __name__=='__main__':
    master('Tabestan',shower(False),-23.87,loop=True)
    master('Saghf',shower(True),-24.67,loop=True)
    master('Barfpakkon',wipe(),-28.31)
