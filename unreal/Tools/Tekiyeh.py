"""Public covered market. Dimensions in metres. Layout comes from survey
lines and the building envelope. Interior details are original interpretations.
"""
from West import *
import MarketPlan as P
from Souk import highbox,spicepot,tray,jug,crock,halo,amber,ivory
from Parterre import bunch
honey='efce9c'; umber='5c3421';green='23634c';sand='f4ddb2';ruby='982829'
def band(m,p,w,h,row=0,c='fff9e9',vert=Z):
    m.rect('Frieze',p,w,h,c,(0,row*.25+.003,max(1,round(w/(4*h))),.244),right=Y,up=vert)
def gate(scene,rng):
    m=Mesh('TekiyehGateway',scene)
    # Local +X points at the visitor standing on the approach.
    with m.at(P.pos(.60,-.128),P.az+180.):
        R=2.229; width=3.072; H=9.227;base=4.213
        t=np.linspace(0.,pi,65)
        Y0=-R*np.cos(t);Z0=base+np.sin(t)*2.046
        edge=np.c_[np.full_like(t,.689),Y0,Z0]
        inside=edge-1.435*X
        top=np.c_[edge[:,:2],np.full_like(t,H)]
        m.grid('Ochre',[edge,top],sand,np.stack([edge[:,1:]*[.667,-.667],top[:,1:]*[.667,-.667]]))
        m.grid('Ochre',[top-1.435*X,inside],honey)
        m.grid('Ochre',[inside,edge],honey,flip=True)
        # Radiating voussoirs follow the curvature around the intrados.
        for i in range(46):
            theta=(i+.5)*pi/46
            y=-(R+.153)*cos(theta);z=base+2.201*sin(theta)
            m.box('Ochre',(.703,y,z),(.138,.152,.321),tone(sand,rng.uniform(.814,1.083)),(0.,0.,degrees(theta)-90.))
        m.pipe('PaleStone',edge+X*.103,.032,'dbb681',n=6)
        for sign in [-1,1]:
            y=(R+width)*.5*sign
            m.box('Ochre',(-.027,y,4.34),(1.435,width-R,9.778),sand,uvs=1.57)
            m.box('PaleStone',(-.027,y,.167),(1.541,width-R+.154,.421),'d9c193')
            m.box('Ochre',(.728,2.313*sign,2.1),(.06,.19,4.202),'d7ba8e',uvs=1.66)
            m.tube('Ochre',(.69,2.953*sign,1.32),(.69,2.953*sign,9.435),.283,honey,18,tex=1.391)
            for z,r,col in [(1.313,.338,honey),(1.416,.295,sand),(8.74,.295,sand),(9.118,.352,'ceaf81'),(9.353,.337,sand)]:
                m.tube('Ochre',(.69,2.953*sign,z),(.69,2.953*sign,z+.116),r,col,20)
            for k in range(12):
                v=polar(k*pi/12-pi/2,.277)
                m.box('Ochre',vec(.687,2.953*sign,9.024)+v,(.141,.048,.281),'ecc593',k*15.-90)
            m.box('PaleStone',(.68,sign*2.955,.644),(.562,.571,1.442),'cbbda6')
            # Folded green iron security gates.
            for j in range(9):
                c=vec(.461-.13*j,sign*(2.183-.089*(j%2)),2.064)
                m.box('EnamelPaint',c,(.041,.054,4.129),green)
                for z in [.283,1.37,2.89,3.95]:
                    m.box('EnamelPaint',(c[0],c[1],z),(.187,.032,.031),green,34*(-1)**j*sign)
            m.box('Metal',(.83,y,2.142),(.212,.312,.461),'35404a')
            m.box('White',(.944,y,2.142),(.032,.233,.394),'efe7d9')
            scene.block(m.point([-.012,y,0]),(.828,.474),P.az+180.)
        for i in range(28):
            m.box('Ochre',(.756,(i-13.5)*.207,9.112),(.247,.122,.273),tone(honey,rng.uniform(.87,1.08)))
        m.box('PaleStone',(.0,0,9.295),(1.769,6.291,.137),'e7caa1')
        m.box('Ochre',(.0,0,8.802),(1.621,6.247,.105),'d7b98b')
        m.box('PaleStone',(.716,0,7.663),(.104,4.318,1.32),'d4b484')
        band(m,(.779,0,7.663),4.113,1.171,0)
        m.box('Solid',(.804,0,7.663),(.069,3.319,.814),'046373')
        for z in [7.262,8.061]:
            m.box('Metal',(.849,0,z),(.053,3.389,.032),'dca035')
        channel(m,'بازار تجریش',vec(.859,0,7.68),2.908,.637,'ffffde','a48150',.048,'Sign',w=1160)
        for z in [4.58,4.74]:
            m.tube('Metal',(-.77,-2.24,z),(-.77,2.24,z),.036,'59473e',n=7)
        m.pipe('Rubber',[(-1.73,-6.256,6.326),(-.461,-4.711,6.634),(.193,-3.01,9.014),(.473,-1.871,8.817),(.493,1.8,8.789),(.275,3.08,9.027),(.47,4.91,5.49),(1.015,7.918,4.677),(-.556,12.633,4.273)],.014,'26231f',n=6)
        for j in range(3):
            p=vec(-.82,(j-1)*1.486,4.716)
            lamp(m,p,.43,'fff6d1',True)
    m.bake(flags=2,maxD=278.)
def shopbay(m,w,k,rng,closed=False,depth=.9):
    # Origin at the aisle limit, +X faces the aisle.
    wo=rng.choice(['78432a','76422b','644332','534030','50483b'])
    m.box('Cement',(-depth*.5,0,.048),(depth+.23,w,.202),'ccc3b2')
    m.box('PaleStone',(-depth*.5,0,3.171),(depth+.044,w,.147),'dbd4bf')
    for sign in [-1,1]:
        m.box('Timber',(-depth*.5,w*.5*sign,1.599),(depth+.029,.126,3.241),wo)
        m.box('PaleStone',(-.04,w*.5*sign,1.557),(.253,.238,3.345),'d6b993')
        m.box('Metal',(.082,w*.5*sign,1.839),(.04,.034,2.57),brass)
        m.box('Cement',(.056,w*.5*sign,.223),(.197,.279,.533),'cdc3aa')
    if closed:
        m.box('Shutter',(-.107,0,1.41),(.163,w-.153,2.62),'918777')
        for z in [.211,2.61]:
            m.box('Metal',(-.014,0,z),(.037,w-.153,.098),'75685b')
    else:
        mat,frame=inventory(k)
        m.rect(mat,(-depth+.011,0,1.43),w-.065,2.739,opacity('fff1db',rng.uniform(.382,.647)),frame,right=-Y)
        for z in [.212,.941,1.941,2.393]:
            m.box('Timber',(-.716,0,z),(.385,w-.096,.064),wo)
            m.box('Metal',(-.513,0,z),(.019,w-.081,.027),brass)
        for y in np.linspace(-.42*w,.43*w,5):
            m.box('Timber',(-.517,y,1.324),(.062,.041,2.491),wo)
        m.rect('Glass',(-.446,0,1.455),w-.07,2.621,'c3ced81d',right=-Y)
        for i in range(6):
            y=(i-2.5)*w*.149
            if stock(k) in (2,3,10,11,9):continue
            p=vec(-.421,y,1.014)
            h=rng.uniform(.198,.318)
            m.tube('EnamelPaint',p,p+Z*h,.074,rng.choice(['97362b','865341','aa9842','ddae42','433b36']),n=9)
            m.tube('Metal',p+h*Z,p+Z*(h+.027),.076,'dcae78',8)
            m.tube('Canvas',p+Z*.05,p+Z*.144,.075,'eddabb',8)
        m.box('Light',(-.214,0,2.606),(.067,w*.84,.057),'ffe1a9ba')
        m.box('Timber',(-.115,0,.443),(.661,w-.119,.681),wo)
        m.box('PaleStone',(-.109,0,.812),(.694,w-.092,.056),'e2d6c1')
        m.box('Metal',(.226,0,.762),(.038,w-.147,.026),brass)
        for i,y in enumerate(np.arange(-.5*w+.343,.5*w-.181,.481)):
            genus=stock(k)
            if genus in (1,6):spicepot(m,-.02,y,.848,8+(k+i)%8,rng,False)
            elif genus in [0,5,7,8]:tray(m,-.029,y,.89,(3 if k==12 else i+k)%8+(8 if genus in [7,8] else 0),rng,.467,.442,10,.121,True,True)
            elif genus in [2,3,10,11]:
                color=['9b3142','22485a','d5a259','516062','36606e','ddb891','9f6842','71435b']
                z=.847
                local=seed('covers %d-%d'%(i,k))
                for j in range(local.randint(3,7)):
                    r=local.uniform(-8.,8.)
                    if genus in [3,10]:
                        m.bevel('Canvas',(-.011,y,z+.032),(.331,.377,.062),.024,local.choice(color),r,steps=2)
                        z+=.066
                    else:
                        width=local.uniform(.185,.291);size=local.uniform(.026,.058)
                        m.box('Canvas',(-.07,y,z+.5*size),(.302,width,size),local.choice(color),r)
                        m.box('Solid',(-.067,y,z+.5*size),(.304,width-.004,size*.706),'e9d3b8',r)
                        z+=size+.002
            elif genus==9:
                m.box('Metal',(.0,y,.976),(.22,.282,.237),'494846')
                m.tube('Metal',(.07,y,.976),(.21,y,.976),.072,'292925',12)
                m.disc('DarkGlass',(.211,y,.976),.055,'312b33',X,12)
            else:crock(m,(-.091,y,.856),.132,rng,i%4,1)
        if k%4==0:
            m.box('Glass',(.216,0,1.073),(.017,w-.163,.491),'d3e7ee25')
            m.box('Glass',(-.163,0,1.321),(.771,w-.171,.022),'dbebee25')
            for i in [-.49,-.23,.23,.49]:
                m.box('Metal',(.22,(w-.176)*i,1.073),(.023,.027,.53),brass)
    m.box('Timber',(-.107,0,2.927),(.32,w-.104,.592),wo)
    label(m,k%32,(.059,0,2.927),w-.211,.524,right=-Y,backlit=(k%3==0))
    m.box('Metal',(.136,0,3.249),(.284,w+.076,.092),'897344')
    for sign in [-1,1]:
        p=vec(.234,sign*w*.326,2.936)
        m.tube('Metal',(-.036,p[1],3.151),p,.019,'544636',6)
        if k%7!=1:lamp(m,p,rng.uniform(.1,.295),rng.choice(['ffdaa1','fff3d6','fffff6']),k%2==0,k%3!=2)
def gallery(m,w,k,rng):
    # Door and transom sit behind a shallow wrought iron Juliet balcony.
    dark=rng.choice(['783721','612e20','542b1b','57351e'])
    m.box('Ochre',(-.228,0,5.926),(.428,w,5.49),'ead0aa',uvs=1.314)
    m.box('Timber',(.017,0,5.797),(.191,w-.374,2.926),dark)
    h=2.164;v=(w-.551)*.25
    for i in range(4):
        y=(i-1.5)*v
        light=(k+i//3)%5 in (0,2,3)
        m.box('DarkGlass',(.116,y,5.478),(.051,v-.056,h),rng.choice(['35444d','996941','536475','564333']) if light else '2d2834')
        if light:
            m.rect('White',(.15,y,5.587),v-.105,1.994,opacity('ffedc8',rng.uniform(.46,1.)),right=Y)
            m.rect('ShowWindow',(.167,y,5.587),v-.114,1.989,'d6ded03d',right=-Y)
        m.box('EnamelPaint',(.136,y,6.881),(.074,v-.041,.482),'bf9441')
        m.box('White' if light else 'DarkGlass',(.184,y,6.884),(.032,v-.102,.376),rng.choice(['eea355','95d6ce','e6ceb0','d7895e','ffffed']))
        for dx in [-.472,.472]:
            m.box('Timber',(.166,y+v*dx,5.784),(.069,.057,2.802),dark)
            if (k+i)%3:
                for z in [5.17,5.77,6.31]:
                    m.box('Metal',(.186,y+v*dx*.43,z),(.027,.031,sqrt((v*.46)**2+.57**2)),'594432',(0.,0.,np.sign(dx)*degrees(atan2(v*.46,.57))))
        for z in [4.551,6.586,7.162]:
            m.box('Timber',(.173,y,z),(.079,v,.067),dark)
    m.box('PaleStone',(.093,0,4.317),(.487,w,.199),'f2dab5')
    for z in [4.582,5.132]:
        m.box('EnamelPaint',(.399,0,z),(.052,w-.226,.045),'514438')
    for y in np.linspace(-w*.461,w*.461,max(6,round(w/.209))):
        m.tube('Metal',(.379,y,4.411),(.398,y,5.135),.016,'654531',n=5)
        if k%4<2:
            m.box('Metal',(.399,y,4.857),(.033,.054,.134),brass)
    for sign in [-1,1]:
        m.box('Ochre',(.044,sign*.5*w,5.773),(.539,.356,3.698),'f5d9ad',uvs=1.57)
        for z in [4.27,7.448]:
            m.box('PaleStone',(.085,sign*.5*w,z),(.641,.45,.138),'dfcea7')
    for z,h,j in [(3.79,.779,0),(7.98,.772,1)]:
        band(m,(.092,0,z),w+.012,h,j)
        for sign in [-1.,1.]:
            m.box('Timber',(.126,0,z+sign*(.5*h+.046)),(.309,w+.013,.111),dark)
def truss(m,span,rise,rng,base=0.,col='465249',radius=.051):
    left=vec(0.,-span*.5,base);right=left+Y*span
    m.tube('EnamelPaint',left,right,radius,col,n=5)
    for sign in [-1,1]:
        p=vec(0.,sign*span*.5,base)
        m.tube('EnamelPaint',p,Z*(base+rise),radius*1.27,col,6)
        for i in range(1,6):
            s=i/6
            q=lerp(p,Z*(base+rise),s)
            u=lerp(p,Z*base,s+1./6)
            m.tube('EnamelPaint',q,u,radius*.61,col,5)
            m.tube('EnamelPaint',q,lerp(p,Z*base,s),radius*.51,col,5)
        m.tube('EnamelPaint',p-Z*rise*.65,lerp(p,Z*base,.287),radius,col,5)
    m.tube('Metal',Z*base,Z*(base+rise),radius*.861,col,6)

def deck(scene,rng):
    m=Mesh('BazaarApron',scene)
    paved=P.dress().segmentize(.36)
    floorface(m,paved,'Pavers',0.,'deccb4',2.88,fn=P.ground,chop=1.21)
    for part in shapely.get_parts(paved):
        pts=shapely.get_coordinates(part.exterior.segmentize(.571))
        pts=P.ground(pts)
        m.grid('Stone',[pts-Z*.631,pts],'c0ac95')
    # Draw the arcade paving slightly proud of its sand bed. This also puts the finish on the slope.
    with m.at(P.pos(.0,.0),P.az):
        for i in range(31):
            u=i*.72;v=u+.72
            z=P.tilelevel(u,0)-P.tilelevel(.0,.0)+.014
            r=degrees(atan2(P.tilelevel(v,0)-P.tilelevel(u,0),.72))
            with m.at((u,0,z),(0,r,0)):
                m.box('Granite',(.36,-.164,-.029),(.722,5.49,.069),'ede4da',uvs=.347,uvshift=(i*.25,0.))
                for y in [-1.34,1.14]:
                    m.box('Granite',(.361,y,.005),(.721,.19,.017),'6c6c6a',uvs=.34)
                    m.box('Metal',(.361,y-.104,.017),(.721,.016,.021),'a79876')
    with m.at(P.pos(0.,0.)+Z*(P.floorZ-P.tilelevel(0.,0.)),P.az):
        m.box('Granite',(38.164,11.077,-.334),(33.18,28.979,.701),'dfd8cd',uvs=.41)
        for a in [26.01,50.74]:
            for v in [a-1.334,a+1.334]:
                m.box('Granite',(v,11.41,.018),(.167,24.12,.033),'5b6461',uvs=.417)
                m.box('Metal',(v+.084,11.41,.021),(.017,24.12,.03),'c59c60')
        for b in [1.094,22.]:
            for v in [b-1.25,b+1.25]:
                m.box('Granite',(38.2,v,.015),(24.346,.163,.029),'5b6461',uvs=.417)
    m.bake(flags=2,maxD=312.)
def arcade(scene,rng):
    m=Mesh('Rasteh',scene)
    z0=P.tilelevel(0.,0.)
    with m.at(P.pos(.0,.0),P.az):
        for sign,yaw,count in [(-1,90.,6),(1,-90.,5)]:
            length=20.851/count
            for k in range(count):
                x=.825+(k+.5)*length;z=P.tilelevel(x,0)-z0
                y=sign*(1.824+.031*rng.random())-.189
                with m.at((x,y,z),yaw):
                    shopbay(m,length,[7,9,0,24,11,1,12,4,29,22,30][k+(6 if sign>0 else 0)],rng,sign>0 and k==3)
                    m.box('Ochre',(-1.482,0,3.565),(.918,length+.073,8.439),honey,uvs=1.461)
                    # Recessed upper fanlights, inset plaster and air conditioning lines.
                    m.box('Ochre',(-.27,0,5.117),(.42,length+.066,3.91),'d8b992',uvs=1.367)
                    arch(m,vec(-.049,0.,3.81),length*.694,2.34,'e4ca9f',True)
                    band(m,(.026,0.,3.514),length,.387,(k//2+3)%4)
                    if k%2==1:
                        with m.at((.0,.06,4.054),90.):ac(m,.0,.414,.766,rng)
                    scene.block(m.point([-.336,0,0]),(.572,.508*length),P.az+yaw)
                    scene.light(m.point([.716,0.,2.491]),rng.choice(['ffdfa6','ffc887','fff6e0']),rng.uniform(61,87),3.818)
                    if k in [0,2,4]:
                        scene.resident(m.point([.762,.674,.023]),P.az+yaw+169+rng.randrange(21))
        # Steel lattice roof, clear and ribbed sections. Broken shafts of sun on the aisle.
        for j in range(12):
            x=.627+j*1.918
            with m.at((x,-.184,6.04)):
                truss(m,4.679,1.616,rng,radius=.036)
                if j%2==0:lamp(m,vec(.0,.152,0.),rng.uniform(1.547,2.203),rng.choice([amber,ivory,'fffbdb']),True)
                for d in [-1.,1.]:
                    m.box('EnamelPaint',(0,d*1.949,-1.368),(.138,.126,2.871),'455741')
                    if j==11:continue
                    tilt=degrees(atan2(1.62,2.34))
                    m.box('Glass' if j%4==2 or j in (1,10) else 'Metal',(.956,d*1.17,.887),(1.904,2.894,.064),'b8d1d454' if j%4==2 or j in (1,10) else '8a8881',(0,0,d*tilt))
        for y in np.linspace(-2.16,1.78,9):
            z=7.652-abs(y+.19)*.692
            m.box('Metal',(11.429,y,z),(21.646,.068,.093),'54534a')
        for i in range(5):
            y=-1.741+.062*i
            t=np.linspace(.001,21.92,128)
            p=np.stack([t,np.full_like(t,y),3.929+.12*i-.288*abs(np.sin(t*.584))],axis=1)
            m.pipe('Rubber',p,.014,'362b28',n=5)
        # A second threshold under a floral lintel, with the view into a brighter hall below.
        with m.at((21.493,-.191,-.287),180.):
            m.box('Ochre',(.0,0.,5.242),(.869,5.518,3.93),'ddbe98',uvs=1.36)
            band(m,(.463,0,3.819),4.296,.713,2)
            for j in [-1,1]:
                m.box('PaleStone',(.018,1.981*j,1.516),(.694,.355,3.77),'e4d4b7')
                m.box('EnamelPaint',(.277,1.781*j,1.63),(.461,.102,3.232),green)
                m.box('Timber',(.437,j*2.153,3.638),(.226,.241,.851),umber)
            for z in [3.306,4.233]:
                m.box('Timber',(.442,0.,z),(.093,4.878,.135),umber)
        m.box('Ochre',(21.924,-.17,7.679),(1.134,5.631,1.544),honey)
        for i,y in enumerate([-.42,.34,.571]):
            scene.resident(P.pos([6.093,11.662,17.934][i],y,.023),[P.az+30,P.az+169,P.az-16][i])
    m.bake(flags=2,maxD=175.)
def hall_edge(m,scene,x,y,yaw,w,n,rng,seedid):
    with m.at((x,y,0.),yaw):
        for i in range(n):
            k=seedid+i;W=w/n
            with m.at((.0,W*(i+.5-n*.5),0.)):
                m.box('Ochre',(-1.416,0.,4.0),(.925,W+.074,9.208),'e9c49c',uvs=1.177)
                shopbay(m,W,k,rng,k%13==1)
                gallery(m,W,k,rng)
                scene.block(m.point([-.431,0.,0.]),(.687,W*.51),yaw+P.az)
                if i%2==0:
                    scene.light(m.point([1.631,.0,2.914]),'ffdfab',98.,5.38)
                if rng.random()<.669:
                    scene.resident(m.point([.956,rng.uniform(-.989,.984),.021]),P.az+yaw+180+rng.uniform(-42,42))
        m.box('Metal',(-.138,.0,8.661),(.583,w,.261),'3b5154')
def hall(scene,rng):
    m=Mesh('BazaarGalleries',scene)
    with m.at(np.r_[P.a,P.floorZ],P.az):
        # The clipped corners are on the far side of the market.
        hall_edge(m,scene,22.79,13.385,0,22.123,5,rng,23)
        hall_edge(m,scene,37.055,-1.716,90.,27.146,6,rng,7)
        hall_edge(m,scene,53.187,11.782,180.,15.423,4,rng,2)
        hall_edge(m,scene,36.457,24.211,-90.,27.705,6,rng,17)
        hall_edge(m,scene,51.428,1.041,149.4,7.078,2,rng,6)
        hall_edge(m,scene,51.519,21.616,-146.,6.718,2,rng,10)
        with m.at((22.238,.0,.0)):
            m.box('Ochre',(-.352,-.152,6.212),(.847,5.543,5.86),sand)
            band(m,(.09,-.114,3.876),4.404,.799,2)
            band(m,(.09,-.091,7.968),4.692,.861,1)
            for s in [-1,1]:
                m.box('Ochre',(.0,s*2.181-.214,1.621),(1.61,.549,3.57),honey)
                m.box('PaleStone',(.327,s*2.181-.214,3.111),(1.115,.786,.25),honey)
            channel(m,'تکیه تجریش',vec(.13,0.,5.782),3.519,.877,'2f655c','a3865f',.096,'Sign')
    m.bake(flags=2,maxD=163.)
def overhead(scene,rng):
    m=Mesh('TekiyehRoof',scene)
    with m.at(np.r_[P.a,P.floorZ],P.az):
        for i in range(9):
            x=21.935+i*4.046
            with m.at((x,11.196,8.486)):
                truss(m,27.412,4.019,rng,col='3d4f4a',radius=.083)
                for d in [-1,1]:
                    if i<8:
                        for k in range(6):
                            span=13.706/6
                            y=d*span*(k+.5)
                            z=4.053-abs(y)*.293
                            glazed=k==0 or (i%3==1 and k in [2,4])
                            m.box('Glass' if glazed else 'Metal',(2.028,y,z+.144),(4.048,2.389,.113),'eaf4ee3e' if glazed else '717069',(0.,0.,d*16.33))
                    if i in (1,4,7):
                        y=d*7.842
                        q=vec(.0,y,-8.486)
                        m.box('EnamelPaint',q+Z*4.28,(.203,.191,8.669),green)
                        m.box('PaleStone',q+Z*.172,(.498,.486,.329),'bfb5a8')
                        m.box('Metal',q+Z*.351,(.391,.401,.141),'354846')
                        m.box('EnamelPaint',q+Z*8.371,(.388,.371,.319),'437455')
                        for h in [2.011,2.831,3.398,7.631]:
                            m.box('Metal',q+Z*h,(.254,.242,.074),'af995e')
                        for j in [-1,1]:
                            m.tube('EnamelPaint',q+Z*7.062,q+Z*8.48+Y*j*1.386,.063,green,n=6)
                            m.tube('Metal',q+Z*.371+Y*.111*j,q+Z*8.29+Y*.111*j,.021,'ad9d76',n=6)
                        scene.block(m.point(q),(.245,.239),P.az)
        for d in [-1,1]:
            for k in range(13):
                y=d*k*13.706/12
                z=12.495-abs(y)*.293
                m.box('Metal',(38.165,y+11.196,z),(33.391,.103,.167),'504944')
        for j in [-1,1]:
            x=21.932 if j==-1 else 54.329
            a0=vec(x,-2.59,8.507);b0=vec(x,24.982,8.507);t=vec(x,11.196,12.535)
            m.raw('Solid',[a0,b0,t],[0,1,2],'625543')
            for k in range(31):
                y=(k-15)*.891
                m.box('Timber',(x-.207*j,y+11.196,8.524+(4.035-.293*abs(y))*.5),(.118,.058,4.205-.293*abs(y)),'69452d')
        # Service catenaries and alternating clusters of pendent electric light.
        for x in [25.981,38.119,50.257]:
            for s in [-1.,1.]:
                lamp(m,(x,11.196+7.842*s,8.273),2.638,'fff9df',True)
            for k in range(2):
                y=np.linspace(-1.513,24.103,49)
                p=np.stack([np.full_like(y,x+.287*k),y,np.full_like(y,6.489+k*.09)-.984*np.sin((y+1.513)/25.616*pi)],axis=1)
                m.pipe('Rubber',p,.017,'392a20',n=5)
                if not k:
                    for q in p[5:-2:6]:lamp(m,q,rng.uniform(.819,1.908),'ffe3b0',False)
        for y in [3.336,11.28,19.042]:
            for x in [25.965,38.115]:
                a1=vec(x,y,5.715)
                b1=vec(x+12.134,y,5.683)
                m.tube('Metal',a1+Z*2.771,a1,.021,'4e493c',n=5)
                m.tube('Metal',b1+Z*2.771,b1,.021,'4e493c',n=5)
                festoon(m,a1,b1,.808,rng,y==11.28)
                scene.light(m.point(.5*(a1+b1)-.96*Z),'fff4d9',248.,8.08)
    m.bake(flags=2,maxD=267.)
def review():
    cams=[[-51.41,93.217,1.745,171.829,3.77,69,0,'XYZ'],[-78.047,85.111,1.401,178.761,5.71,62,0,'XYZ'],[-102.,87.462,.346,169.,8.128,66,0,'XYZ'],
          [-110.249,83.133,-.304,146.842,11.1,74,0,'XYZ']]
    for u,v,z,angle,tilt,f in [(-10.,.2,1.621,-1.,14.,78),(-2.71,-.31,1.672,-1.,8.1,79),
        (1.615,.292,1.741,0.,6.383,81),(7.97,-.41,1.637,4.501,3.102,75),(16.11,.115,1.736,-4.322,3.318,73),
        (22.741,-.326,1.693,37.261,10.263,78),(26.152,1.818,1.68,69.4,7.74,77),(26.214,10.92,1.787,7.681,4.701,80),
        (25.729,22.45,1.667,-39.651,7.961,82),(49.393,22.044,1.595,-143.116,5.336,80),(50.821,.652,1.65,141.17,8.24,82),
        (38.,3.137,3.525,100.,.9,87),(26.,22.8,6.719,-39.,-10.9,84),(27.,1.607,1.633,-149.,8.14,71),
        (20.371,-.529,1.66,178.,6.7,81),(2.442,.391,1.694,178.,5.67,72),(-1.731,.684,1.665,184.,3.677,77)]:
        p=P.pos(u,v,z)
        if u<0:p[2]=P.grade(p[:2])+z
        cams.append([*p,angle+P.az,tilt,f,0,'XYZ'])
    (data/'Bazaar.cameras').write_text('\n'.join(fmt(a).replace('\t',' ') for a in cams)+'\n')
def build():
    scene=Layout('Tekiyeh')
    for f in (deck,gate,arcade,hall,overhead):
        f(scene,seed('Intraday '+f.__name__))
    scene.save();review()
if __name__=='__main__':build()
