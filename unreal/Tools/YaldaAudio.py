"""Electric drive layers. A 9-pole-pair motor and 2:1 reduction in the
model have a 123 Hz electrical fundamental at a contact speed of 10 m/s."""
from Resonance import *
def run():
    t=clock(7.5)
    fundamental=10./(.233*tau)*2*9
    # PWM sidebands and bearings, with pass-band road texture summed separately.
    phase=tau*fundamental*t+.018*np.sin(t*tau*.71)+.031*np.sin(t*tau*2.37)
    wheel=phase/18.
    y=.126*np.sin(phase)+.202*np.sin(2.*phase+.18)+.071*np.sin(4.*phase-.39)
    y+=.033*np.sin(phase*6.)+.041*np.cos(phase*6.+.73*wheel)+.023*np.cos(7.*phase-.52)
    y+=.197*air(t,88,326)+.138*air(t,355,799)+.089*air(t,794,1715)
    y*=1.+.121*np.cos(wheel)+.042*np.cos(3.*wheel)
    master('Aramesh',loopify(y,.58),-22.,loop=True)
    # A low mechanical latch, a short glassy dyad on power up and a different
    # steel knock when the parked stand swings down against its stop.
    for k,on in [('YaldaOn',True),('YaldaRest',False)]:
        y=0.
        t=clock(.76)
        for j,st in enumerate((.028,.09 if on else .195)):
            s=np.maximum(t-st,0.)
            env=(1.-np.exp(-s*1684.))
            f=582.7*(1.+.57*j) if on else 364.-101.*j
            y=y+.94*(np.sin(tau*f*s)+.47*np.sin(tau*f*1.62*s))*env*np.exp(-s*153.)
            y=y+.89*air(t,181.,1787.)*env*np.exp(-s*91.)+.38*np.sin(tau*(f*.23)*s)*env*np.exp(-s*46.)
            if on:y=y+.132*np.sin(tau*659.25*(1.+.25*j)*s)*env*np.exp(-s*9.8)
            else:y=y+.07*np.sin(tau*f*2.43*s)*env*np.exp(-s*23.)
        master(k,y,-30.)
if __name__=='__main__':run()
