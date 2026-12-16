"""Drive Valiasr. An extended, independently selectable run south to Bagh-e Ferdows.
Both loops have the same origin. The last 583 m and the first 403 m reuse the
street in the mystery scenario exactly. Designer grading is a low-pass fit to
the DSM, never a claim to a survey of the road. X north, Y east, metres.
"""
from Form import *
from Route import ecef,origin,basis,camber,cumulative
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from shapely.geometry import Polygon,Point,LineString,box as rect
import shapely
import Route as core
work=root/'_work'/'Ferdows'
work.mkdir(exist_ok=True)
source=json.loads((art/'Map'/'Valiasr.json').read_text(encoding='utf8'))
ways={key:(arr([basis@(ecef(*v)-origin) for v in vertices]),tags) for key,vertices,tags in source['ways']}
out_ids=(1172084494,209018585,916707031,1017768955,824679358)
in_ids=(1243212517,824679356,1546574440,1017768956,1017768954)
def line(ids):
    paths=[ways[i][0] for i in ids]
    assert all(dist(a[-1]-b[0])<.03 for a,b in zip(paths,paths[1:]))
    return np.vstack([a[:-1] for a in paths]+[paths[-1][-1:]])
west=line(out_ids)
east=line(in_ids)
# Use both sets of centre lines. Evaluate the midline in northing first, then
# smooth it by arc length. Near a change in lane count the OSM separation can
# be smaller than two working traffic lanes and aprons. Retain a thin median.
stations0=np.arange(38.,1136.01,.271)
def by_x(path):
    p=path[(path[:,0]<-31.)]
    p=p[np.argsort(-p[:,0])]
    return np.interp(stations0,-p[:,0],p[:,1])
midline=np.c_[-stations0,(by_x(west)+by_x(east))*.5]
m0=cumulative(midline)
meter=np.linspace(0,m0[-1],ceil(m0[-1]*5.))
road0=gaussian_filter1d(np.column_stack([np.interp(meter,m0,axis) for axis in midline.T]),15.62/(meter[1]-meter[0]),axis=0,mode='nearest')
tangent0=unit(np.gradient(road0,axis=0))
r0=np.c_[-tangent0[:,1],tangent0[:,0]]
a=core.L*9./29.
b=core.L*16./29.
zenith=np.argmin(abs(road0[:,0]+1109.))
k=road0[zenith]
f=tangent0[zenith]
g=r0[zenith]
r=12.176
half=5.034+(r-5.034)*smooth((meter-meter[zenith]+86.)/86.)
outer=road0+half[:,None]*r0
innerway=road0-half[:,None]*r0
def anchor(p,start):
    gap0=dist(p-start)
    return np.argmin(gap0)
ix=anchor(outer,core.center(a));iy=anchor(innerway,core.center(b))
start=core.center(a);end=core.center(b)
turn=k+f*(r*np.sin(samples(38,0,pi))[:,None])+g*(r*np.cos(samples(38,0,pi))[:,None])
# Ease into the new centre lines over the first 40 metres.
p1=outer[ix:zenith:9].copy();t=meter[ix:zenith:9]-meter[ix]
p2=innerway[iy:zenith:9].copy();v=meter[iy:zenith:9]-meter[iy]
def easein(q,t,j,invert):
    near=j+t*invert
    blend=smooth((t-6.)/39.)[:,None]
    return lerp(core.center(near),q,blend)
p1=easein(p1,t,a,1.)
p2=easein(p2,v,b,-1.)
insert=np.vstack([p1[dist(p1-turn[0])>1.03],turn,p2[dist(p2-turn[-1])>1.03][::-1]])
c=cumulative(insert)
raw=CubicSpline(c,insert,bc_type=((1,core.tangent(a)),(1,core.tangent(b))))
q=raw(np.linspace(0,c[-1],ceil(c[-1]*8)+1))
sm=gaussian_filter1d(q,1.26*8.,axis=0,mode='nearest')
blend=smooth(np.minimum(cumulative(q),cumulative(q[::-1])[::-1])/12.)[:,None]
extension=lerp(q,sm,blend)
marks=cumulative(extension)
s1=a+marks[-1]
offset=s1-b
L=core.L+offset
N=round(L*2.16)
step=L/N
at=np.linspace(0,L,N+1)
segment=CubicSpline(marks+a,extension,bc_type=((1,core.tangent(a)),(1,core.tangent(b))))
def position(s):
    s=arr(s)
    return np.where(((s>=a)&(s<=s1))[...,None],segment(s),core.center(np.where(s>s1,s-offset,s)))
xy=position(at);xy[-1]=xy[0]
path=CubicSpline(at,xy,bc_type='periodic')
def center(s):return path(s)
def tangent(s):return unit(path(s,1))
def right(s):
    T=tangent(s)
    return np.stack([-T[...,1],T[...,0]],axis=-1)
def kappa(s):
    T=path(s,1);V=path(s,2)
    return (T[...,0]*V[...,1]-T[...,1]*V[...,0])/dist(T)**3
def az(s):
    T=tangent(s)
    return np.rad2deg(np.arctan2(T[...,1],T[...,0]))
def xy_at(s,d=0):return center(s)+right(s)*arr(d)[...,None]
def height(x,y):
    def ramp(z,width):
        p=np.clip(z,0,width)
        return .5*p*p/width+np.maximum(0.,z-width)
    u=-arr(x)
    fall=3.65*smooth((u-92.)/144.)-.037*ramp(u-182.,85.)+.0098*ramp(u-403.,175.)
    return core.height(y)+smooth((-arr(y)-351.)/145.)*fall
def pos(s,d=0,z=0,flat=False):
    h=xy_at(s,d);alt=height(h[...,0],h[...,1])+z+(camber(d) if not flat else 0.)
    return np.concatenate([h,arr(alt)[...,None]],axis=-1)
def pitch(s,d=0):
    T=unit(pos(arr(s)+.04,d)-pos(arr(s)-.04,d))
    return np.rad2deg(np.arcsin(T[...,2]))
def angle(s,d=0):return (az(s),pitch(s,d),0.)
def align(s,d=0,z=0,pitched=False):return pos(s,d,z),angle(s,d) if pitched else az(s)
def walk(s,d=8.25,z=0.):return pos(s,d,z+.158+camber(4.82),True)
near=cKDTree(center(at[:-1]))
def nearest(p):return at[near.query(arr(p)[...,:2])[1]]
def project(p):
    p=arr(p)[...,:2];s=nearest(p)
    for _ in range(3):s+=np.sum((p-center(s))*tangent(s),axis=-1)
    return s%L,np.sum((p-center(s))*right(s),axis=-1)
Ustart=nearest(turn[0]);Uend=nearest(turn[-1]);Bstart=core.Bstart+offset;Bend=core.Bend+offset
def in_square(s):return (s%L>Bstart-1 or s%L<6.)
def on_curve(s):return ((s%L)>Ustart-15 and s%L<Uend+15) or in_square(s)
def width(s):return np.ones_like(s)*4.82
def inner(s):
    s=arr(s)%L
    prior=core.inner(np.where(s>Ustart,s-offset,s))
    form=4.497-1.05*smooth((s-Ustart+38.)/28.)*smooth((Uend+38.-s)/28.)
    return lerp(prior,form,smooth((s-a)/19.)*smooth((s1-s)/19.))
def lane_at(s):
    return s if s<=a else s+offset if s>=b else None
museum_walk=ways[382276323][0][::-1].copy()
museum_park=Polygon(ways[382276322][0])
museum_axis=unit(museum_walk[-1]-museum_walk[0])
museum_edge=vec(-museum_axis[1],museum_axis[0])
museum_gate=float(project(museum_walk[0])[0])
museum_out=float(project(museum_walk[0]-museum_axis*10.)[0])
def gardenxy(x,y):return museum_walk[0]+museum_axis*arr(x)[...,None]+museum_edge*arr(y)[...,None]
def build():
    section=at[(at>a)&(at<s1)]
    seg=pos(section)
    g=np.gradient(seg[:,2],step)
    centerlines=Polygon(center(at[:-1]))
    median=Polygon(xy_at(at[:-1],-inner(at[:-1])-.192))
    ct=dist(path(section,1))
    radius=1./np.maximum(1.e-8,abs(kappa(section)))
    heightfit=arr([pos(s)[2] for s in np.arange(400,Ustart,100)])
    print('Control',a,b,'New',L,Ustart,Uend,Bstart,'Change',offset)
    print('Height',heightfit.round(2),'grade',g.min(),g.max(),'radius',radius.min(),'dS',ct.min(),ct.max())
    print('Ferdows southbound at',museum_out,'return',museum_gate,'Axis',museum_axis,'Gate',museum_walk[0],height(*museum_walk[0]))
    print('Valid',shapely.is_valid_reason(centerlines),shapely.is_valid_reason(median))
    assert median.is_valid and centerlines.is_valid
    assert radius.min()>9.28 and max(abs(g))<.081 and np.max(abs(ct-1.))<.002
    print('At joins',position(a),position(s1))
    assert dist(position(a)-core.center(a))<.001 and dist(position(s1)-core.center(b))<.001
    roadpts=np.vstack([q for q in (west,east)])
    d=near.query(roadpts[(roadpts[:,0]>-1040)&(roadpts[:,0]<-62.)])[0]
    print('OSM node -> drive RMS m',np.sqrt(np.mean(np.square(d))).round(2),'n',len(d),'max',d.max().round(2))
    markers=[L,step,Ustart,Uend,Bstart,Bend,a,b,offset,museum_gate]
    (work/'avenue.tsv').write_text('\n'.join(fmt(row) for row in np.column_stack([at,center(at),kappa(at),width(at),inner(at)]))+'\n')
    (work/'avenue.txt').write_text(fmt(markers)+'\n')
    (work/'streetstudy.json').write_text(json.dumps(dict(route=markers,samples=N,outbound=out_ids,inbound=in_ids,meters=True,foot=382276323,park=382276322,grade=[g.min(),g.max()],radiusMin=radius.min(),residual=d.tolist()),indent=1))
if __name__=='__main__':build()
