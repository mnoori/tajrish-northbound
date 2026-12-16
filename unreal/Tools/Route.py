"""Mapped centre lines, smooth closed driving route, crossfall and runtime stations.
Coordinates in metres from OSM 26817301. The two authored connecting curves and
all verticals are design values, not surveyed geometry. See Art/Map/README.md.
"""
from Form import *
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import Polygon,LineString
osm=json.loads((art/'Map'/'osm-tajrish.json').read_text(encoding='utf8'))
nodes= osm['nodes']
lat0,lon0=nodes['26817301']
def ecef(lat,lon):
    la,lo=map(radians,(lat,lon))
    ecc=0.0066943799901413165
    v=6378137/sqrt(1-ecc*sin(la)**2)
    return vec(v*cos(la)*cos(lo),v*cos(la)*sin(lo),v*(1-ecc)*sin(la))
origin=ecef(lat0,lon0)
la,lo=map(radians,(lat0,lon0))
basis=arr([[-sin(la)*cos(lo),-sin(la)*sin(lo),cos(la)],[-sin(lo),cos(lo),0.]])
def xy(key):return basis@(ecef(*nodes[str(key)])-origin)
def way(key):return arr([xy(n) for n in osm['ways'][str(key)]['nodes']])
def chain(*ids):return np.vstack([way(key)[:-1] for key in ids]+[way(ids[-1])[-1:]])
def cumulative(q):return np.r_[0,np.cumsum(dist(np.diff(q,axis=0)))]
outbound=chain(1172084494,209018585)
inbound=chain(1017768954,783749671,783749658)
square=chain(783749661,1436386466,1436386465,1546396424)
# Approach the gardens with a wide turnaround, using a separated path to avoid a tight U-turn.
u=outbound[:15]
f=unit(u[-1]-u[-2]);d=arr([-f[1],f[0]])
last=u[-1]+f*11.
ctr=last-d*5.40
radius=10.25
turn=ctr+radius*(np.cos(samples(12,0,pi))[:,None]*d+np.sin(samples(12,0,pi))[:,None]*f)
coast=last+4.85*d
entry=[coast-22*f,coast-43*f-d*2.5,coast-61*f-d*4.7]
back=ctr-radius*d
leave=[back-22*f,back-43*f+d*2.5,back-61*f+d*4.7]
inc=inbound[inbound[:,1]>-432.]
# Eastward return merges into southern edge of the square.
loop=np.vstack([u[:-2],entry[::-1],turn,leave,inc[1:-2],[-22.85,-9.8],[-23.1,10.2],
                square[-7:-3],[-12.,84.3],[-5.,87.8],[3.,88.1],square[3:11],
                [16.6,4.9],[10.2,4.2],[5.4,2.85],[0.,0.]])
# Reparameterise the smooth path by numerical length, so d/ds really is distance.
chord=cumulative(loop)
curve=CubicSpline(chord,loop,bc_type='periodic')
dense=np.linspace(0,chord[-1],30001)
D=curve(dense)
# A C2 easing through the square. Source nodes stay in their own reference layer.
signed=(dense+chord[-1]/2)%chord[-1]-chord[-1]/2
blend=smooth((30.-signed)/14)*smooth((signed+80.)/17)
rounded=gaussian_filter1d(D[:-1],5.4/(dense[1]-dense[0]),axis=0,mode='wrap')
rounded=np.vstack([rounded,rounded[0]])
D+=blend[:,None]*(rounded-D)
D-=np.exp(-np.square(signed/21))[:,None]*D[0]
D[-1]=D[0]
A=cumulative(D)
L=float(A[-1]);N=int(round(L*2.0));step=L/N
at=np.linspace(0,L,N+1)
smooth2=CubicSpline(at,CubicSpline(A,D,bc_type='periodic')(at),bc_type='periodic')
def center(s):return smooth2(s)
def tangent(s):return unit(smooth2(s,1))
def right(s):
    T=tangent(s)
    return np.stack([-T[...,1],T[...,0]],axis=-1)
def kappa(s):
    T=smooth2(s,1);B=smooth2(s,2)
    return (T[...,0]*B[...,1]-T[...,1]*B[...,0])/dist(T)**3
def az(s):
    T=tangent(s)
    return np.rad2deg(np.arctan2(T[...,1],T[...,0]))
def xy_at(s,d=0):
    return center(s)+right(s)*np.asarray(d)[...,None]
def height(y):
    # Broad design profile informed by 30 m DSM trends, ignoring individual roof pixels.
    t=-np.asarray(y)
    return 14.9*smooth(t/269)-2.25*smooth((t-253)/100)+3.18*smooth((t-343)/113)-2.45*smooth((t-443)/110)
def camber(d):
    return -.0120*(np.sqrt(np.asarray(d)**2+.36)-.6)
def pos(s,d=0,z=0,flat=False):
    a=xy_at(s,d);alt=height(a[...,1])+z+(camber(d) if not flat else 0)
    return np.concatenate([a,np.asarray(alt)[...,None]],axis=-1)
def direction(s,d=0):
    T=unit(pos(np.asarray(s)+.04,d)-pos(np.asarray(s)-.04,d))
    return T
def pitch(s,d=0):
    T=direction(s,d)
    return np.rad2deg(np.arcsin(T[...,2]))
def angle(s,d=0):return (az(s),pitch(s,d),0.)
def basis3(s,d=0):return rot(*angle(s,d))
def align(s,d=0,z=0,pitched=False):
    return (pos(s,d,z),angle(s,d) if pitched else az(s))
near=cKDTree(center(at[:-1]))
def nearest(p):return at[near.query(arr(p)[...,:2])[1]]
Ustart=nearest(turn[0]);Uend=nearest(turn[-1]);Bstart=nearest([-23.3,0]);Bend=nearest([16.64,2.65])
# Vary the median at the upstream pinch point instead of crossing the return lane.
gap=np.where(at<(Ustart+Uend)*.5,cKDTree(center(at[(at>Uend)&(at<Bstart+10)])).query(center(at))[0],
             cKDTree(center(at[at<Ustart])).query(center(at))[0])
gap[at>Bstart]=16
half=gaussian_filter1d(np.clip(.50*gap-.56,3.65,4.6),9,mode='wrap')
def in_square(s):return (s%L>Bstart-1 or s%L<6.)
def on_curve(s):return ((s%L)>Ustart-15 and s%L<Uend+15) or in_square(s)
def width(s):
    # Narrow at the median through the eastern throat, farther from the outside sidewalk.
    s=np.asarray(s)%L
    return np.ones_like(s)*4.82
def inner(s):
    s=np.asarray(s)%L
    return np.minimum(np.interp(s,at,half),4.6-1.15*smooth((s-Ustart+25.)/22.)*smooth((Uend+25.-s)/22.))
def walk(s,d=8.25,z=0.):return pos(s,d,z+.158+camber(4.82),True)
def street_test():
    road=Polygon(center(at))
    print('route',L,'stations',N,'node pitch',step,'end markers',Ustart,Uend,Bstart,Bend)
    print('valid',road.is_valid,'area',road.area, 'U',turn[0],turn[-1])
    print('min/max radius',1/min(kappa(at)),1/max(kappa(at)),'first 200 m',{
         'rms_planar_offset_source_nodes':float(np.sqrt(np.mean(dist(smooth2(cumulative(outbound)[:7])-outbound[:7])**2))),
         'max_grade_pct':np.max(np.abs(100*direction(at[at<=200])[:,2]))})
    for rr in [[0,30],[35,Ustart-30],[Ustart-30,Uend+30],[Uend+30,Bstart],[Bstart,L]]:
        s=at[(at>=rr[0])&(at<rr[1])]
        print('range',rr,sorted([(round(kappa(si),3),round(si,2)) for si in s],key=lambda t:-abs(t[0]))[:3])
    for r in [-4.6,-3.6,0,4.8,8,11,18]:
        g=LineString(xy_at(at,r))
        print('offset',r,'simple',g.is_simple)
    a=arr([0,5,15,30,75,150,200,Ustart,Uend,Bstart,Bend,L-5])
    print(np.round(np.c_[a,pos(a),az(a)],2))
def bake():
    (data/'circuit.tsv').write_text('\n'.join(fmt(row) for row in np.column_stack([at,center(at),kappa(at),width(at),inner(at)]))+'\n')
    (data/'route.txt').write_text(fmt([L,step,Ustart,Uend,Bstart,Bend])+'\n')
if __name__=='__main__':
    street_test()
    bake()
