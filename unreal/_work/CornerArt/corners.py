"""Walkable-looking edges at grade, the undercroft, and four occupied corners.

Decorative only. No collision, new playable turn or lane marking is added.
"""
from basis import *
from stalls import market_block

PIERS=[(-73.04,-13.23),(-47.09,-14.78),(-21.12,-15.99),(30.85,-17.13),
       (71.15,-29.27),(45.15,-29.89),(19.16,-29.34),(-58.78,-26.47),(-84.75,-25.08)]

def local(w,p):
    return polygon(w.parkway(*arr(p).T))

def strip(w,m,path,width,elevation,c,key='Stone'):
    """Flat inset in the new platform; the authored route remains untouched."""
    flatmesh(m,w.r,key,LineString(w.parkway(*arr(path).T)).buffer(width/2,cap_style='flat')
             .difference(w.p_roi.buffer(.163)),elevation,c,1.7)

def corner_platforms(w):
    r=w.r
    m=Mesh('CornerPlaza')
    # Merge the four platforms around the already triangulated octagonal road.
    # Distance from the exact hull is the trim datum, including the signal pads.
    e,n=r.east,r.north
    region=shp.union_all([ribbon(r,s-17.236,s+17.236,-14.1,11.9,.61) for s in [e,n]])
    inner=w.p_roi
    cut=region.difference(inner.buffer(.161,quad_segs=4))
    base=inner.buffer(9.343,quad_segs=5).intersection(cut)
    flatmesh(m,r,'Walk',base,.1027,lambda a:tone('dfcdb0',.951+.046*np.sin(a[:,0]*.6)),1.31)
    for a,b,h,c,key in [(.049,.326,.0997,'ddddd0','Stone'),(.305,.945,.1156,'d9c9ad','Pavers'),
                           (.944,1.133,.1172,'a57756','Pavers'),(1.129,1.931,.113,'e4d9c3','Pavers'),
                           (2.75,3.015,.115,'aa7059','Pavers'),(3.025,3.355,.118,'edb049','Pavers'),
                           (3.105,3.159,.139,'ffd87a','Stone'),(3.215,3.273,.139,'ffd87a','Stone')]:
        edge=inner.buffer(b,quad_segs=3).difference(inner.buffer(a,quad_segs=3)).intersection(region)
        flatmesh(m,r,key,edge,h,c,1.48)
    # The four diagonal closures have no kerb object in the base. A narrow
    # rounded toe, side face and hand-painted top trim hide the slab edge.
    coords=np.asarray(w.cut.exterior.coords)
    for pair in range(0,8,2):
        p=coords[pair];q=coords[pair+1]
        u=unit(q-p);out=rotate(u)
        assert not inner.contains(Point((p+q)*.5+out*.093))
        size=dist(p-q);count=round(size/.77)
        for j in range(count):
            clip=np.linspace(size*j/count+.006,size*(j+1)/count-.006,3)
            rim=p+clip[:,None]*u
            ds=[-.016,.005,.042,.075,.252,.274]
            hs=[-.026,.039,.099,.112,.11,.085]
            grid=rim[None]+np.asarray(ds)[:,None,None]*out
            col='238581' if (j+pair)%3==1 else 'e7e2d6'
            m.grid('Cement',ground(r,grid,arr(hs)[:,None]),
                color_field([tone(col,.57),tone(col,.81),col,tone(col,1.075),col,tone(col,.84)],grid.shape[:2]))
    # A muted substrate continues behind all four stepped corners, under
    # the piers and beyond the former sharp sidewalk ends.
    groundlot=local(w,[(-85,-62),(-24,-83),(34,-80),(93,-50),(97,26),
                    (54,55),(-30,51),(-69,34),(-87,24)])
    inset=groundlot.difference(inner.buffer(1.11,quad_segs=3))
    flatmesh(m,r,'Stone',inset,-.152,
             lambda a:mix('9d9279','706652',.5+.31*np.sin(.265*a[:,1])+.14*np.cos(.44*a[:,0])),4.41)
    # Fan-shaped transfer platforms. The N approach tapers from the BRT stitch
    # into a sheltered garden, leaving the physical through lanes fully open.
    pads=[
        [(-77,-39),(-39,-41),(-34,-2),(-16,1),(-16,32),(-45,36),(-68,15),(-79,-5)],
        [(-35,-12),(-12,-15),(-1,-23),(9,-9),(-12,19),(-31,18)],
        [(-23,3),(7,4),(9,35),(-3,40),(-23,42),(-37,25)],
        [(6,2),(39,-2),(52,6),(59,24),(44,37),(14,43),(6,35)],
        [(-3,-58),(16,-61),(44,-49),(48,-23),(34,-4),(-6,-6)],
        [(-38,-38),(-9,-42),(-6,-5),(-30,-6)]]
    apron=shp.union_all([local(w,p) for p in pads])
    # Secondary expressway lanes begin at S=2431 and the BRT stops at S=10636.
    # Leave the other carriageways and every road triangle intact.
    apron=apron.difference(inner.buffer(.81,quad_segs=3))
    apron=apron.difference(ribbon(r,10591.,10636.,-15.33,-4.3))
    apron=apron.difference(ribbon(r,2430.,2490.,-21.7,-4.3))
    flatmesh(m,r,'Pavers',apron,.068,
             lambda a:mix('d2ba90','ac9c81',.5+.43*np.cos(a[:,0]*.173)*np.sin(a[:,1]*.069)),2.23)
    under=local(w,[(-33,-35),(-13,-42),(-8,-14),(-13,-5),(-33,-8)]).difference(inner.buffer(.59))
    # Regrade the original island into a partly paved public forecourt.
    flatmesh(m,r,'Walk',under,.153,'bfac91',1.54)
    # Remove the abrupt kerb-to-earth step on both sides of the N approach.
    for s0,s1,sign in [(10636.,10656.,-1.),(2397.,2431.,-1.)]:
        s=stations(s0,s1,.83)
        rim=-r.inside(s)
        band(r,m,'Cement',s,[rim-.226,rim-.766,rim-1.761,rim-3.823],
             [.107,.108,.103,.081],['b0a38a','e8dcc1','c5b295','927d69'],flat=True,flip=True)
    for line in [[(-69,3),(-27,6),(-10,18),(-8,37)],
                 [(12,31),(18,15),(31,11),(47,10)],
                 [(12,-46),(9,-19),(15,-10),(38,-10)]]:
        strip(w,m,line,.198,.087,'79604d')
    w.bake(m,353.,False,'ground')
    w.report['cornerAreaM2']=round(base.area,2)
    w.report['marketApronM2']=round(apron.area,2)

def booth(w,key,u,v,deg,height=.076,scale=1.,cap=121.):
    p=w.ph(u,v,height)
    w.place(key,p,ramp(w.r,p[:2],w.azimuth+deg),scale,cap)

def block(w,u,v,yaw,name,shops,scale=1.,h=.075):
    market_block(w,w.parkway(u,v),w.azimuth+yaw,name,shops,scale,h)

def car(w,name,u,v,yaw,z=.085,scale=.94):
    booth(w,name,u,v,yaw,z,scale,137.)

def infrastructure(w):
    r=w.r;m=Mesh('CornerCourt')
    rng=seed('Watercourse of the bridge');un=rng.uniform
    # Small pools of planted stone around the observed bridge supports.
    for i,(u,v) in enumerate(PIERS):
        p=w.ph(u,v,.162 if i==2 else .073)
        if u<-74 or u>64:continue
        with m.at(p,ramp(r,p[:2],w.azimuth-3.)):
            for s in [-1.,1.]:
                m.box('Stone',(s*1.729,0,.117),(.225,3.51,.365),'b7a78f')
                m.box('Stone',(0,s*1.655,.117),(3.41,.192,.365),'d8c6aa')
                m.box('Solid',(0,s*1.668,.288),(3.71,.194,.089),'236c69')
                m.box('Stone',(0,s*1.463,.124),(3.19,.33,.237),'6f653e')
                for k in [-1.22,0.,1.22]:
                    q=m.point(vec(k,s*1.469,.22))
                    w.place('CornerBloom%d'%((i+1)%3),q,un(0.,360.),.794,73.)
    # Painted crossing posts face the corners, away from signal foundations.
    for s in [r.east,r.north]:
        for side in [-1.,1.]:
            for sign in [-1.,1.]:
                for delta in [7.93,10.76,13.5,16.18]:
                    a=s+delta*sign;d=edge(r,a,side)+side*.83
                    p=r.pos(a,d,.101,True)
                    if np.min(dist(SIGNALS-p[:2]))<1.27:continue
                    if w.p_roi.distance(Point(p[:2]))<.44:continue
                    w.place('CornerPost',p,r.az(a),1.,66.)
    # Off-street taxi lay-by and short perpendicular car bays on both sides.
    # Each line lies behind the pedestrian route and stops at a planted end.
    lots=[(-33.25,14.88,13.5,10.63,-3.,.089),(-59.84,-13.66,12.67,12.12,-4.,.089),
          (22.91,-45.17,15.89,13.45,3.,.081)]
    for k,(u,v,x,y,yaw,h) in enumerate(lots):
        p=w.ph(u,v,h)
        with m.at(p,ramp(r,p[:2],w.azimuth+yaw)):
            m.box('Tar',-Z*.112,(x,y,.224),'999894')
            for i in np.arange(-x/2+.83,x*.5-.29,2.844):
                m.box('Stripe',(i,-y*.5+3.17,.006),(.066,5.15,.012),'e4debb')
                m.box('Cement',(i+1.25,-y*.5+.667,.122),(1.398,.327,.244),'e9ddb1')
            for i in [-1.,1.]:
                m.box('Stone',(i*(x*.5-.09),0,.092),(.191,y,.281),'d1cbbd')
            # Shade strip at the head of each bay, semi-weathered paint.
            for i in np.arange(-x*.5+.47,x*.5-.33,.968):
                m.box('Cement',(i,-y*.5,.143),(.953,.176,.232),
                      '288983' if int(i*2.76)%3 else 'e0e6d7')
            for i in range(3 if k!=2 else 4):
                q=m.point(vec(-x*.5+2.15+i*2.844,-y*.5+3.185,.01))
                w.place(['Pearl','Citrus','Aftab','SkyBlue','Pearl','Oxblood','Pearl'][(k*3+i)%7],
                        q,ramp(r,q[:2],w.azimuth+yaw+(90. if (i+k)%3 else -90.)+un(-3.1,3.1)),
                        un(.879,.947),137.)
    # Green-and-cream stair edges wrap a low planted median at the signal.
    for pt,yaw in [((10.42,22.29),-67.),((-11.72,31.11),77.),((-51.45,8.91),-12.)]:
        q=w.ph(*pt,.076)
        with m.at(q,ramp(r,q[:2],w.azimuth+yaw)):
            for j in range(3):
                m.box('Granite',(0,j*.373,.071+j*.142),(8.14-j*.317,.44,.142),'d5c6ab')
                m.box('Stone',(0,j*.373-.223,.115+j*.142),(8.14-j*.317,.026,.047),'71604e')
            m.box('Stone',(0,1.493,.125),(7.52,1.261,.578),'97744c')
            for j in [-1.,1.]:
                m.box('Stone',(0,1.493+j*.617,.225),(7.581,.172,.607),'c9b290')
                m.box('Stone',(0,1.493+j*.617,.544),(7.63,.202,.068),'efe0be')
            for j in range(8):
                x=(j-3.5)*.857;p=m.point(vec(x,1.48,.434))
                w.place('CornerAgave' if j%3==2 else 'CornerBloom%d'%(j%2),
                        p,un(0.,360.),un(.86,1.13),83.)
    w.bake(m,203.,True,'detail')

def market(w):
    rng=seed('In the shadow of the overpass');un=rng.uniform
    r=w.r
    # These are fictional businesses on the visible edges of the interchange,
    # built with the original game's merchants, apartment fronts and signs.
    for u,v,yaw,home,shops in [
        (-45.3,24.,0.,'Imarat03',(28,6)),(-33.,24.,0.,'Imarat18',(10,2)),
        (-20.7,24.,0.,'Imarat08',(21,18)),(-20.7,39.1,0.,'AtlasOffice01',(19,30)),
        (21.3,15.6,0.,'Imarat12',(14,24)),(33.6,15.6,0.,'AtlasOffice02',(12,9)),
        (45.9,15.6,0.,'Imarat07',(27,4)),(24.2,37.4,-90.,'Imarat04',(20,29)),
        (-55.7,-48.,85.,'Imarat10',(7,22)),(-57.,-60.6,85.,'AtlasOffice00',(8,25)),
        (35.3,-46.3,-90.,'Imarat15',(14,1)),(35.3,-58.7,-90.,'Imarat02',(6,17)),
        (17.3,-67.5,180.,'AtlasOffice04',(15,33)),(4.95,-67.5,180.,'Imarat12',(29,2))]:
        scale=(1.012,.797,1.) if v in (-67.5,39.1) else 1.012
        block(w,u,v,yaw,home,shops,scale)
    for u,v,yaw in [(-59.6,18.1,3.),(-33.8,39.3,4.),(-53.96,-72.9,73.),
                    (16.32,-57.72,180.),(52.48,-50.22,-80.)]:
        booth(w,'Hayat%d'%rng.randrange(5),u,v,yaw,.064,.965,176.)
    # Original tiled murals are positioned in the main sightlines. The
    # support and shoulder clearances are checked against the source meshes.
    booth(w,'CornerMountain0',-56.6,-2.39,-1.5,.08,1.064,206.)
    booth(w,'CornerMountain1',59.82,5.97,.67,.142,.988,227.)
    # Storefront depth and the raised traffic islands are accounted for here.
    for j,u,v,angle0,h in [(0,18.74,7.45,-29.,.097),(1,-18.5,8.47,8.,.091),
                          (2,-47.97,-26.5,88.,.079),(1,13.08,-19.62,-132.,.086),
                          (0,-13.94,-28.6,99.,.155)]:
        booth(w,'CornerKiosk%d'%j,u,v,angle0,h,1.,139.)
    for u,v,yaw,z in [(-10.9,18.11,88.,.081),(-28.5,-28.3,89.,.16),
                       (9.375,-47.13,-94.,.081),(32.,8.7,0.,.108)]:
        booth(w,'HaftShelter',u,v,yaw,z,.902,154.)
    for u,v,yaw,z in [(-46.5,-9.5,90.,.105),(-15.72,-13.29,90.,.173),
                       (-12.29,-18.43,90.,.167),(10.22,-25.31,-93.,.083),
                       (-23.94,9.43,-3.,.086),(14.86,11.68,-60.,.084),
                       (25.21,7.9,0.,.098),(38.21,8.24,0.,.089),(-41.87,9.,-28.,.083)]:
        booth(w,'QueueBench',u,v,yaw,z,.965,91.)
    for u,v,yaw in [(-49.7,-32.38,91.),(-53.54,-29.12,90.),
                    (-56.9,-34.67,88.),(-52.97,-40.78,-176.),
                    (13.16,-32.53,-174.),(20.54,-33.64,177.),
                    (-10.12,24.11,76.),(17.95,33.1,-90.)]:
        car(w,rng.choice(['Pearl','SkyBlue','Aftab','Pearl','Citrus']),u,v,yaw)
    for i,(u,v,yaw) in enumerate([(-45.3,3.2,-14.),(-26.56,5.72,-4.),
                      (14.04,6.54,-22.),(39.71,5.11,-6.),(3.39,-49.6,-95.),
                      (-8.03,31.65,80.),(-47.6,-42.88,75.)]):
        booth(w,'RingLamp',u,v,yaw,.067,.932,202.)
    trees=[(-11.23,8.1),(-22.61,12.15),(-20.32,19.09),(-40.99,15.04),
        (-42.31,4.71),(-46.88,16.9),(-52.7,5.63),(-61.04,7.24),
        (-72.3,13.47),(-48.09,-49.32),(-45.91,-59.39),(-38.43,-66.25),
        (-46.32,-73.14),(-36.18,-54.63),(-17.24,-55.77),(-20.53,-45.57),
        (5.22,-55.34),(7.86,-61.39),(25.77,-60.83),(31.34,-52.96),
        (24.91,-55.57),(58.11,-44.15),(74.31,-48.19),(13.51,17.38),(13.9,28.3),
        (21.19,37.41),(17.96,43.21),(39.91,36.43),(44.23,12.79),(27.42,11.45),
        (51.19,10.17),(4.63,-42.62)]
    for i,(u,v) in enumerate(trees):
        p=w.ph(u,v,.067 if -41.<u<44. else -.012)
        tag='Chenar%02d'%(i%8) if i%4==0 else ('CourtyardTree%d'%(i%5) if i%3 else 'Cypress%d'%(i%3))
        w.place(tag,p,un(0.,360.),un(.72,1.07),201.)
    # Sun-loving planting at the edges, lower growth beneath the concrete.
    gardens=[
        [(-31.,-9.),(-28.,-8.),(-13.,-7.5)], [(-12.,-33.),(-10.6,-31.),(-9.2,-12.4)],
        [(-28.9,-41.),(-24.,-47.),(-15.,-54.)], [(-44.1,-37.),(-45.46,-31.21)],
        [(-44.,-19.),(-44.,-12.9),(-40.7,-6.8)], [(-68.,1.45),(-59.,1.42),(-45.5,1.04)],
        [(-39.,6.8),(-28.,6.51)], [(-8.31,9.19),(-7.7,24.),(-5.2,34.)],
        [(15.,4.71),(12.67,10.31),(14.,16.9)],[(24.,5.88),(32.,6.08),(44.6,4.73),(51.6,4.95)],
        [(7.94,-40.34),(7.91,-26.01),(8.61,-16.93)],[(8.88,-9.93),(23.,-10.57),(43.,-11.3)]]
    for j,garden in enumerate(gardens):
        trail=LineString(w.parkway(*arr(garden).T));length=trail.length
        for i,k in enumerate(np.arange(.4,length,1.317 if j<5 else 1.478)):
            xy=np.asarray(trail.interpolate(k).coords)[0]+[un(-.281,.281),un(-.277,.277)]
            if w.p_roi.distance(Point(xy))<1.21:continue
            if np.min(dist(SIGNALS-xy))<1.57:continue
            z=.158 if j<3 else .086
            p=ground(r,xy,z)
            name='CornerAgave' if i%7==1 else 'Shrub%d'%(i%3) if i%3 else 'CornerBloom%d'%(j%3)
            w.place(name,p,un(0.,360.),un(.67,1.166),84.)
    w.report['parkwayPiersPlanted']=sum(-74.<u<64. for u,v in PIERS)

def create(w):
    corner_platforms(w);infrastructure(w);market(w)
    print('Four corners',w.report['cornerAreaM2'],'m²',len(w.scene.lines),'placements',flush=True)
