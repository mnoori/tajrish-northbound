"""Approximate infill inside the wedge between Jafari and Fanakhosro.
OSM maps the streets but leaves most of the intervening shops untraced.
All tenancies and the building designs here are art direction.
"""
from Crossroads import *
from shapely.affinity import rotate
sites=[
    (64.93,103.01,11.94,10.92,-6.,1,2,23),
    (78.32,100.33,12.63,15.42,-7.,3,0,12),
    (93.21,98.11,14.94,14.64,-7.,4,1,6),
    (108.83,95.07,13.38,14.15,-8.,2,0,19),
    (126.29,91.89,15.71,14.118,-10.,3,2,11),
    (145.47,88.86,17.48,14.14,-10.,4,1,4),
    (161.02,85.48,10.66,13.82,-9.,1,0,18),
    (83.23,116.19,14.82,10.07,14.,2,1,14),
    (100.46,120.58,15.83,10.37,14.,3,2,1),
    (118.01,126.,15.65,12.05,17.,2,0,0),
    (137.85,129.38,19.47,12.16,16.,4,1,6),
    (158.39,136.12,17.74,13.68,17.,3,0,24)]
def wedge():
    used=shapely.unary_union([Polygon(ways[i][0]) for i in [596637310,596637311,679451707]]).buffer(.46)
    street=masks().buffer(3.42)
    for k,(x,y,w,h,a,n,j,s) in enumerate(sites):
        lot=rotate(box2(x-w*.5,y-h*.5,x+w*.5,y+h*.5),a)
        lot=lot.difference(used).difference(street).buffer(0)
        lot=max(shapely.get_parts(lot),key=lambda v:v.area).simplify(1.04)
        yield k,lot,n,j,s
        used=used.union(lot.buffer(.38))
reserve=Polygon([(53.,96.),(69.,91.),(158.,77.),(170.,77.),(171.,149.),(64.,117.)])
