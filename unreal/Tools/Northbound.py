"""First two blocks of Valiasr. An original paper trail through the neighbourhood.
All fabric, paper, fixtures and crates use metres and true storefront transforms.
The illustration sheets are original, kept intact as UV sources in Art/Northbound.
"""
from Route import *
from Letters import tx
from PIL import Image,ImageDraw
from collections import defaultdict

BASE=art/'Northbound'
S='Solid';B='Ledger';M='Metal';G='Gilded';WAL='Cement';EDGE='Cabinet'
gold='bb9051'; ink='163138'; blue='146986'; dark='35312c'; black='252423'; ivory='fff3d1'
def printing():
    # Original typesetting for small physical placards and embossed blue plates.
    from Letters import stamp
    d=Image.new('RGB',(2048,2048),'#faedd5')
    pen=ImageDraw.Draw(d)
    shops=[
      ('آب انار طبیعی','یه لیوان خنکی','8b1821','fff0cd'),('قهوه دمی','هر روز از ساعت هشت','29362d','f0d899'),
      ('اجرای زنده','پنجشنبه‌ها، ساعت هفت','dfae47','342119'),('تازه‌های نشر','ادبیات داستانی ایران','2b4353','f8edcd'),
      ('فالوده شیرازی','با آب‌لیموی تازه','eeede7','1c5069'),('عکس فوری','چاپ عکس رنگی','253738','ecb937'),
      ('گیلاس شمیران','دست‌چین امروز','731c2b','e6ca81'),('گل فروشی','گل‌های تازه رسید','20634d','f6e9d3'),
      ('پسته اکبری','محصول رفسنجان','e7d3ad','384a2a'),('شیرینی تازه','سفارش پذیرفته می‌شود','4e2723','fadba0'),
      ('چای بهاره','از باغ‌های لاهیجان','335e4e','f2d797'),('خیاطی دوک','تعمیرات و دوخت لباس','245270','f0d9ab')]
    for i,(title,sub,c,k) in enumerate(shops):
        a=(i%4)*512;b=(i//4)*384
        pen.rectangle((a,b,a+511,b+383),fill='#'+c)
        pen.rounded_rectangle((a+12,b+12,a+498,b+370),radius=25,outline='#'+k,width=4)
        pen.rounded_rectangle((a+20,b+20,a+490,b+362),radius=22,outline='#'+k,width=1)
        stamp(pen,a+256,b+88,44,i,'#'+k,'#'+c)
        tx(pen,title,a+256,b+207,413,87,'#'+k,weight=879)
        tx(pen,sub,a+256,b+307,378,42,'#'+k,weight=610)
    for i in range(32):
        a=(i%8)*256;b=1152+(i//8)*128
        pen.rectangle((a,b,a+255,b+127),fill='#104389')
        pen.rounded_rectangle((a+5,b+5,a+250,b+122),radius=21,outline='#f6f3eb',width=4)
        tx(pen,str(2784-i*2).translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹')),a+128,b+65,182,72,'#f6f2ea',weight=840)
    for i,(title,col) in enumerate([('تجریش  ـ  ونک','#104783'),('ایستگاه تاکسی','#0b7053'),('خیابان ولیعصر','#10518c'),('دوربرگردان','#074875')]):
        a=i*512;b=1664
        pen.rectangle((a,b,a+511,b+190),fill=col)
        pen.rounded_rectangle((a+7,b+7,a+504,b+183),radius=19,outline='#fcf9ee',width=5)
        tx(pen,title,a+256,b+97,419,103,'#fcf9ee',weight=789)
    for i,(title,c) in enumerate([('آبمیوهٔ بهار','#b32723'),('محصول ایران','#206840'),('گالری ماه','#823520'),('چای  لاهیجان','#38534a')]):
        a=i*512;b=1856
        pen.rectangle((a,b,a+511,b+191),fill='#ecd1a4')
        pen.rectangle((a+7,b+6,a+504,b+183),outline=c,width=4)
        tx(pen,title,a+256,b+94,412,97,c,weight=873)
    d.save(BASE/'Placards.png')
def chalk(i):return (.25*(i%4)+.002,(i//4)*.1875+.002,.246,.1835)
def number(i):return ((i%8)*.125+.001,.5625+.0625*((i//8)%4)+.001,.123,.0605)
def printed(m,p,width,height,uv,mat='Handbill',tint1=W):
    m.rect(mat,p,width,height,tint1,uv,right=-X)

def mural(m):
    # Corrugations run through all four layers of the bird tail. One mesh
    # for 37 interlocking slats, with inset joint shadows and metal end stops.
    lo=.414; hi=2.953;w=5.317;count=37
    for j in range(count):
        h=(hi-lo)/count
        z=lo+j*h
        marks=[(0,.009,'918b85'),(.115,-.023,'c9c4bb'),(.253,-.028,'fff7ec'),(.82,-.019,'fffaf2'),(.943,-.013,'dfd6cc'),(1.,.009,'999282')]
        for (u,y1,c1),(v,y2,c2) in zip(marks,marks[1:]):
            p=vec(w*.5,y1,z+h*u);q=vec(w*.5,y2,z+h*v)
            m.quad('SimorghPaint',[p,p-w*X,q-w*X,q],arr([tint(c1),tint(c1),tint(c2),tint(c2)]),
                (.001,1.-(j+v)/count,.998,(v-u)/count),-Y)
    for a in (-1.,1.):
        m.box(M,(a*2.647,-.037,1.683),(.034,.047,2.599),'8b8b7e')
        for z in np.arange(.52,2.93,.28):m.disc(M,vec(a*2.647,-.062,z),.012,'525651',-Y,7)

def clip(m,x,z,y,j,w,r=.0):
    h=w*1.331
    with m.at((x,y,z),(0.,r,0.)):
        m.box(B,(0,.019,0.),(w+.042,.041,h+.039),'493228')
        m.box(B,(0,-.002,0.),(w+.024,.018,h+.022),'c8a15b')
        printed(m,(0,-.013,0),w,h,(.5*(j%2)+.006,.5*(j//2)+.006,.488,.488),'ShemiranPrint')
        for t in (-1.,1.):
            for a in (-1.,1.):m.disc(B,vec(t*w*.5,-.016,a*h*.5),.0042,'f9d9a4',-Y,7)

def gas_meter(m,rng,side):
    # Individually bracketed pipes wrap around the brick reveal.
    x=side*2.783
    patina=rng.choice(['cba445','b69047','dfb74e','b89763'])
    m.pipe(M,[vec(x,-.044,-.21),vec(x,-.228,.08),vec(x,-.228,.57),vec(x-.191*side,-.228,.57),vec(x-.191*side,-.228,.82)],.024,patina,8)
    m.bevel(B,(x-.103*side,-.226,.886),(.272,.177,.223),.022,'a2a299')
    m.box(B,(x-.103*side,-.317,.914),(.111,.026,.051),'242524')
    for i in range(5):
        m.box(S,(x-.103*side+.017*(i-2),-.331,.914),(.011,.006,.024),'c6c9b9' if i<4 else 'bb4937')
    m.pipe(M,[vec(x,-.23,.946),vec(x,-.23,1.176),vec(x,-.175,1.217),vec(x,-.175,2.982),vec(x,-.125,3.017)],.019,patina,9)
    for t in [1.376,2.751]:
        m.box(M,(x,-.056,t),(.023,.223,.024),'74503a')
        m.tube(M,(x,-.175,t-.028),(x,-.175,t+.029),.025,'847765',8)
    m.box(M,(x,-.224,.295),(.117,.061,.021),'b53622')
    m.hoop(M,vec(x,-.229,1.316),.047,.008,'a6281e',Y,14,5)
def plaque(m,n):
    c=vec(-2.752,-.184,2.129+.07*(n%4))
    m.bevel(B,c,(.258,.029,.141),.009,'ddd6c1')
    printed(m,c-.017*Y,.25,.126,number(n))
    for a in [-1.,1.]:m.disc(B,c+X*a*.11-Y*.02,.004,'babaa7',-Y,6)

def florist(m,rng,p,count):
    # The flower buckets use a pair of tapered shells and a separate rolled rim.
    with m.at(p):
        m.tube(M,O,Z*.323,.121,'8f9186',13,.17)
        m.hoop(M,Z*.321,.169,.007,'c1bcac',Z,18,6)
        m.tube(S,Z*.314,Z*.317,.157,'2f422f',11)
        for n in range(count):
            head=polar(n*2.4,.19*sqrt(n/count),.757-.18*n/count+rng.uniform(-.04,.04))
            foot=head*vec(.585,.585,0)+Z*.315
            m.tube(S,foot,head,.0038,'4f6738',5)
            for a in [1.7,4.56]:
                P=lerp(foot,head,rng.uniform(.23,.76))
                axis=polar(a+n,.077,.116)
                r=polar(a+n+1.57,.026)
                m.quad('Silk',[P,P+axis*.47+r,P+axis,P+axis*.4-r],rng.choice(['5a723e','778443','285236']))
            shade=rng.choice(['c42638','e64b33','faebe0','f5e3d3','f78b80','edb729'])
            m.ball(S,head,(.029,.029,.038),shade,n=6,v=4)
            for j in range(6):
                a=j*tau/6+n
                P=head+polar(a,.014,-.019)
                axis=polar(a,.036,.051)
                r=polar(a+1.57,.025)
                m.quad('Silk',[P,P+axis*.69+r,P+axis+Z*.008,P+axis*.67-r],tone(shade,rng.uniform(.98,1.24)))
def fruit_crate(m,rng,x,z,kind):
    with m.at((x,-.641,z)):
        m.box('Wood',Z*.022,(.676,.447,.044),'a77648')
        for side in (-1,1):
            for h in [.069,.14]:
                m.box('Wood',(0,side*.215,h),(.686,.027,.059),'d7ab6b')
                m.box('Wood',(side*.324,0.,h),(.023,.425,.058),'cb914d')
            for sign in [-1,1]:
                m.box('Wood',(side*.308,sign*.183,.109),(.032,.033,.192),'c49454')
                m.disc(B,(side*.303,sign*.229,.139),.006,'6e645a',Y*sign,6)
        printed(m,(0,-.231,.107),.267,.099,(.003+kind*.25,.91,.244,.086))
        colors=[['9d1920','b62327','7e1d27','cc4436'],['e6a023','ed731d','e78c10','f1ae21'],['7a993e','91a53e','b1b742','aaae4e']]
        for k in range(2):
            for i in range(6-k):
                for j in range(4-k):
                    p=vec((i-(5-k)*.5)*.09+rng.uniform(-.006,.006),(j-(3-k)*.5)*.091,.132+.079*k+rng.uniform(-.005,.012))
                    hue=rng.choice(colors[kind])
                    m.ball('Cabinet',p,(.044,.044,.047),tone(hue,rng.uniform(.86,1.13)),n=8,v=6)
                    if kind==0:m.tube(S,p+Z*.04,p+Z*.058,.009,'974632',6,.014)
                    if rng.random()<.31:
                        a=rng.uniform(0,tau); D=polar(a,.071,.011); N=polar(a+1.57,.017);p+=.047*Z
                        m.quad('Silk',[p,p+D*.4+N,p+D,p+D*.41-N],'5f7937')

def placard(m,x,z,y,k,width=.477):
    p=vec(x,y,z)
    m.box('Wood',p,(width+.06,.052,width*.75+.058),'533c2a')
    m.box(B,p-Y*.026,(width+.02,.018,width*.75+.02),'bd8f4b')
    printed(m,p-Y*.037,width,width*.75,chalk(k))
def easel(m,x,seed0,h=.0):
    with m.at((x,-.773,h),-13.1 if x>0 else 10.2):
        for a in [-1.,1.]:
            for side in [-1.,1.]:
                m.tube('Wood',(side*.236,.268*a,-.059),(side*.236,.021*a,.941),.024,'815031',7)
            m.tube('Wood',(-.255,a*.181,.243),(.255,a*.181,.243),.021,'985932',7)
        m.tube(M,(-.298,.0,.958),(.298,.0,.958),.023,'c09553',8)
        with m.at((0,-.158,.598),(0.,0.,-14.)):
            placard(m,0.,0.,0.,seed0,.474)
def setar(m,base,tilt):
    # 28 cm soundboard, 45 cm walnut neck. Dimensions informed by
    # farabisoft.com/pages/farabischool/instrumentsdetails.aspx?PID=4&SID=31&lang=en
    with m.at(base,(tilt*1.3,tilt*.61,5.)):
        # Longitudinal ribs form a pear-shaped bowl. The board remains
        # planar so the strings, sound holes, bridge and edge binding show.
        heights=[.0,.003,.011,.025,.043,.064,.086,.112,.146,.177,.211,.247,.28]
        widths=[.003,.022,.042,.060,.073,.081,.084,.080,.071,.059,.045,.028,.017]
        deep=[.004,.029,.060,.089,.111,.125,.133,.131,.117,.097,.071,.046,.022]
        def rib(a):
            return [vec(w*cos(a),-.071+d*sin(a),z) for z,w,d in zip(heights,widths,deep)]
        for i in range(14):
            u,v=rib(i*pi/14),rib((i+1)*pi/14)
            m.grid('Wood',np.stack([u,v],axis=1),['8d491e','9d592b','b76d2e'][i%3])
        m.grid('Wood',np.stack([rib(pi),rib(0)],axis=1),['f6c477','d3934d','ebae57'][int(abs(tilt))%3])
        for side in (-1,1):
            for j,z in enumerate(heights[1:]):
                m.tube(B,(side*widths[j],-.0714,heights[j]),(side*widths[j+1],-.0714,z),.0021,'522813',5)
        m.box('Wood',(0,-.058,.552),(.032,.028,.55),'63321a')
        m.box(B,(0,-.073,.505),(.031,.005,.452),'432616')
        m.box('Wood',(0,-.078,.054),(.052,.016,.009),'482210')
        m.box(B,(0,-.078,.731),(.035,.008,.005),'e9d19a')
        for a in [-.009,-.002,.005,.009]:
            m.tube(S,(a,-.086,.054),(a,-.083,.731),.0007,'ffde92',4)
        for semitone in (.5,1,1.5,2,3,3.5,4,4.5,5,6,6.5,7,8,8.5,9,10,10.5,11,12,12.5,13,13.5,14,15,16,17,18):
            p=vec(0.,-.076,.054+.677*2**(-semitone/12.))
            m.tube(S,p-X*.016,p+X*.016,.00115,'e9d7aa',4)
        for i in range(4):
            P=vec(.034*((-1)**i),-.058,.815-.021*i)
            m.tube(B,P,vec(0.,-.058,P[2]),.0036,'463125',6)
            m.ball('Wood',P,(.007,.011,.009),'432f1d',n=6,v=4)
        for j in range(14):
            Q=vec(.022*cos(j*tau/14),-.072,.146+.026*sin(j*tau/14))
            m.disc(B,Q,.0029,'24150b',-Y,8)
        for s in (-1,1):
            m.disc(B,(s*.011,-.072,.146),.0048,'24150b',-Y,9)
            m.tube(B,(s*.054,-.079,.022),(s*.072,-.077,.063),.006,'281c16',6)
            m.tube(B,(s*.054,-.079,.022),(s*.054,-.001,0.),.006,'281c16',6)

def bookrack(m,x,rng):
    with m.at((x,-.575,-.063)):
        for s in [-1.,1.]:
            m.box(M,(s*.551,.0,.642),(.024,.027,1.386),'474337')
            m.box(M,(s*.551,.0,.066),(.037,.521,.037),'474337')
        for l in range(4):
            height=.221+l*.271
            m.box('Wood',(0,-.098,height),(1.115,.223,.029),'915a2c')
            for j in range(6):
                q=vec(-.445+j*.178,-.08,height+.111)
                w=rng.uniform(.132,.149)
                with m.at(q,(0.,rng.uniform(-3.,3.),-10.)):
                    m.box(EDGE,O,(w,.024,.201),'d2c09a')
                    u=(j+l*3)%4
                    printed(m,(0,-.013,0),w,.201,(.5*(u%2)+.008,.5*(u//2)+.006,.484,.488),'ShemiranPrint')
            m.tube(B,(-.56,-.161,height+.054),(.56,-.161,height+.054),.008,'9a7451',6)
def wirework(m,x,n,rng):
    # Catenary approximation. Each cable begins and ends at a ceramic standoff.
    def post(k):return vec(k,-.377,4.292+.032*sin(17*k+n))
    for k in (x-2.857,x+2.857):
        p=post(k)
        m.tube(B,p+Y*.38,p,.026,'796f63',7)
        m.tube('White',p-Y*.041,p+Y*.041,.034,'d4cec1',7)
    for i in range(2+n%2):
        sl=rng.uniform(.105,.43);off=rng.uniform(-.06,.075)
        curve=[lerp(post(x-2.857),post(x+2.857),u)-Z*(sl*4.*u*(1.-u))+Y*off for u in np.linspace(0.,1.,15)]
        m.pipe(S,curve,.007+i*.002,'302d23',6)
    if n%3==1:
        for r in [.143,.189]:m.hoop(S,post(x+2.61)-Z*.167,r,.012,'362e23',Y,23,5)
def gantry(m,j,rng):
    # Narrow vertical enamel signs become visible along the driver's sight line.
    p=vec(-2.741,-.96,4.857)
    m.box(M,p,(.178,.799,1.063),'5a4935')
    for dz in [-.416,.416]:
        m.tube(B,p+Z*dz,p+Z*dz+Y*.95,.035,'473422',8)
    for sign in [-1.,1.]:
        d=p+X*sign*.093
        m.rect('ShemiranPrint',d,.754,1.012,ivory,(.5*(j%2)+.005,.5*(j//2)+.005,.49,.49),right=-sign*Y)
        for z in [-.47,.47]:
            for yp in [-.345,.345]:m.disc(B,d+Y*yp+Z*z+X*sign*.004,.01,'cab78e',X*sign,7)
def coffee(m,rng):
    # Street-side espresso hatch, tamper, saucers and finjan.
    m.box('Wood',(1.393,-.538,.472),(1.495,.528,1.02),'87442d')
    m.bevel('Granite',(1.393,-.538,.999),(1.547,.593,.071),.013,'d8c9a7')
    for x in np.linspace(.686,2.11,17):
        m.box(B,(x,-.815,.512),(.026,.025,.873),'d3934b')
    m.bevel(B,(1.574,-.435,1.28),(.735,.372,.491),.049,'274a4a')
    m.box(B,(1.574,-.608,1.235),(.661,.091,.254),'201e1c')
    m.box(M,(1.574,-.684,1.104),(.727,.207,.021),'d8c39f')
    for t in [-1.,1.]:
        p=vec(1.574+t*.151,-.657,1.375)
        m.tube(M,p,p-.058*Z,.053,'e1ddd2',12)
        m.tube(M,p-Z*.042,p+vec(-.12,-.128,-.052),.016,'33261d',7)
        m.tube('White',p-Z*.26,p-Z*.172,.042,'fcf0e6',12,.055)
    for x in [.873,1.061]:
        for i in range(6):
            p=vec(x,-.477,1.035+i*.027)
            m.tube(S,p,p+Z*.113,.035,'ebd6b8',12,.049)
            m.hoop(S,p+Z*.112,.049,.0037,'fbefdc',Z,12,4)
    placard(m,1.461,.539,-.84,1,.597)

def make():
    printing()
    scene=Layout('Northbound')
    shops=[]
    for ln in (data/'Shared.plan').read_text(encoding='utf8').splitlines():
        parts=ln.split('\t')
        if not parts[0].startswith('Dokan'):continue
        j=int(parts[0][5:])
        XYZ=arr(parts[1:4]);n=float(nearest(XYZ));A=float(parts[4]);scale=arr(parts[7:10])
        if n>216 and n<1048:continue
        shops.append((n,j,XYZ,A,scale))
    print('Overlays on',len(shops),'shop bays')
    projects=defaultdict(list)
    for n,j,tp,A,scale in sorted(shops):
        key=int(n//23)
        projects[key].append((n,j,tp,A,scale))
    plates=0
    for block,rows in projects.items():
        m=Mesh('ChenarRow%02d'%block,scene)
        for n,j,p,a,scale in rows:
            rng=seed('1411-'+str(int(n*100.)))
            with m.at(p,a,scale):
                plaque(m,plates);plates+=1
                if rng.random()<.45:gas_meter(m,rng,1.)
                if rng.random()<.62:wirework(m,0.,j,rng)
                if n>1048.:
                    if j>=32 and n<1200. and n>1120.:mural(m)
                    elif j<32 and j%7==0:gantry(m,3,rng)
                    continue
                def block0(x,y,w,d):
                    point=m.point(vec(x,y,.02));scene.block(point,(w*scale[0],d),a)
                if j==32:
                    mural(m);gantry(m,3,rng)
                if j in (18,2) and n<69.:
                    clip(m,.995,1.748,-.151,0,.829,2.)
                    gantry(m,0,rng)
                    bookrack(m,1.281,rng);block0(1.281,-.609,.579,.329)
                if j==1:
                    easel(m,-1.837,8)
                    block0(-1.837,-.766,.354,.329)
                if j in [0,28]:
                    gantry(m,2,rng)
                    clip(m,-2.219,1.635,-.228,2,.563,1.8)
                    for t in range(3):
                        x=.547+t*.702
                        fruit_crate(m,rng,x,-.023-.028*t,t)
                        if t!=1:fruit_crate(m,rng,x,.194-.028*t,t)
                    block0(1.235,-.641,1.076,.25)
                    placard(m,1.27,.672,-.229,0 if j==0 else 4)
                if j==6:
                    clip(m,-2.198,1.817,-.129,1,.718,-.83);gantry(m,1,rng)
                    m.box('Wood',(1.485,-.474,.077),(1.327,.414,.266),'744631')
                    for i in range(3):
                        x=.996+i*.396
                        setar(m,(x,-.508,.216),7.-8.*i)
                        m.box(B,(x,-.438,.335),(.051,.064,.329),'1e1511')
                    block0(1.485,-.474,.696,.225)
                    placard(m,1.443,1.738,-.141,2,.635)
                if j==8:
                    coffee(m,rng);block0(1.393,-.558,.816,.321)
                if j in [5,17] and n<111.:
                    for f in range(2):florist(m,rng,(1.793+f*.413,-.607,-.025-.011*f),19-f)
                    block0(2.,-.607,.441,.217)
                    if j==5:easel(m,-2.071,9);block0(-2.071,-.788,.354,.332)
                if j in [3,15] and n<118.:
                    clip(m,.233,1.847,-.151,3,.773,-1.)
                if j==26 and n<110.:placard(m,-1.03,1.902,-.122,5,.586)
                if j==16 and n<161.:
                    easel(m,2.072,10);block0(2.072,-.77,.345,.317)
                if j==29:
                    for f in range(3):florist(m,rng,(.796+f*.468,-.556,-.013-.007*f),18)
                    block0(1.279,-.556,.714,.23)
        m.bake(flags=2,maxD=98.)
    scene.save()
if __name__=='__main__':make()

