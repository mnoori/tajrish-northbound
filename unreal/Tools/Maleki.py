"""Valiasr's launch corner. An angled plot leaves room to turn to Maleki.
All shop thresholds level separately. Service fronts are detailed from both roads.
"""
from District import *
from Souk import channel,lamp,halo,festoon,crock
from Signsmith import script
from Frontage import ac,apartment_window,balcony
from shapely.ops import unary_union
iron='35383a';cream='f7ead5';brass='c99047'
saffron='ffbc41';wine='772637';teal='1c5b65'
# Clockwise in local north/east. First edge faces back onto the player's sidewalk.
lot=arr([(2.746,-24.574),(4.092,-16.315),(6.672,-15.11),(11.092,-20.067),(19.859,-29.676),(10.831,-30.497),(9.017,-24.649)])
def facing(a,b):
    tangent=unit(arr(b)-arr(a))
    return dist(arr(b)-arr(a)),degrees(atan2(tangent[0],-tangent[1]))
def kiosk(m,p,c):
    with m.at(p):
        m.bevel('Metal',O,(.181,.325,.204),.029,'343236')
        m.box('Timber',(.032,-.129,.0),(.19,.077,.198),'653e29')
        m.bevel('Chrome',Z*.097,(.155,.278,.031),.007,'beb093')
        m.box('Metal',Z*.137,(.127,.121,.059),iron)
        m.tube('Chrome',(-.015,.106,.104),(-.015,.106,.141),.041,c,n=12)
        for x,r,k in [(.092,.109,iron),(.113,.093,c),(.125,.089,iron),(.167,.091,iron),(.211,.095,c),(.219,.083,iron)]:
            m.tube('Metal',X*x,X*(x+.02),r,k,n=14)
        m.tube('Metal',X*.14,X*.211,.093,'313436',14)
        m.disc('DarkGlass',X*.241,.068,'284651',X,16)
        m.ball('White',(.244,-.019,.021),(.005,.012,.009),'8bb7cc',n=7,v=4)
def sweets(m,w,rng):
    # Individually piped pastries, stacks of gift tins. Window glass sits forward of every tray.
    for h in range(3):
        z=.712+h*.301
        for i in range(4):
            span=w*.244
            y=(i-1.5)*span
            m.box('Metal',(-.383,y,z),(.46,span-.028,.037),'aa865d')
            m.box('PaleStone',(-.38,y,z+.019),(.441,span-.05,.012),'f6e7ce')
            p=(i+h*3)%5
            for t in np.linspace(y-span*.4,y+span*.4,5):
                for d in [-.227,-.388,-.528]:
                    with m.at((d,t,z+.026),rng.uniform(-6.,6.)):
                        if p==0:
                            m.tube('EnamelPaint',O,Z*.093,.058,'ded6ae',9)
                            m.tube('EnamelPaint',Z*.027,Z*.048,.0588,'8e4625',9)
                            m.ball('EnamelPaint',Z*.097,(.051,.051,.025),'b36237',n=7,v=3)
                            m.ball('EnamelPaint',Z*.13,.026,'ce2937',n=6,v=4)
                        elif p in (1,2):
                            m.ball('Canvas',Z*.032,(.07,.064,.041),'c89042' if p==1 else '924c31',e=.81,n=8,v=4)
                            m.ball('EnamelPaint',Z*.071,(.061,.058,.023),'fff6d3',e=.72,n=7,v=3)
                            m.ball('Solid',Z*.097,(.015,.039,.013),'8daa49',n=6,v=3)
                        else:
                            m.box('Canvas',Z*.037,(.117,.127,.071),'f3cc84')
                            m.box('Solid',Z*.027,(.118,.13,.016),'96512e')
                            m.box('Canvas',Z*.077,(.119,.131,.023),'834127' if p==3 else 'afc254')
            m.box('Solid',(-.158,y,z+.034),(.019,.131,.086),cream,(0,-13.,0))
            with m.at([-.146,y,z+.035],(0,-13.,0)):
                channel(m,['گردویی','خامه‌ای','نارگیلی','شکلاتی','پسته‌ای'][p],vec(.003,0,.009),.116,.03,'663417',brass,0,'Solid',w=775)
                m.box('Solid',(.003,0,-.019),(.006,.072,.004),'bc5928')
    for i in range(8):
        x=-1.03;y=rng.uniform(-.47,.47)*w
        co=rng.choice(['b5d7ca',teal,'ebdbbe',wine,'d29549','ac5551'])
        for h in range(rng.randrange(2,6)):
            p=vec(x,y,1.503+h*.096)
            m.box('EnamelPaint',p,(.29,.291,.099),co,rng.uniform(-5,5))
            m.box('Metal',p+.032*Z,(.30,.30,.023),brass)
def trinkets(m,kind,w,rng):
    w=min(w,3.43);cy=.0
    if kind==3:
        for y in np.linspace(-.415*w,.415*w,7):
            with m.at((-.47,y,2.48),rng.uniform(-14,13),rng.uniform(.82,1.04)):
                m.tube('Metal',Y*-.161,Y*.161,.009,brass,6)
                # Tar and setar with wooden peg boxes and sympathetic courses.
                m.box('Timber',(0,0,-.43),(.048,.053,.914),'915436')
                m.box('Timber',(0,0,-.052),(.063,.085,.212),'a27340')
                for k in range(4):
                    p=vec(.005,0,-.061-.038*k)
                    m.tube('Wood',p-.087*Y,p+.087*Y,.019,'452716',6)
                for j in range(2):
                    p=vec(0.,0.,-.885-.183*j)
                    r=.119+.05*j
                    m.ball('Timber',p,(.109,r,r*1.08),'ae6d3c',n=13,v=7)
                    m.disc('Canvas',p+.068*X,.839*r,'efdab5',X,17)
                m.box('Timber',(.101,0.,-1.1),(.039,.107,.017),iron)
                for y0 in [-.015,.0,.015]:
                    m.tube('Metal',(.043,y0,-.158),(.123,y0,-1.12),.0024,'f8ebd1',4)
                for k in range(13):
                    z=-.17-k*.044
                    m.box('Metal',(.025,0.,z),(.006,.066,.006),brass)
        return
    if kind==2:
        for i,y in enumerate(np.linspace(-.427*w,.414*w,9)):
            with m.at((-.636,y,.31),(0,rng.uniform(0,7),rng.uniform(-4.,4.))):
                h=rng.uniform(1.32,1.97)
                col=rng.choice(['98293e','8c4640','aa6347','2c3747','7d2b27'])
                m.tube('Canvas',O,Z*h,.184,col,8)
                for z,r in [(.0,.166),(.27,.066),(h-.322,.079),(h-.095,.135)]:
                    m.tube('Canvas',Z*z,Z*(z+r),.19,'e2cca0',8)
                    m.tube('Timber',Z*z,Z*(z+.023),.192,'284158',8)
        return
    m.box('Timber',(-.456,cy,.474),(.743,w,.506),'694231')
    m.box('Metal',(-.456,cy,.713),(.763,w+.04,.041),brass)
    m.box('EnamelPaint',(-.152,cy,.47),(.139,w+.025,.357),'193d3a')
    for y in np.arange(-w*.49,w*.5,.089):
        m.box('Timber',(-.084,y,.471),(.021,.024,.339),'866042')
    for i,z in enumerate([.691,.989,1.289,1.556]):
        m.box('Stone' if i==0 else 'Metal',(-.394,cy,z),(.619,w,.035),cream if i==0 else 'ae9c7d')
        m.box('Light',(-.101,cy,z-.021),(.018,w-.019,.014),'fed798ac')
        if i==3 or not kind:continue
        for ix,y in enumerate(np.linspace(-w*.416,w*.416,6)):
            if (ix+i*3)%5==1:continue
            with m.at([-.431+rng.uniform(-.029,.042),y,z+.024],rng.uniform(-32.,23.),rng.uniform(.645,.875)):
                kiosk(m,vec(0,0,.103),rng.choice(['b39c75','adb4b1','705139']))
    if kind==0:sweets(m,w,rng)
    else:
        for y in np.linspace(-w*.421,w*.421,7):
            col=rng.choice(['eda022','dbc470','242422','eb8a2c'])
            for i in range(rng.randint(2,5)):
                p=vec(-.822,y,.864+i*.145)
                m.box('Solid',p,(.196,.332,.141),col)
                m.box('Metal',p+.102*X,(.012,.29,.026),'f2d09f')
    for y in [-.5*w,.5*w]:
        m.box('Metal',(-.094,y,1.126),(.031,.031,.868),brass)
        m.box('Metal',(-.657,y,1.126),(.031,.031,.868),brass)
def blossom(m,x,y,z,r,c):
    for i in range(8):
        u=tau*i/8
        m.ball('Metal',vec(x,y,z)+vec(0,cos(u),sin(u))*r*.59,(.029,r*.404,r*.178),c,r=(0,0,-degrees(u)),n=7,v=4)
    m.ball('EnamelPaint',(x+.017,y,z),(.028,.257*r,.257*r),saffron,n=9,v=5)
def cassette(m,kind,w,label,subtitle,hue,glow,rng):
    # Lacquered and fluted picture rail. Profile brass letters, lit with their own return edge.
    m.bevel('EnamelPaint',(.152,0,3.43),(.283,w,1.082),.047,hue)
    for side in [-1,1]:
        m.box('Metal',(.292,.484*w*side,3.444),(.039,.051,.867),brass)
        if kind in (0,1):blossom(m,.345,.395*w*side,3.45,.219,'ecd3a1')
    for z in [2.963,3.931]:
        m.box('Metal',(.304,0,z),(.039,w-.11,.021),brass)
    channel(m,label,vec(.306,0.,3.564),w*.674,.463,glow,brass,.065,'Light')
    if subtitle:
        channel(m,subtitle,vec(.306,0.,3.138),w*.622,.114,'ebd7a4',brass,.023,'Metal',False,675,210)
    for y in (-.329*w,.329*w):
        m.pipe('Metal',[(.017,y,3.924),(.193,y,4.176),(.701,y,4.091),(.753,y,4.02)],.021,iron,n=7)
        m.bevel('EnamelPaint',(.73,y,4.034),(.147,.343,.082),.022,iron,(0,33,0))
        m.box('Light',(.718,y,3.998),(.097,.294,.019),'fff1c9',(0,33,0))
    if kind in (0,2):
        length=.912 if kind==0 else 1.17
        for j in range(19):
            a=(j/19-.5)*(w-.09);b=((j+1)/19-.5)*(w-.09)
            c=hue if j%2==0 else 'e3c690'
            m.grid('Canvas',[[[.152,a,2.947],[.152,b,2.947]],[[length,a,2.692],[length,b,2.692]],[[length,a,2.559],[length,b,2.559]]],c)
        for d in [-1,1]:
            m.tube('Metal',(.059,d*w*.466,2.205),(length,d*w*.466,2.678),.019,iron,7)
        m.tube('Chrome',(length,-w*.5,2.694),(length,w*.5,2.694),.018,brass,n=7)

tenants=[
  (0,'قنادی نسترن','NASTARAN',wine,'ffce85'),
  (1,'عکاسی سپیده','SEPIDEH',teal,'fff4d9'),
  (2,'فرش دستباف','D A R', '702c28','ffe6a1'),
  (3,'ساز و نوا','NAVA','134448','ffebc4'),
  (0,'کافه نسترن','NASTARAN   •   CAFÉ','0d776e','fff1c4'),
]
def emporium(scene,m,a,b,k,rng,door=True):
    w,yaw=facing(a,b)
    p=atgrade((a+b)*.5,.119)
    n=polar(radians(yaw))
    j,title,sub,hue,glow=tenants[k]
    with m.at(p,yaw):
        for z,dep,h,x,col in [(-.109,.54,.327,.345,'968a79'),(.032,.76,.181,.036,'b59e85'),(.13,1.736,.239,-.661,'ece0c4')]:
            if j==0 and z>.12:
                m.box('PaleStone',(-.056,0.,.069),(.51,w,.246),col)
            else:m.box('PaleStone',(x,0.,z),(dep,w,h),col)
        m.box('Timber',(-.71,0.,2.943),(1.673,w,.195),'754322')
        m.box('EnamelPaint',(-.084,0.,3.57),(.276,w,1.53),hue)
        for s in [-1,1]:
            y=s*(w*.5-.082)
            if j!=0:m.box('Timber',(-.723,y,1.512),(1.622,.18,3.162),'97623b')
            else:m.box('Timber',(-.09,y,1.512),(.31,.18,3.162),'97623b')
            m.box('PaleStone',(.067,y,1.835),(.275,.168,4.475),'edddc1')
            m.box('Metal',(.228,y,1.706),(.046,.069,2.32),brass)
            m.box('PaleStone',(.143,y,.296),(.245,.211,.756),'77665d')
            m.box('Metal',(.189,y,2.807),(.176,.227,.133),'b18458')
            m.box('PaleStone',(.062,y,3.431),(.26,.244,1.05),cream)
        # A narrow bevel even where a narrow shop meets the angled public pavement.
        bkg=.5 if j%2 else 0.
        v=.5 if j>1 else .0
        uv=(bkg+.011,v+.007,.478,.483)
        if j!=0:
            m.rect('PastryShop',(-1.261,0,1.596),w-.151,2.748,opacity('fff6dc',.642),uv,right=-Y)
            m.box('Timber',(-1.321,0,1.502),(.078,w,3.195),'503225')
        # Threshold and transom. The glass itself picks up the moving street reflection.
        m.rect('ShowWindow',(.028,0,1.55),w-.252,2.596,'93abab18',right=-Y)
        for h in [.284,2.414,2.8]:
            m.box('Timber',(.048,0,h),(.093,w-.26,.083),'552a1d')
            m.box('Chrome',(.099,0,h),(.019,w-.27,.03),brass)
        if door:
            dw=1.055
            dy=w*.5-1.27
            for x in [dy,dy+dw,-w*.5+.197,(dy-w*.5+.19)*.5]:
                m.box('Timber',(.034,x,1.55),(.108,.095,2.539),'613e2f')
                m.box('Metal',(.085,x,1.54),(.024,.035,2.533),'b58959')
            for z in [.372,2.33]:
                m.box('Timber',(.048,dy+dw*.5,z),(.09,dw,.133),'765337')
            for z in [1.,1.56]:
                m.tube('Metal',(.079,dy+.151,z),(.207,dy+.151,z),.026,brass,8)
            m.tube('Chrome',(.205,dy+.151,.964),(.205,dy+.151,1.61),.031,'c29b62',10)
            offset=-.551
            width=w-1.644
        else:
            offset=0.;width=w-.482
            for x in np.linspace(-w*.5+.167,w*.5-.167,5):
                m.box('Timber',(.033,x,1.62),(.095,.064,2.574),'522f20')
        if j!=0:
            with m.at([0,offset,0.]):trinkets(m,j,width,rng)
        for y in np.linspace(-.343*w,.343*w,3):
            lamp(m,(-.37,y,2.867),.147,'ffe9c1',brim=j in (1,3),glow=False)
        cassette(m,j,w-.26,title,sub,hue,glow,rng)
        m.box('Light',(.085,0,2.858),(.051,w-.28,.027),'ffc588ac')
        scene.light(m.point([.297,0,2.503]),'ffcb89',94.,4.03)
        if k!=4:scene.light(m.point([-.76,-.14,2.357]),'ffcd91',34.,2.46)
        if j==0:scene.block(m.point([-.254,0,.016]),(.494,w*.501),yaw)
        else:scene.block(m.point([-.643,0,.016]),(.938,w*.507),yaw)
        if k in (0,2):
            scene.resident(atgrade(m.point([1.22,-1.,0.]),.116),yaw+173)
def arcade(scene,m,a,b,rng):
    # Recessed brass and walnut entry between the two pastry windows. The
    # centre pair is transparent, including its view of the lit vestibule.
    w,yaw=facing(a,b);p=atgrade((a+b)*.5,.106)
    style=seed('Nastaran entrance 1347')
    dark='37201a'
    leaf='72391f'
    trim='bd8a3f'
    with m.at(p,yaw):
        m.box('Ochre',(-.764,0,3.56),(1.307,w,1.514),'c29967')
        # The shop continues behind this porch. Each door is a moving mesh.
        m.box('PaleStone',(.023,0,.016),(.88,w,.229),'b0a494')
        m.box('PaleStone',(-.412,0,.139),(1.376,w,.229),'dfcdb3')
        m.box('Timber',(-.558,0,2.844),(1.542,w,.145),leaf)
        for d in [-1.,1.]:
            y=d*(.5*w-.161)
            m.box('Timber',(-.49,y,1.421),(1.54,.397,2.87),dark)
            m.bevel('Stone',(.0,y,1.939),(.437,.39,4.537),.016,'d4bda2')
            m.bevel('Metal',(.15,y,.341),(.241,.452,.721),.013,'775532')
            for z in (.647,.708,2.681,2.705,2.84):
                m.box('Lustre',(.225,y,z),(.144,.491,.023),trim)
            m.bevel('Metal',(.18,y,2.773),(.292,.464,.105),.01,'89623d')
            lamp(m,(.16,.435*w*d,3.083),.49,'ffe4b2',True)
            for z in np.linspace(.945,2.46,4):
                m.bevel('EnamelPaint',(.231,y,z),(.045,.286,.296),.014,'18625e')
                m.bevel('Lustre',(.257,y,z),(.017,.172,.172),.008,'b79059',(0.,0.,45.))
                m.bevel('EnamelPaint',(.269,y,z),(.008,.135,.135),.003,'20444a',(0.,0.,45.))
                for phi in samples(8)[:-1]:
                    m.ball('EnamelPaint',(.279,y+.047*cos(phi),z+.047*sin(phi)),(.007,.014,.017),'86bbc4',n=7,v=4)
                m.ball('Metal',(.28,y,z),.023,'e7bb6c',n=10,v=5)
            # Decorative sconce. Warm indirect pool on the stone jamb.
            m.tube('Metal',(.248,y,1.961),(.416,y,1.961),.026,'956436',n=11)
            for z in (1.89,2.116):m.tube('Metal',(.417,y,z-.024),(.417,y,z+.009),.094,'946639',n=12)
            m.tube('Light',(.417,y,1.887),(.417,y,2.098),.073,'ffe3a5',n=12)
            for k in range(4):
                ys=y+.078*sin(k*pi/2)
                m.tube('Metal',(.417+.078*cos(k*pi*.5),ys,1.868),(.417+.078*cos(k*pi*.5),ys,2.11),.007,trim,n=5)
            halo(m,(.505,y,2.012),.742,'ffa953',.44)
            scene.light(m.point([.627,y,2.02]),'ffcf8f',27.,2.04)
            crock(m,(.655,y*.894,.048),.218,style,3 if d>0 else 1,1)
            scene.block(m.point([.631,y*.894,.047]),(.257,.259),yaw)
            # Narrow side returns and door casing.
            for r,hx,wy,col in ((.033,.103,.13,'553225'),(.103,.044,.097,'ba894e'),(.146,.017,.053,'e7bc78')):
                m.box('Timber' if r<.05 else 'Lustre',(r,d*(.5*w-.412),1.527),(hx,wy,2.519),col)
            m.box('Timber',(-.616,d*(w*.5-.354),1.5),(1.36,.096,2.61),'734123')
        for sign in (-1.,1.):lamp(m,(-.695,sign*.518,2.79),.263,'ffd99d',True)
        scene.light(m.point([-.541,.14,2.079]),'ffc87d',56.,3.99)
        for sign in (-1.,1.):
            scene.block(m.point([-.55,sign*1.239,.02]),(.722,.257),yaw)
        m.bevel('Timber',(-.016,0,2.824),(.357,w-.47,.133),.021,'66381e')
        m.bevel('EnamelPaint',(-.013,0.,3.547),(.379,w-.384,1.412),.012,'234246')
        # Shop medallion and punched-metal soffit.
        m.hoop('Metal',(.224,0,3.5),.491,.064,brass,axis=X,n=44)
        m.hoop('Light',(.29,0,3.5),.441,.021,'ffce73',axis=X,n=46)
        m.tube('EnamelPaint',(.0,0,3.5),(.276,0,3.5),.477,'132e2e',n=48)
        channel(m,'۱۳۴۷',vec(.306,0.,3.5),.592,.228,'ffe5a2',brass,.036,'Light',w=772)
        for j in range(18):m.ball('Light',(.178,(j-8.5)*.108,2.845),.019,'ffe8b4',n=8,v=4)
        # The sensor-driven opening has a 1.78 m clear passage.
    
def upstairs(m,poly,rng):
    top=11.93
    wallRim(m,poly,top,4.293,'Ochre','eed7b8',1./tiles['Ochre'])
    for z,dep,h,mat,c in [(4.47,.39,.413,'Stone','c1af93'),(4.221,.431,.116,'PaleStone','dfc9ae'),(4.11,.375,.123,'Metal','82583b'),
          (4.77,.227,.167,'Brick','debf9e'),(8.12,.172,.19,'PaleStone','e6cfa8'),(11.476,.177,.276,'Cement','c1ae9a'),
          (11.65,.427,.167,'Stone','ecddbe'),(11.781,.529,.084,'Metal','6c6256'),(12.021,.13,.47,'Brick','dcbda5'),(12.325,.17,.166,'PaleStone','eee4d1')]:
        rim=poly.buffer(dep,join_style='mitre')
        roof(m,rim,z+.5*h,c);wallRim(m,rim,z+.5*h,z-.5*h,mat,c,1./tiles.get(mat,1.64))
        floorface(m,rim,'Stone',0.,c,2.,lambda p:np.c_[p,np.full(len(p),z-.5*h-.004)]) if z<=4.77 else None
    roof(m,poly,12.15,'958879')
    for a,b in zip(lot,np.roll(lot,-1,axis=0)):
        w,yaw=facing(a,b)
        p=np.r_[.5*(a+b),4.67]
        with m.at(p,yaw+90.):
            n=round(w/2.74)
            for j in range(n):
                x=(.5-(j+.5)/n)*w
                width=(w/n)*.707
                bal=(n>2 and j==0)
                for i in range(2):
                    z=3.391*i
                    high=2.39 if bal else 1.828
                    mn=.453 if bal else .859
                    mid=z+mn+high/2.
                    m.box('PaleStone',(x,-.093,mid),(width+.279,.239,high+.249),'d7bfa0')
                    m.box('Metal',(x,-.129,mid),(width+.142,.266,high+.111),'57554b')
                    apartment_window(m,(x,-.276,mid),width,high,rng.randrange(16),'ecdfd1',.48 if rng.random()<.211 else .1)
                    for u in [-.5,-.165,.165,.5]:
                        m.box('Timber',(x+u*width,-.302,mid),(.049,.079,high+.041),'533d36')
                    m.box('Timber',(x,-.29,mid+.263*high),(width+.061,.094,.063),'432f26')
                    m.box('Stone',(x,-.187,z+mn-.033),(width+.31,.481,.158),'eddcbd')
                    m.box('Brick',(x,-.077,z+mn+high+.217),(width+.312,.309,.104),'c09d83')
                    if bal:balcony(m,x,z+.218,width+.31,0,rng)
                    elif rng.random()<.203:ac(m,x,z+.374,.873,rng)
                    elif i==0:
                        for u in np.linspace(-.5,.5,10):
                            m.box('Metal',(x+u*width,-.372,z+mn+.26),(.022,.061,.448),iron)
                        m.box('Metal',(x,-.378,z+mn+.505),(width+.081,.077,.051),'323438')
                    for v in np.linspace(-.454,.454,6):
                        m.box('Brick',(x+v*width,-.056,z+3.114),(.175,.274,.112),'c9996d')
                m.box('Brick',(x+w/(2*n),-.025,3.348),(.277,.291,6.841),'e3cda8')
        m.tube('Metal',np.r_[a,4.63],np.r_[a,12.38],.089,'6c5a4b',n=8)
    m.box('Brick',(9.87,-23.56,13.496),(4.037,4.151,2.611),'edd5bf',28.)
    m.box('Stone',(9.87,-23.56,14.82),(4.216,4.32,.208),'deceb5',28.)
    for x in [7.228,8.787,10.336]:
        m.box('Metal',(x,-26.51,12.99),(1.097,1.16,1.309),'8ca5af')
        m.box('Cement',(x,-26.51,13.66),(1.187,1.237,.151),'c1d0c7')
        for a in range(4):
            with m.at([x,-26.51,12.99],90*a):
                m.box('Shutter',(.554,0,0),(.082,.793,.871),'536471')
def build():
    scene=Layout('Maleki');rng=seed('First address')
    m=Mesh('AksKhaneh',scene)
    poly=Polygon(lot)
    a,b,c,d,e,f,g=lot
    for i,p in enumerate([a,.5*(a+b),b]):
        if i<2:emporium(scene,m,p,[.5*(a+b),b][i],1-i,rng,door=i==0)
    arcade(scene,m,b,c,rng)
    emporium(scene,m,c,d,4,rng)
    emporium(scene,m,d,(d+e)*.5,2,rng)
    emporium(scene,m,(d+e)*.5,e,3,rng)
    import Nastaran as atelier
    back=atelier.exclude_parlour(poly.buffer(-1.28,join_style='mitre'))
    for patch in shapely.get_parts(back):
        if patch.area>.08:wallRim(m,patch,5.1,-1.,'PaleStone','82685a')
    atelier.build(scene)
    for v,u in [(e,f),(f,g),(g,a)]:
        w,yaw=facing(v,u)
        with m.at(np.r_[.5*(v+u),2.06],yaw):
            m.box('Ochre',(-.317,0,.0),(.61,w,4.613),'decba4')
    upstairs(m,poly,rng)
    m.bake(flags=2,maxD=172)
    scene.save()
if __name__=='__main__':build()
