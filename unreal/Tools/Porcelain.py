"""An istakan making contact with a small patterned porcelain saucer.
Original mono source, placed at each table by the runtime. No imported sample.
"""
from Resonance import *
def contact(name,placing):
    t=clock(.811)
    y=np.zeros_like(t)
    for offset,scale in ([(.013,1.),(.029,.173),(.0415,.089)] if placing else [(.009,.37),(.052,.61)]):
        w=np.maximum(0.,t-offset)
        # Felt at the base of the cup damps glass resonance differently
        # from the flexural modes at the rim of the empty saucer.
        table=[(537.,.34,.022),(991.,.16,.036),(1457.,.57,.074),(1471.,.213,.063),
               (2314.,.221,.066),(2738.,.409,.153),(2771.,.168,.144),(3931.,.183,.069),(5208.,.146,.047)]
        u=np.zeros_like(t)
        for f,a,d in table:
            k=(1. if placing else 1.027)*(1.-offset*.41)
            u+=a*sine(f*k,w)*np.exp(-w/(d*(1. if placing else .493)))
        y+=scale*(u+.21*air(t,1157,7712)*np.exp(-w/.007))*shape(w/.000747)
    if placing:
        y+=.26*sine(202.,t)*np.exp(-t/.045)
    else:
        y+=.215*air(t,739,3851)*shape(t/.033)*shape((.071-t)/.024)
    master(name,y,-30.5 if placing else -35.,maxpeak=.676)
if __name__=='__main__':
    contact('OnPorcelain',True)
    contact('LiftGlass',False)
