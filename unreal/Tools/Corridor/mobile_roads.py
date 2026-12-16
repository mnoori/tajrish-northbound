"""Street section reduction for the phone. Preserve the fitted desktop joints."""
from __future__ import annotations
import math
import numpy as np
from survey import CROSS, Survey, TILE_LENGTH
from world import (base,START,INTERVALS,FLAT_SPAN,FAST,MANDELA,WEST,NORTH_BRT,
                   bands,near_signal,separated,other_edge,highway,edge,
                   stations,Mesh,unit,dist,tint,faces,tiles,Z,Levels)


def tiles_for(r):
    ends=[r.east-CROSS,r.east+CROSS,r.north-CROSS,r.north+CROSS]
    finish=INTERVALS[24]+r.delta
    seq=bands(START,finish,[*ends,*FLAT_SPAN,*FAST,*MANDELA,*WEST,*NORTH_BRT,
                 *np.arange(START+TILE_LENGTH,finish-28.,TILE_LENGTH)])
    return [(a,b) for a,b in seq if near_signal(r,(a+b)*.5)>=CROSS-.001]


def sample_grid(v,spacing=5.65):
    """Use the same columns at both shoulders, the crown, kerbs and walls."""
    p=v['p'][[0,10,20]].astype(float)
    n=p.shape[1]
    keep={0,n-1}
    def subdivide(i,j):
        if j-i<2:
            return
        m=(i+j)//2
        span=dist(p[:,j]-p[:,i]).max()
        if span<=spacing:
            a=np.linspace(0.,1.,j-i+1)[None,:,None]
            error=np.abs((1.-a)*p[:,i:i+1]+a*p[:,j:j+1]-p[:,i:j+1])
            if np.max(error[:,:,:2])<.017 and np.max(error[:,:,2])<.0033:
                return
        keep.add(m)
        subdivide(i,m);subdivide(m,j)
    subdivide(0,n-1)
    return np.asarray(sorted(keep))


def band(r,m,key,s,ds,zs,c,sign=1.,flat=True):
    d=np.stack([np.broadcast_to(t,s.shape) for t in ds])
    z=np.stack([np.broadcast_to(t,s.shape) for t in zs])
    st=np.broadcast_to(s,d.shape)
    p=r.pos(st,d,z,flat=flat)
    normal=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))*sign
    if isinstance(c,list):
        c=np.broadcast_to(np.stack([tint(k) for k in c])[:,None,:],(*d.shape,4))
    uv=np.stack([(st-np.floor(np.mean(st))),-(d-d[0])],axis=-1)/tiles.get(key,1.)
    m.grid(key,p,c,uv,normal,flip=sign<0.)


def curb(r,m,s,side):
    # Retain alternating paint without a sub-centimetre bevel chart. The
    # station subdivision is shared with the carriageway and all paving.
    split=[s[0]]
    for a,b in zip(s[:-1],s[1:]):
        if b-a>3.31:
            split.append(.5*(a+b))
        split.append(b)
    t=np.column_stack([split[:-1],split[1:]])
    d=edge(r,t,side)
    h=.156 if side<0. else .11
    st=np.broadcast_to(t[:,None],(len(t),3,2))
    ds=d[:,None]+side*np.array([0.,.004,.246])[None,:,None]
    z=np.array([-.136,h,h-.007])[None,:,None]
    p=r.pos(st,ds,z,True)
    normal=np.zeros_like(p)
    n=-side*r.right(t)
    normal[:,0,:,:2]=n;normal[:,1,:,:2]=n*.578
    normal[:,1,:,2]=.816;normal[:,2,:,2]=1.
    switch=np.floor(t.mean(1)/2.48).astype(int)%2
    pair=['e4e9de','298a85'] if side<0 else ['dcdacd','acada4']
    if side<0 and highway(t.mean()):
        pair=['e4d5aa','77796f']
    rgb=np.stack([tint(pair[j]) for j in switch])
    colors=np.broadcast_to(rgb[:,None,None,:],(*st.shape,4)).copy()
    colors[:,0,:,:3]*=.72
    f=faces(3,2)[None]+np.arange(len(t))[:,None,None]*6
    m.raw('Cement',p,f,colors,normal,np.stack([st,ds-z],axis=-1),flip=side<0.)


def walk(r,m,s,inner=False,bare=False):
    sign=-1. if inner else 1.
    rim=other_edge(s) if inner else r.outside(s)
    def strip(key,d,z,c):
        band(r,m,key,s,[rim+sign*a for a in d],z,c,sign=sign)
    if bare:
        strip('Cement',[.183,1.,2.1,5.,9.],[.094,.072,.002,-.112,-.781],
              ['bdbcb2','c9c9bf','afa888','a39a77','878364'])
        return
    strip('Pavers',[.205,1.11,1.17],[.101,.105,-.139],
          ['c4bdb3','ddd3c1','54504b'])
    strip('Water',[1.111,1.842],[-.116,-.116],'163b36')
    strip('Walk',[1.785,1.86,2.44,4.54,7.48,10.22,13.],
          [-.151,.102,.111,.106,.098,.031,-.852],
          ['393a36','c5bbae','d6bca8','e7d8bd','c4b29c','998f7d','8a8371'])
    strip('Pavers',[3.,3.37],[.124,.124],'ecbe53')
    for u in np.arange(math.ceil(s[0]/25.45),math.ceil(s[-1]/25.45))*25.45:
        t=np.array([u-1.,u+1.]);d=other_edge(t) if inner else r.outside(t)
        if inner and abs(d[0]-d[-1])>1.:
            continue
        band(r,m,'Metal',t,[d+sign*1.052,d+sign*1.927],[.123,.123],'79807c',sign)


def parallel(r,m,s,mode):
    d0=-10.25 if mode=='express' else -5.72
    y=other_edge(s)
    def strip(key,ds,z,c):
        band(r,m,key,s,ds,z,c,sign=-1.)
    strip('Soil',[-4.71,d0],[.092,.116],['a9a17b','9e9674'])
    strip('Cement',[d0+.185,d0-.04,d0-.05],[.165,.163,-.058],
          ['cdcdc2','c7c7bc','6e7069'])
    strip('Tar',[d0,(y+d0)*.5,y],[-.03]*3,['90918c','c0c1be','818381'])
    strip('Cement',[y+.027,y-.02,y-.25],[-.064,.11,.11],
          ['656862','d7d2c7','deddd5'])
    if mode=='brt':
        for delta in (-.085,.085):
            d=(d0+y)*.5+delta
            strip('Stripe',[d+.034,d-.034],[-.017,-.017],'e7e8db')
        for line in [d0-.26,y+.28]:
            strip('Stripe',[line+.049,line-.045],[-.017,-.017],'eabe50')
    walk(r,m,s,True,mode=='express')


def compact_road(r,name,a,b):
    m=Mesh(name)
    source=Levels.read(name)[0]
    key,verts,_,faces0=next(t for t in source if t[0]=='Road')
    assert len(verts)%21==0
    v=verts.reshape(21,-1)
    keep=sample_grid(v)
    station=np.linspace(a,b,v.shape[1])
    s=station[keep]
    # Keep more transverse rows on the first and last tiles to preserve the
    # two pre-existing seams. Quantize each tile in its own local AABB.
    rows=[0,1,3,4,5,7,9,10,12,14,16,18,19,20]
    if np.isclose(a,START) or np.isclose(b,INTERVALS[24]+r.delta):
        rows=np.arange(21)
    q=v[rows][:,keep].copy()
    # The browser codec quantizes each AABB separately. Extend only the
    # render strip 7 mm in the tangent direction at each seam, following
    # the existing grade. This closes sub-pixel cracks at independently
    # rounded ends without changing curb boundaries or the driving path.
    for i,j in [(0,1),(-1,-2)]:
        end=q['p'][:,i].astype(float)
        tangent=unit(end-q['p'][:,j])
        q['p'][:,i]=end+.007*tangent
    m.grid('Road',q['p'],q['c'],q['uv'],q['n'])
    assert dist(r.center(s)-v['p'][10,keep,:2]).max()<.59,name
    for side in [-1.,1.]:
        curb(r,m,s,side)
    for start,end in bands(a,b,[r.east-17.,r.east+17.,r.north-17.,r.north+17.]):
        center=(start+end)*.5
        if near_signal(r,center)<17.:
            continue
        u=np.unique(np.r_[start,s[(s>start+.01)&(s<end-.01)],end])
        walk(r,m,u,False,highway(center))
        mode=separated(center)
        if mode:
            parallel(r,m,u,mode)
    # The source markings include exact traffic arrows, stop lines and
    # crossing locations. Only remove intermediate collinear points later.
    for key,v,_,f in source:
        if key=='Stripe':
            m.raw('Stripe',v['p'],f,v['c'],v['n'],v['uv'])
    return list(m.flat())


def valley(r):
    """A sparse continuous terrain apron below the exact street surfaces."""
    s=stations(START,INTERVALS[24]+r.delta,3.)
    p=r.center(s)
    from scipy.spatial import cKDTree
    tree=cKDTree(p)
    lo=p.min(0)-276.;hi=p.max(0)+276.
    north=stations(lo[0],hi[0],18.32)
    east=stations(lo[1],hi[1],18.32)
    pts=np.stack(np.meshgrid(north,east),axis=-1)
    d,i=tree.query(pts)
    seam=r.grade(p)
    grade=r.grade(pts)
    z=np.minimum(grade,seam[i]+.057*d)-1.153-.016*np.maximum(d-14.,0.)-28.*np.clip((d-122.)/115.,0.,1.)**2
    q=np.concatenate([pts,z[...,None]],axis=-1)
    for i in range(0,len(north)-1,31):
        for j in range(0,len(east)-1,31):
            mask=np.s_[j:j+32,i:i+32]
            p0=q[mask]
            f=faces(*p0.shape[:2])
            f=f[d[mask].ravel()[f].min(1)<238.]
            if not len(f):
                continue
            ids,ff=np.unique(f.ravel(),return_inverse=True)
            m=Mesh('BacklotGround%02d%02d'%(i//31,j//31))
            m.raw('Stone',p0.reshape(-1,3)[ids],ff,'89826c')
            yield m.name,list(m.flat())
