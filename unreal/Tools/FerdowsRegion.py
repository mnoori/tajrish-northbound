"""Reserved areas used by the low-detail terrain and the extended street."""
from FerdowsRoute import *
from shapely.ops import unary_union
strip=LineString(center(np.arange(a-3.,s1+3.,1.51)))
gardenPlot=Polygon(gardenxy(arr([10.,196.,234.,234.,196.,40.,10.]),arr([-18.,-36.,-37.,42.,41.,21.,18.])))
park=unary_union([museum_park,gardenPlot])
clearance=unary_union([strip.buffer(23.11),park.buffer(1.23)])
shapely.prepare(clearance)
def grade(p):
    # Continuous threshold, a gently falling approach and a level terrace.
    point=arr(p)[...,:2]
    station=np.sum((point-museum_walk[0])*museum_axis,axis=-1)
    offset=np.sum((point-museum_walk[0])*museum_edge,axis=-1)
    z=height(*np.moveaxis(point,-1,0))+.158+camber(4.82)
    blend=smooth((station-13.)/37.)
    return lerp(z,12.724-.0122*np.minimum(station-10.,105.)-.314*smooth((station-115.)/31.),blend)
def buried(p,h,under):
    # Keep the 30 m DEM and the block-scale base out of the street cut.
    p=arr(p)[...,:2];size=h.shape
    result=np.array(h,dtype=float)
    x,y=np.moveaxis(p,-1,0)
    visible=(x<=89.)&(y<=-254.)&(x>=-1321.)&(y>=-1170.)
    subset=p[visible]
    if not len(subset):return h
    d=near.query(subset)[0]
    delta=subset-museum_walk[0]
    station=delta@museum_axis;lateral=abs(delta@museum_edge)
    distance=np.maximum(np.maximum(-station,station-241.),lateral-45.)
    maxZ=np.minimum(height(*subset.T)-under+np.maximum(.0,d-31.)*.599,
                    grade(subset)-under+np.maximum(.0,distance-7.)*.599)
    result[visible]=np.minimum(maxZ,result[visible])
    return result.reshape(size)
# Primary shopping arcade entrance on the northbound carriageway.
# Geodetic placement from OSM pedestrian way 382276323.
def garden_bound(s):return abs(s-museum_gate+9.3)<14.924
