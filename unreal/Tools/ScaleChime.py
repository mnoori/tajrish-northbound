"""Synthesize contact with the stainless steel pan, a dry release, and a scale chime."""
from Resonance import *
def click(up=False):
    t=clock(.471)
    thump=sine(133.,t)*np.exp(-t/.024)+.337*sine(202.,t)*np.exp(-t/.054)
    skin=.154*air(t,643,3518)*np.exp(-t/.041)
    pad=.914*thump+.174*air(t,81,691)*np.exp(-t/.021)+skin
    for f,d,a in [(361.,.037,.229),(763.,.043,.061),(956.,.049,.137),(1648.,.034,.112),(2647.,.119,.042)]:
        pad+=a*sine(f*(.941 if up else 1.),t)*np.exp(-t/d)
    if not up:
        # Two brief pulses following the slight overshoot of the dial.
        for j in [.144,.183]:
            u=np.maximum(0.,t-j)
            pad+=.162*shape(u/.002)*np.exp(-u/.012)*sine(1738.,u)
    master('PickUp' if up else 'OnScale',pad*shape(t/.001),-32.8 if up else -27.18,maxpeak=.758)
def correct():
    t=clock(1.34)
    s=np.zeros_like(t)
    for pitch,vol,delay in [(74,.80,.0),(78,.83,.076),(81,.758,.16),(86,.64,.233)]:
        u=np.maximum(0.,t-delay)
        for factor,level,tail in [(1.,.635,.237),(2.00,.217,.0911),(3.03,.082,.067),(1.004,.197,.152)]:
            s+=vol*level*sine(tone(pitch)*factor,u)*shape(u/.0032)*np.exp(-u/tail)
    master('Bingo',s*shape((1.32-t)/.219),-25.51,maxpeak=.71)
if __name__=='__main__':
    click();click(True);correct()
