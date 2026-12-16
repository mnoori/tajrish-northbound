"""Ceramic and brass transients for a door and a generous pour at Nastaran."""
from Resonance import *
def resonator(f,d,modes):
    t=clock(d)
    y=air(t,712,8126)*.38*np.exp(-t*186.)
    for ratio,g,tau1 in modes:
        # Near-degenerate modes produce the small fluctuations as the rim rings out.
        f1=f*ratio
        y+=g*(sine(f1,t)+.49*sine(f1*1.0033,t,.46))*np.exp(-t/tau1)
    return env(t,.0009,.083)*y
def call():
    y=clock(2.19)*.0
    for z,f,gain in ((.0,1364.,.757),(.153,1767.,.428),(.226,1364.,.41),(.41,1767.,.181)):
        bell=resonator(f,1.58,[(.41,.11,.33),(.97,.6,.242),(1.,.79,.307),(2.417,.291,.183),(4.166,.18,.107),(6.104,.087,.064)])
        mix(y,bell,z,gain)
    t=clock(.53)
    mix(y,env(t,.011,.136)*(air(t,327,674)*.093+air(t,79,162)*.127)*np.exp(-4.52*t))
    master('Chandelier',room(y,.535,.279),-24.1)
def clink():
    t=clock(2.19)
    # A spoon touching the glass, a short slide on a saucer, then it
    # settles on the marble. Limit the bright modes to the first contact.
    y=np.zeros_like(t)
    for j,z in enumerate([.0,.031,.117,.168,.593,.693]):
        note=(3163.,1853.,2776.,3918.,1299.,1707.)[j]
        cup=resonator(note,.617,[(.296,.507,.021),(1.,.585,.089),(1.637,.18,.031),(2.649,.057,.018)])
        mix(y,cup,z,[.46,.27,.414,.18,.43,.164][j])
    tt=clock(.129)
    for z,g in [(.01,.672),(.574,.913),(.619,.614),(.927,.176)]:
        thud=(sine(206.,tt)*.461+.596*air(tt,146,442)+.469*air(tt,684,1503)+.241*air(tt,2378,3937))
        mix(y,env(tt,.0013,.049)*thud*np.exp(-tt*45.),z,g)
    rubbing=env(t,.36,.124,.512)*(.292*air(t,157,676)+.096*air(t,781,1756)+.027*air(t,1976,5623))
    y+=rubbing*(.731+.279*sine(38.,t)+.101*sine(107.,t))
    y=y[:round(rate*1.389)]
    master('Samovar',room(y,.476,.284),-22.82)
if __name__=='__main__':call();clink()
