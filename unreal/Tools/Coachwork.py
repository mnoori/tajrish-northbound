"""Original street cars, all dimensions in metres. Hand-shaped sections and separate wheel assemblies."""
from Route import *
from Glasshouse import cabin_detail,trim_lights,fender
from Letters import label,swatch
from scipy.interpolate import PchipInterpolator
from Civil import crossings
Tyre='1b1a1b'
seal='13161a'
chrome='c7c6b8'
def profile(rows):
    t=arr(rows)
    return PchipInterpolator(t[:,0],t[:,1:],extrapolate=True)
def bend(m,kind,q,col,facing,uv=None):
    q=arr(q)
    N=unit(np.cross(np.gradient(q,axis=1),np.gradient(q,axis=0)))
    flip=np.dot(N.mean((0,1)),facing)<0.
    m.grid(kind,q,col,uv=uv,n=(-N if flip else N),flip=flip)
def rib(m,mat,p,c=W,axis=X):
    p=arr(p)
    flip=np.dot(np.cross(p[1]-p[0],p[-1]-p[0]),axis)<0.
    f=np.array([(0,i,i+1) for i in range(1,len(p)-1)])
    m.raw(mat,p,f,c,n=unit(np.cross(p[1]-p[0],p[-1]-p[0]))*(-1 if flip else 1),flip=flip)
def wheel(m,detail=True,version=0):
    # Lathe local Y points out of the car. Large radii are the tire tread.
    n=54 if detail else 32
    R=frame(Y)
    m.lathe('Sidewalls',O,[(-.086,.174),(-.099,.197),(-.103,.224),(-.103,.266),(-.097,.282),(-.081,.296),
        (-.068,.302),(.068,.302),(.081,.296),(.097,.282),(.103,.251),(.102,.222),(.101,.189),(.092,.174)],
        '37373a',n=n,r=R)
    m.tube('Metal',(0,-.088,0),(0,.083,0),.188,'353536',n=n)
    m.tube('Metal',(0,.084,0),(0,.094,0),.179,'181b1e',n=n)
    m.lathe('Chrome',O,[(.090,.147),(.093,.179),(.095,.183),(.103,.181),(.107,.164),(.101,.145),(.096,.137)],'c5c3ba',n=n,r=R)
    for i in range(7 if version else 10):
        t=i*tau/(7 if version else 10)
        with m.at([cos(t)*.104,.104,sin(t)*.104],(0,degrees(t),0)):
            if detail:
                m.bevel('Metal',O,(.124,.029,.029 if not version else .043),.009,'b0b0a6',r=(2.,.0,.0))
                m.box('Chrome',(.014,.015,.008),(.082,.003,.006),'bbbdb8')
                m.box('Metal',(.021,.013,-.008),(.077,.004,.006),'767771')
            else:m.box('Metal',O,(.119,.025,.025 if not version else .039),'aaa9a6',omit=(3,))
    m.tube('Metal',(0,.094,0),(0,.126,0),.084,'afafab',n=20 if detail else 12)
    m.disc('Solid',(0,.127,0),.042,'303337',Y,14)
    m.hoop('Metal',(0,.124,0),.078,.002,'5f6268',Y,26,4)
    m.disc('Chrome',(0,.128,0),.023,'e0d9c8',Y,6)
    if detail:
        for i in range(4):
            a=i*pi*.5
            x,z=cos(a)*.063,sin(a)*.063
            m.tube('Chrome',(x,.125,z),(x,.136,z),.009,'4f5152',6)
        for i in (.194,.258,.275):m.hoop('Rubber',(0,.102,0),i,.0027,'272626',Y,n,4)
        for y in (-.055,-.021,.021,.055):m.hoop('Rubber',(0,y,0),.301,.003,'0d1013',Y,n,4)
        for a in np.linspace(.0,tau,37,endpoint=False):
            m.tube('Metal',(.133*cos(a),.086,.133*sin(a)),(.133*cos(a),.089,.133*sin(a)),.0067,'212328',5)
        for n0 in (.172,.185,.189):m.hoop('Chrome',(0.,.103,.0),n0,.0016,'b0ada9',Y,n,4)
        for j in range(8):
            for offset in (.0,.092,.147,.192,.247,.263,.314,.332,.396,.437):
                t=tau*j/8+offset
                rr=.224 if j%2==0 else .234
                length=.009 if j%2==0 else .017
                m.box('Rubber',(rr*cos(t),.103,rr*sin(t)),(length,.003,.0031),'333235',(0,degrees(t),0))
        for i in range(44):
            a=i*tau/44.
            m.box('Rubber',(.302*cos(a),0,.302*sin(a)),(.003,.144,.008),'121112',(0,degrees(a),8))
def wheels(m,wb,track,detail=False):
    for x in (wb,-wb):
        for side in (-1,1):
            with m.at(vec(x,track*side,.302),0 if side>0 else 180):wheel(m,detail)
def softshadow(m,wb,track):
    m.rect('Shadow',(.0,0,.016),5.16*wb/1.33,2.39,'101112ea',right=X,up=Y)
    m.rect('Shadow',(.0,0,.02),4.28*wb/1.33,1.93,'191b20ff',right=X,up=Y)
    for x in (wb,-wb):
        for y in (track,-track):
            m.rect('Shadow',(x,y,.013),1.,.622,'060910fa',right=X,up=Y)
def mirrors(m,c,hatch):
    for sign in (-1,1):
        with m.at([.65 if hatch else .72,.791*sign,.97],0,(1,sign,1)):
            m.tube('Rubber',(.0,-.059,-.046),(-.036,.115,.012),.041,seal,9)
            m.ball('Car',O+[-.042,.137,.032],(.085,.138,.077),c,n=12,e=.64)
            m.ball('Rubber',[-.09,.137,.033],(.061,.133,.075),'131419',r=-8,n=12,e=.55)
            m.ball('Chrome',[-.132,.134,.033],(.026,.119,.061),'778995',r=-8,n=12,e=.53)
def coach(m,c='ffb516',hatch=False,taxi=False,plate=48,lux=False):
    wb=1.22 if hatch else 1.327
    track=.721 if hatch else .743
    xf=1.936 if hatch else 2.206
    xr=-1.862 if hatch else -2.196
    if hatch:
        waist=profile([[-1.866,.769,.965],[-1.823,.802,.982],[-1.71,.829,.983],[-1.41,.848,.954],
             [-.75,.846,.909],[.04,.85,.876],[.93,.844,.847],[1.28,.831,.77],[1.61,.792,.68],[1.88,.722,.58],[1.964,.618,.564]])
    else:
        waist=profile([[-2.205,.748,.798],[-2.183,.797,.846],[-2.11,.822,.905],[-1.84,.843,.931],
            [-1.29,.855,.945],[-.95,.859,.938],[.0,.864,.911],[.82,.859,.884],[1.45,.853,.821],[2.04,.827,.748],[2.16,.791,.712],[2.219,.722,.653]])
    def width(x):return waist(x)[...,0]
    def top(x):return waist(x)[...,1]
    def cap(x,t):
        x,t=np.broadcast_arrays(x,t)
        p=(1-t*t)
        z=top(x)+.034*p+.009*smooth((.85-np.abs(t))*35)
        return np.stack([x,t*(width(x)-.043),z],axis=-1)
    # Side body pressings, with open wheel arches down to the actual cut line.
    def wheelcut(x):
        d=abs(abs(x)-wb)
        return np.where(d<.355,.312+np.sqrt(np.maximum(.0,.355**2-d*d)),.206)
    # More samples near vertical portions of the arches.
    xx=np.sort(np.unique(np.round(np.r_[np.linspace(xr,xf,40),-wb+.355*np.cos(samples(25,0,pi)),wb+.355*np.cos(samples(25,0,pi)),xr+.026,xf-.046],6)))
    z0=wheelcut(xx)
    a=abs(abs(xx)-wb)
    arch=smooth((.49-a)/.16)
    for side in (-1,1):
        def panel(x,t):
            bottom=wheelcut(x);z=lerp(bottom,top(x),t)
            # Convex taper at the sill and crisp shoulder.
            Yb=width(x)+.016*np.sin(pi*t)-.058*(1.-smooth(t/.21))-.043*smooth((t-.78)/.22)
            Yb+=.042*smooth((.51-abs(abs(x)-wb))/.23)*(1.-smooth(t/.88))
            return np.stack([x,side*Yb,z],axis=-1)
        t=arr([0.,.043,.095,.25,.45,.67,.78,.84,.926,.965,.995,1.])
        p=panel(*np.meshgrid(xx,t))
        colors=np.broadcast_to(tint(c),(*p.shape[:2],4)).copy()
        colors[:,:,:3]*=arr([.49,.62,.88,.98,.98,1.,1.,1.,1.,1.,1.,1.])[:,None,None]
        coat='TaxiDoor' if taxi else 'Car'
        uvp=np.stack([p[...,0],top(p[...,0])-p[...,2]],axis=-1)
        bend(m,coat,p,colors,Y*side,uvp)
        for hub in [-wb,wb]:
            a=samples(22,0,pi)
            x=hub+.356*np.cos(a);z=.305+.356*np.sin(a)
            y=width(x)
            q=np.stack([x,side*(y+.011),z],axis=1)
            m.pipe('Car',q,.021,c,6)
            bend(m,'Rubber',[q-Y*.015*side,q-Y*.238*side],Tyre,-Z)
            m.disc('Rubber',(hub,side*(track-.136),.31),.353,'101010',side*Y,22)
        # Side moldings and rocker.
        for z,sp,mat,col,thick in [(.21,.061,'Rubber','212126',.047),(.265,.013,'Car',tone(c,.79),.053),(.456,-.015,'Rubber','272729',.053),(.477,-.024,'Metal','6b6961',.009)]:
            m.box(mat,(0,side*(width(0)-sp),z),(2*(wb-.328),.038,thick),col)
        if taxi:
            # Livery is a paint layer measured along the curved outer skin.
            label(m,56,(.48,side*(width(.48)+.026),.590),.49,.091,right=side*X,c='ffe690',backlit=False)
        fender(m,c,side,width,top,wb,hatch,taxi)
        # Panel gaps along door jambs.
        for x in [-1.06,-.088,.95]:
            y=width(x)
            z=top(x)-.008
            q=arr([(x+.052,side*(y-.035),z),(x,side*(y+.006),z-.107),(x-.011,side*(y+.015),max(.56,wheelcut(x)+.026))])
            if abs(x)<.9:q=np.vstack([q,[x,side*(y+.008),.348],[x+.048,side*(y-.032),.236]])
            m.pipe('Rubber',q,.0046,'2c2623',5)
        for x in [-wb,wb]:
            m.bevel('Rubber',(x-.342,side*(track+.022),.201),(.021,.181,.207),.007,'202225',r=(0.,3.,0.))
        # Return lip behind each door. Vary the highlights with the shoulder line.
        xx0=np.linspace(-wb+.34,wb-.34,26)
        q0=panel(xx0,np.full_like(xx0,.77))
        m.pipe('Car',q0+Y*.0017*side,.0067,tone(c,.937),n=4)
    # Roof skin and panel crown.
    for x0,x1 in [(xr,-1.23 if hatch else -1.362),(.74 if hatch else .82,xf)]:
        xx=np.linspace(x0,x1,19)
        tt=arr([-1,-.974,-.92,-.86,-.821,-.75,-.6,-.25,0,.25,.60,.75,.821,.86,.92,.974,1.])
        P=cap(*np.meshgrid(xx,tt))
        bend(m,'Car',P,c,Z)
        for side in [-1,1]:
            line=cap(xx,.86*side)+Z*.002
            m.pipe('Rubber',line,.0045,'343230',4)
    m.box('Rubber',(-.07,.0,.29),(3.6 if hatch else 4.05,1.48,.159),'1e2023')
    m.box('Rubber',(.0,.0,.683),(2.8,1.53,.273),'15171b')
    m.box('Rubber',(-1.221,.0,.855),(.546,1.445,.073),'24262b')
    for side in [-1.,1.]:
        m.box('Rubber',(-.137,side*.752,.667),(2.373,.056,.389),'383531')
    mirrors(m,c,hatch)
    cabin_detail(m,hatch,taxi,lux)
    # Cabin anatomy. Cross sections are kept separate from the belt line for the interior camera.
    if hatch:
        rows=[(-1.78,.958,.778),(-1.698,1.127,.737),(-1.47,1.358,.695),(-1.25,1.429,.686),(-1.12,1.442,.667),
          (-.751,1.459,.672),(-.414,1.47,.678),(-.037,1.445,.682),(.285,1.365,.687),(.451,1.286,.711),(.972,.863,.769)]
        back=-1.78;front=.972;roofA=-1.389;roofB=.239;pillar=-.403
    else:
        rows=[(-1.579,.942,.797),(-1.424,1.051,.765),(-1.002,1.328,.694),(-.88,1.375,.682),(-.69,1.399,.673),
             (-.473,1.405,.676),(-.043,1.397,.676),(.247,1.376,.681),(.352,1.345,.699),(.472,1.268,.724),(.994,.882,.805)]
        back=-1.579;front=.994;roofA=-.94;roofB=.332;pillar=-.211
    cabin=profile(rows)
    def lid(x,t):
        x,t=np.broadcast_arrays(x,t)
        h,b=cabin(x).transpose((2,0,1)) if x.ndim==2 else (cabin(x)[...,0],cabin(x)[...,1])
        return np.stack([x,b*t,h+(.038*(1-t*t)+.008)*(1-.11*x)],axis=-1)
    for part,(a,b) in enumerate([(back,roofA),(roofA,roofB),(roofB,front)]):
        x=np.linspace(a,b,12)
        glass=part!=1
        pts=lid(*np.meshgrid(x,np.linspace(-1,1,15)))
        shade=mix('18262b','486478',np.linspace(.0,.37,15))
        if glass:
            uv=texgrid(np.linspace(0.,1.,pts.shape[1]),np.linspace(0.,1.,pts.shape[0]))
            bend(m,'Windscreen',pts,'698e9e42' if part==2 else '59777d68',Z,uv)
            for t0 in [-.91,.91]:
                m.pipe('Rubber',lid(x,t0),.0068,'252625',6)
        else:
            bend(m,'Car',pts,c,Z)
            bend(m,'Rubber',pts-Z*.037,'383737',-Z)
        for u in [-1,1]:
            m.pipe('Car',lid(x,.996*u),.036 if part==1 else .04,c,7)
            if glass:m.pipe('Rubber',lid(x,.929*u),.013,seal,6)
        for at in [a,b]:
            q=lid(at,np.linspace(-.99,.99,14))
            m.pipe('Rubber' if glass else 'Car',q,.016 if glass else .027,seal if glass else c,7)
        if part==0:
            for x0 in np.linspace(a+.074,b-.062,6):m.pipe('Metal',lid(x0,np.linspace(-.906,.906,9))+.003*Z,.0021,'746851',4)
        if part==2:
            for off in [-.35,.34]:
                ps=lid(np.linspace(b-.09,b-.05,6),np.linspace(off-.526,off+.32,6))+.009*Z
                m.pipe('Rubber',ps,.0088,'151619',5)
    # Window glass and side pillars.
    for side in [-1,1]:
        def sideglass(x,t):
            bot=cap(x,side)
            high=lid(x,side)
            al=np.asarray(t)[...,None]
            return bot*(1-al)+high*al+Y*side*(.012*np.sin(pi*al))
        x=np.linspace(back,front,44)
        q=sideglass(*np.meshgrid(x,np.linspace(0,1,7)))
        bend(m,'Windscreen',q,'55758652',Y*side,texgrid(np.linspace(.0,1.,len(x)),np.linspace(0.,1.,7)))
        m.pipe('Rubber',q[0]+Y*.003*side,.025,'191a1c',6)
        m.pipe('Chrome',q[0]+Y*.025*side,.0065,'a8aaa7',5)
        m.pipe('Rubber',q[-1]+Y*.013*side,.019,'131416',6)
        for a,b,mat,col,topdx in [(back,back+(.39 if hatch else .45),'Car',c,.156),(pillar-.061,pillar+.056,'Rubber',seal,-.034),(front-.059,front,'Car',c,-.038)]:
            t=np.linspace(0,1,6)
            ss,tt=np.meshgrid(np.linspace(a,b,6),t)
            pts=sideglass(ss+tt*topdx,tt)+Y*(.013*side)
            bend(m,mat,pts,col,Y*side)
            bend(m,'Rubber',pts-Y*(.031*side),'363537',-Y*side)
        for x0 in [-.94 if hatch else -.85,.753]:
            q=sideglass(x0-.046*np.linspace(0,1,5),np.linspace(.0,.99,5))
            m.pipe('Rubber',q+Y*.012*side,.013,seal,5)
    if taxi:
        m.bevel('Rubber',(-.284,0,1.455),(.238,.63,.066),.029,seal)
        m.bevel('Light',(-.27,0,1.527),(.165,.526,.128),.035,'ffc33aa5')
        for side in [-1,1]:
            label(m,44,(-.27+.086*side,0,1.529),.466,.113,-side*Y)
    elif lux:
        m.tube('Metal',(-.78,0,1.436),(-.99,0,1.717),.005,'1a1a1b',6)
    fascias(m,c,hatch,taxi,plate,xf,xr,waist)
    trim_lights(m,xf,xr,hatch,top,c)
    return wb,track

def fascias(m,c,hatch,taxi,plate,xf,xr,waist):
    for side,x in [(-1,xr),(1,xf)]:
        rear=side<0
        w=float(waist(x)[0])
        top=float(waist(x)[1])
        y=np.linspace(-1,1,17)
        border=np.maximum(0,abs(y)-.72)/.28
        contours=[(-.03,.90,.208),(.018,.961,.265),(.051,.989,.331),(.052,1.,.412),(.04,1.,.468),(.011,1.,.513),(.0,1.,top-.014),(-.001,.944,top+.005)]
        q=arr([np.stack([x+side*(k-.054*border**2),y*b*w,h+.041*(1.-y*y)*(1 if h>top-.05 else .14)],axis=1) for k,b,h in contours])
        bend(m,'Car',q,c,X*side)
        # Dark bumper insert and colored panel gap.
        m.bevel('Rubber',(x+side*.009,0,.421),(.135,1.64 if not hatch else 1.54,.089),.037,'222426')
        m.box('Chrome',(x+side*.078,0,.432),(.009,1.55 if not hatch else 1.48,.007),'787775')
        for sign in (-1,1):
            pw=.76 if hatch else .821
            m.bevel('Rubber',(x-side*.156,sign*pw,.407),(.447,.079,.105),.036,'222426',r=sign*side*(-4))
        # License plate recess. The region uses an invented four-digit year.
        z=.628 if rear else .338
        xx=x+side*(.008 if rear else .069)
        m.bevel('Rubber',(xx,0,z),(.035,.584,.166),.013,'22242b')
        label(m,plate,(xx+.020*side,0,z),.551,.135,-side*Y,backlit=False)
        if rear:
            m.box('Chrome',(x-.026,0,z+.102),(.062,.63,.031),'afb3b4')
            m.box('Light',(x-.025,0,z+.087),(.016,.38,.009),'f8ddb4a5')
            m.tube('Chrome',(x-.018,.0,top-.031),(x-.036,0,top-.031),.049,'b0b4b0',n=5)
            m.disc('Solid',(x-.037,.0,top-.031),.030,'142033',-X,5)
            m.box('Rubber',(x-.021,0,.499),(.017,1.238,.012),seal)
            m.tube('Metal',(x+.293,-.523,.186),(x-.007,-.523,.186),.053,'5a5856',n=12)
            m.disc('Rubber',(x-.011,-.523,.186),.041,Tyre,-X,12)
            for i in range(6):
                m.box('Chrome',(x-.029,.397+.022*i,.511),(.014,.015,.022),'b2b7b6')
        else:
            m.bevel('Rubber',(x+.033,0,.598 if not hatch else .53),(.059,.806,.142),.019,'131923')
            for a in range(3):
                m.box('Metal',(x+.069,0,(.552 if not hatch else .491)+.041*a),(.018,.727,.011),'767875')
            m.tube('Chrome',(x+.076,0,.6 if not hatch else .528),(x+.086,0,.6 if not hatch else .528),.055,'b4bbb9',n=5)
            m.box('Rubber',(x+.064,0,.27),(.035,.927,.079),seal)
        for s in (-1,1):
            if rear:
                if not hatch:
                    with m.at([x+.020,s*.576,.678],r=s*4,s=(1,s,1)):
                        m.bevel('Rubber',O,(.125,.451,.212),.019,'171516')
                        m.bevel('Car',[-.049,0,.0],(.078,.423,.187),.026,'970e15')
                        m.bevel('Car',[-.072,.018,.039],(.044,.37,.068),.013,'af1717')
                        m.bevel('Car',[-.073,.139,-.042],(.039,.104,.054),.012,'ef702e')
                        m.box('Car',[-.081,-.136,-.043],(.034,.079,.051),'d7d5c8')
                        m.box('Metal',[-.088,0,.001],(.016,.402,.011),'362326')
                        for k in np.linspace(-.13,.17,5):
                            m.box('Car',[-.093,k,.044],(.009,.028,.043),'eb2a29')
                    m.bevel('Car',(x+.089,s*.808,.683),(.244,.048,.16),.022,'8e1517')
                    m.box('Light',(x+.093,s*.834,.716),(.146,.011,.038),'ff1c193d')
                else:
                    m.bevel('Rubber',(x+.026,.691*s,.795),(.139,.219,.382),.049,seal,r=s*9)
                    m.bevel('Car',(x+.008,.699*s,.797),(.139,.206,.359),.034,'a12b25',r=s*9)
                    for v in [0,.114]:
                        m.ball('Car',(x-.051,s*.695,.717+v),(.026,.091,.046),'901511',n=10,v=6,e=.65)
                    m.box('Car',(x-.061,s*.687,.921),(.016,.128,.041),'e3883c')
                m.bevel('Car',(x-.045,.606*s,.28),(.035,.166,.028),.008,'a31a17')
            else:
                if hatch:
                    with m.at((x+.021,s*.536,.633),r=(s*-21,-13,6*s)):
                        m.ball('Chrome',(0,0,0),(.104,.244,.088),'cccbc1',n=14,e=.75)
                        m.ball('Car',(.034,0,0),(.103,.202,.066),'b6b4aa',n=14,e=.76)
                        m.ball('Light',(.124,-.02*s,0),(.033,.097,.052),'ffe4bc9e',n=11)
                else:
                    with m.at((x-.033,s*.589,.61),r=s*(-10)):
                        m.bevel('Rubber',O,(.145,.408,.179),.026,seal)
                        m.bevel('Chrome',(.022,0.,0),(.125,.388,.156),.018,'c7c5b5')
                        m.box('Car',(.089,0,0),(.015,.344,.127),'908e82')
                        for k in [-.081,.032]:
                            m.tube('Metal',(.095,s*k,.0),(.104,s*k,.0),.061,'a6a494',n=14)
                            m.hoop('Chrome',(.106,s*k,0.),.053,.0048,'e2dfd2',X,n=15,sides=4)
                            m.ball('White',(.108,s*k,0.),(.007,.046,.044),'b9b6ab',n=11)
                            m.ball('Light',(.113,s*k,.0),(.004,.035,.032),'ffe8bbc9',n=9)
                        m.box('Car',(.095,s*.156,.0),(.019,.046,.124),'f19834')
                        for u in np.linspace(-.13,.13,9):
                            m.box('Chrome',(.114,u,0),(.004,.002,.115),'aeaba3')
                if not hatch:
                    m.bevel('Glass',(x+.071,s*.563,.621),(.016,.348,.136),.007,'c9dce027',r=s*(-10))
                m.bevel('Rubber',(x+.024,s*.61,.285),(.096,.204,.092),.026,seal)
                m.box('Car',(x+.077,s*.61,.285),(.016,.144,.043),'e3d8ad')
        if hatch and rear:
            m.box('Car',(x+.412,0,1.419),(.256,1.388,.075),c)
            m.box('Light',(x+.278,0,1.393),(.025,.31,.024),'fa201d81')
            m.tube('Rubber',(x+.133,.0,1.039),(x+.302,-.42,1.23),.011,seal,5)
def demo():
    sc=Layout('Showroom')
    for i,(name,c,small,plate) in enumerate(cars):
        x=26+9*i
        sc.place(name,*align(x,1.24 if i==0 else 3.5,.012,True))
        if i<3:sc.place(name,*align(112.,(i-1)*3.,.012,True))
    sc.save()
cars=[('Aftab','ffb30b',False,48),('Pearl','f0ece0',True,49),('Dena','e1dfd9',False,50),
      ('Cedar','233942',False,51),('Citrus','f7ac0a',False,52),('SkyBlue','7e939e',True,53),
      ('Oxblood','7c2422',True,54),('Slate','878e94',False,49)]
def build():
    for i,(name,c,small,plate) in enumerate(cars):
        m=Mesh(name)
        wb,track=coach(m,c,small,i in [0,4],plate,i in [3,6])
        m.save(name+'Body')
        wheels(m,wb,track)
        softshadow(m,wb,track)
        print(name,m.save())
    for v in [0,1]:
        m=Mesh('Alloy%d'%v);wheel(m,True,v);m.save()
        m=Mesh('Radial%d'%v);wheel(m,False,v);m.save()
        m=Mesh('Contact%d'%v);softshadow(m,1.22 if v else 1.327,.721 if v else .743);m.save()
    demo()
    from Eram import fleet
    fleet(Layout('RankCars'))
if __name__=='__main__':build()
