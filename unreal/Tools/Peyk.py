"""پیک • street transport on two wheels. All dimensions in metres.
Axles point right. All moving parts are instanced from actual steering and axle origins,
not a texture animation. Both styles use the same levers, signal logic and plate stock.
"""
from Form import *
from Signsmith import script
from scipy.interpolate import PchipInterpolator as PCH

BONE='f3ead9'
AL='bcbcbc'
SILVER='c4c2b5'
SOOT='232122'
INK='111317'
WARM='635047'
BLACK='292931'
RUST='98402c'
TEAL='1f666c'
NAVY='16385c'
GILT='dea65d'
STRIPE='efc387'
DARK='121620'
CARMINE='b92624'
CLAY='c24632'
CITRON='ffb61d'
def end(m,a,b,r,c=AL,n=8,mat='Metal',r2=None):
    m.tube(mat,a,b,r,c,n,r2=r2)
def bright(m,a,b,r,c=AL,n=12):
    m.tube('Chrome',a,b,r,c,n)
def pair(m):
    for s in (1,-1):
        with m.at(s=(1,s,1)):yield s
def stripe(m,pts,c,w=.002):m.pipe('Car',pts,w,c,6)
def curve(pts,n=32):
    q=arr(pts);u=np.r_[0.,np.cumsum(dist(np.diff(q,axis=0)))]
    return PCH(u,q)(np.linspace(0,u[-1],n))
def sign(m,line,p,w,h,c,**kw):
    script(m,line,p,w,h,c,style='Vazirmatn',weight=823,detail=2,**kw)
def oval(origin,ry,rz,p=.57,count=32):
    a=samples(count)
    return arr(origin)+spow(np.cos(a),p)[:,None]*Y*ry+spow(np.sin(a),p)[:,None]*Z*rz
def wheel(m,modern):
    r=.233 if modern else .298
    rim=.147 if modern else .218
    w=.049 if modern else .042
    b=frame(Y)
    prof=[(-w*.84,rim-.006),(-w,rim+.013),(-w,r-.037),(-w*.95,r-.025),(-w*.64,r-.011),(-w*.39,r-.003),(-w*.15,r),(.0,r)]
    m.lathe('Sidewalls',O,prof+[(-y,z) for y,z in prof[-2::-1]],'343438',56,b)
    # Four bead edges, angled drainage grooves each side of the central rib.
    for s in pair(m):
        m.hoop('Rubber',Y*.995*w,rim+.019,.0022,'19191b',Y,48,4)
        m.hoop('Rubber',Y*.978*w,r-.031,.0018,'24242b',Y,48,4)
        m.hoop('Rubber',Y*.211*w,r-.0012,.0021,'121212',Y,54,4)
        for j in range(32):
            with m.at(O,(0,360*j/32+(0 if s>0 else 4),0)):
                m.pipe('Rubber',[(r-.002,w*.25,-.022),(r-.009,w*.59,-.014),(r-.025,w*.957,.006)],.0021,INK,4)
        hub=.086 if modern else .061
        end(m,O,Y*.052,hub,'615d5b',28)
        bright(m,Y*.051,Y*.058,hub*.84,'a5a49c',24)
        end(m,Y*.057,Y*.065,hub*.42,BLACK,14)
        bright(m,Y*.064,Y*.072,.018,AL,12)
        for a in samples(5)[:-1]:
            p=vec(cos(a)*.031,.054,sin(a)*.031)
            end(m,p,p+Y*.008,.005,'564d49',6)
        # Spoke nipples are staggered around the rim.
        if not modern:
            for j in range(18):
                a=tau*(j+.5*(s<0))/18
                t=a+(.51 if j%2 else -.51)
                p=vec(.052*cos(t),.036,.052*sin(t));q=vec((rim-.011)*cos(a),.007,(rim-.011)*sin(a))
                bright(m,p,q,.00175,'b0afa8',5)
                end(m,q,q+unit(p-q)*.012,.0039,'767467',5)
        else:
            for i in range(6):
                with m.at(O,(0,i*60,0)):
                    m.bevel('Metal',(.108,.012,.019),(.105,.036,.028),.006,'454042',(0,15,0))
                    m.bevel('Chrome',(.104,.028,.026),(.097,.005,.012),.002,'bcb7a6',(0,15,0))
            m.hoop('Car',Y*.042,rim-.005,.0037,BONE,Y,38,6)
    rw=w*.82
    m.lathe('Chrome',O,[(-rw,rim-.019),(-rw-.004,rim-.009),(-rw,rim+.007),(-.011,rim+.006),(.011,rim+.006),(rw,rim+.007),(rw+.003,rim-.011),(rw,rim-.018),(.0,rim-.024),(-rw,rim-.019)],'b8b9b4' if not modern else '706d65',48,b)

def mudguard(m,axis,r,w,front,c):
    # Wrapped edges follow a cylindrical section, independent of rim rotation.
    a=samples(26,*((.73,2.78) if front else (.23,3.35)))
    radius=r+.022
    cols=[(-1,-.024),(-1,-.011),(-.9,-.003),(-.7,.005),(-.37,.009),(0.,.011),(.37,.009),(.7,.005),(.9,-.003),(1,-.011),(1,-.024)]
    pts=arr(axis)+arr([(radius+h)*np.stack((np.cos(a),a*0.,np.sin(a)),axis=1)+Y*y*w for y,h in cols])
    m.grid('Car' if c!=AL else 'Chrome',pts,c,flip=True)
    m.grid('Metal',pts-Z*.0029,'2b2d2f')
    for q in (pts[0],pts[-1],pts[:,0],pts[:,-1]):m.pipe('Chrome',q,.0036,SILVER,7)
    if front:
        for s in pair(m):
            for t in (1.08,2.58):
                target=vec(cos(t)*(radius-.017),w,sin(t)*(radius-.017))
                end(m,arr(axis)+vec(-.034,.081,.121),arr(axis)+target,.0047,AL,6)
    else:
        m.bevel('Rubber',arr(axis)+vec(-radius+.009,0,.014),(.023,w*2.2,.293),.007,BLACK,(0,-7,0))

def plate(m,code,x,z,pitch):
    with m.at((x,0,z),(0,pitch,0)):
        m.bevel('Rubber',O,(.025,.184,.167),.011,BLACK)
        m.bevel('Metal',(-.014,0,0.),(.006,.176,.156),.0029,'edeeeb',steps=2)
        m.box('Car',(-.0175,-.071,.03),(.001,.030,.09),'1a4689')
        m.box('Solid',(-.0175,0,-.009),(.001,.17,.0023),'908979')
        # Synthetic district and registration numbers. They aren't scraped from traffic.
        sign(m,code[:3],(-.0185,.016,.032),.132,.066,INK,right=Y,mat='Solid')
        sign(m,code[3:],(-.0185,0,-.045),.151,.056,INK,right=Y,mat='Solid')
        for s in pair(m):
            end(m,(-.016,.075,.064),(-.022,.075,.064),.0037,'959188',6)
        m.box('White',(-.0185,-.071,.047),(.001,.021,.0037),'f2e7b3')
def blinker(m,p,sgn,forward=False):
    color=opacity('ff8507',1. if sgn>0 else 0.)
    with m.at(p,0 if forward else (0,180,0)):
        end(m,-X*.044,O,.028,BLACK,14)
        bright(m,-X*.014,X*.001,.031,SILVER,14)
        m.ball('TurnStrip',O,(.023,.028,.028),color,n=14,e=.65)
        m.hoop('Car',X*.021,.017,.0013,'af4011',X,14,4)
def tail(m,pos,modern=False):
    with m.at(pos):
        m.bevel('Rubber',O,(.102,.19,.088),.032,BLACK,steps=2)
        m.bevel('Chrome',(-.034,0,0),(.046,.18,.077),.019,'b1ae9e')
        m.bevel('Car',(-.045,0,0),(.052,.171,.071),.019,'99211d',steps=2)
        for k in (-1,1):
            m.bevel('StopStrip',(-.067,.04*k,0),(.014,.067,.052),.006,'f63119')
            for i in range(6):
                m.box('Car',(-.0745,.04*k+.010*(i-2.5),0.),(.002,.0013,.049),'9b1214')
        m.box('Sign',(-.054,0,-.037),(.033,.101,.011),'edd79e')
        for s in pair(m):
            end(m,(.041,.06,-.014),(.033,.161,-.009),.012,BLACK)
            blinker(m,(.01,.166,-.009),s)
def shock(m,a,b,c=AL):
    a,b=arr(a),arr(b)
    with m.at(a,frame(b-a)):
        h=dist(b-a)
        end(m,-Z*.01,Z*.075,.025,BLACK)
        bright(m,Z*.063,Z*(h-.04),.014,'dedcda')
        for z in (.071,h-.051):
            end(m,Z*(z-.008),Z*(z+.008),.033,'817c76',12)
        end(m,Z*(h-.053),Z*h,.024,BLACK)
        t=samples(115,0,10.34*tau)
        m.pipe('Chrome',np.stack([.027*np.cos(t),.027*np.sin(t),np.linspace(.078,h-.061,len(t))],axis=-1),.0051,c,6)
        for z in (0,h):bright(m,(0,-.03,z),(0,.033,z),.012,AL,8)

def headglass(m,pos):
    # Sheet with a real opening for the rider, beaded rim, a crease and four grommets.
    def bend(p):
        p=arr(p).copy()
        p[:,0]-=.205*p[:,2]+.83*p[:,1]**2
        return p
    with m.at(pos):
        inner=oval((0,.0,.403),.176,.076,.63,48)
        outer=oval((0,.0,.294),.281,.335,.39,48)
        pts=arr([bend(lerp(inner,outer,u)) for u in samples(8,0.,1.)])
        m.grid('Glass',pts,'bfd9e425')
        m.pipe('Rubber',pts[0],.0087,'191d23',9,closed=True)
        m.pipe('Rubber',pts[-1],.0043,'373a40',7,closed=True)
        for s in pair(m):
            holes=bend([[0,.229,.022],[0,.225,.246]])
            m.pipe('Chrome',[(.014,.081,-.164),(-.029,.194,-.08),*(holes-X*.012),(-.083,.225,.262)],.0072,SILVER,9)
            for pt in holes:
                end(m,pt-X*.014,pt+X*.009,.016,BLACK,10)
                bright(m,pt+X*.008,pt+X*.013,.006)
            m.pipe('White',bend(lerp(inner,outer,.983))[2:10],.0019,'9aa5ac',5)

def grips(m,modern,custom=False):
    # Grip centre = (+.264, ±.323, 1.045).
    height=1.045
    for s in pair(m):
        points=curve([(.382,.0,.923),(.37,.118,.934),(.328,.18,1.027),(.309,.228,height),(.242,.39,height)],12)
        m.pipe('Chrome',points,.012,AL,9)
        with m.at((.264,.323,height),21):
            end(m,-Y*.07,Y*.073,.0182,INK,14,'Rubber')
            bright(m,Y*.064,Y*.082,.0195,SILVER)
            for i in range(7):
                m.hoop('Rubber',Y*(-.049+i*.017),.018,.00145,'434347',Y,12,4)
            end(m,-Y*.071,-Y*.065,.027,BLACK)
            m.bevel('Rubber',(0,-.092,0),(.057,.046,.061),.014,INK)
            m.box('Car',(-.021,-.093,.02),(.021,.027,.019),RUST if s>0 else TEAL)
            m.pipe('Metal',[(.017,-.094,-.015),(.059,-.065,-.015),(.049,.046,-.021),(.042,.082,-.019)],.0058,AL,8)
            m.ball('Chrome',(.043,.081,-.019),.009,AL,n=8)
        m.pipe('Rubber',[(.308,.224,1.047),(.436,.18,1.019),(.444,.065,.906),(.381,.058,.712)],.0055,INK,6)
        if custom:continue
        m.pipe('Chrome',[(.307,.227,1.057),(.322,.258,1.156),(.299,.34,1.232)],.0075,AL,8)
        with m.at((.302,.357,1.235),(-24,-3,0)):
            m.ball('Rubber',O,(.026,.068,.054 if modern else .065),BLACK,n=20,e=.75 if modern else 1.)
            m.ball('Chrome',(-.014,0,0),(.0128,.062,.048 if modern else .059),'b3c3ce',n=20)
            m.hoop('Metal',(-.012,0,0),.057 if modern else .059,.0022,'92918e',X,22,5)

def instruments(m,modern):
    if modern:
        with m.at((.313,0,1.034),(0,55,0)):
            m.bevel('DarkGlass',O,(.025,.144,.083),.011,INK,steps=3)
            m.bevel('Sign',(-.011,0,0),(.005,.122,.062),.002,'144752')
            for j in range(9):
                m.box('White',(-.015,-.047+j*.011,-.019),(.002,.006,.004),'9efded' if j<6 else '20292d')
    else:
        for s in pair(m):
            with m.at((.395,.059,1.014),(0,31,0)):
                end(m,-Z*.091,O,.054,BLACK,22)
                bright(m,-Z*.018,Z*.006,.056,SILVER,24)
                m.disc('Solid',Z*.007,.051,'1c2024',n=22)
                for a in samples(12,-pi*.27,pi*1.27):
                    m.box('White',polar(a,.043,.008),(.006,.0017,.001),'efdfad',degrees(a))
                m.box('Sign',(.011,.003,.009),(.05,.002,.001),'e64927',19 if s>0 else 82)
                m.disc('Metal',Z*.011,.007,'ada38b',n=12)

def head(m,modern,c,shield,custom=False):
    axle=vec(.61,0,.233) if modern else vec(.647,0,.298)
    mudguard(m,axle,axle[2],.069 if modern else .059,True,c if modern else AL)
    for s in pair(m):
        p=vec(axle[0],.079,axle[2]);q=vec(.376,.079,.919)
        end(m,p-vec(-.013,0,.03),lerp(p,q,.45),.022,'5f6269',12)
        bright(m,lerp(p,q,.426),q,.016)
        for v in (.13,.41,.452,.714,.93):
            end(m,lerp(p,q,v),lerp(p,q,v+.024),.024,BLACK,12)
        end(m,p-Y*.024,p+Y*.029,.014,BONE,6)
        end(m,lerp(p,q,.67),lerp(p,q,.947),.026,BLACK if modern else c,12,'Car')
    end(m,(.38,0,.931),(.502,0,.627),.045,BLACK,12)
    for z in (.701,.906):
        m.bevel('Metal',(.391+(.906-z)*.397,0,z),(.084,.217,.028),.009,'8b8782')
        for s in pair(m):
            end(m,(.39,.079,.912),(.39,.079,.939),.014,'d7d4ca',6)
    if modern:
        # Integrated headlamp with a short upper brow.
        m.ball('Car',(.398,0,.992),(.112,.223,.089),c,n=32,e=.67)
        m.ball('Car',(.474,0,1.017),(.083,.106,.089),c,n=32)
        with m.at((.523,0,1.014),(0,4,0)):
            bright(m,-X*.012,X*.021,.081,SILVER,28)
            end(m,X*.019,X*.026,.077,BLACK,28)
            m.hoop('Light',X*.026,.069,.0038,'bfffff',X,32)
            m.ball('White',X*.026,(.009,.052,.052),'93adb5',n=22)
            m.ball('Light',X*.028,(.01,.031,.029),'e8f8fb',n=18)
        for s in pair(m):blinker(m,(.47,.169,.989),s,True)
    else:
        # Rubber gasket, fluted reflector, chromed rectangular headlamp.
        m.bevel('Rubber',(.489,0,.82),(.159,.227,.155),.042,BLACK,steps=3)
        m.bevel('Chrome',(.549,0,.82),(.071,.224,.147),.019,SILVER,steps=3)
        m.bevel('Metal',(.572,0,.82),(.029,.213,.133),.014,BLACK,steps=2)
        m.bevel('White',(.57,0,.82),(.039,.204,.125),.018,'d9cfbb',steps=3)
        m.ball('Light',(.589,0,.821),(.006,.074,.046),'ffde98',n=16,e=.85)
        for t in range(-7,8):
            m.box('Sign',(.596,.012*t,.82),(.001,.0023,.102),'edd8b8')
        for s in pair(m):
            end(m,(.478,.06,.825),(.478,.164,.825),.012,BLACK)
            blinker(m,(.49,.169,.825),s,True)
        if shield:headglass(m,(.492,0,.959))
    grips(m,modern,custom)
    if not custom:instruments(m,modern)

def stand(m,modern):
    end(m,(-.253,-.119,.214),(-.347,-.296,.056),.013,BLACK,8)
    m.bevel('Metal',(-.34,-.294,.052),(.081,.048,.017),.008,'424346',(0,0,10))
    end(m,(-.29,-.211,.133),(-.297,-.283,.113),.008,AL,6)

def bench(m,modern):
    if modern:
        profile=[(.686,.303,.14,-.274,0),(.703,.345,.161,-.273,0),(.735,.36,.163,-.274,0),(.758,.365,.166,-.273,0),(.789,.339,.159,-.28,0),(.804,.288,.133,-.303,0),(.81,.0,.0,-.304,0)]
        seat='573831'
    else:
        profile=[(.65,.342,.119,-.342,0),(.679,.362,.135,-.343,0),(.744,.368,.146,-.344,0),(.765,.357,.144,-.342,0),(.778,.343,.129,-.344,0),(.782,.31,.113,-.344,0),(.783,.0,.0,-.344,0)]
        seat='272729'
    m.lathe('Rubber',O,profile,seat,40,e=.663 if modern else .453)
    z,rx,ry,x,y=profile[3]
    p=oval(O,rx+.001,ry+.002,.663 if modern else .453,54)
    m.pipe('Car',vec(x,y,z)+np.stack([p[:,1],p[:,2],p[:,0]],axis=1),.0031,'ddd2ba',7,closed=True)
    if not modern:
        for j in range(10):
            u=-.047-j*.064
            m.pipe('Rubber',[(u,-.119,.775),(u,-.066,.7828),(u,.066,.7828),(u,.119,.775)],.0023,'171719',6)
        m.bevel('Rubber',(-.376,0,.745),(.036,.301,.091),.016,'151617',steps=2)
        for s in pair(m):end(m,(-.376,.144,.721),(-.376,.155,.721),.009,AL,10)
def rack(m,modern):
    z=.801 if modern else .759
    with m.at((-.777 if modern else -.812,0,z)):
        for s in pair(m):
            m.pipe('Chrome',[(.244,.143,-.114),(.164,.15,-.105),(.116,.155,.007),(-.113,.155,.006),(-.147,.126,.006),(-.15,.0,.006)],.0103,AL,9)
            bright(m,(.19,.128,-.159),(-.097,.144,-.002),.009)
        for x in (-.106,-.042,.025,.09):bright(m,(x,-.151,0),(x,.151,0),.006)

def bundle(m):
    # Tied wool runner, concentric roll under the fringes.
    with m.at((-.8,.011,.878),7):
        end(m,-Y*.303,Y*.303,.104,'712b23',24,'Solid')
        for s in pair(m):
            end(m,Y*.125,Y*.307,.106,'aa4131',30,'Solid')
            for y in (.029,.064,.094,.113,.122,.167,.219,.247,.26,.269,.291):
                m.hoop('Solid',Y*y,.106,.004 if y<.29 else .007,'c69151' if y<.26 else 'd9cfaf',Y,26,5)
            for i in range(19):
                with m.at(O,(0,i*360/19,0)):
                    m.box('Solid',(.105,.199,0),(.006,.039,.026),'e7c186',(0,0,45))
                    m.box('Solid',(.108,.199,0),(.004,.016,.009),TEAL)
                    m.pipe('Solid',[(.101,.299,.0),(.102,.318,.002),(.091,.351,.005)],.0047,'e5d39e',5)
            for j in range(1,8):
                m.hoop('Solid',Y*.309,.013*j,.0069,'ceaf84' if j%2 else '6a2120',Y,20,5)
            m.hoop('Rubber',Y*.117,.109,.012,INK,Y,26,6)
            end(m,(.054,.119,-.084),(.055,.132,-.153),.01,BLACK)
            end(m,(-.054,.119,-.084),(-.069,.134,-.151),.01,BLACK)

def parcel(m,modern,c):
    dark='124654' if not modern else '9a3328'
    with m.at((-.782 if modern else -.804,0,.985 if modern else .947)):
        m.bevel('Rubber',O,(.386,.46,.357),.047,dark,steps=3)
        m.bevel('Car',(.0,0,.049),(.39,.467,.263),.045,c,steps=3)
        m.bevel('Rubber',(0,0,.153),(.399,.476,.03),.013,INK,steps=2)
        m.bevel('Car',(0,0,.187),(.406,.481,.065),.026,c,steps=3)
        for s in pair(m):
            m.box('Solid',(-.194,.132,-.139),(.006,.078,.023),'b1261e')
            m.bevel('Metal',(-.202,.157,.141),(.018,.045,.065),.006,'83817a')
            m.box('White',(.0,.234,-.06),(.282,.004,.009),BONE)
            with m.at((0,.234,.032),90):
                sign(m,'پیک',(.002,0,0),.19,.111,dark,mat='Solid')
        m.box('White',(-.196,0,-.061),(.003,.383,.007),BONE)
        sign(m,'شمیران',(-.196,0,.035),.295,.132,dark,right=Y,mat='Solid')
        m.bevel('Rubber',(0,0,.226),(.043,.135,.029),.012,BLACK,steps=2)

def classic(m,c):
    axle=vec(-.647,0,.298)
    mudguard(m,axle,axle[2],.064,False,AL)
    bench(m,False)
    # Pressed frame, chain case, paired shocks and crank case.
    for s in pair(m):
        m.pipe('Metal',[(.398,.042,.755),(.204,.071,.223),(-.197,.088,.223),(-.455,.115,.616),(-.752,.097,.675)],.024,'212123',10)
        end(m,(-.164,.084,.315),axle+Y*.091,.026,BLACK)
        end(m,(-.4,.082,.657),(.417,.041,.764),.026,BLACK)
        shock(m,(-.611,.121,.295),(-.486,.141,.672))
        m.bevel('Car',(-.243,.104,.547),(.289,.054,.188),.025,c,(0,7,0),steps=3)
        m.bevel('Rubber',(-.247,.127,.578),(.243,.016,.061),.007,BLACK,(0,7,0))
        for j in range(5):m.box('Metal',(-.324+j*.027,.138,.567+j*.003),(.016,.005,.037),AL,(0,17,0))
        end(m,(-.122,.136,.503),(-.122,.15,.503),.013,SILVER,8)
        end(m,(-.051,.106,.236),(-.051,.25,.236),.015,BLACK)
        end(m,(-.051,.168,.24),(-.051,.256,.24),.024,BLACK,12,'Rubber')
        end(m,(-.456,.11,.319),(-.456,.197,.319),.016,BLACK)

    # Tank and pinstriping drawn on its compound surface from the same section data.
    rows=[(.562,.161,.063,.134,0),(.593,.207,.106,.142,0),(.664,.241,.137,.151,0),(.738,.256,.152,.157,0),(.793,.227,.139,.178,0),(.826,.173,.104,.193,0),(.846,.096,.058,.214,0),(.85,0.,0.,.22,0)]
    interp=PCH([r[0] for r in rows],[r[1:4] for r in rows])
    z=np.linspace(.562,.85,19)
    m.lathe('Car',O,[(a,*interp(a),.0) for a in z],c,40,e=.785)
    for s in pair(m):
        def side(z,a):
            rx,ry,x=interp(z)
            return vec(x+rx*spow(cos(a),.785),ry*spow(sin(a),.785)+.002,z)
        p=arr([[side(.657+.066*u+.037*sin(2.4*u)+k*.005,t) for u,t in zip(np.linspace(0,1,30),np.linspace(2.85,.391,30))] for k in range(6)])
        m.grid('Car',p,STRIPE,flip=True)
        stripe(m,p[0]-Z*.009,'edab58',.003)
        m.ball('Chrome',(.191,.154,.724),(.072,.006,.024),SILVER,(0,7,0),n=20,e=.76)
        m.ball('DarkGlass',(.191,.159,.724),(.052,.003,.015),NAVY,(0,7,0),n=16)
        m.box('Metal',(.192,.163,.724),(.052,.003,.006),BONE,(0,7,0))
    end(m,(.23,0,.843),(.23,0,.855),.042,BLACK,18)
    bright(m,(.23,0,.851),(.23,0,.865),.038,BONE,18)
    m.box('Metal',(.229,0,.866),(.042,.021,.004),AL)
    # Cast finned engine, oil filler, clutch housing and heat shield.
    m.bevel('Metal',(-.012,0,.318),(.351,.237,.217),.061,'777575',steps=3)
    with m.at((.053,0,.389),(0,-15,0)):
        m.bevel('Metal',(0,0,.076),(.158,.153,.205),.025,'383436',steps=2)
        for j in range(10):
            m.bevel('Metal',(0,0,.016+.017*j),(.192,.208,.008),.003,'a69f91')
        m.bevel('Metal',(0,0,.182),(.18,.19,.042),.016,'aba89e')
        for s in pair(m):
            end(m,(-.034,.047,.185),(-.034,.047,.215),.014,INK)
            m.pipe('Rubber',[(-.037,.097,.138),(-.097,.103,.181),(-.204,.084,.224)],.006,BLACK,8)
    for s in pair(m):
        end(m,(.051,.109,.319),(.051,.151,.319),.089,'8e8c8c',22)
        bright(m,(.051,.143,.319),(.051,.156,.319),.067,'aaa59e',22)
        m.hoop('Metal',(.051,.156,.319),.056,.0026,'736e6b',Y,22)
        for a in samples(8)[:-1]:
            q=vec(.051+cos(a)*.079,.15,.319+sin(a)*.079)
            end(m,q,q+Y*.007,.006,BLACK,6)
    m.bevel('Metal',(-.411,-.094,.319),(.602,.036,.101),.017,'433f41',steps=2)
    m.box('Chrome',(-.418,-.115,.332),(.47,.009,.017),'827b72')
    m.pipe('Chrome',curve([(.113,.084,.544),(.234,.097,.51),(.279,.134,.331),(.236,.156,.2),(.072,.173,.171),(-.413,.163,.222)],22),.021,AL,12)
    end(m,(-.237,.164,.206),(-.904,.166,.294),.034,'998c7b',18,'Chrome',.059)
    bright(m,(-.849,.166,.288),(-.912,.166,.295),.055,'c9c1b7',20)
    end(m,(-.905,.166,.295),(-.92,.166,.295),.038,INK,16)
    m.bevel('Chrome',(-.547,.215,.257),(.457,.018,.062),.008,SILVER,(0,-7.5,0))
    for i in range(9):
        m.box('Solid',(-.721+.043*i,.225,.281-i*.0057),(.014,.002,.037),BLACK,(0,18,0))
    tail(m,(-.939,0,.65))
    rack(m,False)


def vespa(m,c):
    mudguard(m,(-.61,0,.233),.233,.066,False,'3c3939')
    bench(m,True)
    profile=[(.257,.102,.061,-.506,.0),(.286,.293,.117,-.469,.0),(.341,.363,.166,-.47,.0),(.464,.389,.207,-.457,.0),(.529,.404,.228,-.439,.0),(.611,.426,.226,-.417,.0),(.662,.426,.199,-.38,.0),(.691,.385,.186,-.328,.0),(.722,.326,.155,-.283,.0),(.735,.281,.095,-.247,.0)]
    m.lathe('Car',O,profile,c,40,e=.698)
    m.bevel('Solid',(-.018,0,.194),(.714,.36,.099),.049,BLACK,steps=3)
    m.bevel('Car',(.019,0,.18),(.706,.374,.102),.045,c,steps=3)
    m.bevel('Rubber',(.048,0,.236),(.495,.339,.031),.014,'393638')
    # An open footwell with a rolled hem. Narrower at the top.
    profile=[(.176,.044,.171,.243,0),(.231,.099,.182,.244,0),(.28,.071,.201,.274,0),(.42,.067,.219,.356,0),(.628,.089,.246,.391,0),(.763,.105,.235,.417,0),(.832,.082,.178,.413,0),(.875,.055,.092,.4,0)]
    m.lathe('Car',O,profile,c,36,e=.81)
    m.ball('Car',(.423,0,.675),(.121,.134,.196),c,n=26)
    for s in pair(m):
        m.pipe('Chrome',[(x,y,h) for h,rx,y,x,_ in profile],.007,SILVER,8)
        m.pipe('Chrome',[(.32,.18,.188),(.12,.18,.166),(-.21,.18,.163),(-.306,.154,.181)],.008,SILVER,8)
        for i in range(4):
            m.box('Metal',(.051,.051+i*.027,.255),(.311,.006,.008),SILVER)
        shock(m,(-.606,.11,.228),(-.51,.147,.541),'9d8568')
        m.bevel('Metal',(-.461,.092,.23),(.438,.087,.132),.041,'403c39',steps=3)
        m.ball('Car',(-.469,.201,.50),(.295,.042,.123),c,(0,-9,0),n=32,e=.881)
        with m.at((-.441,.244,.513),(0,-9,0)):
            m.pipe('Chrome',[(-.288,-.034,.018),(-.157,-.007,.006),(.0,0,.0),(.111,-.004,0),(.189,-.015,0)],.005,SILVER,8)
            for j in range(4):
                m.box('Metal',(-.111+j*.034,-.003,-.036),(.012,.007,.04),AL,(0,25,0))
        end(m,(-.521,.127,.238),(-.63,.15,.251),.061,BLACK,14)
        end(m,(-.534,.142,.238),(-.62,.174,.25),.04,'898680',12)
        m.bevel('Rubber',(.469,.162,.678),(.026,.083,.158),.013,INK,(-35,1,0),steps=2)
        m.bevel('White',(.477,.157,.678),(.014,.057,.133),.007,'c3dae4',(-35,2,0),steps=2)
    for i in range(4):
        m.bevel('Rubber',(.538,0,.632+i*.026),(.016,.087,.016),.007,SOOT)
    m.ball('Metal',(.539,0,.778),(.006,.031,.04),GILT,n=12)
    tail(m,(-.824,0,.619),True)
    rack(m,True)
    m.bevel('Rubber',(-.833,0,.486),(.043,.134,.18),.015,BLACK,(0,-22,0))

def buildBody(m,modern,c,code,back):
    (vespa if modern else classic)(m,c)
    plate(m,code,-.881 if modern else -.987,.466 if modern else .518,-13)
    if back=='box':
        parcel(m,modern,CITRON if not modern else BONE)
    if back=='wool':
        bundle(m)

def contact(m,modern):
    a=.61 if modern else .647
    m.rect('Shadow',(.0,0,.014),2.27,1.067,'141312bf',right=X,up=Y)
    m.rect('Shadow',(.0,0,.018),1.92,.681,'141312c4',right=X,up=Y)
    for x in (a,-a):
        m.rect('Shadow',(x,0,.011),.614,.291,'060910f5',right=X,up=Y)
def parked(m,s):
    modern,c,code,back,shield=s
    a=.61 if modern else .647
    r=.233 if modern else .298
    # The lean pivot is at the bottom of the tire cross-section, not its axle.
    turn=-12 if modern else -9
    z=.036
    with m.at(Z*z,(0,0,-9.75)):
        with m.at(-Z*z):
            buildBody(m,modern,c,code,back)
            stand(m,modern)
            with m.at((-a,0,r)):wheel(m,modern)
            with m.at((a,0,r),turn):
                wheel(m,modern)
                with m.at((-a,0,-r)):head(m,modern,c,shield)
    contact(m,modern)
SKUS=[
    ('Peyk',False,NAVY,'۱۴۶۷۲۳۱','box',True),
    ('Sadaf',True,'f2e1bb','۱۴۹۵۱۶۳','box',False),
    ('Anar',True,'d32827','۱۳۷۸۰۳۹','',False),
    ('Karaj',False,'692022','۱۴۸۳۱۶۸','wool',False),
    ('Simin',False,'343c40','۱۳۴۸۵۹۰','',True),
    ('Sabz',True,'4fa796','۱۴۳۵۳۹۲','',False)]
def build():
    for name,*details in SKUS:
        modern,c,code,back,shield=details
        m=Mesh(name+'Still')
        parked(m,details)
        print(name,'park',m.save(),end=' ')
        if name=='Peyk' or name=='Sadaf':
            for component,fn,args in [('Axle',wheel,[modern]),('Base',contact,[modern])]:
                m=Mesh(name+component)
                fn(m,*args)
                print(component,m.save(),end=' ')
        if name not in ['Simin','Sabz']:
            m=Mesh(name+'Body');buildBody(m,modern,c,code,back)
            print('body',m.save(),end=' ')
            m=Mesh(name+'Fork')
            with m.at((-.61,0,-.233) if modern else (-.647,0,-.298)):head(m,modern,c,shield)
            print('fork',m.save(),end=' ')
        print()
if __name__=='__main__':build()

