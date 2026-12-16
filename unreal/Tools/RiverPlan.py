"""Darband at Tajrish. Centerline from way 160464555 up to the mouth of 160464552.
The masonry section, width and hydraulic grade are estimates, not survey measurements.
"""
from Crossroads import *
from scipy.interpolate import PchipInterpolator
riverLine=ways[160464555][0][-1:-6:-1]
riverCurve=PchipInterpolator(cumulative(riverLine),riverLine,axis=0)
reach=109.3
def ribbon(t,d=0.):
    t=arr(t)
    fwd=unit(riverCurve(t,1))
    return riverCurve(t)+arr(d)[...,None]*np.stack([-fwd[...,1],fwd[...,0]],axis=-1)
def width(t):
    return 2.46+.57*smooth((arr(t)-8.)/51.)
def channel_area(extra=0.):
    t=np.linspace(0.,reach,154)
    l=width(t)+extra
    return Polygon(np.concatenate([ribbon(t,l),ribbon(t,-l)[::-1]])).buffer(0.)
def river_walking():
    shape=Polygon([(40.,38.),(72.,37.),(98.,40.),(109.,43.),(110.,66.),(104.,75.),
                   (76.,87.),(67.,94.),(61.,111.),(46.,111.),(31.,109.),(24.,96.),(36.,56.)])
    return shape.difference(channel_area(.34).buffer(.1))
def apron():
    # A continuous walking surface on both banks, beyond the initial map tile.
    return Polygon([(64.,119.),(105.,132.),(174.,151.),(191.,89.),(181.,16.),(111.,2.),(85.,21.)])
