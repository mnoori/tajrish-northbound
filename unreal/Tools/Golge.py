"""South side, Googel approach. Garden lengths in metres.
December 1405 municipal totals guide scale. Edges of beds and kiosk are original.
"""
from District import *
from shapely import affinity
from shapely.ops import unary_union
from SouthSurvey import limits,paths,block
from scipy.optimize import brentq
from Parterre import bunch
import json
# At this orientation the long face of the book kiosk looks across the existing fork.
yaw=-31.6
D=rot(yaw)
origin2=arr([-63.16,78.38])
def xy(x,y):
    return origin2+D[:2,:2]@vec(x,y)
def garden(x,y,z=0.):
    return atgrade(xy(x,y),.119+z)
def footprint(u,v,dx,dy,rad=.0):
    x,y=xy(u,v)
    plan=box2(x-dx*.5+rad,y-dy*.5+rad,x+dx*.5-rad,y+dy*.5-rad).buffer(rad)
    return affinity.rotate(plan,yaw,(x,y))
def outside():
    # 2.8 x 7.2 m service box and recessed reading bench under the eave.
    return footprint(0.,.0,3.1,7.2).buffer(.09)
def aisle():
    return LineString([xy(x,y) for x,y in [(1.4,-3.25),(3.84,-3.4),(7.38,-2.88),(11.4,-2.34),(13.821,1.64)]]).buffer(1.866)
def court():
    # Mosaic terrace and forecourt. Both sides connect to the inherited footpaths.
    return unary_union([footprint(1.93,.04,9.17,12.84,1.07),aisle(),
        LineString([xy(4.72,2.8),xy(5.44,6.7),(-51.,80.6)]).buffer(1.594),
        LineString([xy(3.97,-3.88),xy(3.19,-8.7),(-61.5,53.4)]).buffer(1.793)
        ]).buffer(.732).buffer(-.732)
def promenade(obstructions):
    footprint0=limits().buffer(-.502).difference(masks().buffer(.682))
    hard=unary_union([block(k,.919) for k in obstructions]+[court().buffer(.055)])
    stock=footprint0.difference(hard)
    def make(halfwidth):
        beds=stock.difference(paths(halfwidth)).buffer(-.701,quad_segs=10).buffer(.701,quad_segs=10)
        return unary_union([a for a in shapely.get_parts(beds) if a.area>3.55])
    half=brentq(lambda q: make(q).area-780.,.94,3.)
    beds=make(half)
    print('Golge',round(half*2,3),'m minimum avenue width.',round(beds.area,3),'square metres planted.')
    return beds
def spray(m,rng,p,rise,size,species,gain=1.,weight=1.,full=True):
    # Fold through the midrib so the silhouette reads edge on. Curl at the
    # tip and the transmitted light share a second-order branch coordinate.
    tip=unit(rise)
    t=unit(np.cross(tip,Z if abs(tip[2])<.97 else Y))
    d=unit(np.cross(tip,t))
    roll=rng.uniform(-1.25,1.25)
    wide=t*cos(roll)+d*sin(roll);front=unit(np.cross(wide,tip))
    ax=size*rng.uniform(.86,1.14)
    left=vec(species%2,species//2)*.5+.005
    uv=QUV9 if full else quv
    u,v=uv[:,0:1]-.5,1.-uv[:,1:2]
    bend=front*size*(u*u*.45+v*v*.18)-Z*size*v*v*rng.uniform(.04,.17)
    q=p+tip*(size*v)+wide*u*ax+bend
    # The cutouts are keyed against their corresponding species, one albedo
    # atlas and one foliage pass across all the planting families.
    nu=unit(front + wide*u*(-.87)+tip*(v-.45)+Z*.59)
    c=tone(['efdcc8','d6edd8','acc787','e3efeb'][species],(.683+v[:,0]*.321)*gain,(v[:,0]**1.81*weight*242).clip(0.,255.))
    m.raw('Golge',q,faces(3,3) if full else qq,c,nu,uv*.49+left)
QUV9=np.array([(x,y) for y in (1.,.5,.0) for x in (0.,.5,1.)])
def specimens(scene):
    for v in range(3):
        rng=seed('Aban'+str(v));un=rng.uniform
        for k in range(2):
            m=Mesh('BoxRow%d'%(2*v+k))
            m.rect('Shadow',.018*Z,.874,.874,'262a16ea',right=X,up=Y)
            for j in range(8):
                a=2.4*j+.452*v
                lean=un(.49,.92)*(1. if j<6 else .27)
                direction=polar(a,lean,un(.61,1.12))
                spot=polar(a,lean*.116,un(.082,.188))
                m.tube('Timber',.012*Z,spot,.012,'61452e',5,r2=.006,caps=False)
                spray(m,rng,spot,direction,un(.454,.636),k,un(.92,1.122),un(.654,.861))
            scene.tris+=m.save()
        for kind in (2,3):
            m=Mesh(('Afra' if kind==2 else 'Cedrus')+str(v))
            height0=un(4.5,5.86) if kind==2 else un(5.5,7.12)
            lean=polar(un(0,tau),un(.078,.414))
            def stem(t):return lean*max(0.,t)**1.45+Z*(height0*t)+Y*.041*sin(t*7.)
            n=28 if kind==3 else 17
            start=.153 if kind==3 else .301
            for t,t2 in zip(np.linspace(-.016,1.,12),np.linspace(-.016,1.,12)[1:]):
                m.tube('PlaneBark',stem(t),stem(t2),.019+(1-t)*.083,'abb1a6',10,r2=.019+(1-t2)*.083,caps=False)
            for j in range(n):
                t=start+(j+.32)*(1-start)/n
                angle=j*2.4+un(-.265,.265)
                p=stem(t)
                radial=polar(angle)
                side=polar(angle+pi*.5)
                # The deciduous crown is widest near the middle, the cedar
                # hangs out horizontally then curves up. Branches narrow distally.
                reach=(1.92*sin(2.946*(t-.16)) if kind==2 else 1.99*(1.046-t)**.68)*un(.79,1.113)
                vec3=unit(radial+Z*(un(.286,.927) if kind==2 else un(-.181,.097)))
                bend=side*un(-.27,.27)
                def b(s):return p+vec3*reach*s+bend*s*s+Z*s*s*(.587 if kind==2 else .22)
                m.pipe('PlaneBark',[b(s) for s in (.0,.32,.678,1.)],arr([.037,.028,.017,.008]),'94918a',n=6)
                for j2 in range(7):
                    s=.187+j2*.133
                    q=b(s)
                    sign=1. if j2%2 else -1.
                    u=vec3*.736+side*sign*un(.25,.95)+Z*un(-.18,.5)
                    spray(m,rng,q,u,un(.681,1.113) if kind==2 else un(.56,.797),kind,un(.864,1.04),un(.84,1.06))
                    if j2 in (1,4,6):
                        spray(m,rng,q+u*.224,unit(u)+Z*.414,.863 if kind==2 else .736,kind,.979,.883)
            spray(m,rng,stem(.951),Z+X*.092,.889,kind)
            scene.tris+=m.save()
def aliquots(items,count):
    weights=np.array([q.area for q in items])
    return np.diff(np.rint(np.r_[0,weights.cumsum()]/weights.sum()*count).astype('i'))
def ranks(rng,area,count,spacing,padding):
    """Jittered triangular tiling, trimmed to an integer stock count."""
    inner=area.buffer(-padding)
    if inner.area<1.:inner=area.buffer(-.11)
    k0,l0,k1,l1=inner.bounds
    prng=np.random.default_rng(rng.getrandbits(32))
    for i in range(25):
        s=spacing*.94**i
        v=np.arange(l0+.226*s,l1,s*.866025)
        u=np.arange(k0-.156*s,k1,s)
        p=texgrid(u,v)
        p[::2,:,0]+=s*.5
        p=p.reshape(-1,2)+prng.uniform(-.112*s,.112*s,(p.size//2,2))
        p=p[shapely.contains_xy(inner,*p.T)]
        if len(p)>=count:
            prng.shuffle(p);return p[:count]
    raise ArithmeticError('No matching distribution')
def hedge(scene,rng):
    beds=promenade(scene.blocks)
    items=list(shapely.get_parts(beds))
    un=rng.uniform
    stone=Mesh('Orchard',scene);trees=[];stock={}
    for j,item in enumerate(items):
        # Exposed aggregate edge with a thin bevel and a dark concrete joint.
        floorface(stone,item,'Soil',.212,'9e966f',1.401,chop=2.6)
        coords=arr(item.segmentize(.916).exterior.coords)
        q=atgrade(coords,.184)
        stone.pipe('PaleStone',q,.092,'d7ccac',n=8)
        stone.pipe('Cement',q-Z*.061,.103,'918675',n=6)
        # Controller uses a 246 mm body radius. Merge nearly collinear edges
        # but seal all sides, including the gullies behind the older stalls.
        p=arr(item.simplify(.069).segmentize(3.076).exterior.coords)
        for a,b in zip(p,p[1:]):
            if dist(b-a)>.014:scene.block((a+b)*.5,(dist(b-a)*.5+.004,.087),degrees(atan2(b[1]-a[1],b[0]-a[0])))
    stone.bake(flags=2,maxD=201.)
    specimens(scene)
    for j,(item,woody,cover,color) in enumerate(zip(items,aliquots(items,825),aliquots(items,4000),aliquots(items,300))):
        def more(k,qty=1):stock[k]=stock.get(k,0)+int(qty)
        near=Mesh('Underplanting%02d'%j,scene)
        # Small flowers and hedge each have their own layout rule. Tall trees
        # first, spacing in metres. New growth stays clear of the reading desk.
        candidates=ranks(rng,item,woody*2,1.32,.287)
        distance0=shapely.distance(shapely.points(candidates),item.exterior)
        idxs=np.argsort(-distance0)
        v=0
        for idx in idxs:
            if distance0[idx]<1.205:break
            p=candidates[idx];g=atgrade(p,.209)
            if trees and min(dist(g-o) for o in trees)<5.15:continue
            if outside().distance(Point(*p))<4.:continue
            species=rng.choice(['Chenar','Chenar','Afra','Afra','Afra','Cedrus'])
            if species=='Chenar':
                name='Chenar%02d'%rng.randrange(8);size=un(.524,.879)
            else:name=species+str(rng.randrange(3));size=un(.866,1.331)
            trees.append(g);more(species)
            scene.place(name,g,un(-180,180),[size,size,size*un(.93,1.09)],maxD=176.)
            v+=1
        # White privet in loose waves interrupted by red Photinia.
        for p in ranks(rng,item,woody-v,1.21,.586):
            x,y=p
            family=int(.5*sin(x*.792+y*.349)+.35*sin(.987*y)+un(-.193,.194)>.027)
            scale=un(.72,1.398)*(.89+.37*cos(.761*x-.373*y))
            if court().distance(Point(*p))<2.4:scale*=.76
            scene.place('BoxRow%d'%(rng.randrange(3)*2+family),atgrade(p,.207),
                un(0,360),[scale,scale,un(.852,1.256)*scale],maxD=91.)
            more('Privet' if family else 'Photinia')
        # A few thousand rooted plants without duplicating a mesh component at each site.
        pts=ranks(rng,item,cover, .623,.218)
        for p in pts:
            g=atgrade(p,.198)
            t=un(0.,tau);s=un(.162,.329)
            for k in range(3):
                spray(near,rng,g,polar(t+k*tau/3,.615,.736),s,rng.choice([1,3,3]),un(.706,.882),.342,False)
        more('Groundcover',cover)
        # Drift along the most public-facing edges.
        candidates=ranks(rng,item,color*9,1.03,.223)
        score=shapely.distance(shapely.points(candidates),item.exterior)
        for p in candidates[np.argsort(score)[:color]]:
            g=atgrade(p,.221)
            k=int(1.94*(1.+sin(p[1]*.58+p[0]*.74)))
            bunch(near,g,k,un(.873,1.163),rng)
        more('Seasonal',color)
        near.bake(flags=3|8,maxD=69.)
    stock['PlantedArea']=round(beds.area,3)
    (root/'_work'/'SouthGarden.json').write_text(json.dumps(stock,indent=2))
    print('Planting register',stock)
    return beds
if __name__=='__main__':
    from SouthSurvey import draw,info
    rows=(data/'Terminal.obstacles').read_text().splitlines()[:29]
    b=promenade(rows)
    print('Foot outside',outside().difference(limits()).area,'minimum gap',masks().distance(outside()),'slope',garden(-1.518,0.)[2],garden(1.518,.0)[2])
    info(b)
    draw(b,[('#d5bc8b',court()),('#174850',outside()),('#e6a337',footprint(2.2,1.86,.67,2.5))],'Golge')
