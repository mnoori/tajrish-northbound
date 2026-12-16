"""Continuous routes in metres. Observations and authoring choices stay distinct."""
from __future__ import annotations
import sys
from dataclasses import dataclass
import numpy as np
from PIL import Image
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import CubicSpline
from scipy.ndimage import map_coordinates, gaussian_filter, percentile_filter, gaussian_filter1d
from scipy.optimize import least_squares, minimize_scalar
from shapely.geometry import LineString
from common import (DEM, DEM_META, MAP, DRIVE, ROOT, ORIGIN, cumulative, dist, unit,
                    rotate, filehash, xy, latlon)

# Reuse the street's elevation model, without invoking any authoring exports.
sys.path.insert(0, str(ROOT/'Tools'))
import FerdowsRoute as base
import Median

A_S = 1528.
A_N = float(base.project(base.xy_at(A_S, -10.068))[0])
SPLIT = .5*(base.center(A_S)+base.center(A_N))
DEFAULT_STEP = .50


def distances(length, step=DEFAULT_STEP):
    return np.linspace(0., length, 1 + int(np.ceil(length/step)))


def terrain_profile():
    """Broad surface field, never a surveyed road or measured bridge soffit."""
    if filehash(DEM,'md5')!=DEM_META['md5']:
        raise ValueError('Unexpected DSM revision')
    with Image.open(DEM) as img:
        raster=np.asarray(img)
    assert raster.shape==(3600,3600)
    # Keep the footprint of the field small; the halo exceeds 600 m.
    bounds=(610,970,1350,1650)
    y0,y1,x0,x1=bounds
    district=raster[y0:y1,x0:x1]
    core=percentile_filter(district,percentile=35,size=(3,3),mode='nearest')
    # About 118 m smoothing along either geographic axis. A narrower 65 m
    # filter inherited a false 9.7% pitch from the dense Mandela roof line.
    field=gaussian_filter(core,sigma=(3.85,4.70),mode='nearest').astype(float)
    def sample(p, raw=False):
        p=np.asarray(p)
        ll=latlon(p)
        row=(36-ll[...,0])*3600-y0
        col=(ll[...,1]-51)*3600-x0
        if np.any((row<2)|(col<2)|(row>len(field)-3)|(col>field.shape[1]-3)):
            raise ValueError('Outside reference terrain halo')
        rc=np.stack([row,col])
        if raw:
            return map_coordinates(district,rc,order=1,mode='nearest')
        return map_coordinates(field,rc,order=3,mode='nearest')
    return sample


def vertical(p, field):
    # A common differentiable height field gives equal height on both sides
    # of any intersection. Blend into the authored loop south of Homayouni.
    p=np.asarray(p)
    height=field(p)-DEM_META['datum']-np.sum(p*p,axis=-1)/(2*6371000.)
    t=np.clip((dist(p-SPLIT)-30.)/325.,0.,1.)
    ratio=t**3*(10.-15.*t+6.*t*t)
    return base.height(*p.T)*(1.-ratio)+ratio*height


@dataclass
class Trace:
    # Positions are ordered by travel direction. Stations use horizontal arc length.
    p: np.ndarray
    s: np.ndarray
    t: np.ndarray
    k: np.ndarray
    grade: np.ndarray

    @property
    def length(self):
        return float(self.s[-1])

    def slice(self, first, last):
        start=first or 0
        stop=None if last is None else last+1
        sl=slice(start,stop)
        return Trace(self.p[sl],self.s[sl]-self.s[start],self.t[sl],self.k[sl],self.grade[sl])


def trace(p, tangent=None):
    p=np.asarray(p)
    s=cumulative(p[:,:2])
    assert np.min(np.diff(s))>1.e-4
    tangent=unit(np.gradient(p[:,:2],s,axis=0,edge_order=2)) if tangent is None else tangent
    bearing=np.unwrap(np.arctan2(tangent[:,1],tangent[:,0]))
    k=np.gradient(bearing,s,edge_order=2)
    grade=np.gradient(p[:,2],s,edge_order=2)
    return Trace(p,s,tangent,k,grade)


def legacy(start,end):
    assert 0<=start<end<=base.L+.001
    s=distances(end-start)+start
    return trace(base.pos(s),base.tangent(s))


def crossover(direction):
    """Fit a low-speed left turn with a finite steering transition at each end.

    Inputs and outputs are stations on the existing drive. The connecting
    trace follows the rear axle of a saloon. The centre and orientation of
    the vehicle must remain continuous as it crosses the median.
    """
    assert direction in (-1,1)
    si,sj=(Median.SB,Median.NB) if direction==1 else (Median.NB,Median.SB)
    u=np.linspace(0.,1.,801)
    f0=direction*Median.T
    ramp=.058
    weight=np.clip(np.minimum(u,1.-u)/ramp,0.,1.)
    angle=cumulative_trapezoid(weight,u,initial=0.)
    angle/=angle[-1]
    def points(params):
        x,y,L=params
        a,b=base.tangent(x),base.tangent(y)
        theta0=np.arctan2(a[1],a[0])
        theta1=np.arctan2(b[1],b[0])
        da=-(theta0-theta1)%(2.*np.pi)
        if da>0.:da-=2.*np.pi
        theta=theta0+da*angle
        t=np.c_[np.cos(theta),np.sin(theta)]
        q=base.center(x)+L*cumulative_trapezoid(t,u,axis=0,initial=0.)
        return q,t
    def loss(params):
        q,t=points(params)
        return np.r_[q[-1]-base.center(params[1]),(q[len(q)//2]-Median.MID)@f0]
    opt=least_squares(loss,[si-5.52,sj+5.52,16.7],bounds=([si-8,sj+3,14],[si-3,sj+8,19]),
                      xtol=1.e-13,gtol=1.e-13,ftol=1.e-13)
    assert opt.success and np.max(abs(opt.fun))<.001
    a,b,L=opt.x
    q,t=points(opt.x)
    # Match the crown, gutter and connector as signed distances to the
    # nearest local road. Projection is restricted to the two crossing legs.
    d=[]
    for s in (si,sj):
        stations=np.full(len(q),s)
        for _ in range(4):
            stations+=np.sum((q-base.center(stations))*base.tangent(stations),axis=1)
        d.append(dist(q-base.center(stations)))
    off=np.minimum(np.minimum(*d),4.521)
    z=base.height(*q.T)+base.camber(off)
    # Avoid the high-frequency noise that the old merge spline introduced in
    # finite differences at a 2 cm step. Keep both transition anchors exactly.
    ids=np.arange(0,len(q),8)
    result=trace(np.c_[q[ids],z[ids]],t[ids])
    assert np.max(abs(result.k))<.23
    return float(a),float(b),result


def source_chain(ways, ids):
    """Verify directed endpoint continuity; return vertices and way stations."""
    coords=[]; refs=[]; starts=[]
    for j,i in enumerate(ids):
        w=ways[i]
        if refs and refs[-1]!=w['nodes'][0]:
            raise ValueError('Disconnected OSM ways at '+str(i))
        if w['tags'].get('oneway')=='-1':
            raise ValueError('Reversed OSM way '+str(i))
        starts.append(max(0,len(coords)-1))
        skip=int(bool(coords))
        # Turn off Modarres at the mapped ramp, not at the end of the motorway.
        # The raw way stays intact in the source bundle.
        last=None
        if j+1<len(ids):
            terminal=ways[ids[j+1]]['nodes'][0]
            if terminal not in w['nodes']:
                raise ValueError('No shared node between '+str(i)+' and '+str(ids[j+1]))
            last=w['nodes'].index(terminal)+1
        refs.extend(w['nodes'][skip:last])
        coords.extend(w['ll'][skip:last])
    p=xy(coords)
    d=cumulative(p)
    assert np.all(np.diff(d)>0)
    return p,refs,[(i,float(d[a]),float(d[b])) for i,a,b in zip(ids,starts,starts[1:]+[len(d)-1])]


def at(p, s):
    d=cumulative(p)
    return np.stack([np.interp(s,d,k) for k in p.T],axis=-1)


def clip(p,start=0.,end=None):
    d=cumulative(p)
    if end is None:
        end=d[-1]
    assert 0.<=start<end<=d[-1]+.0001
    use=(d>start+.03)&(d<end-.03)
    return np.vstack([at(p,start),p[use],at(p,end)])


def project(q,p):
    """Arc length and lateral error from the source polyline to an observation."""
    a=p[:-1];v=np.diff(p,axis=0)
    x=np.clip(np.sum((q-a)*v,axis=1)/np.sum(v*v,axis=1),0.,1.)
    r=dist(q-a-x[:,None]*v)
    j=np.argmin(r)
    return float(cumulative(p)[j]+x[j]*dist(v[j])),float(r[j])


def _east_shift(south,north):
    """Fit both three-lane approaches together to avoid overlapping roadbeds.

    Some opposing OSM axes are less than five metres apart. Their tag values
    cannot establish lane widths. Maintain the existing in-game 10.068 m
    spacing as a target while the streets run side-by-side.
    """
    x=np.arange(915.,1765.,.25)
    def sample(p):
        use=(p[:,0]<-870.)&(p[:,0]>-1799.)
        sub=p[use]
        return np.interp(x,-sub[:,0],sub[:,1])
    w=sample(south)
    e=sample(north[::-1])
    slope=np.gradient(gaussian_filter1d(.5*(w+e),14/.25),.25)
    want=10.18*np.sqrt(1.+slope**2)
    shift=.5*gaussian_filter1d(np.maximum(0.,want-(e-w)),7./.25)
    def move(p,sign):
        q=p.copy()
        q[:,1]+=sign*np.interp(-q[:,0],x,shift,left=0.,right=0.)
        return q
    return move


def _fair(p,sigma=9.,step=.30,periodic=False):
    """Filter high-frequency kinks without shortening straight entries."""
    s=distances(cumulative(p)[-1],step)
    spacing=s[1]-s[0]
    q=at(p,s)
    if periodic:
        q=gaussian_filter1d(q[:-1],sigma/spacing,axis=0,mode='wrap')
        return np.vstack([q,q[0]])
    n=int(np.ceil(4.2*sigma/spacing))
    a=np.arange(1,n+1)[:,None]*spacing
    lo=q[0]-unit(p[1]-p[0])*a[::-1]
    hi=q[-1]+unit(p[-1]-p[-2])*a
    return gaussian_filter1d(np.vstack([lo,q,hi]),sigma/spacing,axis=0,mode='nearest')[n:-n]


def _meet(q,anchor,tangent,length):
    """Match a target position and heading with a C2 quintic taper."""
    d=cumulative(q)
    t=np.minimum(d/length,1.)
    fade=1.-t**3*(10.-15.*t+6.*t**2)
    correction=anchor-q[0]+d[:,None]*(tangent-unit(q[1]-q[0]))
    return q+fade[:,None]*correction


def _separate(a,b,field):
    """Maintain physical space for the divider after registering the joins."""
    from scipy.spatial import cKDTree
    def adjust(x,y):
        p=x.p[:,:2]
        d=cKDTree(y.p[:,:2]).query(p)[0]
        correction=.5*gaussian_filter1d(np.maximum(0.,10.115-d),3.5/DEFAULT_STEP)
        gain=np.clip(np.minimum(x.s,x.length-x.s)/10.,0.,1.)
        correction*=gain**2*(3.-2.*gain)
        out=p+correction[:,None]*rotate(x.t)
        return _drive(out,field,(p[0],x.t[0],1.5),(p[-1],x.t[-1],1.5))
    return adjust(a,b),adjust(b,a)


def _drive(p,field,start=None,end=None,periodic=False,step=DEFAULT_STEP):
    """Arc-length parametrisation and exact tangent constraints at branches."""
    q=p.copy()
    if periodic:
        bc='periodic'
    else:
        if start:
            q=_meet(q,*start)
        if end:
            q=_meet(q[::-1],end[0],-end[1],end[2])[::-1]
        t1=start[1] if start else unit(q[1]-q[0])
        t2=end[1] if end else unit(q[-1]-q[-2])
        bc=((1,t1),(1,t2))
    q=q[np.r_[True,dist(np.diff(q,axis=0))>.002]]
    d=cumulative(q)
    curve=CubicSpline(d,q,bc_type=bc)
    ds=distances(d[-1],step)
    points=curve(ds)
    return trace(np.c_[points,vertical(points,field)],unit(curve(ds,1)))


def _left_fillet(c,ti,to,radius):
    """Constant-radius left bend, located by tangent lines in plan view."""
    angle=np.arccos(np.clip(ti@to,-1.,1.))
    assert rotate(ti)@to<0.
    trim=radius*np.tan(angle/2.)
    center=c-trim*ti-radius*rotate(ti)
    theta=distances(radius*angle,.18)[:,None]/radius
    q=center+radius*(np.sin(theta)*ti+np.cos(theta)*rotate(ti))
    assert dist(q[-1]-(c+trim*to))<.0001
    return q,trim


def expansion(ways,field):
    """Create smooth proposed routes plus the full operable Vanak orbit.

    The central Parkway decision has two exits. One rejoins northbound traffic.
    The other leaves for Modarres, then Nelson Mandela and Haghani. The game
    envelope never follows any of the BRT-only ways south towards Vanak.
    """
    from common import SOUTH, LINK, EAST, NORTH, RING
    south,_,_=source_chain(ways,SOUTH)
    link,_,_=source_chain(ways,LINK)
    east,_,_=source_chain(ways,EAST)
    north,refs,_=source_chain(ways,NORTH)
    circle,_,_=source_chain(ways,RING)
    j=refs.index(1659643591)
    assert dist(link[0]-south[-1])<.001 and dist(link[1]-north[j])<.001
    assert dist(east[0]-north[j])<.001 and dist(east[-1]-circle[0])<.001
    adjust=_east_shift(south,north)
    # A 31.50 m mapped eastbound connector crosses the approach beneath the
    # overpass. Keep an actual straight between the two turning movements.
    w,e=link
    te=unit(e-w)
    ts=unit(w-south[-2])
    tn=unit(north[j+2]-e)
    turn1,trim1=_left_fillet(w,ts,te,12.6)
    turn2,trim2=_left_fillet(e,te,tn,11.6)
    fork=turn2[0]
    merge=turn2[-1]
    assert trim1+2.<16. and trim2+1.<dist(w-e)-16.
    # The carriageway axis is connected before the current turnaround flares.
    a=project(base.center(A_S),south)[0]
    b=project(base.center(A_N),north)[0]
    first=clip(south,a,cumulative(south)[-1]-trim1)
    q=adjust(_fair(first,9.),-1.)
    q=_meet(q[::-1],turn1[0],-ts,23.)[::-1]
    lower=np.vstack([q[:-1],turn1,fork])
    southbound=_drive(lower,field,(base.center(A_S),base.tangent(A_S),55.),(fork,te,3.8))
    # Fit the curving short return into a common merge with the Vanak route.
    start=distances(trim2,.3)[:,None]
    through_east=_drive(fork+start*te,field,(fork,te,1.),(e,te,1.))
    through_north=_drive(e+start*tn,field,(e,tn,1.),(merge,tn,1.))
    short=_drive(turn2,field,(fork,te,.8),(merge,tn,.8),step=.24)
    n0=cumulative(north)[j]+trim2
    q=adjust(_fair(clip(north,n0,b),10.),1.)
    back=_drive(q,field,(merge,tn,32.),(base.center(A_N),base.tangent(A_N),59.))
    southbound,back=_separate(southbound,back,field)
    ring=_drive(_fair(circle,3.5,periodic=True),field,periodic=True,step=.35)
    exit_id=int(np.argmin(dist(ring.p[:,:2]-north[0])))
    assert 5<exit_id<len(ring.s)-5
    inbound=_drive(_fair(east,8.1), field,
                   (e,te,32.),(ring.p[0,:2],ring.t[0],27.))
    valiasr=_drive(_fair(north[:j+1],8.5),field,
                   (ring.p[exit_id,:2],ring.t[exit_id],28.),(e,tn,32.))
    return {'down':southbound,'return':short,'up':back,'east':inbound,
            'entry':ring.slice(0,exit_id),'orbit':ring.slice(exit_id,None),'north':valiasr,
            'crossEast':through_east,'crossNorth':through_north}
