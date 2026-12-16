"""Continuous grade-aware road surfaces, joub, medians and parallel bus lanes."""
from __future__ import annotations
import numpy as np
from scipy.spatial import Delaunay, cKDTree
from shapely.geometry import MultiPoint, Polygon, Point
from shapely import contains_xy
from world import *


def density(r,a,b):
    k=np.abs(r.kappa(stations(a,b,1.))).max()
    return .29 if k>.036 else .52 if k>.009 else .91


def pavement(w,m,a,b):
    r=w.r
    s=stations(a,b,density(r,a,b))
    inner=r.inside(s);outer=r.outside(s)
    # Keep the lane tracks tied to the vehicle path as the shoulder changes.
    parts=[-inner-.024,-inner+.15,-inner+.51,-3.55,-2.77,-2.16,
           -1.71,-1.24,-.805,-.32,0.,.38,.805,1.23]
    colors=['767975','ababaa','d2cfc8','c2c1bc','d0d0ce','b8baba',
            'd5d5d2','dad8d6','bcbebd','dadad8','dedddd','d5d5d3','bbbdbc','d4d4d1']
    t=smooth((outer-1.86)/2.96)
    span=outer-1.23
    for frac,tint2,tint3 in [(.18,'cdcdc8','d7d5d0'),(.31,'c8c7c4','babbb9'),
                              (.49,'bcbab5','d3d2d1'),(.66,'b9b7b1','c9c8c5'),
                              (.81,'a3a198','c6c7c3'),(.929,'9e9b95','a7a39e')]:
        parts.append(1.23+frac*span)
        colors.append((tint2,tint3))
    parts.append(outer+.03);colors.append('62635f')
    st,d,_=grid_args(s,parts,[0.])
    # Match every vertex of the adjacent legacy strip, including floating point
    # quantization. Merely matching the centerline leaves hairline T-junctions.
    seams=[]
    for station,index,legacy in [(w.a,0,START),(w.b,-1,INTERVALS[24])]:
        if abs(s[index]-station)<.0001:
            old=base.inner(legacy)
            profile=np.array([-old-.024,-old+.15,-old+.48,-2.55,-2.15,-1.75,-1.2,-.8,-.34,0.,
                              .34,.8,1.25,1.95,2.32,2.7,3.25,3.77,4.18,4.62,4.85])
            d+=(profile[:,None]-d)*smooth(1.-abs(s-station)/7.)
            seams.append((index,legacy))
    q=r.pos(st,d)
    for i,legacy in seams:
        q[:,i]=base.pos(np.full(len(d),legacy),d[:,i])
    n=unit(np.cross(np.gradient(q,axis=1),np.gradient(q,axis=0)))
    chart=s*round(base.L/4.75)/base.L
    # The original road crosses this chart twice. Ease the 0.43 UV phase
    # discrepancy over the extension so both end seams match exactly.
    jump=r.delta*round(base.L/4.75)/base.L
    chart-=((s-w.a)/(w.b-w.a))*(jump-round(jump))
    uv=np.stack([np.broadcast_to(chart,d.shape),-d/4.48],axis=-1)
    c=np.stack([mix(*v,t) if isinstance(v,tuple) else np.tile(tint(v),(len(s),1)) for v in colors])
    c[:,:,:3]*=(.981+.012*np.cos(s*.094)+.007*np.sin(s*.551))[None,:,None]
    m.grid('Road',q,c,uv,n)
    assert n[...,2].min()>.8,(a,b,n[...,2].min())


def kerb(w,m,a,b,side):
    r=w.r
    n=max(1,round((b-a)/1.24))
    starts=np.linspace(a,b,n+1)
    eps=min(.012,(b-a)*.22)
    t=np.stack([starts[:-1],starts[:-1]+eps,starts[1:]-eps,starts[1:]],axis=1)
    rim=edge(r,t,side)
    foot=r.flatness(t)*base.camber(rim)
    # Always tie the back of the kerb to the adjacent pedestrian platform.
    crown=.158 if side<0 else .11
    profile=arr([(0.,-.027),(.002,0.),(.018,.026),(.041,.035),
                 (.212,.035),(.246,.013),(.247,-.041)])
    shape=(*t.shape,len(profile))
    d=rim[...,None]+side*profile[:,0]
    z=np.empty(shape);z[...,0]=foot-.064
    z[...,1:]=crown+profile[1:,1]-.035
    z+=np.array([-.011,0.,0.,-.011])[None,:,None]
    st=np.broadcast_to(t[...,None],shape)
    p=r.pos(st,d,z,True)
    normal=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=2)))*side
    uv=np.stack([st*.62,(d-z)*.94],axis=-1)
    grey=np.floor(starts[:-1]/2.48).astype(int)%2
    if side<0:
        pair=('e8efdf','278e8b') if not highway(a) else ('e6d39a','696b66')
    else:
        pair=('e0ddd2','a3aba8')
    rgb=np.stack([tint(pair[i]) for i in grey])[:,None,None,:]
    ring=np.array([.47,.88,.97,1.,.98,.85,.47])[None,None,:]
    joints=np.array([.68,1.,1.,.68])[None,:,None]
    c=tone(rgb,ring*joints*(.95+.05*np.cos(starts[:-1]*3.94))[:,None,None])
    idx=faces(4,len(profile))[None]+np.arange(n)[:,None,None]*(4*len(profile))
    m.raw('Cement',p,idx,c,normal,uv,flip=side>0)


def curbline(w,m,a,b,side):
    r=w.r
    s=stations(a,b,1.11)
    d=edge(r,s,side)
    curb=base.camber(d)
    if side>0:
        band(r,m,'Dust',s,[d-.21,d-.15,d+.015],
             [curb+.006,curb+.005,curb+.003],['c0bcb4','8a8580','565957'],tex=.8)
    if near_signal(r,(a+b)/2)>13.8:
        if side<0:
            band(r,m,'Stripe',s,[d+.232,d+.323],[.008,.008],'efbf55',flat=False)
        else:
            band(r,m,'Stripe',s,[d-.382,d-.292],[.008,.008],'ebe9e1',flat=False)


def sidewalk(w,m,s,side,rim,street=True):
    """Continuous stone coping with recessed running water and tactile strip."""
    r=w.r
    def piece(key,ds,z,c,**kw):
        band(r,m,key,s,[rim+side*d for d in ds],z,c,flip=side<0,**kw)
    if not street:
        piece('Cement',[.19,.57,.83,1.09],[.091,.098,.065,.040],
              ['a7a9a5','cdcac4','b9b5ac','968b7e'])
        piece('Soil',[1.08,2.5,4.,6.9],[.026,.004,-.1,-.64],
              ['aaaa83','b4aa7e','9c986f','837a68'])
        return
    piece('Pavers',[.21,.63,.93,1.11],[.101,.109,.106,.094],
          ['a69a88','e2dbcc','d9d0c3','84796b'])
    piece('Cement',[1.03,1.14,1.18,1.184,1.805,1.812,1.844,2.03],
          [.094,.102,.071,-.41,-.41,.069,.103,.101],
          ['a29c8d','dad8cb','998f7f','383d37','394135','978c79','d9d7c6','a6a79f'])
    piece('Water',[1.17,1.25,1.7,1.82],[-.116,-.12,-.12,-.116],
          ['0d1b1b','1b3335','182e30','0d1617'],tex=1.17)
    piece('Walk',[1.98,2.32,3.16,4.43,5.54,6.94,8.,9.25],
          [.101,.112,.111,.105,.105,.099,.096,.078],
          ['a69c92','d7c1aa','ece1d2','efe6cd','dfd5c7','aba296','8f8578','78705f'],tex=.88)
    piece('Pavers',[2.27,2.51],[.119,.119],'b88770')
    piece('Pavers',[3.,3.39],[.123,.123],'e6b34a')
    for center in [3.072,3.194,3.316]:
        piece('Cement',[center-.017,center,center+.017],[.121,.139,.121],
              ['a88449','ffdb84','b48c42'])
    piece('Dust',[9.,11.5,15.],[.058,-.012,-.39],['90816d','998b74','9a8c72'])


def median(w,m,s,d,rim):
    r=w.r
    band(r,m,'Soil',s,[rim-.22,.5*(rim+d),d+.04],[.085,.122,.087],
         ['928462','b9b395','888067'],flip=True)
    band(r,m,'Cement',s,[d+.143,d+.123,d-.06,d-.07],
         [.062,.161,.161,-.03],['87847d','ddd9ca','b6b7ac','54534c'],flip=True)


def parallel(w,m,a,b,mode):
    r=w.r
    s=stations(a,b,1.41)
    outer=other_edge(s)
    outer=np.where(abs(outer+4.497)<.001,other_edge(np.clip(s,a+.001,b-.001)),outer)
    d0=-(10.25 if mode=='express' else 5.72)
    top=np.full_like(s,d0)
    median(w,m,s,top,np.full_like(s,-4.497))
    count=3 if mode=='express' else 2
    # Context only. No parallel carriageway contributes to Survey.road.
    rows=[top+(outer-top)*f for f in np.linspace(0.,1.,count*3+1)]
    colors=['696b68']+['c7c6c3' if j%3 else 'bab9b6' for j in range(1,count*3)]+['7a7977']
    band(r,m,'Tar',s,rows,[-.03]*len(rows),colors,flip=True)
    band(r,m,'Cement',s,[outer+.04,outer+.029,outer-.16,outer-.26],
         [-.059,.105,.116,.097],['62605c','d8d7cc','ebe9df','8e8a81'],flip=True)
    for d in [top-.24,outer+.29]:
        band(r,m,'Stripe',s,[d,d-.085],[-.022,-.022],
             'ecbe52' if mode=='brt' else 'e6e4d9',flip=True)
    if mode=='brt':
        for x in (-.087,.087):
            d=(top+outer)*.5+x
            band(r,m,'Stripe',s,[d,d-.074],[-.021,-.021],'e9e8dd',flip=True)
    else:
        for j in range(1,count):
            marks(w,m,a,b,lambda t:d0+(other_edge(t)-d0)*j/count,
                  interval=7.,run=3.,width=.093,z=-.021,flat=True)
    sidewalk(w,m,s,-1,outer,street=(mode!='express'))


def marks(w,m,a,b,num,interval=6.4,run=2.52,width=.112,z=.008,
          flat=False,spancheck=None,offset=0.,color='ebeade'):
    x=np.arange(np.floor((a-offset)/interval),np.ceil((b-offset)/interval))*interval+offset
    x=x[(x<b)&(x+run>a)]
    if spancheck:
        x=x[spancheck(x)]
    if not len(x):
        return
    st=np.maximum(a,np.minimum(b,x[:,None]+np.linspace(0.,run,5)[None]))
    d=num(st)
    ss=np.broadcast_to(st[:,None,:],(len(st),2,5))
    dd=d[:,None,:]+np.array([-.5,.5])[None,:,None]*width
    p=w.r.pos(ss,dd,z,flat=flat)
    n=unit(np.cross(np.gradient(p,axis=2),np.gradient(p,axis=1)))
    uv=np.stack([ss,-dd],axis=-1)
    f=faces(2,5)[None]+np.arange(len(st))[:,None,None]*10
    m.raw('Stripe',p,f,color,n,uv)


def symbols(w,m,a,b):
    r=w.r
    def allowed(t):
        mask=near_signal(r,t+1.26)>14.
        for s,_ in w.crossings:
            if a-9.<s<b+9.:
                mask&=abs(t+1.26-s)>5.
        return mask
    marks(w,m,a,b,lambda t:np.full_like(t,-1.52),spancheck=allowed)
    marks(w,m,a,b,lambda t:np.full_like(t,1.52),width=.099,
          spancheck=lambda t:allowed(t)&(r.outside(t)>3.89))
    for s,signal in w.crossings:
        if not a<=s<b:
            continue
        outer=r.outside(s);inner=-r.inside(s)
        for d in np.arange(inner+.47,outer-.17,.785):
            band(r,m,'Stripe',stations(s-1.4,s+1.4,.46),[d-.187,d+.187],
                 [.011,.011],'f4efe4',flat=False)
        if signal:
            off=np.linspace(inner+.12,outer-.13,19)
            band(r,m,'Stripe',np.array([s-3.72,s-3.32]),off,[.012]*len(off),
                 'ebe9de',flat=False)
    for k in range(math.ceil((a-9.)/44),math.ceil((b-9.)/44)):
        s=k*44.+9.
        if near_signal(r,s)<17. or min(abs(s-q) for q,_ in w.crossings)<5. or abs(r.kappa(s))>.027:
            continue
        for d in ([.01,-2.95] if k%3==0 else ([.01] if k%2==0 else [-2.95])):
            band(r,m,'Stripe',stations(s-1.69,s+.36,.5),[d-.073,d+.073],
                 [.009,.009],'e9e9df',flat=False)
            for sign in [-1.,1.]:
                p=[(-.31,d+.48*sign),(-.49,d+.351*sign),(.32,d),(.83,d)]
                m.quad('Stripe',[r.pos(s+u,v,.0095) for u,v in p],'edece6',n=Z,flip=sign<0)
    for k in range(math.ceil(a/34.5),math.ceil(b/34.5)):
        s=k*34.5
        if near_signal(r,s)<19. or abs(r.kappa(s))>.022:
            continue
        d=r.outside(s)-.175
        p=r.pos(s,d,.009)
        if not highway(s):
            w.scene.place('Drain',p,(r.az(s),r.pitch(s,d),0.),maxD=59.,flags=1)
        if k%2:
            w.scene.place('Cover',r.pos(s,-1.236,.008),
                          (r.az(s),r.pitch(s,-1.236),0.),maxD=48.,flags=1)


def paired_median(w):
    r=w.r;m=Mesh('AtlasIsland')
    a=START
    s=stations(a,2329.,.95)
    # Anchor the first sample to the oblique clip plane used on AtlasDivider.
    targets=r.xy(s,-4.71)
    p=stations(r.north+8.,r.resume+38.,.37)
    near=cKDTree(r.xy(p,-4.72))
    sn=p[near.query(targets)[1]]
    for _ in range(5):
        sn-=np.sum((r.xy(sn,-4.72)-targets)*r.tangent(sn),axis=-1)
    for _ in range(3):
        sn[0]+=np.dot(r.xy(sn[0],-4.72)-base.center(START),base.tangent(START))
    q=r.xy(sn,-4.72)
    ns=np.linspace(0.,1.,6)
    g=targets[None,:,:]+(q-targets)[None,:,:]*ns[:,None,None]
    z=r.grade(g)+.091+np.sin(ns[:,None]*np.pi)*.023
    p=np.concatenate([g,z[...,None]],axis=-1)
    colors=['9d9375','b3b394','b5b692','b5b391','b3b291','989078']
    m.grid('Soil',p,color_field(colors,z.shape),g/2.4,Z,flip=True)
    # Continue right up to the eastbound crossing with a tessellated island.
    u=stations(s[-1],r.east-CROSS,.69)
    v=stations(r.north+CROSS,sn[-1],.69)
    rim=np.vstack([r.xy(u,-4.72),r.xy(v,-4.72)])
    fill(w,m,'Soil',Polygon(rim),.85,.081,'b2b38b',2.4)
    w.bake(m,w.scene,flags=3,maxD=638.)


def fill(w,m,key,polygon,step,z,c,tex):
    """Retain the outline vertices at each adjoining strip and sample the interior."""
    p=np.asarray(polygon.exterior.coords)[:-1]
    lo,hi=p.min(0),p.max(0)
    points=np.stack(np.meshgrid(*[np.arange(i+step,j-.01,step)
                      for i,j in zip(lo,hi)]),axis=-1).reshape(-1,2)
    mask=contains_xy(polygon.buffer(-.09),*points.T)
    pts=np.unique(np.round(np.vstack([p,points[mask]]),7),axis=0)
    triangles=Delaunay(pts).simplices
    middle=pts[triangles].mean(1)
    triangles=triangles[contains_xy(polygon.buffer(.0001),*middle.T)]
    zz=w.r.grade(pts)+z
    m.raw(key,np.c_[pts,zz],triangles,c,uv=pts/tex)


def signal(w):
    r=w.r;m=Mesh('AtlasSignal')
    # A single triangulated surface at the eastbound and northbound signal.
    # There is no duplicate coplanar layer, and all four approaches meet the
    # exact same elevation function at CROSS where camber is zero.
    rim=[]
    for s in w.cuts:
        node=r.xy(s,np.array([-r.inside(s)-.024,r.outside(s)+.03]))
        rim.extend(node)
    outline=MultiPoint(rim).convex_hull
    fill(w,m,'Road',outline,.41,0.,'d0cfca',4.74)
    for s in [r.east,r.north]:
        for sign in [-1.,1.]:
            u=s+sign*(CROSS+2.66)
            for side in [-1.,1.]:
                d=edge(r,u,side)
                band(r,m,'Pavers',stations(min(u,u-sign*2.66),max(u,u-sign*2.66),.63),
                     [d+side*.224,d+side*1.18,d+side*1.9],
                     [.094,.065,-.089],['d7caba','bcb4a1','867965'],flip=side<0)
    w.report['signal']={'location':r.pos(r.east).tolist(),
                        'surfaceAreaM2':outline.area,'ports':w.cuts}
    w.bake(m,w.scene,flags=2,maxD=325.)


def base_ground(w):
    """A continuous matte underlay extends through all portions of the valley."""
    r=w.r
    lo=r.center(w.clip_s).min(0)-285.
    hi=r.center(w.clip_s).max(0)+285.
    north=stations(lo[0],hi[0],6.2)
    east=stations(lo[1],hi[1],6.2)
    # Use an unbroken grid across section boundaries. The transport surfaces
    # are always above the ground, even on the sharp bend below Parkway.
    for i,(a,b) in enumerate(bands(0.,len(north)-1,np.arange(135,len(north)-1,135))):
        pts=np.stack(np.meshgrid(north[int(a):int(b)+1],east),axis=-1)
        d,j=w.clip.query(pts)
        n,e=pts[...,0],pts[...,1]
        color=tone('a9a385',.82+.12*np.sin(n*.023)*np.sin(e*.031)+.034*np.cos(e*.118))
        roadheight=r.grade(pts)
        neighbor=r.grade(r.center(w.clip_s[j]))
        zcap=np.minimum(roadheight,neighbor+np.clip(.055*d,1.8,5.))
        z=zcap-.58-.016*np.maximum(d-18.,0.)-31.*smooth((d-160.)/113.)
        p=np.concatenate([pts,z[...,None]],axis=-1)
        f=faces(*d.shape)
        f=f[(d.ravel()[f].min(1)<278.)]
        if not len(f):
            continue
        m=Mesh('AtlasValley%02d'%i)
        ids,idx=np.unique(f.ravel(),return_inverse=True)
        uv=np.stack([n,e],axis=-1)/4.31
        m.raw('Dust',p.reshape(-1,3)[ids],idx,color.reshape(-1,4)[ids],
              uv=uv.reshape(-1,2)[ids])
        w.bake(m,w.scene,flags=3,maxD=1290.)


def bridges_over_joub(w,m,a,b,side):
    r=w.r
    spans=[]
    for x,_ in w.crossings:
        if a<=x<b:
            spans.append((x,3.2))
    for x,q,width,*_ in w.openings:
        if q==side and a<=x<b:
            spans.append((x,width+.82))
    for x,q,size in w.shelters:
        if q==side and a<=x<b:
            spans.append((x,size))
    for k in range(math.ceil(a/25.45),math.ceil(b/25.45)):
        s=k*25.45
        if all(abs(s-x)>width*.5+3.3 for x,width in spans):
            spans.append((s,2.01))
    for x,width in spans:
        if near_signal(r,x)<18. or highway(x):
            continue
        side_mode=separated(x)
        if side<0 and not side_mode:
            continue
        y=other_edge(x) if side<0 else r.outside(x)
        p=walk(r,x,y+side*1.5)
        angle=(r.az(x),r.pitch(x,y+side*1.5),0.)
        with m.at(p,angle):
            if width>2.2:
                m.box('Pavers',(0,0,-.047),(width,.94,.112),'d3cbbf')
                for k in [-1.,1.]:
                    m.box('Metal',(0,k*.418,.011),(width,.032,.018),'838989')
            else:
                m.box('Metal',(0,0,-.047),(width,.94,.064),'394140')
                for k in [-1.,1.]:
                    m.box('Metal',(0,k*.408,-.014),(width,.084,.032),'595f61')
                for j in range(16):
                    m.box('Metal',((j-7.5)*width/16.,0,0),(.069,.862,.018),'70777a',
                          omit=(5,))


def tile(w,m,a,b):
    r=w.r
    mid=(a+b)*.5
    if near_signal(r,mid)<CROSS-.001:
        return False
    pavement(w,m,a,b)
    for side in (-1.,1.):
        kerb(w,m,a,b,side)
        curbline(w,m,a,b,side)
    symbols(w,m,a,b)
    for u,v in bands(a,b,[r.east-17.,r.east+17.,r.north-17.,r.north+17.,
                          2332.,2442.,3432.,3452.]):
        h=(u+v)*.5
        s=stations(u,v,1.18 if abs(r.kappa(h))>.008 else 1.98)
        if near_signal(r,h)<17.:
            continue
        sidewalk(w,m,s,1,r.outside(s),street=not highway(h))
        mode=separated(h)
        if mode:
            parallel(w,m,u,v,mode)
        elif 2400.<h<10636. and not 6876.<h<7026.:
            sidewalk(w,m,s,-1,-r.inside(s),street=False)
    for side in [-1.,1.]:
        bridges_over_joub(w,m,a,b,side)
    return True


def construct(w):
    base_ground(w)
    signal(w)
    paired_median(w)
    index=0
    for a,b in w.sections:
        m=Mesh('AtlasRoad%02d'%index)
        if tile(w,m,a,b):
            w.bake(m,w.scene,flags=2,maxD=349.)
            index+=1
    print('Road built',index,'tiles,',sum(w.prepared_meshes.values()),'triangles',flush=True)
