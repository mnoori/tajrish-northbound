"""برگ. Neighborhood book kiosk, a gently opening roof. Structural shell, stock,
1:1 reading desk and the miniature paper theatre use the same local coordinate frame.
"""
from Golge import *
from Signsmith import script
import Books, Samovar
from Nastaran import tea_pour
ink='183337';teal='0b484b';oil='183435';cream='f8dfac';gilt='d4aa60';brass='b88041'
reed='9c6030';teak='764225';oak='b87543';iron='292c29';red='b64122'
light='f9d690';pearl='d1dfc8'
zero=garden(0,0)
def world(x,y,z=0.):return zero+D@vec(x,y,z)
def sign(m,s,p,w,h,c=cream,depth=.002,font='Vazirmatn',size=658,mat='Sign',stroke=.0,right=-Y):
    script(m,s,arr(p),w,h,c,right=right,mat=mat,depth=depth,style=font,weight=size,detail=5,stroke=stroke)
def stamp(m,x,y,z,s,metal='Lustre',c=gilt):
    # Pages of an open book and one leaf. Relief is legible on both ends.
    with m.at((x,y,z),0.,s):
        for a in [-1,1]:
            for i in range(3):
                nc=15
                t=np.linspace(.0,1.,nc)
                p=np.column_stack((0.*t,a*t*(.51+.061*i),-.22+.149*i+.147*np.sin(t*pi*.818)+.054*t))
                m.pipe(metal,p,.028,c,7,caps=True)
            p=[vec(0,a*.01,.168),vec(0,a*.138,.322),vec(0,a*.132,.42),vec(0,.0,.572)]
            m.pipe(metal,p,.019,c,8)
        m.ball(metal,Z*.375,(.021,.068,.117),c,n=12,v=6)
        m.tube(metal,.012*Z,.263*Z,.016,c,n=8)
def vault(x,y):
    # Low gutter behind, two raised tips spill just past the storefront.
    f=(x+1.9)/5.
    s=abs(y)/4.082
    return 3.258+.439*s**1.69+.137*sin(s*pi)+.147*f**3
def curve(m,x,rad,dz,c,mat):
    m.pipe(mat,[(x,y,vault(x,y)+dz) for y in np.linspace(-4.09,4.09,65)],rad,c,n=7,caps=True)
def shell(m):
    # A slab on the local crossfall and a level oak floor.
    m.box('PaleStone',(-.034,0,-.018),(3.14,7.24,.213),'e5d2b1')
    m.box('Timber',(-.062,0,.104),(3.047,7.176,.055),oak)
    m.box('EnamelPaint',(-1.426,0,1.722),(.168,7.012,3.187),teal)
    for j in range(78):
        yy=(j-38.5)*.089
        m.box('Timber',(-1.526,yy,1.697),(.046,.081,3.056),tone(teak,.86+.196*sin(j*.73)))
    for side in [-1,1]:
        for x in [-1.417,-.048,1.364]:
            m.bevel('EnamelPaint',(x,side*3.465,1.824),(.142,.166,3.53),.015,teal)
        m.box('EnamelPaint',(-.022,side*3.478,1.561),(2.936,.114,2.901),ink)
        for j in range(30):
            x=(j-15)*.092
            m.box('Timber',(x,side*3.556,1.512),(.087,.062,2.721),tone(reed,1.+.121*sin(2.713*j)))
        for z in [.189,.431,2.874,3.004]:
            m.box('Lustre',(-.051,side*3.594,z),(3.011,.025,.033),brass)
        # End display mounted on four brass spacers.
        with m.at((-.012,side*3.592,1.646),side*90.):
            m.bevel('EnamelPaint',(.024,0,.0),(.091,2.283,1.811),.037,teal)
            m.box('Timber',(.089,0,.0),(.04,2.147,1.651),'4a2a17')
            for k in [-1,1]:
                m.box('Lustre',(.122,k*1.012,0.),(.024,.034,1.581),gilt)
                m.box('Lustre',(.122,0,k*.775),(.024,2.04,.038),gilt)
            # Hand-printed original poster.
            with m.at((.133,.214,.0),0,1.42):Books.jacket(m,3 if side<0 else 2)
            stamp(m,.133,-.746,.157,.335,'Sign')
            sign(m,'برگ',(.144,-.741,-.172),.351,.179,cream,.007,'NotoNastaliqUrdu')
        # Curved roof brace with a tenon and a gusset plate.
        for x in [1.363,-1.362]:
            yy=3.419*side
            m.tube('EnamelPaint',(x,yy,2.432),(x+.728,yy,3.44),.059,oil,n=8)
            m.tube('Metal',(x,yy,2.47),(x,yy,3.616),.036,gilt,n=11)
    # Curved, seamed copper skin and cedar soffit.
    for i in range(54):
        a=(i-27)*8.18/54
        b=a+8.18/54
        def surf(u,v,dz=.0):return [(x,y,vault(x,y)+dz) for x,y in [(u,a),(v,a),(v,b),(u,b)]]
        for p,q in [(-1.872,1.151),(1.151,2.323),(2.323,3.03)]:
            m.quad('EnamelPaint',surf(p,q,.067),tone('245856',.82+.11*cos(i*2.39)))
            m.quad('Timber',surf(p,q,-.083),tone(oak,.91+.097*cos(i*1.933)),flip=True)
        if i%2==0:
            m.pipe('Lustre',[(x,a,vault(x,a)+.076) for x in [-1.867,1.151,2.322,3.021]],.011,brass,6)
        m.pipe('Timber',[(x,a,vault(x,a)-.109) for x in [-1.867,1.151,2.322,3.021]],.028,teak,5)
        for x,sgn in [(3.03,1),(-1.87,-1)]:
            h=vault(x,a);g=vault(x,b)
            m.quad('EnamelPaint',[(x,a,h-.151),(x,b,g-.151),(x,b,g+.091),(x,a,h+.091)],ink,flip=sgn<0)
    for y in [-4.082,4.082]:
        m.pipe('EnamelPaint',[(x,y,vault(x,y)) for x in [-1.87,1.151,2.323,3.03]],.123,teal,8,caps=True)
        m.pipe('Lustre',[(x,y*1.03,vault(x,y)+.01) for x in [-1.87,1.151,2.323,3.03]],.022,gilt,6,caps=True)
    curve(m,3.047,.016,-.136,gilt,'Lustre')
    curve(m,3.045,.021,.088,brass,'Lustre')
    curve(m,-1.886,.013,-.135,gilt,'Lustre')
    for i,c in [(1.724,oil),(-.214,teak),(-1.337,teak)]:curve(m,i,.081,-.157,c,'Timber')
    # Enamel valance and ribbon of brass studs.
    m.bevel('EnamelPaint',(1.42,0.,2.861),(.234,7.194,.639),.047,teal,steps=3)
    for y in np.linspace(-3.481,3.481,41):
        a=vault(1.32,y)-.109
        m.box('Timber',(1.473,y,(3.142+a)*.5),(.033,.165,max(.023,a-3.088)),teak)
    for i,h in enumerate([2.581,2.617,3.116]):
        m.box('Lustre',(1.547,0,h),(.027,7.066,.014 if i==1 else .023),gilt)
    for y in np.linspace(-3.478,3.48,25):m.ball('Metal',(1.566,y,2.6),(.014,.014,.014),brass,n=6,v=4)
    # Lightbox letters are real shaped polygons.
    sign(m,'کافه کتاب برگ',(1.621,.748,2.888),2.673,.428,'ffdda1',.068,'NotoNastaliqUrdu',675,'Light',4.)
    sign(m,'B A R G',(1.602,-1.492,2.935),1.246,.217,'ffdf9f',.049,'Manrope',760,'Sign')
    sign(m,'BOOKS   &   COFFEE',(1.576,-1.492,2.733),1.205,.097,'e4b865',.011,'Manrope',622,'Sign')
    for y in [-2.833,2.833]:stamp(m,1.583,y,2.817,.497,'Sign','e0ba72')
    # Enamel roundel suspended from the eave.
    for y in [3.652,-3.652]:
        with m.at((2.425,y,2.731),90.*np.sign(y)):
            m.tube('Metal',-.064*X,.064*X,.543,ink,40)
            for x in [-.081,.081]:
                with m.at([x,0,0],180. if x<0 else 0.):
                    m.disc('EnamelPaint',O,.523,'145557',normal=X,n=38)
                    m.hoop('Lustre',.024*X,.495,.016,gilt,X,40)
                    m.hoop('Light',.032*X,.467,.005,'ffba57',X,40,4)
                    stamp(m,.038,.0,.041,.584,'Light','f2c578')
                    sign(m,'برگ',(.042,.0,-.286),.448,.219,'f0d399',.009,'NotoNastaliqUrdu',666,'Sign')
            for s in [-1,1]:m.tube('Lustre',(0,.246*s,.399),(0,.246*s,.957),.013,gilt,n=7)
def books(m,scene,rng):
    # Two big shelving bays to the east, with face-out jackets, drawers,
    # a folded newspaper and a rolling ladder retained on the brass rail.
    for i in range(2):
        y=1.045+i*1.569
        m.box('Timber',(.754,y,1.346),(.143,1.564,2.512),'412a20')
        for s in [-1,1]:
            m.box('Timber',(1.019,y+s*.758,1.344),(.478,.054,2.462),oak)
            m.box('Metal',(1.261,y+s*.758,1.344),(.015,.021,2.455),gilt)
        for j in range(6):
            z=.442+j*.394
            m.box('Timber',(1.011,y,z),(.458,1.511,.038),tone(oak,.918))
            m.box('Lustre',(1.247,y,z),(.013,1.471,.013),gilt)
            m.box('Light',(1.185,y,z-.018),(.024,1.427,.009),'d18f43')
            if j==5:break
            for k in range(3):
                h=y+(k-1)*.483
                if (i+j-k)%3:
                    Books.slab(m,[.878,h,z+.021],.473,.309,rng,k)
                    if k%2:Books.slab(m,[1.064,h,z+.021],.47,.257,rng,j)
                else:
                    scene.place('Hardback%d'%((i+2*j+3*k)%4),world(1.186,h,z+.022),(yaw,10,0),rng.uniform(.873,1.09),maxD=37.)
                    m.box('Metal',(1.051,h,z+.136),(.064,.216,.229),brass)
        for s in [-1,1]:
            m.bevel('Timber',(1.054,y+s*.378,.274),(.419,.726,.304),.011,teak)
            m.bevel('Lustre',(1.284,y+s*.378,.311),(.041,.188,.044),.008,brass)
            m.box('Solid',(1.31,y+s*.378,.311),(.005,.144,.026),cream)
        for k in range(3):
            m.box('EnamelPaint',(1.138,y+(k-1.)*.468,2.473),(.113,.452,.138),oil)
            sign(m,['سفر','شهر','شعر','هنر','قصه','سینما'][i*3+k],(1.202,y+(k-1.)*.468,2.469),.303,.091,gilt,.003)
    m.tube('Lustre',(1.354,.318,2.346),(1.354,3.377,2.346),.017,gilt,n=10)
    for dy in [-.158,.158]:
        y=2.986+dy
        m.tube('Timber',(1.71,y,.018),(1.348,y,2.405),.021,teak,n=9)
        m.hoop('Lustre',(1.354,y,2.346),.035,.011,gilt,Y,n=12)
        m.ball('Rubber',(1.71,y,.011),(.038,.036,.037),'281b11',n=9,v=5)
    for z in np.arange(.197,2.26,.268):
        x=1.716-z*.1518
        m.tube('Timber',(x,2.812,z),(x,3.154,z),.022,oak,n=9)
def mill(m,p):
    with m.at(p,4.5):
        m.bevel('EnamelPaint',(-.041,0,.222),(.211,.2,.457),.036,red)
        m.tube('Metal',(.086,0,.272),(.136,0,.272),.068,'3c3128',n=16)
        m.tube('Metal',(.109,0,.275),(.226,0,.184),.024,'76766a',n=14)
        m.lathe('ShowWindow',O,[(.422,.057),(.475,.039),(.601,.126),(.691,.126)],'bfcabb76',n=21)
        m.lathe('Timber',O,[(.43,.053),(.477,.035),(.599,.121),(.617,.118),(.633,.031)],'412318',n=18)
        m.tube('Metal',.684*Z,.702*Z,.129,'615851',n=21)
        m.box('Chrome',(.119,0,.027),(.247,.219,.05),'b1a695')
        m.tube('Lustre',(.162,0,.048),(.162,0,.142),.049,'dbceba',n=16,r2=.061)
def grouphead(m):
    with m.at((.266,0,.367)):
        m.lathe('Chrome',O,[(-.08,.049),(-.047,.067),(-.027,.064),(-.015,.071),(.017,.058),(.084,.063)],'cba985',n=21)
        m.tube('Chrome',(.05,0,-.048),(.142,0,-.043),.011,'ede3cd',n=10)
        m.tube('Timber',(.133,0,-.043),(.242,0,-.038),.018,'4c2715',n=10,r2=.023)
        m.tube('Lustre',(-.036,0,-.113),(-.036,0,-.034),.006,'e2bf97',n=7)
def tin(m,k,h):
    # A rolled lid, a plated edge and lithograph. UVs reverse Y as seen from +X.
    c=['124746','702922','253864','b2531e','ead8ab','5c2932'][k]
    label=min(h-.033,.238)
    w=min(.123,label*.539)
    m.bevel('EnamelPaint',(0,0,h*.5),(.133,.147,h-.009),.012,c,steps=2)
    for z,r,mat,c0 in [(.008,.009,'Lustre','bb7d47'),(h-.005,.02,'EnamelPaint',c),(h-.015,.004,'Lustre','faac53'),
                     (h+.003,.005,'Lustre','ffcb71')]:
        m.bevel(mat,(0.,0.,z),(.14,.152,r),min(.004,.41*r),c0)
    u,v=k%3,k//3
    x0,x1=(u+.0098)/3.,(u+.9902)/3.
    y0,y1=(v+.0056)/2.,(v+.9944)/2.
    uv=arr([[x1,y1],[x0,y1],[x0,y0],[x1,y0]])
    m.rect('Lahijan',(.0671,0.,(h-.005)*.5),w,label,W,uv=uv)
    for d in [-1,1]:
        m.rect('Lahijan',(.0,d*.0738,(h-.005)*.5),w*.823,label*.739,W,uv=uv,right=-d*X)
    # Tin press marks stamped into the metal lid.
    m.hoop('Lustre',(0.,0.,h+.006),.053,.00154,gilt,n=14,sides=4)
    m.disc('EnamelPaint',(0.,0.,h+.006),.043,c,Z,n=14)

def porcelain(m,k):
    m.lathe('EnamelPaint',O,[(.0,.041),(.002,.042),(.005,.042),(.022,.04),(.039,.036),
            (.056,.032),(.063,.027),(.067,.024),(.069,.023),(.071,.023),(.071,.017),(.068,.015),(.068,.001)],cream,n=28)
    m.hoop('Lustre',(0.,0.,.003),.0411,.00097,gilt,n=28,sides=5)
    m.hoop('EnamelPaint',(.039,0,.031),.016,.0045,cream,axis=Y,n=19,sides=8)
    m.hoop('EnamelPaint',(0.,0.,.013),.041,.0016,teal if k%2 else red,n=28,sides=5)
    m.disc('EnamelPaint',(0.,0.,.0687),.0075,teal,Z,n=18)

def machine(m,p,rng):
    with m.at(p,9.):
        m.bevel('EnamelPaint',O+Z*.252,(.464,.823,.502),.046,'9e321d',steps=3)
        m.bevel('Chrome',(.143,0,.039),(.527,.826,.076),.026,'d7bf94')
        m.bevel('Chrome',(.191,0,.449),(.227,.827,.136),.029,'b39c7b')
        for i in range(19):
            y=(i-9)*.039
            m.box('Metal',(.312,y,.078),(.158,.017,.008),iron)
        for s in [-1,1]:
            y=.169*s
            with m.at((0,y,0)):grouphead(m)
            m.tube('Chrome',(.232,s*.329,.464),(.378,s*.329,.467),.013,'d1bd8f',n=10)
            m.tube('Rubber',(.337,s*.329,.464),(.411,s*.329,.468),.036,iron,14)
            for j in range(5):
                m.tube('Metal',(.301,y+(j-2.)*.031,.45),(.314,y+(j-2.)*.031,.45),.013,ink,9)
                m.disc('Light',vec(.315,y+(j-2.)*.031,.452),.005,'d2daca',X,6)
        for s in [-1,1]:
            m.pipe('Chrome',[(.279,s*.342,.416),(.339,s*.358,.392),(.402,s*.433,.326),(.399,s*.462,.144)],.009,pearl,9)
        for k in range(9):
            x=rng.uniform(-.052,.068)+(.044 if k%2 else -.067)
            with m.at((x,(k-4)*.088,.505),rng.randrange(-15,28)):porcelain(m,k)
def roastery(m,scene,rng):
    # Service bay. Visible storage in the back, taps, ticket spike, menu board.
    m.box('Plaster',(-.766,-1.664,1.389),(.261,3.293,2.487),cream)
    for y in [-3.275,-2.687,-2.099,-1.511,-.923,-.335]:
        m.box('Timber',(-.362,y,.512),(.635,.562,.802),teak)
        m.box('Metal',(-.036,y,.754),(.03,.15,.029),gilt)
    for z in [.962,1.416,1.902,2.332]:
        m.box('Timber',(-.352,-1.68,z),(.599,3.438,.061),oak)
        m.box('Light',(-.17,-1.68,z-.039),(.052,3.325,.014),'c89867')
        m.box('Metal',(-.045,-1.68,z),(.013,3.319,.017),gilt)
        if z>2.:continue
        for j in range(16):
            y=-3.257+j*.206+rng.uniform(-.011,.011)
            k=rng.choice([0,1,2,3,4,5])
            h=[.272,.248,.266,.232,.211,.272][k]+rng.uniform(-.013,.011)
            with m.at((rng.uniform(-.341,-.17),y,z+.031),rng.randrange(-14,12)):
                tin(m,k,h)
    # Slatted counter with rounded apron and polished stone top.
    m.box('EnamelPaint',(1.079,-1.542,.497),(.762,3.657,.928),ink)
    for j in range(45):
        y=-3.306+j*.0793
        m.bevel('Timber',(1.472,y,.538),(.057,.062,.846),.015,tone(reed,1.+.137*sin(j*1.437)))
    m.bevel('PaleStone',(1.268,-1.549,.977),(1.067,3.707,.088),.023,'efdac0',steps=2)
    m.box('Lustre',(1.806,-1.543,.946),(.014,3.626,.012),gilt)
    for i in range(3):
        y=-3.281+i*1.683
        m.tube('Lustre',(1.449,y,.247),(1.745,y,.247),.021,brass,10)
    m.tube('Lustre',(1.745,-3.326,.247),(1.745,.161,.247),.026,gilt,11)
    Samovar.samovar(m,(1.177,-.186,1.024))
    mill(m,(1.107,-2.919,1.024))
    machine(m,(1.116,-2.156,1.024),rng)
    for i in range(2):
        p=vec(1.557,-.287-.197*i,1.024)
        tea_pour(m,p)
        Samovar.warm(m,p+Z*.112,.894*i,.922)
    # Keep today's chalkboard clear of the tea glasses and the service opening.
    with m.at((1.386,-.862,1.022),0.,.702):
        m.box('Timber',(-.118,0.,.022),(.357,.741,.045),teak)
        m.box('Timber',(-.114,0.,.138),(.136,.368,.226),teak)
        m.bevel('EnamelPaint',(.0,.0,.349),(.077,.742,.642),.026,'143536',r=(0.,10.,.0))
        with m.at((.046,.0,.352),(0.,10.,0.)):
            sign(m,'امروز',(.01,.0,.231),.431,.126,'f5d688',.002,'NotoNastaliqUrdu')
            for i,t in enumerate(['چای تازه‌دم','قهوهٔ ترک','کیک هویج','شربت به‌لیمو']):
                sign(m,t,(.011,0.,.11-i*.117),.579,.08,'efd8af',.001)
    m.bevel('Timber',(.337,-1.416,.145),(.632,1.146,.09),.016,teak)
    scene.light(world(1.17,-1.335,2.063),'ffede0',15.8,1.83)
    for y in [-2.981,-1.662,-.316,1.198,2.914]:
        m.tube('Rubber',(1.796,y,2.386),(1.796,y,vault(1.796,y)-.08),.008,iron,n=7)
        m.lathe('Lustre',vec(1.796,y,2.376),[(-.114,.172),(-.095,.176),(.001,.081),(.037,.049),(.138,.029)],brass,n=22)
        m.ball('Light',(1.796,y,2.304),(.073,.073,.092),'ffe29a',n=13,v=7)
        scene.light(world(1.836,y,2.168),'ffdda1',29.1,2.14)
    # Paper menus above the serving bay.
    for i,t in enumerate(['چای','قهوه','بستنی']):
        y=-2.866+i*.994
        m.bevel('Timber',(1.371,y,2.311),(.053,.927,.437),.022,'593523')
        m.box('EnamelPaint',(1.399,y,2.308),(.022,.864,.377),teal)
        sign(m,t,(1.419,y,2.317),.645,.241,cream,.004,'NotoNastaliqUrdu')
def pavilion(scene):
    rng=seed('The rooftops of Shemiran')
    m=Mesh('Barg',scene)
    with m.at(zero,yaw):shell(m)
    m.bake(flags=2,maxD=179.)
    m=Mesh('BargLarder',scene)
    with m.at(zero,yaw):
        books(m,scene,rng);roastery(m,scene,rng)
    m.bake(flags=2,maxD=83.)
    scene.block(world(-.05,.0),[1.557,3.568],yaw)
    scene.block(world(1.556,-1.534),[.25,1.843],yaw)
    scene.block(world(1.576,2.979),[.18,.19],yaw)
def baseplate(m,p,s):
    with m.at(p,0.,s):
        m.lathe('EnamelPaint',O,[(.001,.16),(.025,.16),(.039,.12),(.054,.093),(.118,.043),(.594,.046),(.641,.137)],teal,n=18)
        for z,r in [(.037,.131),(.101,.054),(.527,.054)]:
            m.hoop('Metal',Z*z,r,.006,gilt,n=15,sides=4)
def folding_chair(m):
    # Steel bistro chair. Feet fitted with ferrules and a visible scissor pivot.
    for y in [-.183,.183]:
        p=[(.186,y,.011),(-.174,y,.479),(-.234,y,.734),(-.219,y,.862)]
        m.pipe('EnamelPaint',p,.0143,teal,n=10,caps=True)
        m.tube('EnamelPaint',(-.191,y+.014,.0),(.174,y+.014,.444),.015,teal,n=9)
        m.tube('Metal',(.01,y-.022,.244),(.01,y+.035,.244),.019,gilt,n=8)
        for x in [-.191,.186]:m.tube('Rubber',(x,y,-.014),(x,y,.025),.019,iron,n=8)
    m.tube('EnamelPaint',(-.112,-.191,.111),(-.112,.191,.111),.014,teal,n=9)
    for j in range(5):
        m.bevel('Timber',(.0831*(j-2.),0.,.457),(.078,.432,.026),.009,tone(oak,1.+.075*sin(j*1.8)))
    for z in [.667,.751,.835]:
        m.bevel('Timber',(-.219,0,z),(.029,.44,.071),.007,teak)
        for s in [-1,1]:m.ball('Metal',(-.198,s*.18,z),(.006,.007,.007),brass,n=5,v=3)
    m.rect('Shadow',Z*.024,.827,.732,'1915029b',right=X,up=Y)
def poetry(m):
    # The illustration is printed opposite four original lines of verse. +X
    # points away from Kaveh so printed right is +Y on the horizontal page.
    for s in [-1,1]:
        y=s*.072
        m.bevel('Leather',(.0,y,.003),(.219,.144,.006),.002,'93321d')
        m.box('Solid',(.0,y,.013),(.213,.137,.015),'e3c799')
        for j in range(6):
            m.box('Solid',(-.1067,y,.0075+j*.0024),(.0008,.136,.00046),'b99464')
            m.box('Solid',(.0,.141*s,.0075+j*.0024),(.214,.0009,.00041),'c6ac84')
        # Outer pages stay level across the block, curling gently into the gutter.
        p=np.linspace(0.,1.,23)
        t=.0271+.00032*np.sin(p*4.91)-.0117*smooth((.187-p)/.187)
        q=[vec(x,s*(.001+.14*k),z) for x in [-.106,.106] for k,z in zip(p,t)]
        q=np.array(q).reshape(2,-1,3)
        m.grid('Sign',q if s<0 else q[::-1],'fee9c6')
        for x in (-.099,.099):
            m.pipe('Lustre',[(x,s*(.001+.14*k),z+.00068) for k,z in zip(p[2:-1],t[2:-1])],.00042,brass,n=4)
        m.tube('Lustre',(-.099,y*1.838,.028),(.099,y*1.838,.028),.00043,brass,n=5)
    t=vec(.004,-.076,.028)
    m.rect('Lahijan',t,.094,.181,W,uv=arr([[.329,.496],[.004,.496],[.004,.004],[.329,.004]]),right=-Y,up=X)
    for j,line in enumerate(['خورشید توی استکان توست','توی استکان من هم هست','پس امروز','تهران دو تا خورشید دارد']):
        script(m,line,(.045-.029*j,.074,.0287),.103,.0196,red if j==3 else ink,right=Y,up=X,mat='Sign',style='NotoNastaliqUrdu',detail=5,weight=658)
    for x in [-.071,.074]:
        for y0 in [-.009,0.,.009]:
            m.disc('Lustre',vec(x,.074+y0,.028),.0036 if not y0 else .0018,brass,Z,10)
    m.pipe('EnamelPaint',[(-.081,0,.018),(-.119,-.012,.016),(-.138,-.031,.003)],.00164,red,n=6)

def shade(scene,m,k,heading):
    """Bent ash cantilever leaves the shared book and both sight lines free."""
    pole=-Y*.584
    foot=atgrade(m.point(pole),.131)
    rise=foot[2]-m.P[2]
    scene.block(foot,(.123,.123),heading)
    m.lathe('EnamelPaint',pole+Z*rise,[(-.047,.143),(.018,.141),(.03,.129),(.052,.069),(.09,.049),(.169,.044)],teal,n=21)
    for h,r in [(.04,.107),(.13,.046),(.154,.046)]:
        m.hoop('Lustre',pole+(rise+h)*Z,r,.0043,brass,n=16,sides=6)
    # A quarter bend at 1.99 m puts the lower edge 2.17 m over the terrace.
    t=np.linspace(0.,.5*pi,18)
    spline=[pole+Z*(rise+.125),pole+Z*.967]+[pole*cos(u)+(1.949+.514*sin(u))*Z for u in t]+[.071*Y+2.463*Z]
    m.pipe('Timber',spline,.032,teak,n=12,caps=True)
    elbow=pole+Z*1.916
    m.tube('Metal',elbow,-Y*.133+Z*2.463,.013,brass,n=9)
    for z in [.224,.841,.891,1.899,1.93,2.012]:
        o=pole+Z*z
        m.tube('Lustre',o,o+.027*Z,.0356,brass,n=12)
    height=2.824
    m.lathe('Metal',O,[(2.411,.046),(2.431,.057),(2.487,.056),(2.535,.035),(2.759,.035),(2.79,.068),(2.824,.068),(2.842,.041),(2.866,.022)],brass,n=17)
    m.ball('Lustre',Z*2.882,(.04,.04,.053),gilt,n=15,v=9)
    mat='Canvas';n=10
    for i in range(n):
        w=tau/n
        a=(i+.5)*w
        ci=polar(a)
        step=polar(a+.5*pi)
        # Chordal hem, a wind-tight crown and a deep scallop below each spoke.
        def canopy(u,v):
            u,v=np.broadcast_arrays(u,v)
            r=.019+1.213*v
            belly=np.sin(pi*u)
            x=r*(cos(w*.5)+.04894*(1.-v)*belly)
            y=r*sin(.5*w)*(2.*u-1.)
            z=height-.407*v**1.167-.026*np.sin(pi*v)*belly-.012*belly*v
            return np.stack([(q*x+j*y+b*z) for q,j,b in zip(ci,step,Z)],axis=-1)
        uv=texgrid(np.linspace(0.,1.,13),np.linspace(0.,1.,14))
        p=canopy(uv[:,:,0],uv[:,:,1])
        colors=('f3d699','e3b76c') if k==0 else ('f8dfaa','e9c98f')
        m.grid(mat,p,colors[i%2],flip=True)
        edge=p[-1]
        spoke=p[:,0]
        m.pipe('Timber',spoke-.013*Z,.0104,teak,n=6)
        m.pipe(mat,spoke,.005,tone(cream,.986),n=5)
        m.tube('Metal',Z*2.495,spoke[7]-.012*Z,.0069,brass,n=6)
        m.ball('Lustre',spoke[7]-.012*Z,.0172,brass,n=7,v=4)
        m.ball('Lustre',spoke[-1]-.015*Z,(.016,.016,.023),gilt,n=7,v=4)
        # Woven stripes, binding and a small mark on alternate panels.
        dye=teal if k==0 else '98422b'
        for v,l,c in [(.82,.014,dye),(.846,.006,dye),(.901,.102,dye)]:
            r=np.linspace(0.,1.,13)
            m.grid(mat,np.array([canopy(r,t) for t in (v,v+l)])+.0023*Z,c,flip=True)
        bot=edge-(.117+.119*np.sin(uv[-1,:,0]*pi)**.691)[:,None]*Z
        m.grid(mat,arr([edge,bot]),dye)
        for b in (edge,bot):m.pipe(mat,b,.0061,cream,n=6)
        m.pipe(mat,bot+Z*.015,.0026,gilt,n=5)
        with m.at(1.1742*ci+Z*2.301,degrees(a)):
            if i%2==k:sign(m,'برگ',(.0,0.,0.),.219,.136,cream,font='NotoNastaliqUrdu',depth=.0012)
            else:stamp(m,.0,.0,-.025,.127,'Sign',cream)
    scene.light(m.point(Z*2.398),'ffdfb6',44.,2.742)

def bistro(scene,m,x,y,a,k):
    pos=garden(x,y);rot0=yaw+a
    with m.at(pos,rot0):
        if k in (0,1):shade(scene,m,k,rot0)
        baseplate(m,O,1.125)
        m.tube('Metal',.712*Z,.749*Z,.437,brass,n=36)
        m.tube('PaleStone',.738*Z,.758*Z,.42,'e8d3a7',n=36)
        m.hoop('EnamelPaint',.757*Z,.384,.006,teal,n=42,sides=5)
        m.rect('Shadow',Z*.018,1.,1.,'27170bd0',right=X,up=Y)
        if k==2:tea_pour(m,vec(-.161,.047,.76))
        else:
            from Steeping import place
            place(m,1 if k==0 else 10,rot0)
        Samovar.silver(m,vec(-.004 if k==1 else -.144,.225 if k==1 else .196,.762))
        if k==0:
            place(m,4,rot0)
        elif k==1:
            with m.at((-.071,-.115,.758),-3.):poetry(m)
        else:
            scene.place('Hardback%d'%k,m.point(vec(.112,-.089,.808)),(rot0+8.,90.,0.),.811,maxD=51.)
        for side in [-1,1]:
            # Each pair has a little lateral clearance for their shoes.
            i={(0,-1):1,(0,1):4,(1,-1):10}.get((k,side))
            q0=m.point((X*.739+Y*.098)*side)
            q=atgrade(q0,.131)
            r=rot0+180.*(side==1)+(7 if k==0 else -5 if k==1 else 14)
            height=.47
            if i is not None:
                # Solve vertical contact from the authored vertices. The chair
                # length adapts to the person, retaining an unscaled foot.
                import Levels
                geom=Levels.read('Seated%02d'%i)[0]
                pts=np.vstack([v['p'] for key,v,_,_ in geom if key.startswith(('male_','shoes'))])
                lower=pts[(pts[:,0]<.194)&(pts[:,0]>-.181)&(pts[:,2]<0.)]
                pitch=rot(r)
                feet=pts[pts[:,2]<-.377]@pitch.T
                h=altitude(q[0]+feet[:,0],q[1]+feet[:,1])+.132
                hip=np.max(h-feet[:,2])
                seatOffset=-np.min(lower[:,2])
                height=hip-seatOffset-q[2]
                assert .35<height<.52,height
                scene.clients.append(fmt([i,q[0],q[1],hip,r,1.,side if k==0 else 0.]))
                print('Chair',i,int(1000*height),'mm. Contact',round(1000*(hip+min(feet[:,2]-h)),3))
            scene.place('BargChair',q,r,[1,1,height/.47],maxD=62.)
            scene.block(q,(.254,.236),r)
    scene.block(pos,(.409,.407),rot0)
def lectern(scene,m):
    # A waist-height reading surface, with enough clear space for a wheelchair
    # and a shallow shelf on the visitor side. Book spine runs in local +X.
    x=2.244;y=1.459
    p=garden(x,y)
    with m.at(p,yaw):
        for dy in [-.841,.841]:
            baseplate(m,vec(-.163,dy,-.02),1.29)
            m.box('EnamelPaint',(.0,dy,.801),(.607,.084,.063),ink)
        m.tube('Lustre',(-.16,-.868,.192),(-.16,.868,.192),.023,gilt,9)
        m.bevel('Timber',(.0,.0,.872),(.786,2.173,.091),.024,teak,steps=3)
        m.bevel('Timber',(.018,.0,.911),(.771,2.157,.044),.015,oak,steps=3)
        m.box('Lustre',(.398,0.,.891),(.013,2.088,.024),gilt)
        m.bevel('EnamelPaint',(.414,.0,.755),(.033,1.257,.254),.011,teal)
        for k in [-1,1]:m.ball('Lustre',(.439,k*.581,.761),(.011,.016,.016),gilt,n=8,v=4)
        sign(m,'قصه‌های تجریش',(.439,0.,.763),.931,.184,cream,.004,'NotoNastaliqUrdu')
        m.bevel('Leather',(.0,.0,.942),(.618,.965,.016),.008,'4d281a')
        # Thin brass inlay on all four sides.
        for s in [-1.,1.]:
            m.box('Lustre',(.0,.461*s,.951),(.588,.003,.002),gilt)
            m.box('Lustre',(.293*s,.0,.951),(.003,.921,.002),gilt)
        for j in range(2):
            for i in range(2+j):
                q=m.point(vec(-.028+j*.054,(j-.5)*1.478,.971+i*.048))
                scene.place('Hardback%d'%((j+i)%4),q,(yaw+4.-(i+j)*5.1,90.,0.),.93,maxD=50.)
        # Weighted red bookmark tassel.
        m.pipe('EnamelPaint',[(.137,.0,.965),(.377,.023,.946),(.421,.041,.922),(.438,.043,.84),(.454,.049,.767)],.004,red,n=7)
    scene.block(p,(.404,1.088),yaw)
    scene.light(p+Z*1.935+D[:,0]*.263,'ffdfb3',7.84,1.557)
    return p
def lantern(scene):
    # Shielded lanterns set in the garden. Glass is sandblasted with a
    # slotted brass line and reflected in the brass petals underneath.
    m=Mesh('GardenPageLight')
    m.lathe('EnamelPaint',O,[(0.,.121),(.052,.131),(.078,.102),(.164,.077),(.203,.057),(.594,.048),(.619,.072),(.669,.083),(.749,.162),(.772,.171)],teal,n=13)
    m.tube('Light',.778*Z,1.127*Z,.111,'fcd38b',12,r2=.121)
    for j in range(8):
        a=tau*j/8
        m.tube('Lustre',polar(a,.124,.757),polar(a,.137,1.144),.008,brass,n=6)
        m.pipe('Lustre',[polar(a-.374,.126,.951),polar(a,.143,.863),polar(a+.374,.126,.951)],.004,gilt,6)
    m.lathe('EnamelPaint',O,[(1.121,.134),(1.139,.168),(1.18,.131),(1.207,.062),(1.244,.011)],ink,n=16)
    for z,r in [(.781,.137),(.808,.127),(1.091,.139),(1.144,.167)]:
        m.hoop('Lustre',Z*z,r,.009,gilt,n=24,sides=5)
    m.ball('Lustre',Z*1.246,(.027,.027,.041),gilt,n=8,v=6)
    m.bake()
def evening(scene):
    lantern(scene)
    # Inside the curbs, leaving a clear path between tables and street.
    for x,y in [(-48.17,64.78),(-50.64,76.66),(-56.21,76.91),(-58.19,64.06),(-68.35,75.2),(-64.31,85.19),(-55.311,47.45),(-48.5,39.95),(-51.3,27.38),(-49.31,12.36)]:
        p=atgrade([x,y],.187)
        scene.place('GardenPageLight',p,maxD=121.)
        scene.light(p+Z*1.149,'ffbf75',22.,4.83)
        scene.block(p,(.139,.139))
    # A row of tiny globe lamps above the forecourt.
    from Souk import festoon
    rng=seed('chai and coffee')
    m=Mesh('BargGlobes',scene)
    for side,y in [(-1,-5.979),(1,5.864)]:
        p=garden(5.119,y)
        m.tube('EnamelPaint',p-.094*Z,p+Z*3.764,.034,teal,n=10)
        m.ball('Lustre',p+3.78*Z,(.063,.063,.109),brass,n=11,v=7)
        for z in [.113,.199,3.459,3.722]:
            m.tube('Lustre',p+Z*z,p+Z*(z+.028),.052,gilt,n=9)
        m.tube('EnamelPaint',p-.083*Z,p+.107*Z,.089,teal,n=11)
        scene.block(p,(.074,.074))
        q=world(2.816,side*4.08,3.606)
        festoon(m,q,p+3.647*Z,.45,rng,True)
        mid=(p+3.645*Z+q)*.5-.623*Z
        scene.light(mid,'ffdfae',71.,4.96)
        if side<0:first=p
    festoon(m,first+3.47*Z,p+3.56*Z,1.017,rng,True)
    for y in [-3.51,3.68]:
        scene.light(garden(5.134,y,2.463),'ffdc97',31.,3.66)
    m.bake(flags=3,maxD=115.)
    scene.resident(world(.342,-1.421,.19),yaw+3.6)
    # A pair on the way to the stalls, and two browsers on the non-approach side.
    for x,y,a in [(-48.016,81.188,48),(-47.242,82.192,218),(-56.56,57.66,105)]:
        g=atgrade([x,y],.119)
        if masks().distance(Point(x,y))>1.:scene.resident(g,a)

def terrace(scene):
    scene.clients=[]
    chair=Mesh('BargChair');folding_chair(chair);scene.tris+=chair.save()
    m=Mesh('BargTerrace',scene)
    bistro(scene,m,3.705,4.328,-49.,0)
    bistro(scene,m,3.221,-4.611,32.,1)
    bistro(scene,m,.0,4.982,7.,2)
    p=lectern(scene,m)
    (data/'Covers.tsv').write_text('\n'.join(scene.clients)+'\n')
    evening(scene)
    m.bake(flags=2,maxD=106.)
    shot=Mesh('BargPaving',scene)
    q=court().intersection(limits().buffer(-.16)).difference(masks().buffer(.372))
    # Pavers are projected onto the same street-height function with close seams.
    floorface(shot,q,'Pavers',.128,'cfc0aa',2.096,chop=1.5)
    for w,off,c in [(.169,.12,'285557'),(.042,.356,'e2c17d')]:
        r=q.buffer(-off)
        floorface(shot,r.difference(r.buffer(-w)),'PaleStone',.133,c,1.383,chop=2.4)
    shot.bake(flags=2,maxD=114.)
    (data/'Barg.tsv').write_text(fmt([*p,yaw])+'\n')
    with (data/'Barg.cameras').open(encoding='utf8') as f:lines=f.read().splitlines()[:14]
    for v,to,w in [((.71,.21,1.641),(0.,0.,.99),58),((.526,.0,1.573),(.0,.0,1.011),46),((1.34,-1.29,1.312),(.0,0.,1.03),49)]:
        spot=p+D@vec(*v)
        d=p+D@vec(*to)-spot
        lines.append(fmt([*spot,degrees(atan2(d[1],d[0])),degrees(atan2(d[2],dist(d[:2]))),w,0,'XYZ']))
    (data/'Barg.cameras').write_text('\n'.join(lines)+'\n')
def build():
    scene=Layout('Barg');pavilion(scene);terrace(scene);scene.save()
    path=data/'districts.txt'
    ids=path.read_text(encoding='utf8').split()
    if scene.tag not in ids:path.write_text('\n'.join(ids+[scene.tag])+'\n',encoding='utf8')
if __name__=='__main__':build()
