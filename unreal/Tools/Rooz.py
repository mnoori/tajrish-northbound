"""Rooz, street inspector 17. Dimensions in metres. Four wheels, service hatch and a real pan/tilt housing."""
from Letters import *
ivory='f2edda';grey='686e69';iron='273237';orange='fe691c';ruby='e13816';brass='fdb746'
navy='133a46'; black='191e25';light='81fdf1'
def graphics():
    a=Image.new('RGB',(1024,512),'#172c31')
    d=ImageDraw.Draw(a)
    tx(d,'روز',678,116,490,189,'#fff6de','fa',900)
    burst(d,205,132,111,'#ff9c2d',18,.52)
    d.ellipse((156,85,252,181),fill='#ffb431')
    d.ellipse((185,96,246,157),fill='#172c31')
    d.rectangle((0,256,1023,511),fill='#ff8724')
    tx(d,'خدمات شهری',675,373,572,144,'#152b34','fa',873)
    tx(d,'۱۷',183,376,230,171,'#162f3d','fa',864)
    d.rectangle((344,302,354,446),fill='#172c31')
    a.save(art/'Type'/'Inspection.png')
def screw(m,p,axis=X,r=.005):
    m.disc('Rubber',p,r*1.18,black,axis,10)
    m.tube('Chrome',p,p+r*.37*axis,r,'d6ccc0',8)
    m.disc('Metal',p+r*.38*axis,r*.48,iron,axis,6)
def tire(m):
    m.tube('Chrome',(0,0,0),(0,.057,0),.037,grey,14)
    m.lathe('Rubber',O,[(-.046,.078),(-.042,.114),(-.027,.129),(-.013,.134),(.024,.134),(.037,.129),(.046,.112),(.049,.105),(.048,.093),(.05,.092),(.051,.081),(.049,.075),(.036,.071)],'211f20',42,(0,0,90))
    for j in range(28):
        a=j*tau/28
        for side in [-1,1]:
            with m.at((.133*cos(a),side*.023,.133*sin(a)),(0,degrees(a),0.)):
                m.box('Rubber',O,(.011,.041,.0195),'323236',(0,0,8.*side))
    for k,col in [(.105,'15171b'),(.083,'474341'),(.073,'1d1f21')]:
        m.hoop('Rubber',(0,.0481,0),k,.0023,col,Y,32,4)
    m.tube('Metal',(0,-.044,0),(0,.046,0),.074,grey,27)
    m.tube('Chrome',(0,.046,0),(0,.053,0),.061,'bbbfba',25)
    m.tube('Repair',(0,.053,0),(0,.055,0),.048,orange,24)
    m.tube('Metal',(0,.055,0),(0,.059,0),.034,iron,8)
    for i in range(6):
        a=i*pi/3.;screw(m,vec(.057*cos(a),.054,.057*sin(a)),Y,.005)
    m.tube('Chrome',(0,.059,0),(0,.061,0),.015,grey,12)
def rooz():
    m=Mesh('RoozBot')
    m.bevel('Rubber',(0,0,.193),(.708,.504,.134),.05,iron,steps=3)
    for k in [-.23,.23]:
        m.tube('Metal',(k,-.391,.143),(k,.39,.143),.031,grey,14)
        for side in (-1,1):
            with m.at((k,side*.338,.139),0 if side>0 else 180.):
                tire(m)
            m.hoop('Metal',(k,side*.338,.139),.165,.012,orange,Y,18,6,arc=(.06*pi,.945*pi))
    def belt(profile,c,mat='Repair'):
        m.lathe(mat,O,profile,c,48,e=.38)
    belt([(.149,.279,.221),(.157,.334,.25),(.203,.378,.272),(.361,.401,.288)],ivory)
    belt([(.337,.398,.291),(.352,.409,.299),(.397,.409,.299),(.409,.396,.292)],iron,'Rubber')
    belt([(.353,.41,.301),(.391,.41,.301)],orange)
    belt([(.397,.402,.291),(.401,.408,.295),(.421,.404,.292),(.68,.336,.26),(.705,.315,.244),(.73,.277,.22),(.738,.222,.194),(.738,.002,.002)],ivory)
    for side in [-1,1]:
        with m.at((.01,.28*side,.52),(90.*side,7.3,0)):
            m.bevel('Rubber',O,(.018,.371,.163),.009,iron)
            m.bevel('Chrome',(.009,0,0),(.012,.354,.147),.005,'b0b4a8')
            m.rect('Inspection',(.016,0,0),.332,.09,W,uv=(.998,.5,-.996,.498))
            for d in [-.154,.154]:
                for z in [-.061,.061]:screw(m,vec(.0155,d,z),X,.003)
        for i in range(3):
            p=vec(.405,.094*side+i*.031*side,.375)
            m.box('Light',p,(.012,.02,.012),'ffd68cdd')
        m.tube('Chrome',(-.22,.178*side,.705),(-.228,.178*side,.755),.01,'cdcbb7')
        m.tube('Chrome',(-.10,.178*side,.725),(-.108,.178*side,.755),.01,'cdcbb7')
        m.tube('Rubber',(-.105,.178*side,.755),(-.233,.178*side,.755),.011,'313438')
    with m.at((.376,0,.555),(0,14.,0)):
        m.bevel('Metal',O,(.03,.442,.224),.014,iron,steps=3)
        m.bevel('Repair',(.015,0,0),(.019,.427,.211),.009,grey,steps=2)
        m.bevel('DarkGlass',(.026,0,0),(.01,.385,.168),.005,'081221')
        m.rect('Echo',(.032,0,-.002),.358,.131)
        m.tube('Light',(.027,-.072,.087),(.027,.072,.087),.007,'b0fff4',8)
        for sy in [-1,1]:
            for sz in [-1,1]:screw(m,vec(.025,sy*.199,sz*.089))
    with m.at((.389,0,.271),(0,-9,0)):
        m.bevel('Repair',O,(.023,.265,.107),.011,'ddd9c5',steps=3)
        for z in [-.031,-.01,.011,.032]:
            m.bevel('Rubber',(.012,0,z),(.007,.194,.008),.003,'23262d')
    with m.at((-.371,0,.495),(180,14,0)):
        m.bevel('Metal',O,(.046,.321,.129),.02,'242932')
        for i in range(9):m.box('Light',(.024,(i-4)*.029,.0),(.006,.022,.032),light if i<6 else '657d7f')
    # Concentric column seals and braided power on the back.
    for z,r,h,co in [(.727,.103,.016,navy),(.743,.089,.019,'91846d'),(.762,.062,.067,iron),(.829,.047,.02,orange),(.849,.035,.212,'cfcdc7'),(1.013,.042,.062,iron)]:
        m.tube('Chrome' if z==.849 else 'Repair',(0,0,z),(0,0,z+h),r,co,24)
    P=np.linspace(0,1,52)
    m.pipe('Rubber',np.stack([-.067-.037*np.sin(pi*P),.053*np.sin(P*tau),.745+.321*P],1),.009,'282424',7)
    for i in range(4):
        p=polar(pi*.25+i*pi/2,.083,.763)
        screw(m,p,Z)
    m.save()
    head=Mesh('RoozEye')
    head.bevel('Repair',(-.02,0,.0),(.176,.438,.174),.053,ivory,steps=5)
    head.bevel('Repair',(.032,0,.004),(.068,.439,.174),.032,orange,steps=4)
    head.bevel('Metal',(.063,0,.001),(.058,.415,.154),.029,iron,steps=5)
    head.bevel('DarkGlass',(.084,0,0),(.023,.396,.14),.011,'081117',steps=3)
    head.rect('Inspection',(-.109,0,.0),.277,.078,W,(.996,.001,-.994,.496),right=-Y)
    for k in [-1,1]:
        for j in range(5):head.box('Rubber',(-.057+j*.012,k*.219,.001),(.004,.004,.056),'141e2a')
        for j in range(3):
            p=vec(.097,k*(.128+j*.018),.001)
            head.tube('Light',p,p+.003*X,.0056,brass if j==2 else '73e1ff',10)
        for z in [-.052,.052]:screw(head,vec(.096,k*.169,z),X,.0037)
    for x,r,col,mat in [(.084,.095,'12161c','Rubber'),(.092,.087,'888880','Chrome'),(.101,.085,orange,'Repair'),
        (.106,.08,iron,'Rubber'),(.114,.073,'a7f8ff','Light'),(.119,.068,'30465b','Metal')]:
        head.tube(mat,X*x,X*(x+.013),r,col,48)
    for i in range(44):
        p=vec(.113,.077*cos(i*tau/44.),.077*sin(i*tau/44.))
        head.tube('Metal',p,p+.005*X,.0022,'242528',5)
    head.ball('DarkGlass',(.131,0,0),(.018,.059,.059),'155479',n=44)
    head.hoop('Light',.149*X,.033,.0023,'64feff',axis=X,n=34)
    head.ball('Car',(.145,.0,.0),(.007,.026,.026),'09121b',n=20)
    head.ball('Fire',(.153,.011,.016),(.001,.006,.005),'ffffed',n=9)
    head.ball('White',(.152,.022,.012),(.002,.003,.003),'aedceb',n=7)
    head.ball('Glass',(.134,0,0),(.022,.064,.064),'6387a727',n=28)
    head.save()
    m=Mesh('RoozShadow')
    m.rect('Shadow',(.01,0,.013),1.59,1.51,'0d0906da',right=X,up=Y)
    for s in [-1.,1.]:
        for f in [-1.,1.]:m.rect('Shadow',(.23*f,.338*s,.015),.39,.214,'04040cfe',right=X,up=Y)
    m.save()
if __name__=='__main__':graphics();rooz()
