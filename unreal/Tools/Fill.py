"""Free surface in a flared tea glass. Coordinates in centimetres.
The quasi-static solve clips each horizontal slice by the gravity plane.
"""
import numpy as np
from scipy.optimize import brentq
from scipy.interpolate import PchipInterpolator
VU=np.array([0.,.22,.64,1.17,2.44,4.82,6.1,7.72,9.,9.48,9.71])
RU=np.array([2.72,2.91,2.86,2.63,2.36,2.13,2.20,2.46,2.87,2.97,3.01])
pivot=5.03
thickness=.127
bottom=.53
top=VU[-1]
maxSlope=np.tan(.465)
step=.0025
z=np.arange(bottom+step/2.,top,step)
r=np.interp(z,VU,RU)-thickness
def volume(h,slope):
    # Integrate circular segments to the lower side of the world horizontal plane.
    x=np.clip((h-z)/r/max(1.e-9,slope),-1.,1.)
    a=r*r*(np.pi*.5+np.arcsin(x)+x*np.sqrt(np.maximum(.0,1.-x*x)))
    return step*a.sum()
def surface(slopes):
    amount=volume(top-.036-(RU[-1]-thickness)*maxSlope,maxSlope)
    s=np.linspace(0.,maxSlope,31)
    # Interpolate the monotone height table on a uniform angular slope grid.
    centre=PchipInterpolator(s,[(brentq(lambda h:volume(h,w)-amount,bottom,top) if w>0. else np.interp(amount,np.cumsum(r*r*step*np.pi),z+step*.5)) for w in s])
    height=centre(np.minimum(maxSlope,slopes))
    gap=top-height-slopes*(RU[-1]-thickness)
    assert gap.min()>0.
    check=np.linspace(.004,maxSlope,117)
    error=max(abs(volume(centre(t),t)-amount) for t in check)
    print('%.2f ml, volume residual <= %.4f ml. Headroom at lip %.2f mm'%(amount,error,gap.min()*10.))
    assert error<.035 and np.max(slopes)<maxSlope+.000001
    return height-pivot
