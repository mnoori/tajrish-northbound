"""Eram. Two one-way access lanes with three sculpted canopies, dispatch and a quiet tea kiosk.
Layout follows OSM 537810468 and 1193958978. The precise bays, roofs, clock and route boards are invented.
"""
from District import *
from Souk import *
from Coachwork import coach,wheels,softshadow
from Frontage import ac
oil='134d4c';mint='8adbc4';ink='183239';gold='ebaa37';warm='f1d289';fog='d8dfd6';cement='c9baa6'
def fleet(scene):
    for name,c,h,k,shiny in [('Lime','218365',False,48,False),('Zard','f8bd11',False,52,True),('Saffron','df9507',True,48,False)]:
        m=Mesh(name)
        wb,track=coach(m,c,h,True,k,shiny)
        wheels(m,wb,track);softshadow(m,wb,track)
        scene.tris+=m.save()
def taxi(scene,x,y,yaw,name='Zard',lev=.132):
    c=atgrade([x,y],lev)
    f=rot(yaw)
    h=atgrade([[x,y]+f[:2,i]*.1 for i in range(2)])[:,2]-c[2]+lev
    pitch,roll=np.degrees(np.arctan(h/.1))
    scene.place(name,c,(yaw,pitch,-roll),maxD=202.)
    scene.block(c,(1.961 if name=='Saffron' else 2.226,.937),yaw)
def analog(m,p,r):
    # Brass and dark green enamel with offset hand axes to indicate 20:17 local.
    with m.at(p,0,r):
        m.tube('Metal',-X*.213,X*.004,1.156,oil,72)
        m.disc('White',.012*X,.995,'ffefd5',X,n=80)
        for rad,width,c in [(1.082,.077,brass),(1.012,.025,ink),(.943,.009,brass),(.479,.007,brass)]:
            m.hoop('Metal',.023*X,rad,width,c,X,64,6)
        for i in range(60):
            a=2.*pi*i/60.
            v=.854 if i%5==0 else .899
            m.box('Solid',(.031,-v*sin(a),v*cos(a)),(.027,.044 if i%5==0 else .014,.16 if i%5==0 else .061),ink,(0,0,-degrees(a)))
        for j,a in enumerate([(8.+17./60.)*tau/12.,17.*tau/60.]):
            d=vec(0.,-sin(a),cos(a))
            length=.54 if j==0 else .821
            m.box('EnamelPaint',(.059+.052*j)*X+d*(length*.5-.052),(.036,.085-j*.037,length+.104),ink if j==0 else 'ad3418',(0,0,-degrees(a)))
        m.tube('Metal',X*.109,X*.174,.085,brass,16)
        m.disc('Solid',X*.177,.046,'952413',X,16)
def chay():
    m=Mesh('CafeEram')
    rng=seed('moon')
    m.lathe('PaleStone',O,[(-.588,5.26),(.116,5.26),(.169,5.19),(.193,4.941)],'ebd6ad',n=64)
    m.disc('Pavers',Z*.192,5.101,'c6bda9',n=72)
    m.lathe('Glaze',O,[(.192,4.63),(.884,4.63)],'dbc395',n=92,tex=1.614)
    m.lathe('Timber',O,[(.871,4.664),(.911,4.836),(.979,4.831),(.991,4.66)],'8e6951',n=66)
    m.lathe('Stucco',O,[(2.611,4.676),(3.432,4.758)],'b6d2c7',n=72)
    m.lathe('EnamelPaint',O,[(2.65,4.68),(2.749,4.829),(3.247,4.83),(3.424,5.16),(3.551,5.19)],oil,n=96)
    m.lathe('Metal',O,[(3.545,5.209),(3.634,5.23),(3.689,5.049),(3.73,4.907)],brass,n=84)
    m.lathe('EnamelPaint',O,[(3.703,5.09),(3.806,4.997),(4.172,3.194),(4.366,.36),(4.386,.013)],'286965',n=96)
    m.disc('Solid',Z*2.591,4.658,'563c2d',-Z,64)
    for k in range(16):
        with m.at(O,22.5*k):
            m.pipe('Metal',[(.077,0,4.421),(3.19,0,4.188),(5.11,.0,3.72)],.019,tone(mint,.76),n=7)
            m.box('Timber',(4.428,0,2.603),(.445,1.91,.174),'c8a477')
            pos=vec(4.499,-.892,.972)
            m.tube('Timber',pos,pos+Z*1.743,.078,'916237',n=11)
            m.tube('Metal',pos,pos+Z*.19,.083,brass,12)
            m.tube('Metal',pos+Z*1.458,pos+Z*1.673,.113,brass,12)
            # Each opening sits behind a real shelf and border. Two shop bays open to the park.
            m.rect('Stall',(3.849,0,1.814),1.75,1.85,opacity(W,.371),window(3 if k%3 else 2),right=-Y)
            m.box('Timber',(4.061,0,1.012),(.423,1.71,.145),'b48447')
            m.box('Timber',(4.062,0,1.638),(.433,1.624,.072),'b59a62')
            for i in [-1.,1.]:
                m.box('EnamelPaint',(4.304,i*.837,1.79),(.61,.105,1.613),oil)
            for j in range(7):
                x=-.65+j*.209+rng.uniform(-.021,.021)
                jug(m,(4.142,x,1.676),rng.choice(['312523','e4552c','af9736','a62225','c98432']),rng.uniform(.81,1.33))
            if k not in (7,8,9,10):
                m.rect('ShowWindow',(4.429,0,1.787),1.759,1.682,'8272534e',right=-Y)
                for y in [-.612,-.347,0.,.352,.614]:m.tube('EnamelPaint',(4.511,y,.965),(4.511,y,2.597),.017,oil,6)
            elif k in [7,9]:
                crock(m,(4.68,-.52,.967),.161,rng,k%4)
                crock(m,(4.66,.55,.967),.141,rng,3)
            if k%2==0:
                lamp(m,(4.784,.0,2.682),.193,'ffd59a',True)
                if k%4==0:
                    channel(m,'چای',vec(4.848,.0,3.012),1.32,.385,'ffdc8b',brass,.04,'Light')
                else:
                    channel(m,'قهوه',vec(4.848,.0,3.012),1.482,.378,'fdf5dd',brass,.037,'Sign')
            else:
                for i in range(3):m.disc('Metal',(4.869,.243*(i-1),2.989),.045 if i!=1 else .068,brass,X,8)
    m.tube('EnamelPaint',Z*3.83,Z*5.893,1.104,oil,8)
    for a in [0.,90.,180.,270.]:
        with m.at(O,a+6.):
            analog(m,vec(1.096,0,5.384),.893)
    m.lathe('EnamelPaint',O,[(6.387,1.447),(6.491,1.52),(6.547,1.444),(6.988,.245),(7.034,.127)],'167c76',n=8)
    m.ball('Metal',Z*7.08,(.161,.161,.256),gold,n=14)
    m.tube('Chrome',Z*7.261,Z*7.902,.016,brass,n=9)
    m.hoop('Metal',Z*7.792,.264,.023,brass,X,30,6)
    m.disc('EnamelPaint',Z*7.792,.138,gold,X,12)
    return m
routes=[('ولنجک','VELENJAK'),('بام تهران','BAM'),('دربند','DARBAND'),('ونک','VANAK'),('نیاوران','NIAVARAN'),('تجریش','TAJRISH')]
def cover(m,n):
    routestr,english=routes[n]
    h=3.008
    co=['166d6b','0b5668','115363','237a68','145266','1b6a6c'][n]
    # Shallow vaulted roofing. Local X is the length along the line of cars.
    v=np.linspace(-1.,1.,53)
    t=np.linspace(-4.518,4.518,49)
    U,V=np.meshgrid(t,v)
    Q=np.stack([U,V*1.786,h+.637*(1.-V*V)+.017*np.sin(2*pi*U/.199)],axis=2)
    m.grid('Canvas',Q,co)
    m.grid('Canvas',Q-Z*.035,tone(co,1.384),flip=True)
    for side in [-1.,1.]:
        for x in (-4.476,.0,4.474):
            y=side*1.482
            g=vec(x,y,-.318)
            m.tube('EnamelPaint',g,g+Z*3.537,.071,oil,n=10)
            m.tube('Metal',g,g+Z*.835,.086,zinc,n=10)
            m.tube('Metal',g+Z*.828,g+Z*.894,.088,gold,n=10)
            m.tube('Metal',g+Z*2.997,vec(x,.617*side,h+.48),.038,brass,n=7)
        m.tube('EnamelPaint',(-4.55,side*1.755,h),(4.56,side*1.755,h),.059,'dcb55c',n=9)
        m.tube('White',(-4.51,side*1.628,h-.043),(4.516,side*1.628,h-.043),.018,'fff3dd',n=7)
    for x in t[::8]:
        p=arr([x*X+1.796*Y*q+Z*(h-.042+.637*(1-q*q)) for q in v[::2]])
        m.pipe('EnamelPaint',p,.047,'d2d4be',n=7)
    m.tube('EnamelPaint',(-4.524,0.,3.559),(4.524,0.,3.559),.047,zinc,n=7)
    for x in [-2.456,1.863]:
        m.box('White',(x,0,3.404),(2.252,.123,.084),ivory)
    for side in (-1.,1.):
        with m.at((4.491*side,0.,0.),0. if side==1 else 180.):
            m.bevel('EnamelPaint',(.011,.0,2.89),(.134,3.056,.66),.058,co)
            m.box('Metal',(.085,0,3.152),(.016,2.969,.024),brass)
            m.box('Metal',(.085,0,2.589),(.016,2.984,.024),brass)
            channel(m,routestr,vec(.09,-.572,2.876),1.475,.407,'fdeac3',brass,.025,'White')
            channel(m,english,vec(.091,.827,2.891),1.182,.206,'ffe6ac',brass,.019,'White',False,770,44)
            m.box('Metal',(.127,.236,2.912),(.016,.014,.344),brass)
    for x in [-2.122,2.122]:
        for s in [-1.,1.]:
            with m.at((x,s*1.38,2.985),s*90.):
                m.box('EnamelPaint',(.056,0.,0.),(.086,2.11,.532),oil)
                label(m,43,vec(.102,0,0),2.078,.498,-Y)
    return m
def steelbench():
    m=Mesh('QueueBench')
    for z in [.136,.406]:
        m.tube('Metal',(-1.19,0,z),(1.19,0,z),.038,'717d7a',9)
    for x in [-1.063,1.063]:
        m.box('EnamelPaint',(x,0,.247),(.094,.075,.497),oil)
        m.box('Metal',(x,0,.04),(.159,.471,.081),iron)
        m.tube('Metal',(x,-.253,.434),(x,.238,.434),.021,zinc,7)
    for i in range(4):
        x=-.857+.569*i
        with m.at((x,0,.0)):
            m.bevel('EnamelPaint',(0,0,.458),(.513,.487,.062),.029,'8badae')
            m.bevel('EnamelPaint',(0,.24,.706),(.523,.068,.47),.033,'69979d',(0,0,9.3))
            for k in np.arange(-.197,.21,.044):
                m.box('Metal',(k,.2,.703),(.012,.009,.391),oil,(0,0,9.3))
            m.box('Metal',(0,.284,.913),(.432,.069,.021),zinc)
    return m
def nametag():
    m=Mesh('EramGate')
    for y in [-4.971,4.971]:
        g=vec(.0,y,-.376)
        m.tube('EnamelPaint',g,g+5.62*Z,.129,oil,n=16)
        m.tube('Cement',g,g+Z*1.059,.228,cement,n=8)
        m.tube('Metal',g+Z*4.031,g+Z*4.187,.147,brass,n=11)
        m.tube('Metal',g+Z*4.916,g+Z*5.093,.148,brass,n=11)
        m.tube('Metal',g+Z*3.712,vec(0.,y*.627,4.832),.049,'cdb17c',n=7)
    for h in [4.187,5.032]:
        m.tube('Metal',(0,-4.994,h),(0,4.994,h),.068,oil,12)
    m.bevel('EnamelPaint',(.0,.0,4.581),(.347,8.742,1.558),.143,oil)
    m.bevel('EnamelPaint',(.193,0.,4.582),(.111,8.514,1.354),.051,'115563')
    for k in [-1,1]:
        for z in [3.971,5.185]:
            m.box('Metal',(.264,k*2.064,z),(.041,4.187,.043),gold)
        label(m,44,vec(.264,k*3.269,4.575),1.472,.535,-Y,backlit=False)
    channel(m,'پایانه تاکسی ارم',vec(.264,0.,4.746),4.357,.629,'fcebd1',brass,.074,'Sign')
    channel(m,'ERAM TAXI TERMINAL',vec(.264,0.,4.194),3.727,.19,'ffc955',brass,.038,'Light',False,740,151)
    return m
def shelters(scene,rng):
    # Safe curb lane. Y axis is transverse, and +X recedes toward the Alborz.
    for i in range(6):
        m=Mesh('EramRoof%d'%i)
        scene.tris+=cover(m,i).save()
    scene.tris+=steelbench().save()
    def put(i,x,y,az,chairs=True):
        p=atgrade([x,y],.119)
        r=rot(az);slope=degrees(atan((altitude(x+4.5*r[0,0],y+4.5*r[1,0])-altitude(x-4.5*r[0,0],y-4.5*r[1,0]))/9.))
        scene.place('EramRoof%d'%i,p,(az,slope,0.),maxD=236.)
        for a in [-4.48,0.,4.48]:
            for dy in [-1.48,1.48]:
                scene.block(p+r@vec(a,dy,0.),(.071,.071),az)
        scene.light(p+2.875*Z,'ffcf98',62.,4.379)
        if chairs:
            for a in [-2.25,2.25]:
                seat=p+r@vec(a,.99,.0)
                seat=atgrade(seat,.127)
                scene.place('QueueBench',seat,(az,slope,0.),maxD=93.)
                scene.block(seat,(1.141,.316),az)
            for j in range(3):
                q=p+r@vec((j-1)*3.157+rng.uniform(-.656,.53),rng.uniform(-.964,.05),0.)
                scene.resident(atgrade(q,.119),az+rng.uniform(131.,274.))
    put(0,47.414,32.11,-2.)
    put(1,56.556,31.713,-3.43)
    put(2,66.008,30.623,-9.57)
    put(3,76.167,28.943,-10.11)
    put(4,44.44,6.967,-9.12)
    put(5,53.693,5.525,-9.12)
    for i in range(3):
        put((i+2)%6,86.+9.35*i,27.-2.087*i,-12.7,False)
    gate=atgrade([40.17,32.104],.12)
    scene.tris+=nametag().save()
    scene.place('EramGate',gate,176.,maxD=244.)
    for j in (-1,1):scene.block(gate+rot(176)[:,1]*(j*4.97),(.229,.226))
def lanes(scene,rng):
    m=Mesh('EramPaving',scene)
    # Mark the two cadastral surfaces. A thin oil-stained taxi bay beyond the passengers.
    area=Polygon(ways[1193958978][0]).buffer(-.241)
    carpark=Polygon(ways[537810468][0])
    shape=area.union(carpark)
    floorface(m,shape,'Tar',.129,'f2e7da',3.89,chop=3.51)
    access=Polygon([[39.0,-3.57],[40.32,14.07],[66.43,9.02],[64.17,-8.11]])
    for start,end in [(vec(40.63,7.51),vec(61.39,4.33)),(vec(41.7,32.406),vec(60.57,31.63)),(vec(60.57,31.63),vec(112.33,21.086))]:
        line=LineString([start,end]).buffer(1.865,cap_style='flat',join_style='round')
        line=line.intersection(shape)
        if line.area<.05:continue
        for o in shapely.get_parts(line):
            floorface(m,o,'Pavers',.148,'f3dfbb',2.51,chop=3.)
    def boundary(p,q,width=.057,c='edce92'):
        line=LineString([p,q]).buffer(width,cap_style='flat')
        floorface(m,line,'Stripe',.142,c,1.91,chop=3.)
    for p in [vec(42.482,-1.517),vec(45.412,15.1)]:
        direction=unit(vec(1.,-.155))
        transverse=unit(vec(.155,1.))
        side=1. if p[1]<0. else -1.
        for k in range(13):
            q=p+direction*(2.567*k)
            if k not in ([8,10,11] if side>0 else [1,7,11]):
                taxi(scene,*q,degrees(atan2(direction[1],direction[0]))+side*90.+rng.uniform(-2.3,2.3),rng.choice(['Citrus','Lime','Zard','Saffron','Zard','Citrus']),.145)
            for j in range(1+int(k==12)):
                a=q+direction*(j-.5)*2.567
                boundary(a-2.48*transverse,a+2.48*transverse,.049,'fcedbd')
        boundary(p-direction*1.284+side*transverse*2.74,p+direction*(12.5*2.567)+side*transverse*2.74,.061)
    # The non-public part of the depot climbs with the road profile.
    for j in range(14):
        x=78.+j*5.845
        if j in (5,8,10):continue
        for sign in [-1,1]:
            y=28.4-(x-78.)*.194+sign*3.58
            taxi(scene,x,y,(-11.54 if sign==1 else 168.46)+rng.uniform(-3.2,2.1),rng.choice(['Citrus','Zard','Lime']),.144)
    for x,y,u in [(54.1,19.122,83.6),(54.51,36.247,139.),(47.517,36.17,-154.),(46.15,36.039,37.),(39.877,30.77,-71.),(41.392,17.606,157.)]:
        scene.resident(atgrade([x,y],.131),u)
    for y in [28.412,35.72]:
        for x in np.arange(39.516,54.8,1.74):
            q=atgrade([x,y-(x-40.)*.055],.122)
            m.tube('EnamelPaint',q,q+Z*.667,.062,oil,8)
            m.tube('Metal',q+.465*Z,q+.582*Z,.066,gold,9)
            m.ball('Metal',q+Z*.674,(.067,.067,.043),gold,n=8,v=4)
            scene.block(q,(.067,.065))
    m.bake(flags=2,maxD=234.)
def coffee(scene,rng):
    # Circular footprint OSM 596637312. The facade, commerce and clock are our design.
    p=atgrade([53.493,55.891],.103)
    scene.tris+=chay().save()
    scene.place('CafeEram',p,0,maxD=279.)
    for a in samples(28)[:-1]:
        scene.block(p+polar(a,4.499),(.4,.56),degrees(a))
    for a in np.arange(-.75,.9,.27)+pi:
        q=p+polar(a,rng.uniform(5.77,6.22))
        scene.resident(atgrade(q,.124),degrees(a)+180+rng.uniform(-41.,25.))
    for d in range(6):
        a=pi*2*d/6
        scene.light(p+polar(a,4.94,2.149),'ffc675',64.,4.02)
    for x,y,t in [(42.836,61.663,-127.),(45.657,50.191,167.),(46.796,49.821,33.),(43.005,65.723,-22.),(44.152,65.159,151.),(43.32,56.04,12.)]:
        scene.resident(atgrade([x,y],.116),t)
def garden(scene,rng):
    f=Mesh('EramTerrace',scene)
    pts=[(46.348,53.881,.753),(45.85,61.09,.771),(50.713,63.887,.822),(61.1,50.305,1.021),(57.29,47.731,.779),
         (64.572,59.559,1.17),(68.82,48.878,.899),(74.,55.763,1.213),(44.426,46.632,.815),(42.23,15.886,.83),
         (48.412,73.694,1.047),(43.16,66.912,1.116),(38.395,13.225,.73),(65.,-4.814,.81),(74.,13.,1.176)]
    for x,y,s in pts:
        p=atgrade([x,y],.123)
        scene.place('Chenar%02d'%rng.randrange(8),p,rng.randrange(360),s=s,maxD=214.)
        scene.place('TreeBase',p,90.,s=1.239,maxD=112.)
        scene.block(p,(.445,.434))
    def border(p,q):
        p,q=arr(p),arr(q)
        d=dist(q-p)
        length=ceil(d/1.65)
        for t in range(length):
            u=atgrade(p+(q-p)*t/length,.118)
            v=atgrade(p+(q-p)*(t+1)/length,.118)
            yaw=degrees(atan2(*(v-u)[[1,0]]));slope=degrees(atan2((v-u)[2],dist((v-u)[:2])))
            mid=(u+v)*.5
            f.box('PaleStone',mid+.166*Z,(dist(u-v)+.003,.973,.442),'c2bcaa',(yaw,slope,0.))
            f.box('Cement',mid+.398*Z,(dist(u-v)+.004,1.023,.125),'b2ac9a',(yaw,slope,0.))
            scene.block(mid,(dist(v-u)*.51,.513),yaw)
            for j in [-.23,.23]:
                scene.place('Shrub%d'%rng.randrange(3),mid+(v-u)*j+.42*Z,rng.randrange(360),(.73,.711,.891),maxD=117.)
    border((62.,64.42),(77.632,59.8))
    border((58.45,67.124),(45.513,70.628))
    border((46.1,45.74),(65.361,45.58))
    border((78.,45.3),(96.453,40.827))
    border((34.481,3.058),(35.561,9.475))
    border((43.232,-6.34),(68.032,-9.588))
    for a,b in [([44.,47.673],[60.33,47.816]),([43.23,68.308],[59.,65.021]),([35.906,6.823],[73.477,1.476])]:
        div=ceil(dist(arr(b)-arr(a))/9.5)
        q=atgrade(np.linspace(a,b,div+1),.122)
        for k,p in enumerate(q):
            f.tube('Metal',p,p+Z*5.217,.041,'54493b',n=6)
            scene.block(p,(.052,.052))
            if k:festoon(f,q[k-1]+Z*5.119,p+Z*5.119,.71,rng,k%2==0)
    f.bake(flags=2,maxD=152.)
def build():
    scene=Layout('Eram')
    rng=seed('Tajrish above the taxis')
    fleet(scene)
    shelters(scene,rng);lanes(scene,rng)
    coffee(scene,rng);garden(scene,rng)
    scene.save()
if __name__=='__main__':build()
