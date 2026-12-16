"""Street junctions. Match both edges of the curving pavement to mapped street axes."""
from Route import *
from functools import lru_cache
import shapely
from shapely.geometry import Point, box as box2
city=json.loads((art/'Map'/'StreetPlan.json').read_text(encoding='utf8'))
NOD={int(k):basis@(ecef(*v)-origin) for k,v in city['nodes'].items()}
ways={k:(arr([NOD[v] for v in ids]),t) for k,ids,t in city['ways']}
junctions={
 'ToDarband':([1546574441,656638087,783749672],4.9,False),
 'FromDarband':([1037489658],4.34,True),
 'TownHall':([1546574442,175813471],6.48,False),
 'FromQods':([1022524420],6.37,True),
 'Fanakhosro':([31778704],4.57,False),
 'Jafari':([38584599],4.18,True),
 'JafariLink':([338978471],2.42,False),
 'CabReturn':([488460227],2.89,True),
 'CabStand':([488460228],2.83,False),
 'Googel':([307618752],2.54,False),
 'GoogelSlip':([1247127304],2.13,False),
 'Giyahi':([488892769],2.68,False),
 'Maleki':([160464535],5.11,False),
 'FromMaleki':([160464470,1024821144],4.94,True)}
@lru_cache(None)
def trace(name):
    ids,width,rev=junctions[name]
    v=[]
    for k in ids:
        line=ways[k][0]
        if rev:line=line[::-1]
        if v and dist(v[-1]-line[-1])<dist(v[-1]-line[0]):line=line[::-1]
        if v and dist(v[-1]-line[0])<.1:line=line[1:]
        v.extend(line)
    path=arr(v)
    cum=cumulative(path)
    if len(path)>3:
        fit=CubicSpline(cum,path,axis=0,bc_type='natural')
        # Slight tangent smoothing, no corner cutting on sharp bends.
        q=np.arange(0,min(298,cum[-1])+.05,.61)
        reg=arr([np.interp(q,cum,pts) for pts in path.T]).T
        path=lerp(reg,fit(q),.436)
    return path,width
def extent(name,d):
    path,w=trace(name)
    line=LineString(path).buffer(w+.62,quad_segs=8)
    s=np.arange(1042,L+15,.125)
    idx=shapely.intersects_xy(line,*xy_at(s,d).T)
    if not idx.any():return None
    return s[idx][0],s[idx][-1]
@lru_cache(None)
def holes(d=5.38):
    spans=sorted(x for n in junctions if (x:=extent(n,d)) is not None)
    merged=[]
    for a,b in spans:
        if merged and a-merged[-1][1]<2.13:merged[-1][1]=max(b,merged[-1][1])
        else:merged.append([a,b])
    return merged
def clear(s,w=0.,d=5.38):
    if 16.<s<1038:return True
    return not any(a-w<((s-1042)%L+1042)<b+w for a,b in holes(d))
if __name__=='__main__':
    for k in junctions:print(k,*(tuple(round(float(x),2) for x in (extent(k,d) or [])) for d in (5.38,10.8,19.)))
    print(holes())
@lru_cache(None)
def masks():
    arms=[LineString(v).buffer(w,join_style='round') for v,w in [trace(n) for n in junctions]]
    # Rounded aprons at the entries. The approach axes are mapped, radii are for the game.
    arms.append(LineString([(-8.,97.07),(-6.58,96.42),(-4.68,95.81),(-2.7,95.48),(-1.2,95.42),
                            (.79,95.58),(3.25,96.03),(9.,97.58)]).buffer(2.316))
    arms.append(LineString([(39.68,21.5),(37.41,19.22),(36.05,17.12),(33.71,10.51),
                            (30.81,5.26),(29.96,3.44),(28.91,-.1)]).buffer(1.863))
    return shapely.unary_union(arms)
@lru_cache(None)
def maskindex():
    q=masks().segmentize(.117)
    return cKDTree(shapely.get_coordinates(q.boundary))
def curb_drop(q):
    # Project asphalt openings into every layer of the raised sidewalk.
    x,y=np.moveaxis(q[...,:2],-1,0)
    dist=maskindex().query(q[...,:2])[0]
    signed=dist*np.where(shapely.intersects_xy(masks(),x,y),-1,1)
    return 1.-smooth((signed-.055)/.421)
def slots(scene,m):
    foot=Polygon(xy_at(at[:-1],4.82))
    crop=box2(-228.,-234.,257.,303.).difference(foot)
    ext=masks().intersection(crop)
    pad=ext.buffer(1.91).intersection(crop)
    return ext,pad
