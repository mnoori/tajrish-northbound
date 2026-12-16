"""An original mobile tea cart, samovar, queue and hanging lights at Vanak."""
from plaza import *
BRASS='c8984b'
TILE='146d6a'
BLUE='1b444f'
RED='ad4635'
HONEY='fbdb92'
CREAM='f8efcb'
IRON='3c3932'
WOOD='884724'

def chai(m,p,s=1.):
    with m.at(p,0.,s):
        m.tube('Stone',O,.008*Z,.074,CREAM,n=10,r2=.082)
        m.tube('Solid',.009*Z,.025*Z,.036,'e9bb71',n=9,r2=.027)
        m.lathe('DarkGlass',O,[(.023,.027),(.05,.033),(.088,.028),(.111,.035),(.118,.038)],'974620',n=10)
        m.disc('Solid',.119*Z,.035,'a54f24',Z,10)
        m.tube('Metal',.111*Z,.119*Z,.039,BRASS,n=10,caps=False)

def samovar(m,p):
    with m.at(p):
        m.lathe('Metal',O,[(0,.172),(.051,.18),(.081,.128),(.163,.126),(.218,.091),
                (.253,.135),(.28,.191),(.329,.227),(.483,.232),(.532,.206),(.566,.148),
                (.595,.195),(.627,.198),(.657,.133),(.69,.117)],BRASS,n=18)
        for z,r in [(.081,.134),(.238,.134),(.351,.231),(.57,.159),(.604,.194)]:
            m.hoop('Metal',Z*z,r,.009,'e6ba71',n=16,sides=4)
        for sign in [-1.,1.]:
            m.pipe('Metal',[(sign*.199,0,.496),(sign*.292,0,.578),(sign*.324,0,.547),
                    (sign*.319,0,.378),(sign*.207,0,.354)],.021,IRON,n=6)
        m.tube('Metal',(0,-.185,.344),(0,-.326,.344),.025,BRASS,n=8)
        m.tube('Metal',(0,-.317,.271),(0,-.317,.399),.021,BRASS,n=7)
        m.tube('Metal',(-.052,-.317,.407),(.054,-.317,.407),.012,IRON,n=6)
        # White porcelain teapot with a little blue floral band.
        m.ball('Stone',Z*.789,(.147,.132,.106),CREAM,n=12,v=6)
        m.tube('Stone',Z*.868,Z*.902,.097,CREAM,n=10,r2=.065)
        m.ball('Metal',Z*.927,.028,BRASS,n=7,v=4)
        m.hoop('Solid',Z*.783,.136,.012,TILE,n=16,sides=4)
        m.tube('Stone',(-.105,0,.764),(-.241,0,.887),.053,CREAM,n=7,r2=.018)
        m.hoop('Stone',(.154,0,.797),.078,.018,'f3ecca',Y,n=10,sides=5)

def cart(w):
    m=Mesh('CornerVanakChai')
    for x in [-.846,.846]:
        for side in [-1.,1.]:
            with m.at(vec(x,side*.52,.376)):
                m.hoop('Rubber',O,.344,.035,'222522',Y,n=19,sides=5)
                m.hoop('Metal',O,.318,.016,BRASS,Y,n=18,sides=4)
                for a in np.linspace(0.,math.pi,6,endpoint=False):
                    v=.323*vec(math.cos(a),0,math.sin(a))
                    m.tube('Metal',-v,v,.008,BRASS,n=4,caps=False)
                m.tube('Metal',-.067*Y,Y*.067,.07,'9b7647',n=8)
            m.box('Metal',(x,side*.448,1.316),(.063,.063,1.976),BRASS)
    m.box('Metal',Z*.405,(2.32,.936,.123),IRON)
    m.box('Timber',Z*.742,(2.413,.988,.538),WOOD)
    for i in range(16):
        m.box('Solid',((i-7.5)*.144,-.517,.738),(.116,.067,.483),
              [BLUE,TILE,'25605d'][i%3])
    for z in [.469,.972]:
        m.box('Metal',(0,-.541,z),(2.47,.088,.049),BRASS)
    for x in [-.761,0.,.761]:
        for a in [0.,45.]:
            m.box('Solid',(x,-.569,.724),(.281,.021,.281),HONEY,r=(0,a,0))
        m.disc('Solid',(x,-.589,.724),.098,'ab5937',-Y,n=10)
        m.disc('Metal',(x,-.593,.724),.056,BRASS,-Y,n=8)
    m.box('Timber',Z*1.016,(2.573,1.226,.096),'ad7148')
    m.box('Metal',(0,-.593,1.029),(2.57,.071,.046),'e3ab63')
    # Two glazed side cases for sugar loaves, dates and saucers.
    for side in [-1.,1.]:
        m.box('Timber',(side*1.119,0,1.119),(.272,.881,.138),'b88450')
        for i in range(4):
            m.box('Stone',(side*1.124,(i-1.5)*.209,1.239),(.202,.171,.097),
                  ['ca8245','e1ad63','b04e2c',CREAM][i])
        m.box('Metal',(side*1.12,.381,1.321),(.219,.067,.443),TILE)
    samovar(m,vec(.564,-.021,1.071))
    m.tube('Metal',(-.513,-.117,1.063),(-.514,-.117,1.091),.358,BRASS,n=16)
    for j in range(6):
        chai(m,vec(-.745+(j%3)*.224,-.227+(j//3)*.204,1.09))
    # Folding spruce roof, stitched panels, scalloped sun shade and porcelain bulbs.
    for i in range(15):
        x=(i-7)*.204
        c=(TILE if i%4 else BLUE) if i%2==0 else CREAM
        for side in [-1.,1.]:
            m.box('Solid',(x,side*.546,2.384),(.202,1.168,.049),c,r=(0,0,side*18.2))
            m.box('Solid',(x,side*1.088,2.109),(.202,.05,.197),c)
            m.disc('Solid',(x,side*1.117,2.026),.099,c,side*Y,n=8)
    m.box('Metal',Z*2.585,(3.193,.087,.092),BRASS)
    for side in [-1.,1.]:
        m.box('Metal',(0,side*1.094,2.227),(3.128,.079,.071),BRASS)
        for x in [-1.343,-.641,0.,.641,1.343]:
            m.ball('Light',(x,side*.841,2.049),(.046,.046,.068),'ffe59c',n=6,v=3)
        m.box('Metal',(side*1.309,0,2.169),(.079,2.26,.077),BRASS)
    # Lit sign faces the approaching driver. The lettering remains geometry
    # in both versions; no tiny texture or translated decal is required.
    for x in [-.73,.73]:
        m.tube('Metal',(x,-.503,2.396),(x,-.503,2.912),.023,BRASS,n=6)
    m.box('Metal',(0,-.533,2.829),(2.11,.129,.678),'d9ac64')
    m.box('Solid',(0,-.609,2.829),(2.029,.044,.602),'7c2f29')
    letters(m,'چای تازه‌دم',(0,-.648,2.846),1.857,.474,'fff0b3',weight=828)
    for i in [-1.,1.]:
        m.disc('Solid',(i*.937,-.651,2.838),.045,HONEY,-Y,8)
    w.bake(m,kind='hero')
    w.put(m.name,62.25,-25.02,177.,.178,1.,163.)

def visitor(w,i):
    """Posed, articulated counter staff and tea drinkers, one local mesh apiece."""
    m=Mesh('CornerVanakGuest%d'%i)
    skin=['bb845f','ce9970','bb8961'][i]
    coat=['e8ded0','d6a149','577489'][i]
    cloth=['433b39','383546','343f4f'][i]
    hair=['3a302e','185b59','312c29'][i]
    shoe=['2d2720','784332','745341'][i]
    # Forward points along +X, both arms finish on the tea tray or cup.
    for side in [-1.,1.]:
        heel=vec(.044*side,.112*side,.084)
        knee=vec(.019*side+.026,.111*side,.49)
        hip=vec(0,side*.095,.897)
        m.ball('Rubber',heel+vec(.063,0,-.027),(.142,.064,.062),shoe,n=8,v=4,e=.76)
        m.tube('Solid',heel,knee,.063,cloth,n=8,r2=.085)
        m.tube('Solid',knee,hip,.082,cloth,n=8,r2=.109)
    low=.599 if i==1 else .831
    m.lathe('Solid',O,[(low,.159,.226),(.908,.139,.208),(1.028,.112,.187),
             (1.252,.148,.213),(1.382,.145,.226),(1.446,.083,.115)],coat,n=12,e=.799)
    if i==0:
        m.lathe('Solid',O,[(.624,.175,.223),(.919,.152,.217),(1.164,.155,.212)],TILE,n=12,e=.81)
        m.box('Solid',(.137,0,1.194),(.032,.274,.319),TILE)
        for y in [-.098,.098]:
            m.tube('Solid',(.144,y,1.304),(-.023,y,1.431),.022,TILE,n=5)
    if i==1:
        m.box('Timber',(-.039,.234,.916),(.241,.133,.273),'9c4a32')
        m.pipe('Solid',[(0,.236,1.038),(-.057,.211,1.334),(.017,.174,1.422),(.086,.2,1.011)],.021,'71412f',n=5)
    for sign in [-1.,1.]:
        arm=vec(0,sign*.209,1.351)
        elbow=vec(.034,sign*.263,1.088) if sign<0 else vec(-.019,.241,1.073)
        wrist=vec(.334,-.119,1.143 if i==0 else 1.246) if sign<0 else vec(.074,.238,.898)
        if i==0 and sign>0:wrist=vec(.281,.139,1.118)
        m.ball('Solid',arm,.084,coat,n=7,v=4)
        m.tube('Solid',arm,elbow,.082,coat,n=8,r2=.068)
        m.ball('Solid',elbow,.069,coat,n=7,v=4)
        end=wrist if i else elbow+(wrist-elbow)*.57
        m.tube('Solid',elbow,end,.067,coat,n=8,r2=.052)
        if not i:m.tube('Solid',end,wrist,.05,skin,n=7,r2=.039)
        m.ball('Solid',wrist,(.064,.041,.062),skin,n=7,v=4)
        if i and sign<0:chai(m,wrist+vec(.038,.045,-.069),.892)
    m.tube('Solid',Z*1.366,Z*1.535,.066,skin,n=10)
    with m.at(vec(.031,0,1.575),((16.,-9.,0.) if i==0 else (-14.,-5.,0.))):
        m.ball('Solid',O,(.108,.093,.138),skin,n=12,v=7,e=.87)
        m.ball('Solid',(.102,0,.004),(.024,.023,.029),skin,n=6,v=4)
        for s in [-1.,1.]:
            m.ball('Solid',(.1,s*.037,.026),(.01,.012,.006),'3b3025',n=5,v=3)
            m.tube('Solid',(.094,s*.021,.043),(.086,s*.057,.05),.006,hair,n=4)
        if i==1:
            m.lathe('Solid',O,[(-.265,.191,.19,-.042,0),(-.117,.136,.126,-.041,0),
                    (.041,.142,.108,-.039,0),(.128,.109,.092,-.027,0),(.157,.03,.025)],hair,n=12,
                    angle=(.63,math.tau-.63))
            m.ball('Solid',(-.017,0,.098),(.133,.114,.079),hair,n=10,v=5)
        else:
            m.ball('Solid',(-.054,0,.037),(.087,.096,.103),hair,n=10,v=5)
            m.ball('Solid',(-.012,0,.103),(.119,.103,.068),hair,n=10,v=5,e=.777)
            m.ball('Solid',(.092,0,-.041),(.019,.057,.014),hair,n=7,v=3)
            if i==2:m.ball('Solid',(.038,0,-.088),(.066,.076,.055),'493a34',n=9,v=4)
        if not i:
            m.tube('Solid',Z*.103,Z*.177,.109,'eadfca',n=10,r2=.1)
            m.tube('Solid',Z*.146,Z*.165,.107,RED,n=10,caps=False)
    w.bake(m,kind='person')
    x,y,a,z,s=[(62.12,-25.836,86.,.182,1.035),(61.13,-23.65,-46.,.186,.964),
               (63.37,-23.421,-121.,.162,1.039)][i]
    w.put(m.name,x,y,a,z,s,101.,False)

def lighting(w):
    m=Mesh('CornerVanakLamps');r=w.r
    points=[(55.18,-23.623),(62.67,-30.68),(72.83,-25.29)]
    tops=[]
    for i,pt in enumerate(points):
        p=ph(w,*pt,.154);high=4.814 if i!=1 else 5.326
        with m.at(p):
            m.lathe('Metal',O,[(0.,.161),(.222,.153),(.453,.097),(high-.38,.064),
                   (high-.308,.103),(high,.081)],BLUE,n=8)
            for h in [.46,high-.286,high-.108]:
                m.tube('Metal',Z*h,Z*(h+.071),.098,BRASS,n=8)
            m.ball('Light',Z*(high+.15),(.143,.143,.231),'ffde88',n=8,v=5)
            m.tube('Metal',Z*(high+.34),Z*(high+.462),.113,BRASS,n=6,r2=.02)
            tops.append(m.point(Z*(high-.19)))
    for a,b in zip(tops[:-1],tops[1:]):
        u=np.linspace(0.,1.,14)
        q=a+u[:,None]*(b-a)-4.*(u*(1.-u))[:,None]*Z*.841
        m.pipe('Metal',q,.02,'363936',n=4)
        for j,v in enumerate(q[1:-1]):
            m.tube('Metal',v-Z*.017,v-Z*.169,.018,'484334',n=5)
            m.tube('Metal',v-Z*.217,v-Z*.149,.089,BRASS,n=6,r2=.032)
            m.ball('Light',v-Z*.268,(.064,.064,.097),'ffd892',n=6,v=4)
    w.bake(m,163.,True,'decor')

def create(w):
    cart(w)
    for i in range(3):visitor(w,i)
    lighting(w)

    cycle(w)
    cafe(w)

def cycle(w):
    m=Mesh('CornerVanakCycle')
    red='ab4432';steel='c5c7b4'
    with m.at(O,(0,0,-6.7)):
        for sign in [-1.,1.]:
            center=vec(.558*sign,0,.348)
            m.hoop('Rubber',center,.323,.029,'252422',Y,n=24,sides=6)
            m.hoop('Metal',center,.297,.011,steel,Y,n=20,sides=4)
            for j in range(16):
                a=math.tau*j/16.
                m.tube('Metal',center+((-1.)**j)*Y*.03,center+.296*vec(math.cos(a),0,math.sin(a)),.0046,steel,n=3,caps=False)
            m.tube('Metal',center-Y*.067,center+Y*.067,.037,steel,n=6)
            a=np.linspace(-.48,math.pi+.48,13)
            path=center+.359*np.c_[np.cos(a),np.zeros(len(a)),np.sin(a)]
            m.pipe('Metal',path,.021,red,n=6)
        pedal=vec(-.108,0,.309);saddle=vec(-.228,0,.797);bar=vec(.359,0,.842)
        head=vec(.416,0,.63)
        for a,b,c,d in [(pedal,saddle,red,.028),(pedal,head,red,.032),(saddle,bar,red,.021),
                        (head,bar,red,.033),(bar,(.328,0,1.071),steel,.018),
                        (saddle,(-.243,0,.941),steel,.021)]:
            m.tube('Metal',a,b,d,c,n=8)
        for s in [-1.,1.]:
            hub=vec(-.558,.048*s,.348)
            m.tube('Metal',pedal,hub,.016,red,n=6)
            m.tube('Metal',saddle,hub,.015,red,n=6)
            m.tube('Metal',head,(.558,s*.046,.348),.018,red,n=6)
            m.tube('Metal',pedal+Y*.071*s,pedal+vec(s*.133,.071*s,-.087*s),.012,steel,n=5)
            m.box('Rubber',pedal+vec(s*.133,.127*s,-.087*s),(.071,.108,.032),'242421')
            m.tube('Metal',hub,(-.66,s*.085,.787),.009,steel,n=5)
            m.tube('Metal',saddle,(-.66,s*.085,.787),.012,steel,n=5)
        m.hoop('Metal',pedal+Y*.071,.107,.016,steel,Y,n=12,sides=5)
        m.tube('Metal',(-.554,.072,.407),(-.109,.072,.423),.012,'594d38',n=5)
        m.ball('Timber',(-.238,0,.932),(.155,.108,.044),'654739',n=9,v=4)
        m.pipe('Metal',[(.242,-.31,1.038),(.291,-.178,1.062),(.332,0,1.071),
              (.291,.178,1.062),(.242,.31,1.038)],.019,steel,n=7)
        for s in [-1.,1.]:
            m.tube('Rubber',(.287,.191*s,1.055),(.237,.328*s,1.038),.025,'4d3726',n=8)
        m.box('Timber',(.611,0,.858),(.291,.383,.216),'b58758')
        for z in [.776,.827,.882,.95]:
            m.box('Solid',(.611,0,z),(.303,.394,.021),'e6b974')
        # A small bouquet wrapped in kraft paper in the carrier.
        for i in range(7):
            a=math.tau*i/7
            tip=vec(.623+.132*math.cos(a),.171*math.sin(a),1.034+.056*math.sin(a*3))
            m.tube('Solid',(.631,0,.927),tip,.024,'5b7f39',n=5,caps=False)
            m.ball('Solid',tip,.048,[HONEY,'e66e52','d84d68'][i%3],n=6,v=3)
        m.tube('Metal',pedal+X*.09,(.108,.217,-.024),.011,'544534',n=5)
    w.bake(m,kind='cycle')
    w.put(m.name,65.192,-15.277,-29.58,.16,1.,108.)

def cafe(w):
    m=Mesh('CornerVanakCafe')
    m.lathe('Metal',O,[(.018,.275),(.043,.283),(.141,.067),(.716,.042)],BLUE,n=10)
    m.tube('Timber',Z*.712,Z*.784,.471,'ae7445',n=16)
    m.hoop('Metal',Z*.753,.476,.009,BRASS,n=16,sides=4)
    for i in [-1.,1.]:
        chai(m,vec(.098,.261*i,.785))
        with m.at(vec(.009,.804*i,0.),8.*i):
            for j in [-1.,1.]:
                for k in [-1.,1.]:
                    m.tube('Timber',(.196*j,.194*k,0),(.16*j,.163*k,.459),.025,WOOD,n=5)
                m.tube('Timber',(.159*j,.163*i,.433),(.161*j,.212*i,.928),.028,WOOD,n=6)
            for j in range(4):
                m.box('Timber',((j-1.5)*.102,0,.451),(.096,.409,.059),'bc8354')
            for h in [.783,.883]:
                m.box('Timber',(0,.214*i,h),(.381,.039,.086),'be824b')
    w.bake(m,kind='furniture')
    w.put(m.name,67.741,-23.493,-17.,.16,1.,116.)
    w.put(m.name,58.441,-29.223,37.,.16,.96,116.)
    m=Mesh('CornerVanakShade')
    m.tube('Metal',Z*.772,Z*2.772,.029,BRASS,n=8)
    m.ball('Metal',Z*2.764,.064,BRASS,n=8,v=4)
    for j in range(12):
        a=np.linspace(j*math.pi/6,(j+1)*math.pi/6,4)
        radial=np.c_[np.cos(a),np.sin(a)]
        xy=arr([.025,.588,1.21,1.373])[:,None,None]*radial
        p=np.concatenate((xy,np.broadcast_to(arr([2.718,2.602,2.399,2.299])[:,None,None],(4,4,1))),axis=-1)
        c='aa4237' if j%2 else 'f6d7a3'
        m.grid('Solid',p,c,flip=True)
        m.grid('Solid',p-Z*.017,tone(c,.787))
        m.grid('Solid',[p[-1],p[-1]-Z*.157],c,flip=True)
        m.pipe('Metal',p[:,0]-Z*.028,.014,BRASS,n=4)
        m.ball('Metal',p[-1,0]-Z*.17,.033,BRASS,n=6,v=3)
    w.bake(m,kind='shade')
    w.put(m.name,67.741,-23.493,-17.,.16,1.,116.)
