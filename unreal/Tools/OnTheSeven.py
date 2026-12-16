"""On the 7. Battery inverter, air compressors, synthetic door chimes and PA.
Only the PA recordings use locally synthesised speech, with no live inference.
"""
from Resonance import *
from DialogueSource import cache
def tone0(sec,f):
    t=clock(sec)
    return (sine(f,t)+.123*sine(2.007*f,t,.64)+.137*sine(f*.992,t,.87))*env(t,.012,.116)*np.exp(-4.03*t)
def hatch(closing):
    mix0=np.zeros_like(clock(2.12))
    z=.421 if closing else .0
    if closing:
        for i in [0.,.167]:
            mix(mix0,tone0(.216,1226.),i,.135)
    t=clock(.883)
    puff=(.323*air(t,161,674)+.711*air(t,1451,4672)+.419*air(t,6147,9373))
    puff*=env(t,.017,.271)*np.exp(-4.4*t)*(.62+.046*sine(31.,t))
    mix(mix0,puff,z,.447)
    t=clock(1.274)
    ramp=shape(t/.251)*shape((1.079-t)/.266)
    gear=oscillator(68.+129.*ramp+1.2*sine(9.,t),t)
    drive=.074*(np.sin(gear)+.461*np.sin(gear*2.013)+.228*np.sin(gear*3.07))
    mix(mix0,env(t,.057,.211,1.041)*ramp*(drive+.067*air(t,51,378)+.016*air(t,568,1124)),z+.044,.864)
    for a in (.185,1.146):
        for i in [0.,.066]:
            t=clock(.295)
            tap=air(t,42,272)+.324*air(t,1257,3268)+sine(86.,t)+.221*sine(149.,t)
            mix(mix0,tap*env(t,.002,.074)*np.exp(-42.*t),z+a+i,(.17 if a<1 else .29)*(.68 if i else 1.))
    master('DoorsClose' if closing else 'DoorsPart',room(mix0,.433,.331),-23.2)
def motor():
    t=clock(6.99)
    field=oscillator(169.+.548*sine(1.197,t)+.036*air(t,5,13),t)
    y=np.sin(field)+.327*np.sin(2.009*field)+.18*np.sin(.501*field)+.186*np.sin(5.996*field)
    y+=.16*air(t,120,383)+.09*air(t,1801,3414)
    master('Inverter',room(loopify(y),.507,.191,True),-25.8,loop=True)
    v=clock(9.67)
    road=air(v,38,124)*.843+.486*air(v,142,387)+.206*air(v,831,1731)+.113*air(v,2483,6562)
    road*=.792+.061*sine(.286,v)+.051*sine(4.968,v)+.024*sine(21.,v)+.025*air(v,.96,4.86)
    y=loopify(road)
    master('Carriage',room(y,.308,.353,True),-21.8,loop=True)
    t=clock(1.69)
    bell=np.zeros_like(t)
    mix(bell,tone0(.563,806.4),.0,.83);mix(bell,tone0(1.13,1075.2),.168,.786)
    master('CallBell',room(bell,.68,.237),-23.41)
    t=clock(.95)
    y=env(t,.036,.37)*air(t,1150,5162)*np.exp(-4.65*t)+.076*air(t,58,276)*env(t,.048,.264)
    master('Kneel',room(y,.57,.279),-23.9)
def take(k,t0=0.,t1=12.):
    hz,data=wav.read(cache/'terminal'/(k+'.wav'))
    x=data[int(t0*hz):int(t1*hz)]/32768.
    x=ss.resample_poly(x,rate,hz)
    sample=np.flatnonzero(np.abs(x)>max(.015,np.max(abs(x))*.058))
    x=x[max(0,sample[0]-1200):sample[-1]+2501]
    return power(fade(filter(x,101,7913),.003,.015),.176)
def announcement(i,voice):
    y=clock(len(voice)/rate+1.54)*.0
    # Short 5th down then an intentionally band-limited public address speaker.
    mix(y,tone0(.456,943.),.02,.159);mix(y,tone0(.67,629.),.181,.18)
    x=voice+.284*filter(voice,794,2126)+.187*filter(voice,2649,3577)
    comp=.442*np.tanh(2.65*filter(x,183,5631))
    mix(y,comp,.76,1.)
    t=clock(len(y)/rate)
    y+=.00143*air(t,513,5218)*env(t,.042,.279)
    master('PA%d'%i,room(y,.508,.231),-19.28)
def printline():
    announcement(0,take('pa01'))
    announcement(1,take('alto0'))
    announcement(2,take('pb22'))
    announcement(3,take('pb32'))
    announcement(4,np.r_[take('pa40'),clock(.263)*0.,take('pa71',3.36)])
    announcement(5,take('pa50'))
    announcement(6,take('pa62'))
if __name__=='__main__':hatch(True);hatch(False);motor();printline()
