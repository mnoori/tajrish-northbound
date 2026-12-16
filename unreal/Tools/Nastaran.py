"""A confectionery on an oblique site on the west side of the square.

The projecting fit-out, shop and Maleki shopfronts share one datum. Inside
is an original invention, not a claim about any particular business's floor plan.
X looks out of the door, X=0 at the threshold. Z=0 on the sales floor.
"""
from ShopPlan import *
import Samovar
from Roseraie import bouquet as vase
from Shirini import gift,dyes,linen,labels,warm,gilt,aged,copper,tea
from Signsmith import script
from Souk import lamp,halo,crock
from shapely.geometry import box as limits
from contextlib import contextmanager
ivory='fff3d6';walnut='643d2c';patina='285c5a';brown='46281d';matte='0c393b';plum='752c3e';velvet='154644'
rng=seed('rose and nightingale')
def door(sign):
    m=Mesh('LeftLeaf' if sign>0 else 'RightLeaf')
    h=pivot
    # The hinge is at 0.0 local. The leaves meet at a 7 mm gap between stiles.
    with m.at([-.032,-sign*h,-.254]):
        y=.5*h*sign
        for y0 in (sign*.049,sign*h):
            m.bevel('Timber',(.032,y0,1.532),(.113,.091,2.516),.007,walnut)
            for d in (-1.,1.):
                m.box('Lustre',(.032+d*.064,y0,1.54),(.016,.013,2.447),gilt)
        for z,width in ((.575,.596),(.924,.099),(2.178,.073),(2.665,.156)):
            m.bevel('Timber',(.036,y,z),(.098,h-.06,width),.005,walnut)
            for e in (-1.,1.):
                for b in (-1.,1.):m.box('Lustre',(.036+.052*b,y,z+.421*width*e),(.006,h-.137,.012),gilt)
        for d in (-1.,1.):
            m.bevel('Lustre',(.032+d*.054,y,.593),(.021,h-.183,.428),.009,'c9914a')
            m.bevel('Timber',(.032+d*.067,y,.593),(.022,h-.219,.397),.006,brown)
            for yy in np.linspace(y-.306,y+.306,11):m.bevel('Timber',(.032+d*.084,yy,.592),(.015,.04,.344),.005,'895131')
            for edge in (-1.,1.):
                yy=y+edge*(.5*h-.088)
                m.tube('Lustre',(.032+d*.064,yy,.966),(.032+d*.064,yy,2.641),.012,'dca454',n=8)
            for z in (1.223,1.614):
                m.tube('Metal',(.032+d*.04,sign*.058,z),(.032+d*.159,sign*.058,z),.019,gilt,n=10)
                m.disc('Lustre',(.032+d*.081,sign*.058,z),.041,'d59d51',X*d,n=13)
            m.tube('Lustre',(.032+d*.159,sign*.057,1.19),(.032+d*.159,sign*.057,1.647),.018,'f7d489',n=12)
            for radius in (.159,.171):m.hoop('Metal',(.032+d*.014,y,1.764),radius,.0041,'d4a05e',axis=X,n=36)
            script(m,'نسترن',vec(.032+d*.023,y,1.771),.282,.21,'f9dc95',-Y*d,Z,'Lustre',depth=.002,detail=4,weight=783)
        m.rect('ShowWindow',(.032,y,1.77),h-.057,1.694,'a5c0c818',right=-Y)
        for j in range(3):
            cent=vec(.042,y+(j-1)*.255,2.414)
            for d in (-1.,1.):
                for e in (-1.,1.):m.tube('Metal',cent+Y*.128*d,cent+Z*.185*e,.011,'ce9144',6)
            m.disc('Light',cent+X*.016,.019,'ffdc9d',X,9)
        for t in [.54,1.57,2.59]:
            m.tube('Lustre',(.032,sign*h,t-.068),(.032,sign*h,t+.068),.023,gilt,n=12)
        m.bevel('Metal',(.018,y,2.744),(.071,.321,.035),.011,'464647')
    m.save()

def plank(m,p,d,c=walnut,b=.004):
    m.bevel('Timber',p,d,b,c)
def rim(m,p,d,col=gilt):
    m.box('Lustre',p,d,col)
def brass(m,p,q,r=.008,k=gilt):
    m.tube('Lustre',p,q,r,k,n=8)
@contextmanager
def stretch(m,a,b):
    v=arr(b)-arr(a);dl=dist(v)
    yaw=degrees(atan2(-v[0],v[1]))
    with m.at(np.r_[(arr(a)+arr(b))*.5,0.],yaw):
        yield dl
def stop(scene,m,p,w,b):
    v=m.R[:,0]
    scene.block(m.point(arr([*p,0.])),[.5*w,.5*b],degrees(atan2(v[1],v[0])))
def setpiece(scene,m,key,p,r=0.,s=1.,cutoff=22,flags=1):
    M=m.R@axisrot(r)
    yaw=degrees(atan2(M[1,0],M[0,0]))
    scene.place(key,m.point(p),yaw,s,maxD=cutoff,flags=flags)

def pilaster(m,x,y,h):
    m.box('Timber',(x,y,h*.5),(.104,.14,h),brown)
    for z,a in ((.12,.116),(.811,.1),(h-.177,.179),(h-.011,.158)):
        m.box('Timber',(x,y,z),(.13,.19,a),walnut)
        rim(m,(x+.012,y,z-.35*a),(.143,.194,.018))
    for d in [-.031,0,.031]:m.box('Lustre',(x+.056,y+d,h*.5+.221),(.011,.009,h-1.04),gilt)

def rosette(m,p,n,r,color,material='Lustre'):
    with m.at(p):
        for a in np.arange(n)*(360/n):
            with m.at(O,a):
                m.ball(material,(r*.574,0.,.0),(r*.421,r*.153,.0017),color,n=8,v=3)
        m.disc(material,Z*.002,r*.202,gilt,Z,14)
def starfloor(m):
    # Dark border and precisely cut limestone field. Small dark cabochons lie
    # on the four tile corners. They remain level under the threshold walk.
    floorface(m,plan,'Granite',0,'44706b',.72,lambda p:np.c_[p,np.full(len(p),-.005)])
    def inlay(s,c,z):
        patch=plan.buffer(-s,join_style='mitre')
        floorface(m,patch,'PaleStone',0,c,1.63,lambda p:np.c_[p,np.full(len(p),z)])
    inlay(.236,'bc9c67',-.0041);inlay(.258,'3d5953',-.0035)
    inlay(.366,'ad915f',-.003);inlay(.385,'b8a590',-.0024)
    inner=plan.buffer(-.404,join_style='mitre')
    for i in range(-13,1):
        for j in range(-5,6):
            a,b=i*.626+.15,j*.626-.32
            tile=limits(a,b,a+.622,b+.622).intersection(inner)
            if tile.area<.004:continue
            co=rng.choice(['fff0d3','fae5cc','f6e4c8','f4dfc6','f5e6d4'])
            floorface(m,tile,'PaleStone',0,co,.923,lambda p:np.c_[p,np.zeros(len(p))])
            p=vec(a-.002,b-.002,.001)
            if inner.contains(Point(*p[:2])):
                m.box('Granite',p,(.093,.093,.0016),matte,45)
                m.box('Metal',p+.001*Z,(.011,.011,.0011),gilt,45.)
    # Diamond gol-o-bolbol carpet inside the door.
    m.bevel('Canvas',(-1.681,.0,.006),(1.231,1.659,.012),.006,brown)
    m.rect('Lithograph',(-1.681,.0,.013),1.54,1.129,'f1d7cb',linen(2),right=-Y,up=-X)
    for n in (-1.,1.):
        for k in range(57):
            y=(k-29)*.026
            m.box('Canvas',(-1.681+.634*n,y,.004),(.057,.011,.006),warm,0.)

def chandelier(m,scene,p,r=.59,stem=.653):
    with m.at(p):
        m.lathe('Lustre',O,[(-.087,.04),(-.034,.09),(-.009,.159),(.014,.158)],gilt,n=28)
        brass(m,O,-stem*Z,.016)
        with m.at(-stem*Z):
            m.lathe('Lustre',O,[(-.338,.0),(-.31,.066),(-.266,.086),(-.221,.066),(-.153,.114),(-.122,.093),(-.081,.047),(.022,.022)],'c89353',n=24)
            m.hoop('Metal',-Z*.123,r,.014,gilt,n=34,sides=7)
            for yaw in np.arange(8)*45.:
                with m.at(O,yaw):
                    brass(m,(.058,.0,-.244),(r*.65,.0,-.111),.012)
                    brass(m,(r*.65,.0,-.111),(r,.0,-.111),.012)
                    m.ball('Light',(r,.0,-.031),.069,'ffe8b7ab',n=14,v=7)
                    m.lathe('Metal',(r,.0,-.114),[(-.03,.026),(.008,.049),(.024,.07)],gilt,n=14)
                    for k in [0,.184,.423,.61]:
                        q=polar(k,r,-.123)
                        end=q-Z*(.167+.052*cos(k*8.))
                        brass(m,q,end,.0024)
                        m.ball('Chrome',end,(.015,.015,.047),'e4c6a4',n=6,v=3)
            m.ball('EnamelPaint',-Z*.371,(.052,.052,.103),'d0a265',n=12,v=6)
            scene.light(m.point(-Z*.427),'ffedda',57.,5.56)

def chiller(m,scene,a,b,side=0,built_in=False):
    # m frame has X into the room, Y along the refrigerated case.
    with stretch(m,a,b) as w:
        depth=.604
        stop(scene,m,[0.,0.],depth+.056,w+.05)
        body=patina if built_in else tea
        m.box('Timber',(.0,.0,.289),(depth,w,.578),walnut)
        m.box('EnamelPaint',(.0,.0,.274),(depth+.017,w-.121,.378),body)
        for k in (-1.,1.):
            for v in np.arange(.0,.823,.036):
                y=w*(v/.823-.5)
                m.box('Timber',(k*.315,y,.274),(.042,.026,.336),'734531')
            for z,h,c in [(.044,.081,matte),(.105,.023,gilt),(.448,.011,gilt),(.485,.021,aged),(.554,.012,gilt)]:
                m.box('Lustre' if c!=matte else 'EnamelPaint',(k*.324,.0,z),(.04,w+.015,h),c)
        for z in (.544,):
            m.bevel('PaleStone',Z*z,(depth+.102,w+.05,.077),.009,ivory)
        for j in [-1,1]:
            y=.5*w*j
            m.box('Timber',(.0,y,.881),(.613,.056,.688),walnut)
            for d in [-1,1]:
                rim(m,(j*.313,d*.495*w,.932),(.031,.029,.741))
                rim(m,(j*.317,d*.237*w,.918),(.013,.015,.707))
            # Inclined case front and sliding rear panes. Normal incidence is
            # kept clear to preserve the view through both sides of the glass.
            m.rect('ShowWindow',(j*.314,0,.909),w-.069,.701,'88b2b911',right=Y*j)
            rim(m,(j*.321,.0,1.251),(.028,w+.031,.046))
        for layer,z in enumerate((.592,.809,1.028)):
            m.box('Metal',(.0,.0,z),(.543,w-.065,.015),'917551')
            m.box('Light',(.0,.0,z-.014),(.343,w-.07,.008),'fff0ce3f')
            # Trays sit on shelves with clearance to slide the glass doors open.
            n=int((w-.101)/.45)
            for i in range(n):
                y=(i-(n-1)*.5)*((w-.103)/n)
                idx=(layer*2+i//2+side)%4
                setpiece(scene,m,'Shirini%d'%idx,(rng.uniform(-.019,.016),y,z+.016),rng.choice([0.,180.]),1.,cutoff=22.)
                for e in [1,-1]:
                    if layer==2 and i%2==0:
                        p=vec(.31*e,y-.007,z+.044)
                        m.bevel('Metal',p,(.012,.167,.076),.003,gilt)
                        m.box('EnamelPaint',p+.007*e*X,(.004,.155,.067),tea)
                        script(m,labels[idx],p+.0094*e*X,.137,.049,'ffefb4',-e*Y,Z,'White',detail=3,weight=762)
        m.rect('ShowWindow',Z*1.25,w,.605,'acbabe18',right=Y,up=-X)
        for d in [-1.,1.]:
            rim(m,(.0,.5*w*d,1.25),(.658,.052,.048))
            m.box('Light',(d*.216,.0,1.232),(.017,w-.079,.009),'ffdb9aa1')
        for j in (-.247,.247):scene.light(m.point([.017,j*w,1.152]),'ffe7cd',2.07,1.47)
        if w>1.55:
            # Handwritten labels behind a narrow rail. Small product stacks,
            # weighted against the vertical of each mullion.
            for j in (-.36,.33):
                y=w*j
                m.box('Timber',(0.,y,1.276),(.427,.315,.026),brown)
                for t in range(1+(side+int(j*11))%3):
                    setpiece(scene,m,'Tin%d'%((t+int(j*11)+side)%4),(.003,y,1.29+.097*t),t*8+2,.915,cutoff=29.)

def deco_wall(m,a,b):
    with stretch(m,a,b) as w:
        m.box('Limewash',(-.082,.0,1.77),(.163,w+.032,3.828),'ede1c9')
        m.box('Timber',(-.021,.0,.435),(.069,w,.87),brown)
        m.box('EnamelPaint',(-.004,.0,.502),(.068,w-.024,.644),tea)
        for z,h in [(.051,.093),(.863,.112),(.749,.028),(2.784,.046),(3.023,.081),(3.086,.042),(3.246,.075)]:
            m.box('Timber',(.038,.0,z),(.077,w+.037,h),walnut)
            rim(m,(.081,.0,z+.319*h),(.009,w,.011),gilt)
        for y in np.linspace(-w*.5+.07,w*.5-.07,max(2,round(w/.89))):
            m.box('Timber',(.041,y,.462),(.035,.069,.757),walnut)
        pilaster(m,.02,w*.5,3.046)
        pilaster(m,.02,-w*.5,3.046)
def storage(m,scene,a,b,n,banquette=False):
    deco_wall(m,a,b)
    with stretch(m,a,b) as w:
        m.box('Timber',(.043,0.,1.782),(.124,w-.142,1.791),brown)
        part=(w-.141)/n
        for j in range(n+1):
            y=part*(j-.5*n)
            pilaster(m,.283,y,2.838)
            m.box('Timber',(.171,y,1.818),(.285,.058,1.825),walnut)
            if j==n:continue
            mid=y+part*.5
            m.box('EnamelPaint',(.102,mid,1.8),(.031,part-.049,1.794),patina)
            if banquette and j==1:
                p=vec(.205,mid,1.832)
                size=min(1.608,part-.178)
                m.bevel('Lustre',p,(.084,size+.096,size+.096),.014,gilt)
                m.box('Timber',p+.021*X,(.052,size+.049,size+.049),brown)
                m.rect('Lithograph',p+.049*X,size,size,'fffdf4',linen(1),right=-Y)
                continue
            for k in range(5):
                z=.933+.341*k
                m.box('Timber',(.216,mid,z),(.277,part-.081,.037),walnut)
                rim(m,(.358,mid,z),(.012,part-.091,.014))
                m.box('Light',(.292,mid,z-.031),(.018,part-.147,.014),'ffd6846d')
                if k==4:continue
                each=int((part-.072)/.242)
                for t in range(each):
                    offset=mid+(t-(each-1)*.5)*(part-.123)/each
                    kind=(j+k+(t//2))%4
                    if t%2==1:
                        with m.at([.222,offset,z+.02],(90+rng.uniform(-4,4),.0,.0)):
                            # Boxes facing the customer, inclined against the back of the shelf.
                            m.bevel('EnamelPaint',(.0,.0,.127),(.213,.095,.241),.008,dyes[kind])
                            m.rect('Lithograph',(.0,-.049,.127),.213,.239,W,linen(kind),right=-X)
                    else:
                        for step in range(rng.choice([2,3,3,4])):
                            setpiece(scene,m,'Tin%d'%kind,[.229,offset,z+.019+step*.072],rng.uniform(-3.,3.),.691,cutoff=24.)
        stop(scene,m,[.144,0.],.333,w)
def tea_pour(m,p,k=1):
    with m.at(p):
        m.lathe('EnamelPaint',O,[(0.,.038),(.007,.044),(.011,.071),(.018,.079),(.024,.08),(.023,.071),(.014,.044),(.011,.01),(.011,.0)],'f8e6bc',n=22)
        m.hoop('Lustre',Z*.023,.079,.0017,gilt,n=22,sides=5)
        m.lathe('ShowWindow',O,[(.011,.024),(.015,.032),(.029,.029),(.067,.024),(.105,.036),(.114,.037)],'d0c9ba55',n=19)
        m.lathe('EnamelPaint',O,[(.018,.025),(.024,.03),(.068,.023),(.093,.031),(.096,.001)],'8c2a0e',n=19)
        for z,r in [(.015,.031),(.102,.036),(.113,.037)]:
            m.hoop('Lustre',Z*z,r,.0018,gilt,n=20,sides=5)
        m.hoop('Lustre',(.0,.038*k,.063),.025,.0027,gilt,axis=X,n=17,sides=5)
        m.hoop('Lustre',Z*.017,.059,.00121,gilt,n=32,sides=5)
        for i in range(22):
            a=i*tau/22.
            r=.069
            m.ball('EnamelPaint',polar(a,r,.019),(.0027,.0064,.00097),('145054' if i%2 else 'd79143'),degrees(a),n=7,v=3)
        m.hoop('Lustre',Z*.084,.029,.00103,gilt,n=22,sides=4)
        Samovar.warm(m,Z*.096,1.+k*.397)
        for n in range(3):m.bevel('Canvas',(-.047,.017*(n-1),.023),(.013,.015,.014),.001,'fff7dc',n*11)

def register(m,scene):
    # Cash counter and fitted tea cupboard. The 1.5 m space behind the
    # counter is kept clear of displays at staff eye height.
    with m.at([ -5.35,.406,0. ]):
        stop(scene,m,[0.,0.],.815,3.712)
        m.box('Timber',Z*.462,(.739,3.68,.912),brown)
        m.box('EnamelPaint',X*.372+Z*.501,(.056,3.601,.729),velvet)
        plank(m,Z*.891,(.868,3.741,.064))
        m.bevel('PaleStone',Z*.965,(.883,3.778,.102),.008,ivory)
        for z in (.173,.797,.934):rim(m,(.416,0.,z),(.04,3.695,.022))
        for sign in (-1,1):
            for x in np.linspace(.549,1.8,34):
                m.box('Timber',(.407,x*sign,.493),(.042,.024,.587),'96502e')
            brass(m,(.434,.512*sign,.191),(.434,.512*sign,.814),.017)
        m.rect('Lithograph',(.414,.0,.485),.901,.537,'e3ce95',linen(0),right=-Y)
        # Register, visible readout, paper roll and a narrow receipt.
        with m.at([.093,.812,1.02],12.):
            m.bevel('Rubber',Z*.018,(.307,.37,.036),.006,'161f20')
            m.bevel('Metal',(-.042,.0,.122),(.112,.136,.244),.012,'292b2a')
            with m.at([0,.0,.233],[.0,12.,.0]):
                m.bevel('Rubber',O,(.054,.293,.159),.009,'17242a')
                m.box('DarkGlass',X*.026,(.009,.263,.122),'123342')
                script(m,'خوش آمدید',X*.034,.229,.086,'ffe0a6',-Y,Z,'Light',weight=672,detail=4)
            m.bevel('Metal',(.057,.37,.086),(.218,.181,.152),.009,'333e3c')
            m.box('Rubber',(.105,.37,.164),(.014,.13,.005),'101718')
            m.box('Canvas',(.094,.37,.204),(.002,.1,.089),ivory,(0.,9.,0.))
        # A cake being boxed. Brass scale pan, spare tape, two finished parcels.
        m.bevel('Metal',(.036,-.669,1.073),(.398,.49,.111),.012,'878479')
        m.bevel('EnamelPaint',(.117,-.664,1.079),(.247,.419,.091),.009,'f5ddad')
        m.box('DarkGlass',(.243,-.664,1.073),(.021,.318,.063),'092933')
        script(m,'۰٫۰۰۰',(.258,-.667,1.075),.131,.044,'a3ffd6',-Y,Z,'Light',weight=729,detail=3)
        m.tube('Lustre',(.01,-.681,1.124),(.01,-.681,1.188),.052,gilt,n=19)
        m.lathe('Metal',(.01,-.681,1.183),[(.0,.003),(.0,.173),(.026,.245),(.03,.242),(.01,.176),(.01,.01)],'dbc9ae',n=24)
        m.bevel('PaleStone',(.181,.027,1.041),(.454,.691,.054),.008,'e2b98f')
        setpiece(scene,m,'Shirini1',[.184,.019,1.079],90.,.89)
        gift(m,[.082,-1.256,1.019],-6,1,.347)
        gift(m,[.04,-1.254,1.118],4.,0,.273)
        vase(m,(.09,1.607,1.019))
        Samovar.samovar(m,(-.164,-1.542,1.032))

def serving(m,scene):
    # Low cafe table with tea glasses, sugar, a ceramic dish and folded paper.
    with m.at([-3.741,1.897,.0],-14.):
        stop(scene,m,[0.,0.],.841,.83)
        m.lathe('Metal',O,[(0.,.202),(.019,.239),(.029,.228),(.056,.072),(.671,.038),(.731,.267)],gilt,n=23)
        m.lathe('PaleStone',O,[(.723,.408),(.735,.424),(.754,.424),(.763,.408),(.764,.0)],'ffeece',n=37)
        m.hoop('Metal',Z*.754,.425,.0061,gilt,n=32)
        m.hoop('Lustre',Z*.766,.383,.0024,gilt,n=32)
        for side in [-1,1]:
            tea_pour(m,(.114,.201*side,.766),side)
        vase_at=vec(-.21,.161,.766)
        with m.at(vase_at,11.,.541):vase(m,O,1)
        m.box('Canvas',(-.133,-.119,.769),(.33,.238,.005),'ceaf99',14.)
        Samovar.silver(m,[-.221,-.088,.777])
        # The selected dish is placed at this setting by Shop.cpp.
        # Keep the guest's line of sight across the table clear.
    for idx,x in enumerate([-.691,.691]):
        with m.at([-3.73+x,1.94,.0],207. if idx else -18.):
            stop(scene,m,[0.,0.],.473,.473)
            for y in [-.168,.168]:
                for d in [-.17,.17]:
                    m.tube('Timber',[d*1.2,y*1.2,.0],[d,y,.447],.022,walnut,8,.018)
                m.tube('Timber',[-.17,y,.439],[-.24,y,.928],.023,walnut,8)
                brass(m,[-.19,y,.13],[.19,y,.13],.011)
            m.bevel('Timber',Z*.419,(.421,.415,.059),.017,walnut)
            m.bevel('Canvas',Z*.471,(.437,.437,.083),.038,plum,steps=2)
            m.bevel('Canvas',(-.219,.0,.787),(.058,.348,.267),.024,plum,(.0,8.,.0))
            for y in [-.105,.0,.105]:m.ball('Lustre',(-.188,y,.786),.008,gilt,n=6,v=4)
            plank(m,[-.237,0.,.928],(.056,.431,.051),walnut,.013)

def relief(m,scene):
    # Clerestory and perimeter mouldings. Opal lamps fall below a gold star
    # on the underside of a raised ceiling coffer.
    m.box('Plaster',(-3.967,.0,3.552),(8.004,7.084,.186),'ebdec8')
    for x,y,r in [(-2.41,1.109,.368),(-4.3,-.932,.421)]:
        for radius,z,w,c in ((r*1.51,3.446,.032,brown),(r*1.423,3.448,.027,gilt),(r*1.313,3.446,.02,patina),(.194,3.423,.019,gilt)):
            m.hoop('Lustre' if c==gilt else 'Timber',(x,y,z),radius,w,c,n=57,sides=6)
        for j in range(12):
            a=tau*j/12
            p=vec(x,y,3.447)
            m.ball('Lustre',p+polar(a,r*.79),(r*.497,.041,.014),gilt,degrees(a),n=8,v=3)
            m.ball('EnamelPaint',p+polar(a,r*1.019),(.041,.042,.018),patina,n=9,v=4)
        chandelier(m,scene,[x,y,3.451],r,.531)
    for x,y in [(-6.56,2.),(-5.217,2.032),(-6.826,-1.031),(-4.861,-1.401),(-3.375,-1.144),(-3.541,2.16),(-1.761,1.497),(-1.762,-.993)]:
        m.tube('Lustre',(x,y,3.416),(x,y,3.467),.125,gilt,16)
        m.disc('Light',(x,y,3.41),.096,'ffe8ab',-Z,16)
    for c,a in enumerate([J,K]):
        t=vec(.0,1.42376*(-1. if c else 1.))
        with stretch(m,t,a) as w:
            m.box('Timber',(0,0,3.249),(.436,w+.057,.65),brown)
            for z in [2.74,2.797,3.19,3.31]:
                rim(m,[-.198 if not c else .198,0.,z],(.082,w+.131,.041))
    m.box('Timber',[-.784,0.,3.117],(1.551,2.863,.971),brown)
    rim(m,[-1.556,0.,2.713],(.014,2.682,.048))
    m.box('EnamelPaint',[-1.546,0.,2.937],(.066,2.644,.313),tea)
    script(m,'به امید دیدار',[-1.589,0.,2.947],1.237,.27,'ffde93',Y,Z,'Light',detail=6,weight=633)
    with m.at([-5.781,.229,.0]):
        # Walnut fascia over the serving counter. Letter edges catch the light.
        m.bevel('Timber',(.0,.0,2.989),(.249,3.958,.983),.024,brown)
        m.bevel('Lustre',(.125,.0,2.992),(.046,3.892,.827),.012,gilt)
        m.bevel('EnamelPaint',(.151,.0,2.984),(.039,3.85,.782),.012,matte)
        script(m,'قنادی نسترن',(.186,0.,3.002),1.923,.611,'f9dc9a',-Y,Z,'Light',.014,detail=6,weight=709)
        for d in (-1.,1.):
            script(m,'۱۳۴۷' if d>0 else 'تجریش',(.188,d*1.418,2.98),.592,.303,ivory,-Y,Z,'Lustre',.011,detail=5)
            m.hoop('Lustre',(.177,d*1.418,2.98),.35,.006,gilt,axis=X,n=30,sides=6)
        for y in [-1.51,.0,1.51]:
            lamp(m,(.117,y,2.498),.123,'ffefcd',True,glow=False)
            scene.light(m.point([.218,y,2.238]),'fff1d6',12.4 if y<0. else 6.7,3.12)
    for y in [-.633,.379,1.439]:
        scene.light(m.point([-6.781,y,2.419]),'ffedcc',6.25,2.44)

def build(scene):
    export()
    for sign in (-1.,1.):door(sign)
    m=Mesh('Confectionery',scene)
    with m.at(at(0.,0.),angle):
        starfloor(m)
        # The geometry and the collision boxes share the very same line segments.
        # The outer windows are part of the facade in Maleki.py.
        for i,j in [(1,2),(4,5),(5,6)]:
            a,b=bay[i],bay[j]
            mid=(a+b)/2
            if np.linalg.det(np.stack((b-a,inside_local-mid)))>0:a,b=b,a
            deco_wall(m,a,b)
            with stretch(m,a,b) as w:stop(scene,m,[.0,.0],.147,w)
        storage(m,scene,bay[4],bay[3],3,True)
        storage(m,scene,bay[3],bay[2],4)
        chiller(m,scene,(-1.376,1.698),(-3.142,2.916),0)
        chiller(m,scene,(-1.43,-1.369),(-3.598,-2.021),1)
        chiller(m,scene,(-3.621,-2.03),(-5.765,-2.675),2)
        register(m,scene)
        serving(m,scene)
        relief(m,scene)
        # Closed ends of the counter keep visitors in the sales room.
        stop(scene,m,[-5.35,2.228],.733,.516)
        stop(scene,m,[-5.335,-1.949],.743,1.32)
        # Do not let the customer into the recess behind the coolers.
        for a,b in [([-.926,-.969],[-1.587,-1.427]),([-.912,1.091],[-1.572,1.837]),([-3.081,2.901],[-3.75,3.074])]:
            with stretch(m,a,b) as w:stop(scene,m,[.0,.0],.195,w)
    m.bake(flags=2,maxD=86.)
inside_local=flatten(inside[:2])
