"""Coordinate frame for the covered market, +x from the threshold into the hall.
Walkable walls, render geometry and the controller share the grade and width.
"""
from District import *
from shapely.affinity import affine_transform
a,b=ways[595218176][0]
D=unit(b-a)
R=arr([D,(-D[1],D[0])]).T
az=degrees(atan2(D[1],D[0]))
depth=dist(b-a)
floorZ=-2.437
def local(xy):
    return (arr(xy)-a)@R
def tilelevel(u,v):
    # A continuous 1.3% decline on entering, finishing level just before the hall.
    return lerp(float(altitude(*a))+.158,floorZ,smooth(u/20.822))+.0016*np.clip(-v,-2,2)*(1.-smooth(u/7.))
def xy(u,v):
    return a+vec(u,v)@R.T
def pos(u,v,h=.0):
    return np.r_[xy(u,v),tilelevel(u,v)+h]
def plot(poly):
    return affine_transform(poly,[R[0,0],R[0,1],R[1,0],R[1,1],a[0],a[1]])
def route():
    return Polygon([(-72,78),(-79,73),(-89,68),(-100,60),(-123,69),(-145,77),
                    (-158,75),(-167,72),(-172,81),(-159,90),(-128,93),(-120,97),
                    (-97,103),(-89,102),(-77,101),(-67,96)])
def hall():
    return Polygon([(21.714,-3.01),(49.49,-3.01),(54.74,4.14),(54.74,18.872),
        (51.195,24.186),(47.84,24.97),(34.,25.4),(21.714,25.4)])
def interior():
    # Aisle bounds outside the unplayable rear stock rooms. Stall legs are separate.
    return box2(-2.41,-1.783,24.61,1.41).union(hall().buffer(-1.771)).union(box2(23.1,-1.189,26.2,3.18))
def inside_xy(p):
    u,v=np.moveaxis(local(p),-1,0)
    return (u>-.032)&(v>=-3.37)&(v<np.where(u<21.706,2.371,28.1))
def grade(p):
    u,v=np.moveaxis(local(p),-1,0)
    t=tilelevel(u,v)
    natural=altitude(*np.moveaxis(p,-1,0))+.145
    blend=smooth((u+4.243)/4.218)*smooth((v+5.21)/2.058)*(1.-smooth((v-3.021)/2.944))*(1.-smooth((u-21.735)/1.951))
    return np.where(inside_xy(p),t,lerp(natural,t,blend))
def ground(p):
    return np.c_[p,grade(p)]
def fill():
    return route().buffer(2.78).union(plot(box2(-.64,-3.38,22,2.57).union(hall()))).buffer(0.)
def outside():
    return route().buffer(-.73).difference(plot(box2(-.569,-6.3,24.61,5.8)))
def getarea():
    return outside().union(plot(interior()))
from functools import lru_cache
@lru_cache(maxsize=1)
def dress():
    return fill().difference(masks().buffer(.186))
def update_height(q,z):
    mask=(q[:,0]<-72.06)&(q[:,1]>55.)&(q[:,1]<144.)
    ij=np.where(mask)[0]
    if len(ij):
        iq=q[ij]
        path=dress()
        shapely.prepare(path)
        take=ij[shapely.contains_xy(path,iq[:,0],iq[:,1])]
        z[take]=grade(q[take])
    return z
