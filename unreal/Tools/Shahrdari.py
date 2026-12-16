"""The commercial opening of Shahrdari. Units are metres.
The chemist's footprint is 1247128304. The colour bands, rooftop display,
pedestrian crossing and garden sign are interpreted from street photography.
Unsurveyed dimensions (bridge, stalls and ads) are design choices.
"""
from West import *
from Souk import festoon
from Frontage import balcony
from Relief import channel
slate='3b4444';ivory='f5e8d0';smoke='818387';board='ece4ce';blue='125695';sea='0a6b62';maroon='962624'
def pylon(m,p):
    with m.at(p):
        m.box('Metal',O,(.861,.112,.092),slate)
        m.tube('Metal',X*.07-Z*.67,X*.386,.036,'4c4340',7)
        with m.at(X*.683, (0.,-21.,0.)):
            m.box('Metal',O,(.352,.621,.121),slate)
            m.box('Light',Z*-.062,(.287,.525,.028),'ffe0ad75')
            for y in [-.2,0.,.2]:m.box('Metal',vec(0.,y,.075),(.297,.026,.062),iron)
def display(m,width,h,kind,nb):
    # Both displays use the same print stock. All typography is shaped separately.
    m.box('Metal',(-.122,0,0),(.237,width+.188,h+.173),'5a534a')
    m.box('EnamelPaint',(-.035,0,0),(.095,width+.063,h+.061),'b9b3a0')
    m.rect('ScreenPrint',(.013,0,0),width,h,'fff7e7de',(.003,.5*kind+.008,.994,.484),right=-Y)
    if kind==0:
        channel(m,'آلبالو',vec(.025,-width*.335,.207*h),width*.174,h*.376,'fff3c8',ivory,0.,'Light')
        channel(m,'یه جرعه تابستون',vec(.024,-width*.056,0.),width*.327,h*.442,'fff6e8',ivory,0.,'Sign',w=890)
        channel(m,'آبمیوه طبیعی',vec(.023,-width*.334,-.239*h),width*.173,h*.168,'ffebb3',ivory,0.,'Sign',w=630)
        m.box('EnamelPaint',(.023,-.236*width,0.),(.017,.006*width,h*.613),'ffedcd')
    else:
        channel(m,'پسته و زعفران',vec(.024,.157*width,.109*h),width*.529,h*.405,'ffdf92',ivory,0.,'Light',w=822)
        channel(m,'از رفسنجان تا شمیران',vec(.024,.159*width,-.239*h),width*.531,h*.181,'fff0cc',ivory,0.,'Sign',w=620)
    for y in np.linspace(-width*.5,width*.5,nb+1):m.box('Metal',(-.26,y,.0),(.134,.147,h+.23),iron)
    for y in np.linspace(-width*.423,width*.423,nb):pylon(m,vec(.26,y,h*.5+.129))
def whiteplus(m,w):
    for a,b in [(w*.91,w*.33),(w*.33,w*.91)]:
        m.box('EnamelPaint',O,(.157,a+.074,b+.074),'175338')
        m.box('Light',(.084,0,0),(.033,a,b),'76ff97a5')
def pharmacy(scene,rng):
    m=Mesh('Pharmacy',scene)
    poly=outline(1247128304,.17)
    pts=arr(poly.exterior.coords)
    z=altitude(-21.,130.)+.119
    top=z+17.433
    wallRim(m,poly,top,z-2.,'Cement','a79986',.38)
    for a,b in zip(pts,pts[1:]):
        w,yaw=facing(a,b)
        center=np.r_[.5*(a+b),z]
        west=-125.<yaw<-60.
        street=west or yaw>168 or yaw< -126.
        with m.at(center,yaw,vec(.368 if yaw<-136. else 1.,1.,1.)):
            for y in (-1,1):m.box('PaleStone',(.225,y*(w*.5-.103),9.022),(.63,.275,17.479),'e8d6b3')
            # Each floor has steel sash windows divided into six slim bays on the narrow face.
            for k,h in enumerate((5.961,9.112,12.263,15.414)):
                warm='ffd9af' if rng.random()<.269 else 'a4b2bb'
                N=max(3,int(w/1.37))
                span=(w-.523)/N
                m.box('Metal',(.047,0,h),(.138,w-.203,2.294),slate)
                for j in range(N):
                    y=(j-(N-1)*.5)*span
                    with m.at((0.,y,h),90.):
                        apartment_window(m,(0,-.122,0.),span-.015,2.021,rng.randrange(16),warm,rng.uniform(.063,.283))
                    m.box('Metal',(.143,y+span*.5,h),(.138,.042,2.152),'c4bda9')
                    m.box('Metal',(.162,y,h+.562),(.127,span,.062),'675f49')
                    if k>0 and (k*7+j*2)%9==1:
                        with m.at((0.,y,h-1.627),90.):ac(m,0.,.161,.763,rng)
                if west and k in (1,2):
                    w0=w-.71
                    m.box('EnamelPaint',(.186,0,h-.061),(.067,w0,1.823),'f0bd32' if k==1 else 'e8b932')
                    channel(m,'آموزشگاه زبان' if k==2 else 'کلاس‌های تابستانی',vec(.233,.0,h+.184),w0-.39,1.023,'342822','755a39',.015,'EnamelPaint')
                    for y in [-w0*.286,w0*.286]:
                        channel(m,'ثبت نام' if y<0 else 'طبقه دوم',vec(.233,y,h-.584),w0*.355,.318,maroon,'755a39',0.,'EnamelPaint')
                    for y in np.linspace(-.5*w0,.5*w0,N+1):
                        m.box('Metal',(.252,y,h-.08),(.062,.041,1.852),'a78345')
                if street and k==0:
                    m.box('EnamelPaint',(.282,0,h-.237),(.235,w-.364,.987),'287655')
                    channel(m,'آزمایشگاه شمیران' if west else 'ساختمان پزشکان',vec(.414,0,h-.192),w-.881,.575,'fff6db','77725e',.039,'Light')
                m.box('PaleStone',(.214,0,h-1.187),(.807,w+.043,.253),'f4e6ce')
            if west or street or (yaw<6. and yaw>-70.):
                m.box('PaleStone',(.415,0,-.106),(1.1,w,.346),'bba98e')
                m.box('Cement',(.547,0,2.973),(1.312,w,.183),'a9987c')
                m.box('EnamelPaint',(.532,0,3.639),(1.323,w+.018,1.229),blue)
                m.box('Light',(.945,0,2.851),(.172,w-.111,.058),'ffffd0bf')
                for j in [-1,1]:m.box('Metal',(.484,.5*j*(w-.188),1.65),(1.02,.194,3.476),'414344')
                for j in range(3):
                    offset=(j-1)*(w-.331)/3.
                    m.rect('Counter',(.044,offset,1.636),(w-.327)/3.,2.524,'e6ecefa3',(.006+(1-j)*.162,.009,.162,.483),right=-Y)
                    if j!=1:
                        for l in range(4):
                            level=.617+l*.463
                            m.box('EnamelPaint',(.466,offset,level),(.38,(w-.47)/3.,.047),'d8cead')
                            N=max(2,int(w/.583))
                            for t in range(N):
                                h=.211+rng.uniform(-.056,.101)
                                d=vec(.481,offset+((t+.5)/N-.5)*(w-.635)/3.,level+h*.5+.021)
                                m.box('EnamelPaint',d,(.236,(w-.706)/N*.272,h),rng.choice(['dcd4c6','d5d7c3','9fa8a2','e4e5db']))
                                m.box('EnamelPaint',d+X*.12-Z*h*.226,(.017,(w-.61)/N*.245,h*.27),rng.choice([teal,blue,maroon,'e9a633']))
                    m.rect('ShowWindow',(.757,offset,1.523),(w-.34)/3.,2.671,'a2cdee61',right=-Y)
                for y in np.linspace((.482-w)*.5,(w-.482)*.5,7):
                    m.box('Metal',(.781,y,1.527),(.089,.071,2.832),'d0cec0')
                for h in [.221,2.254,2.791]:m.box('Metal',(.809,0,h),(.096,w-.366,.074),'d6c8ba')
                if w>=5.7:
                    with m.at((1.22,w*.402,3.603)):whiteplus(m,.994)
                    channel(m,'داروخانه میدان تجریش',vec(1.205,-w*.071,3.702),w*.739,.798,'ffe98c','c29f55',.081,'Light')
                else:channel(m,'داروخانه',vec(1.214,0.,3.697),w*.872,.784,'ffdc89','bdad47',.05,'Light')
                scene.block(m.point(vec(.444,0.,0.)),(.462,w*.5),yaw)
                scene.light(m.point(vec(1.41,0.,2.498)),'ffedc3',38.,3.87)
            if west:
                with m.at((.245,0,19.652)):display(m,w+.315,3.011,1,5)
                for y in np.linspace(-w*.462,w*.462,5):
                    m.tube('Metal',vec(-.244,y,17.413),vec(-.244,y,21.093),.077,iron,n=7)
                    m.tube('Metal',vec(-2.869,y,17.436),vec(-.244,y,20.47),.077,slate,n=7)
    for h in [4.42,7.571,10.722,13.873,17.024]:
        stoneband(m,poly,z+h,.353,1.109,'deceb2')
        stoneband(m,poly,z+h+.524,.487,.145,'d2c4ad')
        stoneband(m,poly,z+h-.456,.399,.095,'b3a596')
    stoneband(m,poly,top+.317,.414,.333,'f6e7c8')
    roof_set(m,poly,top+.429,rng)
    m.bake(flags=2,maxD=370.)
def plaque(scene):
    m=Mesh('TajrishName',scene)
    # Blue and white hanging panel, clipped corners with two cast ornaments at the top.
    p=vec(-8.04,78.042,.119)
    yaw=172.
    cobalt='094381';white='faf5e9'
    with m.at(p,yaw):
        for s in [-1,1]:
            x=Y*(s*1.617)
            m.lathe('EnamelPaint',x,[(-.157,.131),(.074,.131),(.099,.098),(.172,.103),(.391,.067),(.43,.078),(.55,.072),(.62,.053),(2.837,.051),(2.9,.077),(2.941,.047)],cobalt,n=14)
            m.ball('EnamelPaint',x+Z*2.98,.077,cobalt,n=12)
            for h in [.631,.681,2.859]:
                m.hoop('Metal',x+Z*h,.058,.011,'e0bf81',n=14,sides=6)
            hs=np.linspace(-.263*pi,1.802*pi,39)
            radius=np.linspace(.38,.056,len(hs))
            curl=Y*s*(radius[:,None]*np.cos(hs[:,None])+1.232)+Z*(radius[:,None]*np.sin(hs[:,None])+2.958)
            m.pipe('EnamelPaint',curl,.031,cobalt,n=7)
            m.ball('Metal',curl[-1],.043,'e3ba78',n=8)
        for h in [1.59,2.516]:m.box('EnamelPaint',(0.,0.,h),(.079,3.19,.047),cobalt)
        pts=arr([(-1.573,-.393),(-1.32,-.631),(1.32,-.631),(1.574,-.393),(1.574,.393),(1.32,.631),(-1.32,.631),(-1.573,.393)])
        with m.at(Z*2.064):
            path=np.c_[np.zeros((8,)),pts]
            def cover(x,sy,sz,col,mat='EnamelPaint'):
                q=path*vec(1.,sy,sz)+x*X
                f=[[0,k,k+1] for k in range(1,len(q)-1)]
                m.raw(mat,q,arr(f).astype(int),col,X,q[:,1:])
            for x,sy,sz,c in [(.089,1.,1.,cobalt),(.092,.968,.922,white),(.096,.94,.86,cobalt),(.098,.93,.83,white)]:
                cover(x,sy,sz,c)
                with m.at(O,180.):cover(x,sy,sz,c)
            m.grid('Metal',[np.vstack([path,path[0]])-X*.087,np.vstack([path,path[0]])+X*.087],cobalt)
            for d in [0.,180.]:
                with m.at(O,d):
                    channel(m,'میدان تجریش',vec(.105,-.133,.198),2.333,.471,'113680',cobalt,.007,'EnamelPaint',w=890)
                    channel(m,'TAJRISH SQ.',vec(.105,-.106,-.222),2.381,.303,'17377b',cobalt,.006,'EnamelPaint',False,w=833,spacing=95)
                    m.hoop('EnamelPaint',vec(.116,1.188,.071),.174,.017,cobalt,axis=X,n=16,sides=5)
                    for s in [-1,1]:
                        m.tube('EnamelPaint',vec(.122,1.188+s*.097,.128),vec(.123,1.188,.04),.021,cobalt,n=6)
                    m.tube('EnamelPaint',vec(.123,1.188,-.073),vec(.123,1.188,.044),.025,cobalt,n=6)
        m.tube('EnamelPaint',vec(.0,-1.619,2.796),vec(0.,1.621,2.795),.044,cobalt,7)
        m.box('EnamelPaint',(0.,.0,2.933),(.24,1.717,.109),cobalt)
        m.box('Light',(.022,.0,2.883),(.18,1.538,.021),'ffe6c76d')
        scene.block(p,(.148,1.687),yaw)
        scene.light(m.point((.623,0.,2.962)),'ebefee',29.,3.58)
    m.bake(flags=2,maxD=167.)
def litter_bin(m,p,yaw):
    with m.at(p,yaw):
        for i,c in enumerate(['e2ac31','268772']):
            z=vec(.0,-.297+.594*i,.0)
            m.bevel('EnamelPaint',z+Z*.556,(.444,.496,.713),.061,c)
            m.bevel('EnamelPaint',z+Z*.858,(.472,.504,.276),.057,tone(c,.762))
            m.box('Solid',z+vec(.237,0,.838),(.016,.398,.172),'282821')
            for y in [-.13,-.067,.0,.067,.13]:
                m.box('Metal',z+vec(.219,y,.452),(.012,.011,.331),'4e634f')
        for k in [-1,0,1]:m.box('Metal',vec(.0,k*.59,.59),(.089,.076,1.231),slate)
        m.bevel('Metal',(.0,.0,1.133),(.621,1.32,.122),.047,'57695f')
def old_light(m,p,z=4.71):
    with m.at(p):
        m.lathe('EnamelPaint',O,[(-.081,.194),(.189,.194),(.281,.133),(.644,.107),(.673,.138),(.747,.12),(.854,.078),(z-.544,.069),(z-.433,.111),(z-.377,.078),(z-.312,.161)],'384043',n=12)
        for h in [.717,.791,z-.41]:m.hoop('Metal',Z*h,.11,.018,brass,n=12,sides=6)
        m.ball('Light',Z*(z-.134),(.23,.23,.247),'ffe7bc9b',n=15)
        m.lathe('Metal',Z*z,[(.011,.23),(.136,.173),(.251,.054),(.381,.021)],'393b38',n=14)
        for a in samples(4)[:-1]:
            m.pipe('Metal',arr([Z*(z-.315)+polar(a,.147),Z*(z-.145)+polar(a,.238),Z*(z+.069)+polar(a,.197)]),.012,slate,n=6)
def frontage(scene,rng):
    # Local ground-facing edges. Preserve the widening on the approach to Fanakhosro.
    for k,stories,edges,col,variant,key in [
        (1247128303,3,[0,3],'c7b793',1,1),
        (595218166,1,[6,7],'e3ccb0',0,7),
        (595218167,3,[4,5],'dbc19e',0,11),
        (595218117,3,[3,0],'b9b9a7',1,8),
        (595218163,1,[0],'c4b899',0,3),
        (595218155,2,[0,1],'bfada1',0,11),
        (596637317,0,[0,7,8],'dec299',0,5),
        (596637316,1,[3,4,5],'e1c39f',0,10),
        (596637305,1,[3],'d2bd9f',0,4),
        (596637307,2,[3],'d2be9d',2,8)]:
        precinct(scene,'Arcade'+str(k),outline(k),stories,rng,edges,hue=col,clad=variant,key=key,hero=True)
    precinct(scene,'ArcadeRow',outline(595218165).convex_hull,1,rng,[4,5,6],hue='c8c3b6',clad=0,key=1)
    # The old single-storey shop run is irregular, turning on a 2.5 m chamfer.
    old=Polygon([(-12.184,127.419),(-11.83,123.842),(-9.689,121.241),(-6.712,120.218),(2.693,118.912),(9.732,120.103),(16.173,123.302),(22.924,127.526),(21.619,129.249),(8.118,126.884),(-5.211,126.301)])
    old=orient(old.simplify(.491),sign=-1.)
    m=Mesh('Esplanade',scene)
    wallRim(m,old,4.48,-.691,'Ochre','c6996a',.546)
    stoneband(m,old,4.651,.183,.546,'dbc6ab')
    stoneband(m,old,4.965,.251,.11,'9b866e')
    pts=arr(old.exterior.coords)
    idx=0
    for a,b in zip(pts,pts[1:]):
        w,angle=facing(a,b)
        if w<2.011 or angle>13. and angle<150.:continue
        count=max(1,round(w/3.675))
        for j in range(count):
            q=atgrade(lerp(a,b,(j+.5)/count),.121)
            with m.at(q,angle):
                merch(m,w/count,[14,10,12,4,7,16,11,19,30,29,5,1][idx%12],rng)
                if idx==2:
                    m.rect('Counter',(.169,0.,1.687),w/count-.159,2.615,'ffe2c4bd',window(1),right=-Y)
                    m.box('EnamelPaint',(1.343,0.,3.674),(.111,w/count-.136,1.083),'3d2823')
                    channel(m,'طلا و جواهر',vec(1.403,.0,3.668),w/count-.471,.642,'efc988','87654b',.047,'Light')
                scene.block(m.point([.672,.0,.0]),(.671,w*.499/count),angle)
                if idx%3==0:scene.light(m.point([1.74,.0,2.591]),'ffe3a3',34.,3.72)
                idx+=1
    # Raised exhaust ducts and roof signs.
    for x,y,z,c in [(-5.41,123.94,6.15,'8aa2a4'),(4.712,123.11,5.962,'a4a59e'),(16.026,126.79,5.936,'aed2cd')]:
        m.box('Metal',(x,y,5.096),(1.24,1.151,1.44),'6e6861')
        m.box('EnamelPaint',(x,y,z),(1.137,.987,1.16),c)
        for yaw in [0.,90.,180.,270.]:
            with m.at([x,y,z],yaw):
                m.box('Shutter',(.569,0.,0.),(.092,.898,.807),c)
    with m.at((-1.981,119.325,5.965),-96.5):
        m.box('Metal',O,(.128,6.394,1.34),'773737')
        channel(m,'شیرینی فروشی',vec(.083,.0,.0),5.971,.949,'ffebcb','aa6655',.076,'Light')
        for y in np.linspace(-2.96,2.96,5):
            m.box('Metal',(-.176,y,-.967),(.111,.117,3.01),slate)
            m.tube('Metal',vec(-.161,y,.341),vec(-1.741,y,-1.251),.06,iron,n=6)
    m.bake(flags=2,maxD=261.)
def furnishings(scene,rng):
    m=Mesh('ShahrdariStreet',scene)
    for name,side,spans in [('TownHall',1,[(28.1,37.),(40.6,48.865),(72.144,79.289)]),
                           ('FromQods',-1,[(22.93,34.18),(37.854,47.14),(67.752,85.34)]),
                           ('Fanakhosro',1,[(18.1,29.77),(35.184,45.712)]),
                           ('Googel',-1,[(14.799,21.786),(29.98,34.72)])]:
        for a,b in spans:
            def loc(station,d=.722):
                p,r=axis(name,station,(trace(name)[1]+d)*side)
                return atgrade(p,.121),r[0]
            centers=round((b-a)/1.678)
            path=[loc(v)[0] for v in np.linspace(a,b,centers+1)]
            for j,(x,y) in enumerate(zip(path,path[1:])):
                t=degrees(atan2((y-x)[1],(y-x)[0]));p=.5*(x+y);u=dist(x-y)
                with m.at(p,t):
                    m.box('Cement',(.0,.0,-.09),(u+.014,.247,.328),'e6dfcb' if j%2==1 else '518474')
                    m.pipe('EnamelPaint',arr([[-.498*u,.0,-.041],[-.498*u,.0,.684],[-.451*u,.0,.839],[-.391*u,.0,.901],[.391*u,.0,.901],[.451*u,.0,.839],[.498*u,.0,.684],[.498*u,.0,-.041]]),.039,'ede8d1',n=7)
                    m.box('EnamelPaint',(.0,.0,.241),(u,.047,.063),'c8d5ce')
                    for t0 in [-1,0,1]:
                        m.hoop('EnamelPaint',vec(t0*u*.275,.0,.573),min(.177,u*.118),.019,'658f85',axis=Y,n=13,sides=5)
                    if j%2==0:m.ball('EnamelPaint',vec(.498*u,.0,.749),.075,'cab993',n=7)
                scene.block(p,(u*.5,.089),t)
    for p in [(7.901,105.781),(11.674,111.21),(-10.041,108.67),(-18.414,121.778),(-49.625,106.736),(-42.738,99.571),(-62.834,110.354),(-68.676,99.79),(-15.671,63.26),(-2.2,80.771)]:
        a=atgrade(p,.117)
        old_light(m,a,4.779)
        scene.block(a,(.172,.172))
        if p[1]<119.:scene.light(a+Z*4.337,'ffd394',103.,6.17)
    for x,y,yaw in [(6.812,106.62,60.),(-15.24,112.75,-39.),(-41.877,100.768,124.73),(-68.141,98.818,-138.)]:
        p=atgrade([x,y],.117)
        litter_bin(m,p,yaw)
        scene.block(p,(.31,.681),yaw)
    for x,y,t in [(-9.384,110.107,134.),(9.97,110.76,29.),(-46.938,104.361,117.9),(-59.914,96.717,175.61)]:
        p=atgrade([x,y],.124)
        scene.place('SeatMahalle',p,t,maxD=122.)
        scene.block(p,(1.04,.32),t)
    for a,b in [((-3.94,103.491),(5.181,108.137)),((-8.477,109.19),(-15.622,116.995)),((-50.294,107.513),(-57.557,116.133)),((-60.97,97.142),(-68.93,95.571))]:
        curb(m,a,b,scene,.794,.361,False,True)
        for q in np.linspace(a,b,ceil(dist(arr(b)-arr(a))/.942)):
            scene.place('Shrub%d'%rng.randrange(3),atgrade(q,.422),rng.randrange(360),(.723,.621,.787),maxD=121.)
    trees(scene,rng,[(-4.87,106.27,.827),(-9.8,112.875,.731),(-.346,102.76,.932),(5.89,109.16,.997),(17.84,111.84,1.095),(26.43,113.425,1.027),(35.697,117.839,1.21),(46.75,121.813,1.172),(-40.292,98.775,.991),(-47.336,108.018,1.115),(-54.23,116.072,.774),(-56.139,97.58,1.115),(-66.67,99.379,.883),(-72.78,97.059,1.083),(-61.05,153.631,.97),(-65.01,163.313,.87),(-41.28,178.12,.883)])
    # Re-use the boulevard's streetlight profile at the transition to the side avenue.
    for name,side,distances in [('TownHall',1,[31.5,74.,98.,125.]),('FromQods',-1,[25.782,78.,106.,138.]),('Fanakhosro',1,[19.,49.,78.])]:
        for k in distances:
            p,r=axis(name,k,side*(trace(name)[1]+1.193))
            scene.place('AvenuePole',p,r[0]+(180 if side<0 else 0),s=.913,maxD=244.)
            scene.block(p,(.132,.132))
    # Crossing and street garden share the municipal ironwork.
    for x,y,t in [(-14.817,119.31,22.),(-13.823,119.62,-146.),(-4.02,116.86,115.),(3.163,114.871,-107.21),(-7.973,103.56,19.7),(-7.19,103.539,176.),
                  (10.317,114.433,142.),(9.53,115.046,-47.),(-44.43,101.72,119.),(-49.527,102.293,37.72),(-48.82,102.91,-145.),
                  (-53.61,110.183,-47.18),(-57.249,98.507,23.78),(-58.048,97.96,86.61),(-69.7,104.6,8.)]:
        scene.resident(atgrade([x,y],.121),t)
    m.bake(flags=2,maxD=233.)
def book():
    from Overpass import pos as deck,half as span
    scenes=[
    ((-5.846,85.723,1.732),(-22.,133.,7.775),67),
    ((-17.381,71.188,1.426),(-21.,131.,7.771),66),
    ((-17.55,76.941,1.436),(-7.451,78.487,2.532),54),
    ((-12.913,82.435,1.483),(-43.291,138.715,5.58),57),
    ((-20.898,109.907,1.691),(-24.187,130.715,7.373),72),
    ((-17.237,119.223,1.746),(-7.738,121.365,3.816),67),
    ((-32.384,113.173,1.812),(-43.291,138.715,6.677),72),
    ((-47.688,114.057,1.719),(-53.,124.167,4.582),63),
    (deck(-14.867,-span,1.771),deck(-6.33,-span,4.875),69),
    (deck(-.069,-10.234,7.864),(-4.,48.,4.7),72),
    (deck(.088,10.223,7.864),(-1.,76.,4.18),79),
    (deck(.52,.0,7.864),(-57.,184.,3.881),76),
    ((-21.86,139.26,42.71),(-19.,81.,4.5),86),
    ((-44.21,88.192,1.766),(-54.4,121.26,6.111),72),
    ((7.19,97.632,1.585),(-3.66,119.,3.677),67),
    ((-14.47,59.401,32.5),(-21.,117.,3.),78)]
    lines=[]
    for p,q,w in scenes:
        d=arr(q)-arr(p)
        lines.append(fmt([*p,degrees(atan2(d[1],d[0])),degrees(atan2(d[2],dist(d[:2]))),w,0,'XYZ']))
    (data/'East.cameras').write_text('\n'.join(lines)+'\n')
def build():
    from Overpass import overpass
    scene=Layout('Shahrdari');rng=seed('Shahrdari and the dry fruit seller')
    pharmacy(scene,rng);overpass(scene,rng,display);plaque(scene)
    frontage(scene,rng);furnishings(scene,rng)
    book()
    scene.save()
if __name__=='__main__':build()
