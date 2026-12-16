"""Build the commercial frontage, side streets, garden walls and deep blocks.

Follow OSM pedestrian junctions and mapped building clusters. The shops, signs
and unrecorded garden frontages are original speculative dress, not a cadastral
survey. s,d in metres in the FerdowsRoute coordinate system.
"""
from FerdowsRoute import *
from FerdowsCivil import junctions,opening,gap
from FerdowsRegion import park
from Frontage import base,bay,levels
from Signsmith import script
from Sundown import festoon
def polygons(kind):
    items=[]
    for key,(p,t) in ways.items():
        if not any(k in t for k in kind) or len(p)<4:continue
        poly=Polygon(p).buffer(.0)
        if not poly.is_empty:items.append(poly)
    return shapely.STRtree(items)
buildings=polygons(['building'])
green=polygons(['leisure','natural','landuse'])
def tolot(p):
    q=Point(p[:2]);bounds=buildings.geometries[buildings.nearest(q)]
    lawn=green.geometries[green.nearest(q)]
    return bounds.distance(q),lawn.distance(q)
def plots():
    # The cubic spline's length is lane centre length. Use measured parcel
    # frontage at d=11.35 instead when the outside edge of a bend fans out.
    openings=[(c-w-.71,c+w+.71)for c,w,g,key,n in junctions]
    openings.extend([(museum_gate-24.12,museum_gate+8.99),(Ustart-8.21,Uend+6.17)])
    lo=383.83
    for u,v in sorted(openings)+[(s1-11.53,s1+1)]:
        if u>lo+3.31:
            samples=np.linspace(lo,u,round((u-lo)*6)+1)
            edge=cumulative(xy_at(samples,11.36));cnt=max(1,round(edge[-1]/12.448))
            marks=np.interp(np.linspace(0.,edge[-1],cnt+1),edge,samples)
            yield from zip(marks[:-1],marks[1:])
        lo=v
def set_back(scene,m,x,A,rng,site,wall):
    # Return a silhouette above the frontages. Keep out of the pedestrian court.
    far=rng.choice([23.7,26.8,28.12,32.5])
    c=walk(site,far)
    if park.distance(Point(c[:2]))<18.:return
    if rng.random()<.18:
        scene.place('CourtyardTree%d'%rng.randrange(5),c,A,rng.uniform(1.22,1.79),maxD=267.)
        return
    h=rng.uniform(8.23,22.54) if wall else rng.uniform(11.62,29.32)
    if not wall and rng.random()<.15:h+=rng.uniform(8.,16.)
    col=rng.choice(['c5b9a8','e1c4a4','c1c2bc','eed4b7','e6e4db','cabcb3','c2cbce','a68b79'])
    with m.at(c,A+rng.uniform(-3.,3.)):
        w=rng.uniform(11.6,17.67)
        m.box('Far',Y*4.76+Z*(h*.5-3.4),(w,14.63,h+6.8),col,omit=(5,))
        m.box('Stone',vec(0,-2.624,h-.11),(w+.21,.319,.312),'e7d7bc')
        m.box('Stucco',vec(-1.71,1.6,h+1.11),(4.16,4.21,2.29),col)
        for t in range(rng.randint(0,3)):
            m.box('Metal',vec(2.12+1.31*t,.57,h+.78),(1.12,1.11,1.34),rng.choice(['8295a1','b7bdc4','c8bdb3']))
        if wall:
            m.box('Stucco',(0,-6.1,.187),(w,5.83,6.87),'bda587')
            scene.place('Shrub%d'%rng.randrange(3),walk(site+.44,15.21),A,rng.uniform(.97,2.31),maxD=112.)
        if rng.random()<.36 and h>18.:
            x0=rng.uniform(-3.,3.)
            m.tube('Metal',(x0,4.8,h),(x0,4.8,h+5.92),.053,'636261',n=5)
            for j in (-1.,1.):m.tube('Metal',(x0+j*2.32,4.8,h+4.81),(x0,4.8,h+4.88),.032,'646469',n=5)
def build_parcels(scene):
    rng=seed('The arch above the shops');un=rng.uniform
    oldj=[];oldk=[];log=[]
    m=None;current=-1
    for number,(lo,hi) in enumerate(plots()):
        st=(hi+lo)*.5
        tag=int((st-380.)/125.)
        if current!=tag:
            if m and m.sections:m.bake(maxD=419.,flags=2)
            m=Mesh('Promenade%02d'%tag,scene)
            current=tag
        d=un(11.19,11.88)
        p=walk(st,d,.041);A=az(st)
        delta=xy_at(hi,d)-xy_at(lo,d)
        A=degrees(atan2(delta[1],delta[0]))
        scale=dist(delta)/base
        # Cabinet fronts at a tightly curved parcel face the chord.
        p[:2]=(xy_at(hi,d)+xy_at(lo,d))*.5
        sampled=walk(st,17.2)
        bdist,gdist=tolot(sampled)
        wall=(gdist<4.61 or (bdist>5.45 and (cos(.053*st)+.4*cos(.027*st)+un(-.48,.571)>.367)))
        if 2447.<st<2550. or 747.<st<872.:wall=False
        if 1320.<st<1347.:wall=True
        if park.intersects(Point(walk(st,18.87)[:2])):wall=True
        if wall:
            h=rng.choice([0,0,1,2,3,4])
            scene.place('Hayat%d'%h,p,A,(scale*1.046,1.,1.),maxD=214.)
            for j,q in enumerate(np.linspace(lo+1.56,hi-1.28,3)):
                if j==1 and rng.random()<.712:continue
                if (j%2) and rng.random()>.5:
                    scene.place('Cypress%d'%rng.randrange(3),walk(q,13.32),un(-180.,180.),un(.85,1.38),maxD=194.)
                else:
                    scene.place('Chenar%02d'%rng.randrange(8),walk(q,un(13.54,16.22)),un(-180.,180.),un(.711,1.23),maxD=237.)
                scene.place('Shrub%d'%rng.randrange(3),walk(q,d-.71),A,s=un(.53,1.181),maxD=69.)
            record=['garden',h]
        else:
            choices=[j for j in range(len(levels)) if j not in oldj[-8:]]
            if st<730. and rng.random()<.55:choices=[j for j in choices if levels[j]<4] or choices
            apt=rng.choice(choices);oldj.append(apt)
            scene.place('Imarat%02d'%apt,p,A,(scale,un(.822,1.041),un(.975,1.036)),maxD=287.)
            record=['building',apt]
            for row in range(2):
                t=p+polar(radians(A),scale*(row-.5)*bay)
                j=rng.choice([i for i in range(35) if i not in oldk[-23:]])
                oldk.append(j)
                t[2]=float(height(*t[:2])+.159+camber(4.82))
                scene.place('Dokan%02d'%j,t,A,(scale,1.,(4.18+p[2]-t[2])/4.18),maxD=149.)
                record.append(j)
                if j<32:scene.light(t+rot(A)@vec(0,-.95,2.71),'ffd9b2',78.,4.34)
        scene.block(p+polar(radians(A+90),4.56),(scale*base*.5,4.97),A)
        log.append(dict(station=st,side='inbound' if st>Uend else 'outbound',lo=lo,hi=hi,record=record,position=p.tolist(),nearestBuilding=bdist,nearestGreen=gdist))
        set_back(scene,m,p,A,rng,st,wall)
    if m and m.sections:m.bake(maxD=419.,flags=2)
    (work/'promenade.json').write_text(json.dumps(log,indent=1))
    print(len(log),'parcels',len(oldj),'buildings',len(oldk),'shopfronts',len(log)-len(oldj),'garden walls')
def corner(scene,m,st,w,slope,sign,rng):
    # A taper and side returns create plausible depth for branching alleys.
    q=walk(st,11.12)
    A=az(st)
    enter=atan2(1.,slope)
    theta=A+degrees(enter)
    axis=rot(theta)[:,0];edge=rot(theta)[:,1]
    half=w*sin(enter)
    def at(x,y,z):
        p=q+x*axis+y*edge
        p[2]=height(*p[:2])+.159+camber(4.82)+z
        return p
    road=np.linspace(2.6,54.,22)
    ds=[-half,-half+.189,-half+.351,-half+.48,.0,half-.48,half-.35,half-.19,half]
    v=arr([[at(x,d,.02 if i in [0,8] else .015-.019*smooth((x-2.7)/2.44)) for x in road] for i,d in enumerate(ds)])
    v[:,:,2]-=np.minimum(3.,np.maximum(road-24.,0)*.11)[None,:]
    m.grid('Road',v,'aeacad',texgrid(road/4.55,-arr(ds)/4.55))
    for sign0 in [-1.,1.]:
        for k in range(4):
            px=at(8.08+k*7.44,(half+.38)*sign0,.0)
            m.box('Cement',px-Z*.102,(7.49,1.23,.61),'d7d2c4',theta)
            if k>0:
                m.box('Brick',px+edge*1.35*sign0,(8.1,1.43,5.21),'bc9770',theta)
                m.box('Ochre',px+edge*1.35*sign0+Z*2.65,(8.16,1.65,.268),'e0cca6',theta)
            if k==2 or (sign0>0 and k==1):
                scene.place('Chenar%02d'%rng.randrange(8),px,theta,unif(rng,.8,1.07),maxD=173.)
    # Enamel Tehran street plates. Mapped local names in Persian.
    d=10.37;plate=walk(st+w+.48,d)
    scene.block(plate,(.07,.08),A)
    with m.at(plate,A-18.):
        m.tube('Metal',O,Z*2.819,.052,'767b78',n=10)
        m.tube('Metal',Z*.415,Z*.734,.055,'13615f',n=10)
        p=vec(-.655,-.008,2.387)
        m.bevel('Metal',p,(1.461,.12,.483),.047,'e7dfd5')
        m.bevel('Solid',p-Y*.06,(1.364,.049,.408),.023,'144486')
        script(m,sign.strip(),p-Y*.089,1.253,.294,'f3ede2',X,Z,'White',style='Vazirmatn',detail=4,weight=691)
def unif(rng,x,y):return rng.uniform(x,y)
def branches(scene):
    rng=seed('Sides')
    for j,(st,w,slope,idx,n) in enumerate(junctions):
        m=Mesh('SideStreet%02d'%j,scene)
        corner(scene,m,st,w,slope,n,rng)
        m.bake(maxD=182.,flags=2)
def aprons(scene):
    m=Mesh('RetailGround',scene)
    for l,r in [(21.,a+1.),(b-1.,1044.)]:
        s=np.linspace(l,r,round((r-l)*.65)+1)
        v=arr([core.walk(s,d,z) for d,z in [(11.,-.17),(14.,-.15),(28,-.4),(99,-1.2)]])
        m.grid('Dust',v,'93806c',uv=texgrid(s*.2,np.array([.0,-.6,-3.4,-17.62])),n=Z)
    m.bake(flags=3)
def circuit(scene):
    # A fictional public terrace at the designed turn.
    rng=seed('The crescent and the plane tree')
    m=Mesh('Crescent',scene)
    stations=np.linspace(Ustart-8.25,Uend+6.39,45)
    p=arr([walk(stations,d,z)for d,z in [(11.,-.082),(11.72,.017),(13.9,.079),(19.64,.15),(24,.26),(26,.271)]])
    m.grid('Pavers',p,'e6d8bf',uv=p[:,:,:2]*.63)
    for j in range(len(stations)-1):
        t=(stations[j]+stations[j+1])*.5
        p=walk(t,13.47)
        with m.at(p,az(t)):
            length=dist(xy_at(stations[j],13.47)-xy_at(stations[j+1],13.47))
            m.box('Brick',Z*.39,(length+.148,.935,1.79),'cf9675')
            m.box('Stone',Z*1.285,(length+.18,1.06,.153),'fff4df')
            if (j%2)==0:
                m.box('Stone',vec(0.,-.572,.61),(.38,.353,1.329),'f0cc95')
                m.box('Metal',vec(.0,-.69,1.21),(.466,.516,.117),'332c30')
                m.ball('Light',vec(.0,-.69,1.488),(.221,.221,.24),'ffe7a9',n=10)
        scene.block(p,(length*.52,.63),az(t))
        if j%3==0:
            scene.place('Cypress%d'%rng.randrange(3),walk(t,16.14),az(t),rng.uniform(1.25,1.63),maxD=248.)
        scene.place('Shrub%d'%rng.randrange(3),walk(t,12.71),az(t),rng.uniform(.881,1.239),maxD=131.)
    for d in (22.,32.):
        for st in np.linspace(Ustart,Uend,19):
            scene.place('CourtyardTree%d'%rng.randrange(5),walk(st,d),rng.uniform(-180.,180.),rng.uniform(.881,1.685),maxD=273.)
    launch=np.arange(Ustart-23.,Uend+28.,11.631)
    for j,(u,v) in enumerate(zip(launch[:-1],launch[1:])):
        p=walk(u,6.942,5.877);q=walk(v,6.942,5.877)
        if not j:
            m.tube('Metal',p-Z*6.03,p+Z*.087,.043,'457574',n=7);scene.block(p,(.074,.074))
        m.tube('Metal',q-Z*6.03,q+Z*.087,.043,'457574',n=7);scene.block(q,(.074,.074))
        festoon(m,p,q,1.005,rng,True)
    m.bake(flags=2,maxD=264.)
def cameras():
    lines=[
        (379.,.29,1.32,1.,2.,64.,0.),(465.,.23,1.45,-2.,4.,71.,0.),(549.,.8,1.6,-.1,4.,67.,0.),
        (740.,-.11,2.7,1.,2.,61.,0.),(792.,-1.,1.882,-71.,4.,71.,0.),(911.,7.27,1.78,77.,.6,74.,0.),
        (1021.,-2.5,4.69,-1.,.2,66.,0.),(1426.,-.81,1.78,1.,3.,71.,0.),(Ustart-16.,-.12,1.48,-14.,3.2,72.,0.),
        (Uend+4.,-.12,1.48,-6.,5.2,76.,0.),(2021.,.33,1.623,4.,4.,71.,0.),(2209.,.11,3.14,1.4,4.,65.,0.),
        (2406.,.3,2.51,-.4,4.,68.,0.),(2496.,-.91,1.661,51.,2.,74.,0.),(2646.,.12,1.634,1.6,5.,68.,0.),
        (2830.,.12,1.317,4.,4.,66.,0.),(s1-18.,.18,1.318,4.,4.,68.,0.)]
    (data/'South.cameras').write_text('\n'.join(fmt(row) for row in lines)+'\n')
def build():
    scene=Layout('Promenade')
    build_parcels(scene);branches(scene);circuit(scene);aprons(scene)
    scene.save();cameras()
if __name__=='__main__':build()
