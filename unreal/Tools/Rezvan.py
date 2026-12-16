"""رضوان / Darbandi • an arts hall with a ceramic work on the north return.
Building outline is way 602530527 on the same projected grid as the post
office. Architecture, tile panel, garden, class notices and open-air book
stall are original set dressing, not survey observations.
"""
from West import *
from Relief import channel
from Signsmith import script
from Pishtaz import tiny
from Frontage import apartment_window
from math import ceil
from functools import lru_cache

IVORY='eddec9';SHADOW='2f2c25';SILL='cbb8a2';DARK='283435';GLAZE='26545a'
BRICK='e9be86';MALLARD='187674';OAK='815838';CANARY='ffd04b'
def linear(m,p,q,tint=IVORY,r=.011,mat='Metal',n=8):
    m.tube(mat,p,q,r,tint,n)
def bar(m,p,q,rad=.04,tone='555144'):
    a,b=arr(p),arr(q);d=b-a
    m.box('Metal',.5*(a+b),(dist(d),rad,rad),tone,(degrees(atan2(d[1],d[0])),degrees(atan2(d[2],dist(d[:2]))),0))
def pane(m,y,z,w,h,n,power,tone='d6d2b7',frame=MALLARD,barred=False,depth=.0):
    # Positive X is out toward the street.
    with m.at((depth,y,z)):
        m.box('PaleStone',(.046,0.,0.),(.192,w+.258,h+.251),SILL)
        m.box('Solid',(.114,0.,0.),(.094,w+.092,h+.088),SHADOW)
        with m.at((.171,0,0),90.):
            apartment_window(m,O,w,h,n%16,tone,power)
        for k in (-.5,.5):
            m.box('Metal',(.184,k*w,0.),(.088,.054,h+.052),frame)
            m.box('Metal',(.184,0.,k*h),(.088,w,.06),frame)
        m.box('PaleStone',(.178,0.,-.5*h-.084),(.515,w+.35,.112),IVORY)
        m.box('Metal',(.193,0.,.266*h),(.093,w,.052),frame)
        count=max(2,ceil(w/1.14))
        for j in range(1,count):
            yy=w*(float(j)/count-.5)
            m.box('Metal',(.197,yy,.0),(.101,.039,h),frame)
        if barred:
            for j in np.arange(-.5*w+.117,.5*w,.166):
                m.box('Metal',(.302,j,0.),(.026,.021,h+.108),'3d4846')
            for j in (-.483,.0,.483):
                m.box('Metal',(.319,.0,j*h),(.046,w+.174,.04),'414f4a')
def relief(m,scene,title,w,h,y,z,d,base='224f54',ink='ffedb6'):
    with m.at((d,y,z)):
        m.box('Metal',(.0,0.,0.),(.214,w+.124,h+.122),'56493f')
        m.bevel('EnamelPaint',(.097,0.,0.),(.076,w,h),.032,base,steps=2)
        for k in [-1.,1.]:
            m.box('Metal',(.134,k*(w*.5-.091),.0),(.022,.011,h-.168),'c69655')
            m.box('Metal',(.134,.0,k*(h*.5-.091)),(.022,w-.168,.011),'c69655')
        channel(m,title,vec(.138,0.,.0),w-.447,h-.303,ink,'9b7841',.082,'Light')
def facade(scene,m,p,w,yaw):
    with m.at(p,yaw):
        # A quartet of pale structural ribs frames two brick piers and three
        # bays of repeating metal-casement classrooms.
        for k in (-1.,1.):
            for a in (w*.5-.064,5.931):
                m.box('PaleStone',(.149,k*a,6.648),(.524,.147,13.872),IVORY)
            m.box('Brick',(.058,k*6.972,6.54),(.37,1.951,13.755),'d7b798')
            for z in (1.985,5.672,9.157,12.591):
                pane(m,k*7.001,z,1.172,1.952,int(z*1.18+k),.11 if k<.5 else .356,'bac2bf','907146',z<2.5,.161)
            # Low bronzed lattice returning around the door.
            for j in range(17):
                m.box('Metal',(.471,k*(5.069+.034*j),2.75),(.126,.021,5.49),'87684b')
        for row in range(3):
            z=5.44+row*3.373
            for j in (-1,0,1):
                lit=[.481,.335,.141,.06,.624,.14,.041,.351,.287][(j+1)+row*3]
                pane(m,j*3.77,z,3.436,2.236,5*j+7*row+6,lit,'c5c2ac','33605a')
                m.box('Cement',(.268,j*3.77,z+1.284),(.936,3.918,.133),IVORY)
                m.box('Metal',(.706,j*3.77,z+1.305),(.118,3.903,.113),GLAZE)
            for j in (-1.5,-.5,.5,1.5):
                m.box('PaleStone',(.312,j*3.77,z),(.598,.147,3.4),SILL)
        # Splayed entrance and a canopy over the door.
        m.box('EnamelPaint',(.147,.0,1.455),(.254,10.351,3.861),'43342b')
        for j in (-1.,1.):
            pane(m,j*3.375,1.528,2.76,2.21,int(9+4*j),.738,'e9ce9c','a6875c',False,.228)
            pane(m,j*.891,1.435,1.647,2.721,int(9+4*j),.748,'c5b591',GLAZE,False,.229)
            for y in (.08,1.737,1.9,4.864):
                m.box('Metal',(.481,j*y,1.455),(.167,.109,2.974),GLAZE)
            m.box('EnamelPaint',(.463,j*.928,.239),(.113,1.654,.365),GLAZE)
            for z in (.911,1.416):
                linear(m,vec(.434,.221*j,z),vec(.654,.221*j,z),'af8951',.019)
            linear(m,vec(.654,.221*j,.81),vec(.654,.221*j,1.529),'edc88b',.027)
            m.box('Metal',(.439,j*.94,1.777),(.055,.582,.208),GLAZE)
            tiny(m,'ورود' if j<0 else 'خروج',vec(.47,j*.94,1.778),.43,.142,IVORY)
        m.box('PaleStone',(.97,0.,2.974),(2.386,10.992,.25),SILL)
        m.bevel('EnamelPaint',(2.169,.0,2.971),(.103,10.995,.263),.024,'224343')
        m.box('Metal',(2.206,.0,3.126),(.097,11.15,.061),brass)
        m.box('Light',(2.214,.0,2.969),(.047,10.889,.036),'ffbd6e')
        for y in [-4.974,-3.314,-1.657,.0,1.657,3.314,4.974]:
            linear(m,vec(1.584,y,2.82),vec(1.584,y,2.745),brass,.158)
            linear(m,vec(1.584,y,2.738),vec(1.584,y,2.727),'ffce79',.137,'Light',12)
        for y in (-3.658,.0,3.658):
            scene.light(m.point((1.535,y,2.49)),'ffdda4',45.,3.8)
        relief(m,scene,'کانون فرهنگی تربیتی رضوان',10.52,1.053,.0,3.642,.529)
        scene.block(m.point([.162,.0,.0]),(.379,8.414),yaw)
def panel(scene,m,origin,angle):
    # Each 174 mm square is slightly different. Joints and profile are
    # geometry with the print shared across each face in one material section.
    rows,cols=32,48
    pitch=.174
    w,h=pitch*cols,pitch*rows
    rng=seed('ceramic')
    with m.at(origin,angle):
        m.box('Cement',(.079,.0,.0),(.214,w+.509,h+.524),'7d6452')
        m.box('Cement',(.171,.0,.0),(.069,w+.083,h+.075),'413e33')
        for k in (-1.,1.):
            m.box('PaleStone',(.153,k*(w*.5+.162),0.),(.312,.27,h+.61),IVORY)
            m.box('EnamelPaint',(.235,k*(w*.5+.056),0.),(.216,.033,h+.114),GLAZE)
            m.box('PaleStone',(.175,.0,k*(h*.5+.162)),(.384,w+.506,.269),IVORY)
            m.box('EnamelPaint',(.235,.0,k*(h*.5+.056)),(.216,w+.114,.033),GLAZE)
        for i in range(rows):
            for j in range(cols):
                e=rng.uniform(.0017,.0029)
                side=pitch*.5-e
                mid=vec(.221+rng.uniform(-.0029,.0029),(.5*cols-.5-j)*pitch,(.5*rows-.5-i)*pitch)
                mat=tone('fcf9f9',rng.uniform(.879,1.028))
                corners=arr([[.0,-1.,-1.],[.0,1.,-1.],[.0,1.,1.],[.0,-1.,1.]])
                tile=mid+corners*(side-.0029)
                foot=mid+corners*side-X*.0039
                base=vec((j+1)/cols,i/rows,-1./cols,1./rows)
                m.quad('Cheshmeh',tile,mat,base)
                for u in range(4):
                    v=(u+1)%4
                    m.quad('EnamelPaint',[foot[u],foot[v],tile[v],tile[u]],'7e8e7f')
        m.box('Cement',(.231,.0,h*.5+.321),(.859,w+.721,.124),SILL)
        for y in (-2.67,.0,2.67):
            for k in (-1,1):
                linear(m,vec(.284,y+k*.41,-h*.5-.183),vec(.958,y+k*.41,-h*.5-.389),'685743',.023)
            with m.at((.932,y,-h*.5-.338),(0.,-23.,0.)):
                m.bevel('Metal',O,(.292,1.279,.146),.021,'334345')
                m.box('Light',(.0,.0,.077),(.167,1.167,.012),'ffdc9f')
            scene.light(m.point((1.225,y,-h*.5+.527)),'ffdead',48.,5.94)
        # Original credit plate. Artwork is fictional, dated in-universe.
        with m.at((.282,-w*.5+.771,-h*.5-.694)):
            m.bevel('Metal',O,(.496,1.422,.487),.026,GLAZE)
            tiny(m,'دو پرستو',vec(.251,.0,.08),1.17,.19,'ffdf9d',k=693)
            tiny(m,'تجریش     ۱۳۶۷',vec(.251,.0,-.122),1.108,.121,'f4ddc4',k=501)
def centre(scene):
    rng=seed('Rezvan arts club')
    b=outline(602530527)
    v=arr(b.exterior.coords)
    m=Mesh('Rezvan',scene)
    p=atgrade(.5*(v[1]+v[2]),.119)
    z0=p[2];roofline=z0+13.837
    wallRim(m,b,roofline+.89,z0-1.333,'Ochre',BRICK,.479)
    wallRim(m,b.buffer(.108,join_style='mitre'),z0+2.272,z0-1.336,'PaleStone','94897b',.722)
    for z in (3.231,13.913,14.721):
        stoneband(m,b,z+z0,.289 if z>4. else .162,.176,SILL)
    stoneband(m,b,roofline+.421,.178,.313,GLAZE,'EnamelPaint')
    roof_set(m,b,roofline+.897,rng)
    facade(scene,m,p,*facing(v[1],v[2]))
    # The eastern edge recedes down a 5.6% grade toward the west facade.
    w,yaw=facing(v[2],v[3])
    origin=np.r_[v[2],z0]
    with m.at(origin,yaw):
        panel(scene,m,vec(0.,-5.001,7.27),0.)
        for k in range(12):
            y=-.103-.839*k
            pane(m,y-.452,11.872,.521,1.621,1+k%6,.177,'e6decb',GLAZE)
        for i in range(7):
            y=-12.357-i*4.201
            for r in range(3):
                z=5.401+r*3.411
                pane(m,y,z,2.931,1.956,r*4+2*i,rng.choice([.03,.153,.243,.51]),'cfcfbd',GLAZE)
                m.box('PaleStone',(.159,y,z+1.131),(.582,3.417,.176),IVORY)
            m.box('PaleStone',(.089,y+2.035,8.544),(.391,.202,10.63),SILL)
        for y in [-.484,-9.516,-22.842,-39.436]:
            end=atgrade(m.point([.38,y,.0]),.137)[2]-z0
            linear(m,vec(.524,y,end),vec(.524,y,14.21),'838586',.075)
            for z in np.arange(end+.44,14.2,2.312):
                m.box('Metal',(.364,y,z),(.471,.186,.053),'62584e')
        scene.block(m.point((.157,-w*.49,.0)),(.327,w*.51),yaw)
    for i in (0,3):
        edge(m,scene,v[i],v[i+1],3,roofline,rng,i,shopsOn=False)
    m.bake(flags=2,maxD=367.)

def walklights(scene,m):
    # A shielded lamp pours most of its light toward the gallery. The iron
    # arm faces inward, clear of passing traffic and planter canopies.
    for x,y,t in [(-48.752,-27.71,-5.),(-59.864,-26.402,4.),(-69.18,-28.991,16.),(-80.546,-31.212,21.)]:
        p=atgrade([x,y],.119)
        with m.at(p,t-90.):
            m.bevel('PaleStone',Z*.132,(.561,.563,.379),.063,SILL)
            m.bevel('Metal',Z*.336,(.446,.446,.057),.016,GLAZE)
            for i in (-1.,1.):
                for j in (-1.,1.):
                    linear(m,vec(i*.162,j*.162,.336),vec(i*.162,j*.162,.396),brass,.019)
            for z0,z1,r in [(.353,.529,.177),(.518,1.,.143),(.973,1.114,.159),(1.088,1.16,.114),(1.157,4.87,.074)]:
                linear(m,Z*z0,Z*z1,GLAZE,r,'EnamelPaint',12)
            for a,r in [(.516,.174),(.991,.166),(1.131,.122),(4.14,.087),(4.734,.091)]:
                linear(m,Z*(a-.013),Z*(a+.013),brass,r,'Metal',12)
            m.ball('Metal',Z*4.904,.113,brass,n=10,v=7)
            curve=arr([[.0,0,4.221],[.289,0,4.458],[.641,0,4.57],[1.04,0,4.6],[1.311,0,4.541],[1.659,0,4.315]])
            m.pipe('EnamelPaint',curve,.043,GLAZE,n=9)
            bar(m,(.0,.0,4.691),(1.003,.0,4.592),.066,GLAZE)
            m.hoop('Metal',vec(.46,0,4.225),.156,.016,brass,axis=Y,n=23)
            bar(m,(.024,.0,3.893),(.675,.0,4.207),.047,GLAZE)
            with m.at((1.639,0,4.261)):
                linear(m,Z*.112,O,GLAZE,.126,'Metal',14)
                m.tube('EnamelPaint',Z*.037,-Z*.114,.118,GLAZE,18,r2=.492)
                linear(m,-Z*.114,-Z*.157,'b09a53',.502,'Metal',18)
                m.tube('Light',-Z*.157,-Z*.312,.269,'ffdfa4',18,r2=.157)
                linear(m,-Z*.313,-Z*.336,GLAZE,.155,'Metal',14)
                scene.light(m.point((0,0,-.435)),'ffe6b9',324.,6.33)
        scene.block(p,(.26,.26),t)
def yard(scene):
    from Darband import at_slope
    from Parterre import bunch
    from Books import table,jacket
    m=Mesh('RezvanGarden',scene);rng=seed('Tochal swifts')
    un=rng.uniform
    # Parcel entrance and a stepped wall. Each bay has its own level seat,
    # stone coping and reused finials. Continue the orchard behind it.
    f=-39.25
    piers=[-42.134,-47.45,-50.534,-53.765,-56.996,-60.227,-63.458,-66.689,-69.92,-73.151,-76.574]
    area=Polygon([(-42.,f-.25),(-76.46,f-.25),(-73.2,-75.32),(-42.17,-75.32)]).buffer(.037)
    floorface(m,area,'Soil',.164,'887050',2.812,chop=2.547)
    # Retaining wall and hedge in the back give depth through the fence.
    for a,b in [((-42.39,-51.33),(-42.39,-75.25)),((-42.39,-75.25),(-73.54,-75.25))]:
        a,b=arr(a),arr(b)
        for k in range(6):
            v=lerp(a,b,(k+.5)/6.)
            p=atgrade(v,.159);length=dist(a-b)/6.
            with m.at(p,facing(a,b)[1]+90.):
                m.box('Brick',Z*1.044,(length+.021,.217,2.71),'cda675')
                m.box('Cement',Z*2.417,(length+.033,.332,.147),'efdbbf')
    for j,x in enumerate(piers):
        p=atgrade((x,f),.119)
        with m.at(p):
            h=3.517 if j<2 else 2.576
            m.box('Ochre',Z*(h*.5-.091),(.482,.514,h+.182),BRICK)
            for z in (.207,.654,h-.116):
                m.box('PaleStone',Z*z,(.553,.591,.131),IVORY)
            m.box('EnamelPaint',Z*h,(.635,.608,.068),MALLARD)
            if j%3==1 or j==0:
                linear(m,Z*h,Z*(h+.227),GLAZE,.123,'Metal',10)
                m.ball('Light',Z*(h+.342),.201,'ffdb90',n=14,v=9)
                scene.light(p+Z*(h+.479)+Y*.146,'ffdda1',25.,3.13)
            scene.block(p,(.277,.291))
        if not j:continue
        a=piers[j-1]
        width=a-x;g=atgrade(((a+x)*.5,f),.119)
        scene.block(g,(width*.5,.212))
        with m.at(g,90.):
            w=width-.454
            if j==1:
                # Blue service gate under the chenar.
                for k in (-1.,1.):
                    with m.at((0,k*w*.248,.0)):
                        m.bevel('Metal',Z*1.478,(.164,.491*w,2.913),.01,'243e4d')
                        m.box('EnamelPaint',X*.081+Z*1.459,(.046,.47*w,2.758),'455f72')
                        for b in np.arange(-1.031,1.055,.143):
                            m.box('Metal',(.119,b,1.489),(.05,.035,2.619),'577289')
                        for z in (.191,2.137,2.78):
                            m.box('Metal',(.158,0,z),(.076,.486*w,.104),'829097')
                        for z in (.39,1.81,2.681):
                            linear(m,vec(.131,k*1.167,z),vec(.131,k*1.167,z+.176),SHADOW,.046)
                        linear(m,vec(.21,-k*1.015,1.057),vec(.21,-k*1.015,1.388),IVORY,.018)
                m.box('EnamelPaint',(.18,.0,3.141),(.272,w+.16,.464),'22415a')
                tiny(m,'ورود خودروهای پست',vec(.321,.0,3.14),3.33,.286,IVORY,716,'Sign')
                m.box('Metal',(.29,.0,3.431),(.677,w+.388,.087),'a4a69f')
                with m.at((.172,1.179,1.65)):
                    m.box('Metal',O,(.032,1.22,.49),'f1dfc0')
                    tiny(m,'توقف ممنوع',X*.022,1.152,.267,'982d1b',881)
                continue
            m.box('Ochre',Z*.242,(.327,w+.027,.872),BRICK)
            m.box('Cement',Z*.131,(.382,w,.363),'807769')
            m.box('PaleStone',Z*.701,(.435,w+.043,.102),IVORY)
            for z in (.802,1.857,2.146):
                m.box('EnamelPaint',Z*z,(.088,w,.054),GLAZE)
            for i in range(17):
                y=w*((i+.5)/17.-.5)
                m.box('Metal',(0.,y,1.468),(.031,.026,1.478),GLAZE)
                linear(m,vec(0,y,2.203),vec(0,y,2.254),brass,.032)
                if i<16:
                    m.hoop('EnamelPaint',vec(0,y+w/34.,2.002),w/34.,.0099,MALLARD,axis=X,n=11,sides=4)
            if j in (3,5,7,9):continue
            scene.place('Boxwood%d'%(j%3),g-Y*.662,0,(1.371,1.,1.85),maxD=156.)
        scene.place('Boxwood%d'%((j+1)%3),g-Y*1.03,0,(1.418,1.26,2.73),maxD=159.)
    for i in range(94):
        x=un(-73.39,-48.76);y=un(-72.36,f-1.27)
        scene.place('Shrub%d'%rng.randrange(3),atgrade([x,y],.171),rng.randint(-90,90),un(.76,1.4),maxD=164.)
    trees(scene,rng,[(-51.7,-43.9,.864),(-54.9,-51.7,.922),(-61.035,-42.89,.81),(-67.1,-46.3,.73),
                     (-46.39,-58.72,.77),(-60.965,-61.82,1.1),(-65.93,-69.,1.06),(-50.87,-67.12,.87)])
    # Several small reading alcoves beside the avenue.
    for x,y,t in [(-44.435,-27.721,-9.),(-55.182,-25.915,-6.),(-64.291,-26.554,12.),(-74.3,-29.281,17.),(-86.6,-33.63,18.)]:
        g=atgrade([x,y],.119)
        with m.at(g,at_slope(g,t)):
            m.box('Soil',Z*.193,(3.773,1.097,.384),'69583e')
            for k in [-1.,1.]:
                m.box('PaleStone',Y*k*.567+Z*.191,(4.026,.136,.53),IVORY)
                m.box('PaleStone',X*k*1.923+Z*.191,(.136,1.012,.529),SILL)
                for a in np.arange(.556,1.821,.211):
                    for v in (-.266,.141):
                        bunch(m,vec(k*a+un(-.049,.049),v+un(-.101,.105),.418),rng.choice([0,0,2,3]),un(.673,1.034),rng)
            scene.block(g,(2.011,.646),t)
            scene.place('Chenar%02d'%rng.randrange(8),g+Z*.343,rng.randrange(360),un(.671,.889),maxD=258.)
            scene.place('SeatMahalle',m.point((.0,-1.013,.0)),at_slope(g,t+180.),maxD=124.)
            scene.block(m.point((.0,-1.013,.0)),(.994,.364),t)
    # Outdoor prints on freestanding metal screens. The four designs match
    # the real books you can walk up to under the sign on Valiasr.
    for j,x in enumerate((-52.12,-55.351,-61.842,-65.073)):
        a=atgrade([x,f+.522],.119)
        with m.at(a,90.):
            m.box('Timber',(.0,.0,1.648),(.092,1.67,1.693),OAK)
            m.box('Plaster',(.047,.0,1.648),(.031,1.585,1.61),IVORY)
            with m.at((.067,.0,1.681),0.,1.346):jacket(m,j)
            for k in (-1.,1.):
                m.box('Metal',(.046,.841*k,1.317),(.063,.057,2.669),GLAZE)
                m.box('Metal',(.078,.841*k,.038),(.737,.089,.129),GLAZE)
                linear(m,vec(.043,k*.692,2.442),vec(.494,k*.692,2.721),brass,.016)
            m.box('Metal',(.48,.0,2.724),(.211,1.449,.062),GLAZE)
            m.box('Light',(.48,.0,2.69),(.133,1.394,.031),'ffe196')
            scene.light(m.point((.634,.0,2.564)),'ffe3b1',7.3,2.072)
            scene.block(a,(.872,.288))
    table(scene,m,atgrade([-57.69,-36.814],.121),93.)
    for x,y,t in [(-57.692,-37.738,86.),(-57.312,-35.644,-114.),(-64.756,-37.711,-105.),(-70.11,-34.78,20.),(-69.17,-34.26,-141.),(-82.38,-33.496,-46.)]:
        scene.resident(atgrade([x,y],.119),t)
    walklights(scene,m)
    m.bake(flags=2,maxD=224.)
def build():
    scene=Layout('Rezvan')
    centre(scene);yard(scene)
    scene.save()
if __name__=='__main__':build()

