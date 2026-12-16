"""An open stretch of the Darband / Tajrish river next to the north taxi rank.
Bank axes, missing wall and river mouth match the street model. Fictional rail and furnishings.
"""
from West import *
from RiverPlan import *
from Shahrdari import old_light,litter_bin
from Signsmith import script
from shapely.ops import unary_union
color='1b605c'
gridstone='d5cbbb'
railing='245957'
def deck(u,v=0.):return atgrade(ribbon(u,v),.119)
def depth(s):
    # Low-flow grade is continuous and monotone. Nearly level reaches, short riffles.
    s=arr(s)
    lift=0.*s
    for a,dz,w in [(4.114,.167,.63),(9.815,.272,.52),(17.421,.358,.881),(19.621,.087,.46),
                   (30.714,.297,1.194),(34.41,.167,.77),(38.7,.334,.681),(46.17,.197,.942),
                   (54.394,.314,.571),(65.812,.441,.75),(71.48,.211,.42),(77.17,.291,.497),
                   (84.51,.177,1.11),(91.675,.324,.88),(94.722,.173,.62),(106.19,.416,.794)]:
        lift+=dz*smooth((s-a+w*.57)/w)
    return -2.211+.0171*s+lift
def boulder_grade(s,d):return np.r_[ribbon(s,d),depth(s)]
def stream(scene,rng,section=None,name='RiverCut'):
    # Supply a continuous slope and banks for any surveyed reach.
    if section is None:import Darband as section
    reach=section.reach
    riverCurve,ribbon,width=section.riverCurve,section.ribbon,section.width
    deck,depth,boulder_grade=section.deck,section.depth,section.boulder_grade
    m=Mesh(name,scene)
    s=np.linspace(0.,reach,315)
    q=np.linspace(-1.,1.,35)
    h=width(s)
    for d in [-1,1]:
        side=d*h
        T=deck(s,side)
        # Deliberately thick below-grade toe, damp up to high-water mark.
        def foot(o,z):return np.c_[ribbon(s,side+d*o),depth(s)+z]
        levels=[foot(-.346,-.32),foot(-.273,.188),foot(-.132,.771),T-.23*Z,T+.012*Z]
        for j,(a,b) in enumerate(zip(levels,levels[1:])):
            vc=np.zeros((2,len(s),4))
            for k,cross0 in enumerate((a,b)):
                ywet=cross0[:,2]-depth(s)
                var=.82+.21*np.sin(s*.713+1.4*d)*np.cos(s*1.447)+.087*np.sin(3.77*s+.928*d)**3
                vc[k]=tone(mix('3e3d29','c1baad',smooth((ywet-.176)/1.31)),var*(.93-.276*np.exp(-((cross0[:,2]-T[:,2]+.23)/.25)**2)))
                vc[k,:,3]=np.clip(.286+.41*ywet,.35,1.)*255.
            uv=np.stack([np.column_stack([s*.442,-pos[:,2]*.442]) for pos in (a,b)])
            m.grid('Stone',[a,b],vc,uv,flip=d<0.0)
        rim=[deck(s,side+d*r)+Z*z for r,z in [(-.172,-.32),(-.172,.12),(.316,.12),(.316,-.24)]]
        m.grid('PaleStone',rim,'b5afa2',flip=d<0.0)
    # Culvert entrance under the round pavilion
    for t,f in [(0.,1),(reach,-1)]:
        yaw=degrees(atan2(*riverCurve(t,1)[::-1]))
        hw=float(width(t))
        p=deck(t)
        with m.at(p,yaw):
            m.box('Stone',(-.266*f,0,-1.423),(.573,2*hw+.122,3.32),'706d64')
            m.box('Solid',(.041*f,0,-1.84),(.07,2*hw-.934,2.713),'131817')
            for d in [-1,1]:
                m.box('Cement',(.117*f,d*(hw-.192),-1.514),(.502,.54,3.63),'b7ac98')
            m.box('Cement',(.192*f,0,-.228),(.47,hw*2+.246,.548),'c5b4a1')
            m.tube('Metal',(.432*f,-hw,-.319),(.432*f,hw,-.319),.064,'5a4531',10)
            for y in np.arange(-hw+.54,hw-.459,.182):
                m.tube('Metal',(.087*f,y,-.448),(.131*f,y,-2.881),.019,'524330',6)
    # Each facet of the surface follows the same analytic grade.
    s=np.linspace(-.018,reach+.025,1091)
    S,D=np.meshgrid(s,q)
    v=D*width(S)
    U=S+.271*np.sin(S*.566+2.76*v)+.119*np.cos(S*1.61+4.66*v)
    H=depth(U)
    xy=ribbon(S,v)
    uv=np.stack([S,v],-1)
    foam=np.clip(.83*(depth(U+.61)-depth(U-.167)-.011)/.286,0,1)
    # Standing waves and shore foam have fixed locations, their spray travels downstream.
    ca=np.sin(S*5.74+v*3.951+np.sin(S*2.4)*1.561)
    sh=np.cos(S*9.866-v*4.26+np.sin(v*1.634)*2.121)
    foam*=.469+ca*.292+.21*sh+.13*np.cos(v*3.+S*.752)
    foam=np.clip(foam+.33*smooth((np.abs(D)-.74)/.202),.041,1.)
    # Downstream, narrow white wakes taper away from each rock. Upstream a bow ripple forms.
    rocks=[]
    for j in range(139):
        a=1 if j%2 else -1
        t=rng.uniform(.89,73.) if j>37 else rng.uniform(.643,23.62)
        r=rng.uniform(.117,.372)*(1.+(.38 if j%7==0 else 0.))
        off=a*width(t)*rng.choice([.711,.866,.758,.245,.329,.848,.574,.878,.864,.167])
        rocks.append((t,off,r))
        y=v-off
        behind=t-S
        wake=smooth((behind+r*.685)/(.77*r))*np.exp(-np.maximum(0.,behind)/(.157+r*1.88))
        wake*=np.exp(-((np.abs(y)-(.61*r+.25*behind))/(.091+r*.333))**2)
        ring=np.exp(-((np.sqrt(behind**2+y**2)-r*.762)/.157)**2)
        foam+=wake*.889+ring*.673
    foam=np.clip(foam,.039,1.)
    wave=.041*(ca+sh*.68)*(.451+foam*1.176)
    wbody=np.concatenate([xy,(H+wave)[...,None]],-1)
    tinting=mix('356d6b','726c51',np.clip(.38+.33*np.sin(S*.893+v*.601)+.23*np.sin(v*3.+S*2.65)+.3*D**6,0.,1.))
    tinting[...,:3]*=(.48+.48*smooth((1.-np.abs(D))/.436))[...,None]
    tinting[...,3]=foam*255.
    m.grid('Darband',wbody,tinting,uv)
    for t,off,r in rocks:
        p=boulder_grade(t,off)
        m.ball('RiverRock',p-Z*(r*.345),(r,.84*r,r*rng.uniform(.67,1.31)),rng.choice(['a19680','cdc1b8','a49998','7e8072']),(rng.randrange(180),rng.randrange(-41,41),rng.randrange(-36,36)),8,6,rng.uniform(.46,.916))
    m.bake(flags=2,maxD=253.)
def fence(scene,section=None,name='Abshar'):
    if section is None:import Darband as section
    reach,deck,width=section.reach,section.deck,section.width
    m=Mesh(name,scene)
    q=np.linspace(0.,reach,56)
    def rail(p):
        for a,b in zip(p,p[1:]):
            d=b-a
            heading=degrees(atan2(d[1],d[0]))
            scene.block((a+b)*.5,(dist(d)*.5+.034,.114),heading)
            m.tube('Lustre',a-.049*Z,a+Z*1.141,.053,railing,10)
            m.box('Metal',a+Z*.156,(.163,.162,.124),'395451',heading)
            m.ball('Lustre',a+Z*1.138,(.078,.078,.079),'d1964c',n=10,v=6)
            for z,r in [(.26,.031),(.811,.023),(1.034,.038)]:
                m.tube('Lustre',a+Z*z,b+Z*z,r,railing,8,caps=False)
            for t in np.arange(1,10)/10.:
                f=a+t*d
                m.tube('Lustre',f+Z*.26,f+Z*1.04,.014,railing,6,caps=False)
            if dist(d)>1.45:
                mid=a+d*.5
                m.hoop('Metal',mid+.555*Z,.188,.022,'bc9654',axis=np.cross(d,Z),n=16,sides=5)
    for sign in [-1,1]:fence_path=deck(q,(width(q)+.136)*sign);rail(fence_path)
    for t in [0.,reach]:
        d=width(t)+.136
        rail(deck(np.full(4,t),np.linspace(-d,d,4)))
    m.bake(flags=2,maxD=171.)
def fitness():
    # Elliptical walker, two independently pivoted steps, rolled steel tube and enamel.
    m=Mesh('RiversideGym')
    blue='1481a2';orange='ed7723';lemon='e1bd33'
    for d in [-1,1]:
        side=Y*d*.54
        m.tube('Metal',side-Z*.119,side+Z*1.284,.064,blue,10)
        m.tube('Metal',side-Z*.056,side+Z*.171,.118,orange,10,r2=.096)
        m.ball('Metal',side+Z*1.269,(.071,.072,.084),lemon,n=10,v=6)
        for sgn in [-1,1]:
            mid=side+X*(sgn*.43)
            m.tube('Metal',mid-Z*.103,mid+Z*.099,.083,blue,10)
            m.tube('Metal',mid+Z*.067,side+Z*.441,.031,blue,8)
        joint=side+Z*.991
        m.tube('Metal',joint+Y*.129,joint-Y*.129,.093,orange,12)
        m.tube('Chrome',joint+Y*.156,joint-Y*.156,.045,'d59b56',12)
        with m.at(joint-Y*(d*.119),(0.,-d*12.,0.)):
            m.tube('Metal',-Z*.818,Z*.582,.038,orange,10)
            m.tube('Rubber',Z*.285,Z*.604,.041,'305863',9)
            m.tube('Metal',-Z*.781,-Z*.781-Y*(d*.343),.041,blue,10)
            m.bevel('Metal',-Z*.741-Y*(d*.219),(.36,.228,.056),.024,lemon)
            for i in range(-5,6):m.box('Rubber',(i*.027,-d*.219,-.712),(.013,.17,.01),'584c3a')
    return m
def shelter(scene):
    # A cross-axis view from above the culvert, at its threshold.
    m=Mesh('DarbandMarker',scene)
    p=deck(.03,-.03)
    with m.at(p,180+degrees(atan2(*riverCurve(0.,1)[::-1]))):
        m.bevel('Metal',(.155,0,.823),(.083,2.63,.514),.028,'1b6266')
        m.rect('Metal',(.198,0,.828),2.546,.441,'eed4a7',right=Y)
        m.rect('EnamelPaint',(.2,0,.828),2.512,.412,'144a57',right=Y)
        script(m,'رودخانهٔ دربند',(.207,0,.838),2.37,.326,'f9dfad',depth=.008)
        for d in [-1,1]:m.tube('Metal',(.12,d*1.207,.273),(.12,d*1.207,1.079),.022,'ad8058',6)
    m.bake(flags=2,maxD=81.)

def at_slope(p,yaw):
    d=rot(yaw)[:2,:2].T
    h=atgrade(p[:2]+.05*d)[:,2]-atgrade(p[:2])[2]
    return yaw,degrees(atan(h[0]/.05)),-degrees(atan(h[1]/.05))
def bank(scene,rng):
    m=Mesh('DarbandPark',scene)
    scene.tris+=fitness().save()
    un=rng.uniform
    # Deliberately keep walking room close to the handrails.
    def plant(h,g,tag=None,s=1.):
        yaw=un(-180,180)
        if tag is None:tag='Chenar%02d'%rng.randrange(8)
        scene.place(tag,g,yaw,s,maxD=248 if h else 126.)
        if h:scene.block(g,(.373*s,.373*s))
    def bench(g,yaw):
        scene.place('SeatMahalle',g,at_slope(g,yaw),maxD=109)
        scene.block(g,(.997,.342),yaw)
    # Center path and small pockets for exercise.
    west=Polygon(ways[679028104][0]).intersection(box2(79.,20.,157.,63.))
    garden=Polygon(ways[679028103][0]).intersection(box2(54.,34.,165.,89.))
    incl=[]
    for q in [14.,30.8,47.8,71.5,86.7]:
        line=LineString([ribbon(q,3.),ribbon(q,26.)])
        incl.append(line.buffer(1.171))
    path=LineString(ribbon(np.arange(-1.,103.),11.353)).buffer(1.496)
    area=garden.difference(unary_union(incl+[path])).difference(channel_area(3.32)).union(west.difference(channel_area(2.67)))
    area=area.difference(masks().buffer(1.742)).buffer(-.563).buffer(.512)
    for patch in shapely.get_parts(area):
        if patch.area<3.:continue
        floorface(m,patch,'Soil',.193,'b8c771',1.741,chop=2.1)
        edge=atgrade(shapely.get_coordinates(patch.exterior.segmentize(1.249)),.169)
        m.pipe('Cement',edge,.081,'ddd0b0',n=6)
        lo,bot,hi,top=patch.bounds
        grown=[]
        for x in range(ceil(patch.area*.642)):
            p=vec(un(lo,hi),un(bot,top))
            if not shapely.contains_xy(patch,*p):continue
            g=atgrade(p,.181)
            if rng.random()<.54:
                plant(False,g,'Bahari%d'%rng.randrange(4),un(.693,1.214))
            elif rng.random()<.44:
                plant(False,g,'Shrub%d'%rng.randrange(3),un(.565,1.019))
            elif g[0]>81 and patch.boundary.distance(Point(p))>.581 and all(dist(old-g)>5.45 for old in grown):
                plant(True,g,s=un(.821,1.33))
                grown.append(g)
    for j,t in enumerate([4.62,10.971,21.248,34.434,41.072,57.741,77.886]):
        side=1 if j!=1 else -1
        offset=width(t)+2.613
        axis=degrees(atan2(*riverCurve(t,1)[::-1]))
        if j in (0,1) or side<0:continue
        g=deck(t,side*offset)
        bench(g,axis+180.)
    for t in [8.15,16.357,26.1,36.9,48.72,59.3,69.9]:
        g=deck(t,width(t)+2.83)
        old_light(m,g,4.247)
        scene.block(g,(.145,.145))
        if t<41.:
            scene.light(g+Z*4.18,'ffd6a9',23.,3.741)
            if t in (16.357,36.9):
                p=deck(t-1.166,width(t)+2.773)
                litter_bin(m,p,-101.)
                scene.block(p,(.37,.69),-101.)
    for a in [17.72,21.42,25.12,35.28,38.54]:
        g=deck(a,11.35+(.294 if a<30. else -.314))
        axis=degrees(atan2(*riverCurve(a,1)[::-1]))
        scene.place('RiversideGym',g,at_slope(g,axis-90.),maxD=119.)
        scene.block(g,(.73,.724),axis)
    for t,off,a in [(6.141,2.16,-134.),(16.314,4.34,69.),(9.626,10.85,-82.),
                    (20.,15.5,105.),(25.55,9.747,0.),(29.,4.512,-151.),(39.7,4.71,-64.),(9.05,-4.298,74.)]:
        if abs(off)<3.3:off=3.67
        scene.resident(deck(t,off),a)
    # Step from the north crossing into the alley with the little pavilion.
    for x,y,s in [(49.,76.62,.83),(57.81,75.831,1.131),(69.87,76.243,1.03),(68.44,67.821,1.187),
                  (79.1,75.75,1.214),(87.88,74.33,1.12),(96.14,72.51,.899),(108.62,70.885,1.106),
                  (45.01,106.247,.692),(52.265,94.61,1.023),(62.018,94.741,.92),(73.71,91.73,1.131)]:
        g=atgrade([x,y],.126)
        if masks().distance(Point(x,y))<.929:continue
        plant(True,g,s=s)
        scene.place('TreeBase',g,at_slope(g,0.),1.12,maxD=104.)
    for i,(a,b) in enumerate([(51.34,55.871),(61.072,67.937),(73.211,76.221),(80.4,88.41),(93.276,99.113),(103.857,110.)]):
        for x in np.arange(a,b,1.19):
            y=76.279-max(0.,x-71.)*.129
            p=atgrade([x,y],.119)
            m.box('Cement',p+Z*.213,(1.148,.773,.522),'bab5a2',at_slope(p,-7.2 if x>71. else 0.))
            plant(False,p+Z*.396,'Shrub%d'%rng.randrange(3),.791)
            scene.block(p,(.637,.402),-7.)
    for x,y,t in [(44.,69.88,-7.),(54.29,74.21,180.),(73.34,73.729,166.),(53.74,95.08,162.)]:
        if masks().distance(Point(x,y))>.673:bench(atgrade([x,y],.121),t)
    m.bake(flags=2,maxD=214.)
def ivies(scene):
    from Garden import spray
    rng=seed('wild vine on the stone')
    m=Mesh('Tendrils',scene)
    rand=rng.uniform
    for side in [-1,1]:
        for q in [2.66,7.14,14.41,24.671,32.22,48.91,61.,78.13]:
            u=q+rand(-1.29,1.55)
            length=rand(1.163,3.61)
            maxH=rand(.44,1.49)
            for s in np.arange(u,u+length,.139):
                w=width(s)
                p=deck(s,side*(w+.034))+Z*.141
                x=unit(np.r_[riverCurve(s,1),.0])
                y=np.cross(x,Z)*side
                height=(.67+.29*np.sin(s*3.238)+.233*np.cos(s*1.162))*maxH*rand(.51,1.14)
                path=arr([p,p+y*.176+.096*Z,p+y*.29,p+y*.314-height*Z])
                m.pipe('Timber',path,.008,'4e5b27',n=4)
                for r,j in enumerate(np.arange(-.127,height,.158)):
                    c=p+y*(.257+rand(.043,.127))-Z*j
                    v=unit(y*.182-Z*rand(.184,.41)+x*(1. if r%2 else -1.)*rand(.11,.32))
                    spray(m,c,v,rand(.292,.653),rand(.0,tau),rng.choice(['a4b16e','a1c184','d2d192','88a786']),rng,.087,'Sycamore')
    m.bake(flags=2,maxD=119.)
def main():
    scene=Layout('Darband');rng=seed('Upstream on market day')
    stream(scene,rng);fence(scene);shelter(scene);bank(scene,rng);ivies(scene)
    scene.save()
if __name__=='__main__':main()
