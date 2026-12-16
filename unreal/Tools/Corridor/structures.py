"""Mapped Parkway, Mirdamad and pedestrian decks, plus the Vanak garden."""
from __future__ import annotations
import math
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import LineString, Point
from common import RING
from world import *
from Signsmith import script

SPANS=[
    ('ParkwayEast',(153259299,499592133),5.43,'پل پارک‌وی','PARKWAY'),
    ('ParkwayWest',(153259300,816546285),5.43,'پل پارک‌وی','PARKWAY'),
    ('MirdamadEast',(57832176,),3.83,'بلوار میرداماد','MIRDAMAD'),
    ('MirdamadWest',(57832187,),3.83,'بلوار میرداماد','MIRDAMAD'),
]
WALKS=[153259442,58765442,379524709]


def join_origins(w,ids):
    points=[]
    for key in ids:
        chain=xy(w.ways[key]['ll'])
        if points:
            assert dist(chain[0]-points[-1][-1])<.04,key
            chain=chain[1:]
        points.append(chain)
    return np.vstack(points)


def plan(w):
    r=w.r
    for name,ids,half,fa,en in SPANS:
        path=join_origins(w,ids)
        w.buffers.append((LineString(path),half+1.98))
        w.decks.append((name,path,half,fa,en,ids))
    for i,key in enumerate(WALKS):
        item=next(q for q in w.meta['gradeSeparation'] if q['way']==key)
        s=w.offsets[item['key']]+item['edgeStationM']
        q=xy(w.ways[key]['ll'])
        T=unit(q[-1]-q[0])
        S=r.tangent(s)
        if T@r.right(s)<0.:
            T=-T
        d=float(T@r.right(s))
        assert d>.76
        width=(r.outside(s)+3.12-other_edge(s)+3.11)/d
        base=r.center(s)+T*(other_edge(s)-3.11)/d
        tip=base+T*width
        line=LineString([base,tip])
        w.buffers.append((line,1.7))
        w.interchanges.append((s,base,tip,key))
        for sign,p in [(-1.,base),(1.,tip)]:
            u,_=w.project(p)
            w.reserved.append((float(u),sign,9.87))
    ring=join_origins(w,RING)
    center=np.mean(ring[:-1],axis=0)
    # Robustly register the roundabout to all observed outline points.
    coeff=ring-center
    aa=np.c_[2.*coeff,np.ones(len(coeff))]
    b=np.sum(coeff*coeff,axis=1)
    sol=np.linalg.lstsq(aa,b,rcond=None)[0]
    center+=sol[:2]
    radius=float(np.mean(dist(ring-center)))
    w.ring=(center,radius,ring)
    w.report['vanak']={'center':center.tolist(),'radiusM':radius,'sourceWays':list(RING)}
    w.report['structures']=[]


def letters(m,words,p,w,h,right,material='White',color='fffae4',weight=747):
    script(m,words,p,w,h,color,right,Z,material,.0,style='Vazirmatn',
           weight=weight,detail=4)


def deck(w,name,path,half,fa,en,ids):
    r=w.r
    m=Mesh('Atlas'+name)
    q=cumulative(path);length=q[-1]
    k=CubicSpline(q,path,bc_type='natural')
    # Continue the longitudinal deck to the embankment beyond each mapped
    # bridge end. At the road intersection the full study clearance applies.
    u=stations(-116.,length+116.,1.92)
    t=np.clip(u,0.,length)
    norm=unit(k(t,1))
    p=k(t)+(u-t)[:,None]*norm
    right=rotate(norm)
    amount=smooth(np.minimum(u+116.,length+116.-u)/127.)
    z=gaussian_filter1d(r.grade(p),7.1,mode='nearest')+7.2*amount+.041
    def section(key,ds,zs,colors):
        points=p[None]+np.asarray(ds)[:,None,None]*right[None]
        points=np.concatenate([points,(z[None]+np.asarray(zs)[:,None])[...,None]],axis=-1)
        uv=np.stack([np.broadcast_to(u,points.shape[:2]),-(points[...,2]-z+
                    .67*np.asarray(ds)[:,None])],axis=-1)/tiles.get(key,1.)
        m.grid(key,points,color_field(colors,points.shape[:2]),uv)
    section('Tar',[-half,-half+.3,0.,half-.3,half],[0.,0.,.041,0.,0.],
            ['858681','bcc0b9','dad9d3','c3c1b7','8f8d81'])
    # Cast bridge fascia and clean continuous underside visible from the car.
    section('Cement',[half,half,half-.21,half-.33,-half+.33,-half+.21,-half,-half],
            [.02,-.58,-.72,-.79,-.79,-.72,-.58,.02],
            ['ded5bf','b6b0a6','9d968e','686e69','6d746f','9fa19b','c2bbae','e4dcd0'])
    for sign in [-1.,1.]:
        ds=[half-.38,half-.31,half-.253,half-.118,half-.06,half]
        zs=[-.03,.143,.583,.615,.584,-.03]
        if sign<0:
            ds=-np.asarray(ds[::-1]);zs=zs[::-1]
        section('Cement',ds,zs,['b2aa9a','e0dad1','e4dfd4','cdc9c0','c5bdaf','a5a39c'])
        # Slender rail above a recessed blue-green tile band.
        ys=np.array([half+.007,half+.007])
        section('Solid',sign*ys,[.008,-.204][::int(sign)],'236364')
        section('Metal',sign*np.array([half-.115,half-.115]),[1.073,.989][::int(sign)],'838b88')
        section('Metal',sign*np.array([half-.11,half-.11]),[.854,.806][::int(sign)],'aab2ac')
        section('Metal',sign*np.array([half-.37,half-.37]),[-.791,-.963][::int(sign)],'73796d')
    girder_count=4 if half>4 else 3
    for d in np.linspace(-half+1.17,half-1.17,girder_count):
        x=d+np.array([.337,.26,.148,.148,.272,.29,-.29,-.272,-.148,-.148,-.26,-.337])
        section('Cement',x,[-.73,-.88,-.937,-1.28,-1.34,-1.44,-1.44,-1.34,-1.28,-.94,-.88,-.73],
                ['737870','a3aca5','999d95','908675','a7a28f','adab9e',
                 'a6a89e','a5a297','878884','919189','a1a29c','73776e'])
    def locate(s):
        ds=np.clip(s,0.,length)
        tangent=unit(k(ds,1))
        p0=k(ds)+(s-ds)*tangent
        return np.r_[p0,np.interp(s,u,z)],average_tangent((0,0),tangent)
    # Map the real bridge axes. Heights and structural module sizes are
    # gameplay design values derived from the common smoothed grade model.
    crossing=[]
    for obj in w.meta['gradeSeparation']:
        if obj['way'] in ids:
            original=LineString(path)
            s=original.project(Point(obj['atXY']))
            ground=r.grade(np.array(obj['atXY']))
            if not crossing or min(abs(s-j) for j in crossing)>10.:
                crossing.append(s)
            w.report['structures'].append({'way':obj['way'],'kind':'bridge',
                'station':w.offsets[obj['key']]+obj['edgeStationM'],
                'headroomM':float(np.interp(s,u,z)-ground-1.44)})
    for i,s in enumerate(np.arange(-91.,length+97.,3.25)):
        pos,yaw=locate(s)
        with m.at(pos,yaw):
            for sign in [-1.,1.]:
                m.box('Metal',(0,sign*(half-.102),.823),(.072,.072,.47),'9a9f99')
            if i%5==0:
                m.box('Metal',(0,0,-.946),(.058,half*1.77,.28),'6f7771')
                for f in [-1.,1.]:
                    m.box('Light',(0,f*half*.57,-1.195),(.58,.134,.038),'fae7bf')
            if i%8==2 and 0.<s<length:
                with m.at((0,half-.31,.59)):
                    m.tube('Metal',O,7.8*Z,.083,'9da499',n=8,r2=.052)
                    m.pipe('Metal',[(0,0,7.57),(0,-.53,8.14),(0,-1.46,8.31),(0,-2.42,8.33)],.041,'a7b0a7',n=7)
                    m.box('Metal',(0,-2.49,8.3),(.281,.88,.118),'79807b')
                    m.box('Light',(0,-2.48,8.234),(.228,.79,.041),'ffedc9')
    ncolumns=0
    for s in np.arange(-48.,length+63.,26.):
        pos,yaw=locate(s)
        if w.active(pos,9.26):
            continue
        t,d=w.project(pos)
        if separated(t) and other_edge(t)-2.1<d<-2.76:
            continue
        high=pos[2]-r.grade(pos[:2])-1.45
        if high<1.54:
            continue
        with m.at(pos,yaw):
            m.box('Cement',(0,0,-high-.97),(2.51,2.54,1.35),'918c81')
            m.tube('Cement',(0,0,-high-1.54),(0,0,-1.87),.846,'b9b5a9',n=14,r2=.96)
            m.tube('Cement',(0,0,-2.25),(0,0,-1.72),.89,'ccc5b4',n=14,r2=1.49)
            m.box('Cement',(0,0,-1.656),(1.72,half*1.69,.693),'c7c3b9')
            for sign in [-1.,1.]:
                m.box('Cement',(0,sign*half*.44,-2.13),(1.43,half*.69,.49),
                      'aead9f',(0.,0.,sign*18.))
            for zz,c in [(.11,'32746f'),(.284,'d7cbb4'),(.425,'266660')]:
                m.tube('Solid',(0,0,-high-.72+zz),(0,0,-high-.59+zz),.935,c,n=14,caps=False)
        ncolumns+=1
    # Bilingual enamel fascia faces approaching traffic below the bridge.
    if crossing:
        u0=max(crossing) if name.endswith('East') else min(crossing)
        center,yaw=locate(u0)
        with m.at(center,yaw):
            for sign in [1.]:
                a=vec(0.,half+.17,-.129)
                m.bevel('Metal',a,(6.19,.142,1.138),.059,'909b9c')
                m.box('White',a+Y*.081,(6.09,.046,1.073),'efe9dc')
                m.box('Solid',a+Y*.109,(5.98,.021,.97),'174967')
                letters(m,fa,a+vec(0,.128,.178),5.26,.384,X)
                letters(m,en,a+vec(0,.128,-.238),5.33,.247,X,color='a6e3d4',weight=715)
    for s in list(np.arange(18.,length-13.,87.3)):
        pos,yaw=locate(s)
        d=-1.82 if int(s)%2 else 1.59
        grade=math.degrees(math.atan((np.interp(s+1.,u,z)-np.interp(s-1.,u,z))*.5))
        p0=pos+rot(yaw)@vec(0.,d,.041)
        w.scene.place(['Pearl','Citrus','Aftab','Zard'][int(s)%4],p0,
                      (yaw,grade,0.),maxD=214.)
    w.bake(m,w.scene,flags=2,maxD=693.)


def footbridge(w,index,s,p0,p1,way):
    r=w.r
    depth=dist(p1-p0)
    f=unit(p1-p0);yaw=average_tangent(p0,p1)
    point=(p0+p1)*.5
    z=max(r.grade((p0[None]+np.arange(21)[:,None]*(p1-p0)/20.)))+6.54
    m=Mesh('AtlasFoot%02d'%index)
    h=depth*.5
    # An open lattice and translucent roof cast patterned shadows across
    # the road. Entry cores lie outside both physical carriageways.
    with m.at(np.r_[point,z],yaw):
        m.box('Cement',(0,0,-.126),(depth+2.4,2.57,.266),'c2beae')
        for sign in [-1.,1.]:
            m.box('Metal',(0,sign*1.181,-.318),(depth+2.58,.17,.49),'366e70')
            m.box('Metal',(0,sign*1.181,-.563),(depth+2.58,.26,.082),'8eaaa9')
            m.box('Metal',(0,sign*1.185,1.145),(depth+1.14,.085,.102),'577d7b')
            m.box('Metal',(0,sign*1.19,2.44),(depth+2.44,.129,.124),'3d7071')
            m.box('Metal',(0,sign*1.183,.395),(depth+2.42,.059,.052),'759a9b')
        span=np.linspace(-h,h,round(depth/2.1)+1)
        for i,u in enumerate(span):
            for sign in (-1.,1.):
                m.box('Metal',(u,sign*1.185,1.193),(.112,.109,2.485),'427777')
                if i<len(span)-1:
                    m.tube('Metal',(u,sign*1.185,.14+2.24*(i%2)),
                           (span[i+1],sign*1.185,2.38-2.24*(i%2)),.048,'94b2a9',n=6)
                    for j in np.linspace(u,span[i+1],9)[1:-1]:
                        m.box('Metal',(j,sign*1.181,.628),(.032,.037,1.03),'759b98')
            m.box('Metal',(u,0,-.287),(.125,2.34,.13),'5b7c78')
            m.box('Light',(u,0,2.676),(.184,.722,.068),'ffeed5')
        theta=np.linspace(-1.1,1.1,10)
        roof=np.zeros((2,len(theta),3))
        roof[:,:,0]=np.array([[-h-1.28],[h+1.28]])
        roof[:,:,1]=np.sin(theta)*1.633
        roof[:,:,2]=2.37+.575*np.cos(theta)
        m.grid('Metal',roof,'317c78',flip=True)
        m.grid('Metal',roof-Z*.033,'a7ccc6')
        for sign,end in [(-1.,p0),(1.,p1)]:
            height=z-r.grade(end)
            x=sign*h
            m.box('Granite',(x,0,-height-.047),(2.81,2.82,.454),'a0988d')
            m.box('DarkGlass',(x,0,1.24-height*.5),(2.15,2.13,height+2.73),'41716e')
            for i in [-1.,1.]:
                for j in [-1.,1.]:
                    m.box('Metal',(x+i*1.11,j*1.11,1.21-height*.5),
                          (.18,.18,height+2.81),'51827f')
            for yy in [-1.,1.]:
                for i in np.arange(-height,2.81,1.37):
                    m.box('Metal',(x,yy*1.134,i),(2.24,.069,.092),'9fb4af')
            m.box('Metal',(x,0,2.691),(2.58,2.65,.23),'438282')
            # Stair flights follow the pavement direction instead of the deck
            # normal, avoiding diagonal encroachment into a traffic lane.
            t,d=w.project(end)
            side=1. if d>0. else -1.
            with m.at((x,0,0),r.az(t)-yaw+(180. if side<0 else 0.)):
                last=2.08
                for step in range(32):
                    u=1.37+step*.266
                    v=-height*(step+.55)/32.
                    m.box('Cement',(u,0,v),(.286,1.62,.212),'d8cebe')
                    for q in [-1.,1.]:
                        m.box('Metal',(u,q*.783,v+.563),(.044,.047,1.02),'6b9891')
                for q in [-1.,1.]:
                    m.tube('Metal',(1.34,q*.786,1.05),(9.71,q*.786,1.05-height),.045,'57978e',n=6)
                    m.tube('Metal',(1.34,q*.777,-.22),(9.68,q*.777,-.22-height),.121,'507272',n=8)
            w.scene.block(end,(1.234,1.234),yaw)
        # The vertical signs can be read from the roadway by day and at dusk.
        with m.at((0.,-1.353,.52),-90.):
            m.box('Solid',O,(.12,4.24,.824),'245c64')
            letters(m,'پل عابر پیاده',-X*.072,3.82,.49,Y)
    w.report['structures'].append({'way':way,'kind':'footbridge',
        'station':s,'headroomM':float(z-r.grade(r.center(s))-.604)})
    w.bake(m,w.scene,flags=2,maxD=326.)


def vanak(w):
    r=w.r;scene=w.scene
    center,radius,source=w.ring
    m=Mesh('AtlasVanak')
    angles=np.linspace(0.,math.tau,228)
    unitcircle=np.stack([np.cos(angles),np.sin(angles)],axis=1)
    inner=radius-6.24
    # The modeled through road takes the first exit. The rest of the ring
    # establishes the roundabout spatially and stays outside Survey.road.
    def ring(material,radial,elevations,c,valid=None):
        pts=center+np.array(radial)[:,None,None]*unitcircle[None]
        z=r.grade(pts)+np.asarray(elevations)[:,None]
        q=np.concatenate([pts,z[...,None]],axis=-1)
        f=faces(len(radial),len(angles))
        if valid is not None:
            keep=valid(pts)
            f=f[keep.ravel()[f].all(1)]
        m.raw(material,q,f,color_field(c,z.shape),flip=True)
    def outside(pts):
        return ~w.active(pts,4.72)
    ring('Tar',[inner+.13,radius-2.,radius+1.9,radius+6.2],
         [-.142,-.103,-.124,-.217],['858782','babbb6','bdb8b5','74756c'])
    ring('Stripe',[radius-1.28,radius-1.17],[-.098,-.098],'eaebe3',outside)
    ring('Stripe',[radius+2.04,radius+2.14],[-.113,-.113],'e4dfcd',outside)
    ring('Cement',[inner-1.5,inner-.67,inner+.07,inner+.301,inner+.305],
         [.197,.204,.198,.194,-.17],['8c988b','e4dccf','fff6e8','328c81','21645d'])
    ring('Soil',[.03,8.,14.,20.,23.,29.,33.,inner-.84],
         [.47,.49,.42,.36,.31,.29,.23,.185],
         ['a79772','9a9c6a','788960','97a65e','83955a','73855b','8a9965','899863'])
    ring('Pavers',[19.14,19.35,22.12,22.35],[.413,.407,.389,.383],
         ['e4ca9e','d8c3a6','dbcdaf','9a9f8a'])
    ring('Walk',[32.77,34.28],[.31,.29],'cfb18e')
    rng=seed('Four windows in Vanak')
    for j,a in enumerate(np.linspace(0.,math.tau,67,endpoint=False)):
        d=np.array([math.cos(a),math.sin(a)])
        q=center+d*(inner-2.96)
        z=r.grade(q)
        if not w.active(q,6.2):
            scene.place('Shrub%d'%rng.randrange(3),np.r_[q,z+.22],rng.uniform(0.,360.),
                        rng.uniform(.84,1.65),maxD=143.)
        if j%4==0:
            q=center+28.6*d
            scene.place('Cypress%d'%rng.randrange(3),np.r_[q,r.grade(q)+.284],
                        rng.uniform(0.,360.),rng.uniform(.79,1.31),maxD=236.)
        if j%5==0:
            q=center+34.7*d
            if not w.active(q,6.72):
                scene.place('RingLamp',np.r_[q,r.grade(q)+.34],math.degrees(a)+90.,.86,maxD=213.)
        if j%6==0:
            q=center+(radius+3.89)*d
            if not w.active(q,8.41):
                a0=math.degrees(a)+90.
                pitch=math.degrees(math.atan((r.grade(q+rotate(d))-r.grade(q-rotate(d)))*.5))
                scene.place(rng.choice(['Aftab','Lime','Citrus','Pearl','Zard','Pearl']),
                            np.r_[q,r.grade(q)-.13],(a0,pitch,0.),maxD=183.)
    # Original game landmark, deliberately separate from the source map.
    z=r.grade(center)
    with m.at(np.r_[center,z+.45],-31.):
        m.tube('Granite',-Z*.68,Z*.48,11.36,'ac9e88',n=67)
        m.tube('Cement',Z*.44,Z*.64,10.71,'e1d7c4',n=67)
        m.tube('Water',Z*.649,Z*.719,10.33,'205452',n=67)
        m.tube('Granite',Z*.69,Z*1.53,4.33,'827466',n=52,r2=4.11)
        for i,a in enumerate(np.arange(0.,360.,90.)):
            with m.at((0,0,1.47),a):
                t=np.linspace(-math.pi*.14,math.pi*.84,31)
                p=np.c_[2.78*np.sin(t),3.79+2.54*np.cos(t),1.36+5.16*(1.-np.cos(t))]
                m.pipe('Metal',p,.49,'c49254',n=11,caps=True)
                m.pipe('Light',p+Y*.423,.072,'ffdf93',n=7)
                m.box('Granite',(0,3.69,.443),(2.89,2.15,1.18),'e4ceaa')
                m.tube('Rain',(0,7.2,-.68),(0,7.2,1.75),.058,'92cbc4',n=6,r2=.03)
        m.ball('Metal',Z*8.,(2.37,2.37,2.37),'d9ae68',n=28,v=18)
        m.hoop('Metal',Z*8.,3.38,.151,'b8874d',axis=X,n=54,sides=8)
        m.hoop('Metal',Z*8.,3.12,.14,'a57444',axis=Y,n=54,sides=8)
    for angle in [-1.19,1.92,.39]:
        q=center+np.array([math.cos(angle),math.sin(angle)])*(radius+7.63)
        if w.active(q,12.):
            continue
        with m.at(np.r_[q,r.grade(q)],math.degrees(angle)):
            m.box('Stone',Z*1.32,(.34,6.57,2.47),'b5a78f')
            m.box('Solid',Z*1.45-X*.19,(.06,6.41,2.12),'186767')
            letters(m,'میدان ونک',Z*1.85-X*.23,5.19,.78,Y)
            letters(m,'VANAK SQUARE',Z*.954-X*.23,5.42,.41,Y,color='c5ecdf')
    w.bake(m,scene,flags=2,maxD=488.)


def construct(w):
    for args in w.decks:
        deck(w,*args)
    for i,args in enumerate(w.interchanges):
        footbridge(w,i,*args)
    vanak(w)
