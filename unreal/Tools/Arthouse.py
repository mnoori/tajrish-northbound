"""Four independent sellers along the public entrance walk. The little
exhibition and business names belong to the alternate 1405 setting.
"""
from CineWalk import *
from Aftab import drink
from Books import display,slab
from Souk import crock,jug
from Parterre import bunch
bazaars=[
    (39.861,1,'کتاب‌سرای چنار','CHENAR', 'ae3427', '841a15'),
    (55.372,-1,'کافه سایه','SAYEH', 'b65529','49302a'),
    (73.91,1,'مینای آبی','MINA', '1c6d6f','254952'),
    (92.459,-1,'عکاسی قاب','GHAB', '345354','15282c')]
def folding_chair(m,c,yaw,hue):
    with m.at(c,yaw):
        for s in (-1.,1.):
            a=vec(.203,.182*s,.013);b=vec(-.199,.182*s,.013)
            m.pipe('Metal',arr([a,vec(-.203,.182*s,.443),vec(-.265,.182*s,.846)]),.016,'252f31',n=7)
            m.tube('Metal',b,vec(.194,.182*s,.445),.017,'2d3739',n=7)
            m.tube('Chrome',vec(.0,.174*s,.237),vec(.0,.198*s,.237),.021,'7c7871',n=8)
        for d in [-1.,1.]:
            m.bevel('EnamelPaint',vec(.0,.0,.45)+X*d*.093,(.17,.402,.028),.013,hue)
            m.bevel('EnamelPaint',vec(-.247,0.,.726)+Z*d*.051,(.022,.441,.088),.012,hue,(.0,9.,.0))
        m.rect('Shadow',Z*.015,.795,.833,'241b1237',right=X,up=Y)
def alfresco(m,rng):
    shade=rng.choice(['957c56','236c63','983938','c8853b'])
    m.lathe('Metal',O,[(.0,.234),(.026,.229),(.043,.136),(.088,.068),(.141,.036),(.671,.038),(.708,.107)],'2c2d33',n=19)
    m.tube('Timber',Z*.725,Z*.783,.361,'b07c51',n=37)
    m.hoop('Lustre',Z*.754,.363,.009,'b68c48',n=34,sides=6)
    for s in [-1.,1.]:
        folding_chair(m,vec(.0,s*.615,.0),-s*90.+rng.uniform(-14.,14.),shade)
        drink(m,vec(rng.uniform(-.109,.124),s*.19,.783),rng.choice(['fbc15e','bbe19c','e18e81']))
    m.rect('Shadow',Z*.015,1.171,1.2,'241e1a68',right=X,up=Y)
    m.box('Timber',vec(-.161,0.,.841),(.09,.093,.117),'af6c3b')
    for i in range(6):
        m.box('White',vec(-.16+.012*(i-2),0.,.908),(.006,.089,.087),'eed0b8',(0.,i*-5.+9.,0.))
def cafe_tools(m,rng):
    for y in [-2.711,1.814]:
        with m.at((-.063,y,1.039)):
            m.bevel('Metal',vec(.0,.0,.118),(.415,.921,.213),.038,'333c3f')
            m.bevel('EnamelPaint',vec(-.051,.0,.378),(.421,.889,.438),.071,'85341f')
            m.bevel('Chrome',vec(.13,.0,.433),(.145,.852,.251),.028,'afa9a1')
            for s in [.0,-.241,.241]:
                m.tube('Chrome',vec(.071,s,.249),vec(.071,s,.383),.059,'dcccb7',n=9)
                m.tube('Metal',vec(.091,s,.315),vec(.307,s,.338),.021,'1a1819',n=7)
                m.bevel('White',vec(.211,s,.459),(.026,.147,.059),.008,'f0ca8f')
            for k in range(9):
                m.lathe('Limewash',vec(.0,(k-4)*.088,.588),[(.0,.04),(.032,.037),(.057,.035),(.062,.031),(.063,.0)],'f1e3ce',n=13)
    for y in [-1.57,-1.103,-.615,.63,.907,2.554]:
        c=rng.choice(['ffa657','88c6ae','e8835c','b56c45'])
        drink(m,vec(.013,y,1.034),c)
        if rng.random()<.52:
            m.lathe('Glaze',vec(.117,y+.073,1.034),[(.0,.038),(.068,.054),(.13,.051),(.167,.038),(.197,.028)],'bb7759',n=11)
def cameras(m,rng):
    # Tabletop display pieces, local +X toward passer-by.
    for i in range(6):
        q=vec(.0,(i-2.5)*1.019,1.027)
        with m.at(q,rng.uniform(-18.,33.),rng.uniform(.841,1.15)):
            m.bevel('Metal',vec(.0,.0,.173),(.239,.427,.332),.022,'20302d')
            m.bevel('Chrome',vec(.0,.0,.327),(.269,.443,.044),.013,'dbd4cf')
            for s in [-1.,1.]:
                m.tube('Metal',vec(.0,s*.094,.388),vec(.0,s*.094,.32),.053,'64625d',n=10)
                m.tube('Metal',vec(-.073,s*.128,.485),vec(.038,s*.128,.485),.124,'24241f',n=21)
                with m.at((.041,s*.128,.485),180.,.128):reel(m,O,1.)
            for j,(x,t,r,c) in enumerate([(.102,.1,.091,'222323'),(.17,.061,.099,'bba46f'),(.222,.013,.112,'303331')]):
                m.tube('Metal',vec(x,.0,.177),vec(x+t,.0,.177),r,c,n=21)
            m.disc('Orsi',vec(.241,.0,.177),.079,'325989',X,22)
def awnings(m,k,col,rng):
    for j in range(18):
        a=(j-8.5)*.41
        c=col if j%2==0 or k==3 else 'dcae75' if k==1 else 'f4e6ca'
        v=arr([vec(.183,a,3.218),vec(.633,a,3.153),vec(1.161,a,3.034),vec(1.533,a,2.865),vec(1.541,a,2.692)])
        width=Y*.206
        m.grid('Silk',np.stack([v+width,v-width],axis=1),c)
        m.pipe('Silk',v+width,.009,tone(c,.81),n=5)
        m.box('Timber',vec(1.475,a,2.817),(.066,.412,.06),'493532')
        if j%2==1:
            lamp(m,vec(1.334,a,2.846),rng.uniform(.111,.16),'ffdfb5',False,False)
    for y in [-3.683,3.683]:
        m.pipe('Metal',arr([(0.,y,2.317),(1.514,y,2.837),(.0,y,3.184)]),.018,'4a4942',n=6)
def room(scene,k,rng):
    x,s,title,en,col,base=bazaars[k]
    yaw=yaw0-90.*s
    q=pt(x,8.987*s)
    m=Mesh('Dalan%02d'%k,scene)
    with m.at(q,yaw):
        m.box('Brick',(-2.79,.0,1.766),(1.09,7.914,5.204),'e8ba91')
        m.box('Granite',(-1.16,.0,-.392),(3.469,8.21,.862),'d0c1aa')
        m.box('Stone',(-.344,.0,.046),(2.106,7.851,.078),'dacdb7')
        m.box('Timber',(-1.115,.0,3.175),(2.785,7.941,.296),base)
        m.box('Limewash',(-1.629,.0,3.991),(3.993,8.114,1.971),'efd5ac')
        m.box('Timber',(.283,.0,3.683),(.38,7.87,.996),base)
        m.bevel('Metal',(.526,.0,3.721),(.194,7.831,.976),.037,col)
        for z in [3.321,4.125]:
            m.box('Lustre',vec(.628,.0,z),(.024,7.464,.032),gold)
        script(m,title,vec(.674,.0,3.715),3.614,.689,'ffe8b6',-Y,Z,'White',depth=.056,detail=6,weight=722)
        for side in (-1.,1.):
            m.box('Brick',(-1.484,side*3.962,1.784),(4.116,.522,5.614),'e3b086')
            m.bevel('Stone',(.449,side*3.933,1.916),(.499,.612,4.529),.047,'e8d5ac')
            m.bevel('Timber',(.443,side*3.953,1.8),(.643,.621,3.691),.018,col)
            for z in (.156,3.064,3.508):
                m.bevel('Metal',(.464,side*3.933,z),(.677,.713,.121),.031,gold)
            if side<0:script(m,en,vec(.639,side*2.73,3.703),1.209,.288,'ffdaa2',-Y,Z,'White',style='Vazirmatn',weight=751,detail=3)
            else:script(m,['کتاب','قهوه','هنر','تصویر'][k],vec(.639,side*2.716,3.713),1.164,.337,'ffe5b7',-Y,Z,'White',style='Vazirmatn',weight=735,detail=4)
        m.rect('Pardis',(-2.124,.0,1.588),7.54,3.193,'fff7f3',((k%2)*.5+.003,(k//2)*.5+.003,.494,.494),right=-Y)
        for y in np.linspace(-3.64,3.64,7):
            m.box('Timber',vec(.151,y,1.63),(.167,.084,3.271),base)
            m.box('Metal',vec(.24,y,1.618),(.049,.066,3.155),col)
        m.box('EnamelPaint',(.02,.0,.474),(.793,7.427,1.041),col)
        for y in np.arange(-3.636,3.695,.256):
            m.box('Timber',vec(.411,y,.485),(.074,.223,.788),base)
            m.box('Metal',vec(.459,y,.5),(.026,.177,.667),col)
        m.bevel('Stone',vec(.115,.0,.993),(.912,7.551,.093),.027,'f2ddc6')
        for z in (.18,.944):m.box('Metal',vec(.478,.0,z),(.025,7.578,.034),'d6a763')
        for y in [-3.038,-1.829,-.608,.611,1.838,3.046]:
            lamp(m,vec(-.241,y,3.131),rng.uniform(.437,.624),'ffdda1',True,False)
            scene.light(m.point(vec(.092,y,2.317)),'ffc074',18.31,2.71)
        awnings(m,k,col,rng)
        # A copper cornice and sloping tiled roof hidden behind the sign band.
        m.box('Timber',(-1.422,.0,4.724),(4.913,8.816,.391),base)
        m.bevel('Timber',(.633,.0,4.347),(.804,8.638,.327),.029,base)
        m.box('Lustre',(.961,.0,4.32),(.166,8.538,.056),gold)
        for y in np.linspace(-3.99,3.99,29):
            m.box('Timber',(.721,y,4.252),(.399,.091,.246),base)
            m.ball('Light',vec(.933,y,4.275),.0281,'ffd7aa',n=6,v=4)
        for j in range(33):
            y=(j-16.)*.261
            m.tube('EnamelPaint',(.956,y,4.493),(-3.976,y,5.735),.152,'7a4235',n=11)
        if k==0:
            for side in (-1.,1.):
                with m.at((-.897,side*1.754,.057)):
                    display(scene,m,3.473,int(side>0),rng)
            for j in range(5):
                slab(m,vec(.199,(j-2)*1.16,1.047),.717,.314,rng,j)
                p=m.point(vec(.464,(j-2)*1.16+.46,1.046))
                scene.place('Hardback%d'%(j%4),p,(yaw,19.,.0),.757,maxD=53.)
        elif k==1:cafe_tools(m,rng)
        elif k==2:
            for j in range(11):
                q=vec(.026,(j-5)*.635,1.048)
                crock(m,q,rng.uniform(.127,.233),rng,j%4)
                if j>0:
                    m.disc('Glaze',vec(-.528,q[1]-.214,1.919),.287,'56b6dc',normal=X,n=31)
                    m.hoop('Metal',vec(-.521,q[1]-.214,1.919),.284,.009,gold,X,n=25,sides=5)
        else:cameras(m,rng)
    m.bake(flags=2,maxD=125.)
    physical(scene,x,9.455*s,4.021,1.281)
def furnishings(scene,rng):
    # Compressed tea garden visible under the canopies.
    for j in range(3):
        m=Mesh('Chai%d'%j)
        alfresco(m,rng)
        scene.tris+=m.save()
    for j,p in enumerate([(26.,-1.),(28.,-1.),(61.33,-1.),(63.15,-1.),(85.89,1.),(87.67,1.),(104.61,1.),(106.456,1.)]):
        x,s=p;y=s*7.911
        angle=s*90.
        move(scene,'Chai%d'%(j%3),x,y,.004,angle,1.,maxD=58.)
        physical(scene,x,y,.918,.435)
        if j%2==0:move(scene,'Saayeh%d'%[5,1,2,3][j//2],x+.923,s*8.423,.0,angle,.926,maxD=114.)
    for x,s in [(23.382,1.),(36.6,-1.),(43.05,-1.),(50.624,1.),(62.682,1.),(70.14,-1.),(83.66,-1.),(101.7,-1.),(114.334,1.),
                (136.3,1.),(140.,-1.),(156.526,-1.),(162.,1.),(179.288,1.),(180.934,-1.)]:
        y=s*(7.69 if x<119 else 11.112)
        move(scene,'SeatMahalle',x,y,.008,180. if s>0 else 0.,maxD=111.)
        physical(scene,x,y,1.015,.341)
def fences(scene,rng):
    for side in [-1.,1.]:
        for j,(x0,x1) in enumerate([(14.46 if side<0 else 23.7,61.733),(61.733,122.171),(122.171,161.),(161.,191.42)]):
            m=Mesh('Dewar%d%d'%(j,int(side>0)),scene)
            with m.at(P0,yaw0):
                y=side*(9.31 if j<2 else 14.12)
                spans=np.linspace(x0,x1,round((x1-x0)/3.27)+1)
                for a,b in zip(spans[:-1],spans[1:]):
                    mid=(a+b)*.5
                    if any(s==side and abs(x-mid)<4.54 for x,s,*_ in bazaars):continue
                    height0=2.31 if j<2 and (39.<mid<109.) else 1.364
                    h=height0+rng.uniform(-.011,.029)
                    with m.at(local(mid,y),ground_frame(mid,y)):
                        m.box('Brick',vec(.0,.0,h*.5-.573),(b-a+.153,.651,h+1.147),'e0b194')
                        m.box('Stone',vec(.0,.0,h),(b-a+.034,.772,.113),'c8b393')
                        m.box('Granite',vec(.0,.0,.106),(b-a+.071,.724,.276),'9a8977')
                        m.box('Brick',vec((b-a)*.5,.0,h*.5),(.451,.781,h+.71),'ebae7c')
                        m.box('Granite',vec((b-a)*.5,.0,h+.309),(.605,.897,.138),'e7d8c4')
                        if h<1.61:
                            for t in np.arange(-.5*(b-a),.5*(b-a),.147):
                                m.tube('Metal',vec(t,.0,h),vec(t,.0,h+.674),.018,'235254',n=5)
                            m.box('Metal',Z*(h+.58),(b-a+.063,.041,.049),'354c4a')
                        if j==0 or j==1:
                            if rng.random()<.44:
                                m.bevel('Glaze',vec(.0,-side*.324,h*.5),(.811,.059,.813),.023,'dec18d')
                                m.bevel('Glaze',vec(.0,-side*.37,h*.5),(.692,.061,.697),.023,'8abacf')
                        if (round(a*5)%3)==2:
                            m.ball('Light',vec((b-a)*.5,.0,h+.532),(.163,.163,.172),'ffda8f',n=12)
                    move(scene,'CourtyardTree%d'%rng.randrange(5),mid,y+side*rng.uniform(3.471,5.694),-.14,rng.uniform(.0,360.),rng.uniform(.841,1.261),maxD=177.)
                    if rng.random()<.871:
                        move(scene,'Shrub%d'%rng.randrange(3),mid+1.,y-side*.56,.0,rng.uniform(.0,360.),rng.uniform(.68,1.274),maxD=69.)
                # Curbs on the returns protect the edge of the slab.
                if j==0:
                    pred=lane_edge(y,10.15)
                    with m.at(local((x0+pred)*.5,y),ground_frame((x0+pred)*.5,y)):
                        m.box('Brick',Z*.617,(abs(x0-pred)+.147,.557,2.069),'e8ac77')
                        m.box('Granite',Z*1.708,(abs(x0-pred)+.15,.634,.124),'ded1be')
            m.bake(flags=2,maxD=181.)
def lamps(scene,rng):
    m=Mesh('Mehrgan',scene)
    for s in [-1.,1.]:
        ropes=[]
        for k,x in enumerate([24.759,35.81,48.299,59.073,69.951,82.365,93.731,103.598,112.372,121.792]):
            y=5.541*s
            p=pt(x,y,4.883+sin(k*2.797)*.27)
            m.tube('Metal',p+Z*.176,pt(x,y,-.123),.031,'1d3230',n=8)
            m.tube('Lustre',p-Z*.073,p+Z*.044,.052,'bc9655',n=8)
            ropes.append(p)
            if k%3==2:
                q=pt(x,-y,p[2]-elev(x,-y))
                if s>0:festoon(m,p,q,rng.uniform(.824,1.411),rng,k==2)
        for p,q in zip(ropes,ropes[1:]):
            festoon(m,p,q,rng.uniform(.723,1.054),rng,False)
    m.bake(flags=3,maxD=133.)
def build():
    scene=Layout('Salon')
    rng=seed('A walk through a century')
    for k in range(4):room(scene,k,rng)
    furnishings(scene,rng);fences(scene,rng);lamps(scene,rng)
    scene.save()
    writecams('Pardis',[(x-k,s*1.462,1.641,s*(90.-degrees(atan2(k,7.5))),7.336,77.)for (x,s,*rest),k in zip(bazaars,[.409,2.918,-1.95,-.83])]+[
        (61.12,-4.181,1.476,-135.,3.68,67.),(39.346,6.941,1.851,73.,1.2,71.),(82.653,-1.613,1.708,-3.,3.,59.),
        (102.339,-1.714,1.706,2.,1.,57.),(28.216,1.837,1.584,179.,9.,76.)])
if __name__=='__main__':build()
