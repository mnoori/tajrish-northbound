"""The three lanes at the south transit edge.
Behind the outer stop a run of independent stalls faces north over the park's mapped walks.
"""
from District import *
from Souk import *
from shapely import affinity
# Widths, type, signboard, fascia, trim, spelling, equipment count.
stalls=[
 ('نرگس شمیران','137065','ddd9b7',0,3,'FLOWERS'),
 ('باغ گیلاس','633332','ffc972',1,1,'CHERRY ORCHARD'),
 ('چای دارچین','185568','bb8f4e',2,2,'SPICES'),
 ('میوه‌سرای البرز','247430','bbcc86',1,0,'ALBORZ'),
 ('رب انار','7f1e26','e2b963',1,1,'ROBB'),
 ('گل و گیاه','205646','93c47a',0,7,'GOL'),
 ('عطاری بهار','804020','eacc93',2,6,'BAHAR'),
 ('نارنج تجریش','da5d20','f9c87b',1,5,'NARENJ'),
 ('آجیل و خشکبار','701d24','eebb52',2,2,'NUTS'),
 ('گل‌فروشی مریم','145775','b7cce1',0,3,'MARYAM'),
 ('صد دانه یاقوت','572138','e4ae84',1,4,'YAGHOUT'),
 ('باران','006977','e89e4f',3,-1,'BARAN')]
def fittings(m,j,back,n,rng):
    # merchandise at different depths, broken by little sliding-door rails
    m.rect('Stall',(back+.024,0.,1.49),3.704,2.252,opacity(W,.455),window(n),right=-Y)
    m.box('Timber',(-.478,0,.54),(.658,3.62,1.081),'896749')
    for y in np.arange(-1.67,1.711,.119):
        m.box('Timber',(-.12,y,.526),(.057,.104,1.06),tone('9f7146',rng.uniform(.81,1.04)))
    m.box('Timber',(-.442,.0,1.07),(.881,3.65,.076),'a77d47')
    m.box('Metal',(-.004,.0,1.083),(.02,3.65,.049),brass)
    if n==0:
        for t in [-1.,1.]:
            for i in range(4):
                crock(m,(-.32,t*(.515+i*.323),1.098),.133,rng,(i+j)%4,1)
            crock(m,(.174,t*1.593,.055),.213,rng,rng.randrange(4))
    elif n==1:
        for i in range(6):tray(m,-.413,-1.456+.582*i,1.145,rng.randrange(7),rng,.53,tilt=11,full=False)
    elif n==2:
        for i in range(6):spicepot(m,-.32,1.45-.58*i,1.11,8+(j+i)%8,rng)
    if n in (1,2,3):
        for s in (-1.,1.):
            with m.at((-.721,1.49*s,1.464)):
                m.box('Timber',O,(.324,.562,.046),'a98952')
                for k in range(4):
                    jug(m,(.074,(k-1.5)*.124,.035),rng.choice(['933421','9c1821','721425','dd7e2b','b1b38e']),rng.uniform(.82,1.138))
    # Scales and thermal receipt printer.
    if n==1 or n==3:
        with m.at((-.151,1.28,1.114),4):
            m.bevel('EnamelPaint',O+Z*.072,(.326,.421,.144),.022,'a1ae9b')
            m.box('Metal',Z*.16,(.347,.433,.039),'cacfba')
            m.box('Solid',(.149,.166,.287),(.042,.043,.424),iron)
            m.bevel('Solid',(.149,.119,.518),(.096,.221,.148),.017,iron)
            m.box('Light',(.2,.119,.529),(.011,.164,.049),'57e29aa8')
def booth(j):
    name,paint,detail,n,stand,en=stalls[j]
    m=Mesh('Hojre%02d'%j)
    rng=seed(m.name)
    w=4.067
    h=3.348+(j%3)*.046
    back=-2.076
    m.box('Cement',(-.989,.0,-.066),(2.311,w,.264),'b8ac96')
    m.box('PaleStone',(.129,.0,.016),(.337,w,.091),'e1c599')
    m.box('EnamelPaint',(back-.073,0,1.466),(.156,w-.012,2.919),paint)
    m.box('Timber',(-1.022,0.,2.723),(2.186,w,.122),'bc9869')
    m.box('Metal',(-1.042,0.,h-.396),(2.281,w,.464),'4d514e')
    for side in [-1.,1.]:
        y=side*(w*.5-.113)
        m.box('Timber',(-1.053,y,1.337),(2.198,.176,2.669),'784c2c')
        m.box('EnamelPaint',(-.006,y,1.351),(.243,.234,2.728),paint)
        for y1 in [-.076,.076]:m.box('Metal',(.122,y+y1,1.33),(.021,.016,2.594),detail)
        for z in [.27,.318,2.548,2.592]:m.box('Metal',(.135,y,z),(.02,.236,.032),brass)
        m.box('Timber',(-.232,y-side*.097,1.914),(.074,.048,1.576),'ae7b41')
        m.box('Metal',(-1.058,y+side*.15,2.484),(2.19,.039,.04),zinc)
    from BackLane import panel
    fittings(m,j,back,n,rng)
    panel(m,j,paint,detail,n,h,rng)
    m.box('Metal',(.053,.0,2.588),(.46,w,.216),zinc)
    # Rolled steel shutters, opening strap and laminated tacks.
    for i in range(5):m.tube('Metal',(.264,-1.91,2.516+i*.037),(.264,1.91,2.516+i*.037),.02,tone(zinc,rng.uniform(.79,1.11)),7)
    m.box('EnamelPaint',(.067,.0,h-.344),(.394,w-.056,.761),paint)
    m.box('EnamelPaint',(.29,.0,h-.344),(.072,w-.112,.714),tone(paint,.94))
    for z in (h-.677,h+.006):m.box('Metal',(.34,0.,z),(.043,w,.033),detail)
    channel(m,name,vec(.331,0.,h-.334),3.352,.489,opacity('fff3d6',.963),detail,.046,'Sign',w=820 if j%3 else 670)
    if j in [0,3,6,9]:
        for sign in [-1,1]:
            for k in range(8):
                a=tau*k/8.
                m.ball('Metal',(.352,1.709*sign+.093*cos(a),h-.334+.093*sin(a)),(.021,.026,.026),detail,n=6,v=4)
            m.disc('Light',(.362,1.71*sign,h-.334),.043,ivory,X,12)
    m.box('Timber',(-.99,.0,h+.067),(2.806,w,.138),'594334')
    if j%2!=0:
        for i in [-1,1]:
            p=vec(.289,i*1.26,h+.1)
            m.pipe('Metal',[p,p+.339*X+.121*Z,p+.507*X+.079*Z],.017,detail,n=6)
            m.box('Metal',p+.482*X+Z*.077,(.19,.334,.093),iron,(0,-18,0))
            m.box('White',p+.468*X+Z*.034,(.17,.306,.032),ivory,(0,-18,0))
    # Folded trapezoid rain flashing
    T=np.linspace(-w/2,w/2,89)
    f=.029*np.clip(3*np.cos(2*pi*(T+w/2)*22/w),-1,1)
    m.grid('EnamelPaint',[np.c_[np.full_like(T,.51),T,.114+f+h],np.c_[np.full_like(T,-2.367),T,.30+f+h]],tone(paint,1.25))
    m.box('EnamelPaint',(.46,0,h+.083),(.143,w,.113),tone(paint,.87))
    for i,y in enumerate(np.linspace(-1.45,1.45,5)):
        lamp(m,(-.13,y,2.598),rng.uniform(.055,.224),ivory if i%2==0 else 'ffc877',i%2==1)
    if n==0:
        for y in [-1.564,1.27]:
            m.tube('Rubber',(-.819,y,2.701),(-.819,y,2.105),.009,'414338',5)
            crock(m,(-.819,y,1.935),.131,rng,rng.randrange(4))
    # side texts on painted enamel end panels
    for s in [-1,1]:
        with m.at((-1.08,2.035*s,1.83),90*s):
            m.box('EnamelPaint',O,(.066,1.687,.551),paint)
            channel(m,en,vec(.048,0.,.0),1.48,.271,'fff1cf',detail,.017,'EnamelPaint',False,w=790,spacing=127)
    return m
def stall(scene,j,x,y,yaw,rng,extras=True):
    tag,paint,c,n,stand,en=stalls[j]
    r=rot(yaw)
    p=atgrade([x,y],.118)
    def locate(dx,dy,dz=0.):return p+r@vec(dx,dy,dz)
    scene.place('Hojre%02d'%j,p,yaw,maxD=208.)
    scene.block(locate(-.946,0.),(1.198,2.07),yaw)
    scene.light(locate(.235,.48,2.304),'ffc382',68.,3.65)
    if stand>=0 and extras:
        off=rng.uniform(-.2,.2)
        a=yaw+rng.uniform(-3.5,3.5)
        scale=rng.uniform(.927,1.033)
        pos=locate(2.17+rng.uniform(-.123,.171),off)
        scene.place('Besat%02d'%stand,pos,a,s=scale,maxD=98.)
        scene.block(pos+rot(a)[:,0]*.215,(.769*scale,1.439*scale),a)
        size=rng.uniform(.952,1.007)
        scene.place('Saayeh%d'%[1,0,3,5,4,0,2,3,1,4,6][j],pos-rot(a)[:,0]*.421,a+34.*rng.random(),(size,size,rng.uniform(.976,1.067)),maxD=161.)
        scene.light(pos+.351*X+Z*2.135,'ffe3b6',48.,3.177)
        scene.resident(locate(1.052,rng.choice([-.56,.678])),yaw+rng.uniform(-33,32))
        if j not in (3,6,7,10):scene.resident(locate(3.412,off+rng.choice([.739,-.317])),yaw+175.+rng.uniform(-27,27))
    elif stand==-1:
        scene.resident(locate(.772,-.219),yaw+177)
    if j in [1,5,7,11]:
        scene.resident(locate(3.96,1.6),yaw+211.)
def sunday(scene):
    rng=seed('Gardens of Asia')
    for j in range(len(stalls)):
        scene.tris+=booth(j).save()
    addresses=[(-39.68,1.341,6.36),(-40.14,5.443,6.36),(-40.602,9.542,6.36),(-41.06,13.651,6.36),
        (-41.88,20.892,6.89),(-42.374,24.994,6.89),(-42.864,29.11,6.89),
        (-43.808,37.896,7.24),(-44.33,41.969,7.24),(-44.848,46.088,7.24),(-45.366,50.185,7.24),
        (-47.672,61.44,7.48)]
    # Breaks at 16.7, 33.3, 53.1 metres align with the recorded paths.
    for j,(x,y,yaw) in enumerate(addresses):stall(scene,j,x,y,yaw,rng)
    m=Mesh('SundayCables',scene)
    for u,v in [(0,3),(4,6),(7,10)]:
        A=[]
        for j in range(u,v+1):
            x,y,yaw=addresses[j]
            p=atgrade([x,y],3.483)+rot(yaw)@vec(.305,1.569,0.)
            m.tube('Metal',p,p+Z*1.338,.026,'403d32',6)
            A.append(p+Z*rng.uniform(1.117,1.285))
            if j>u:festoon(m,A[-2],A[-1],.262,rng,False)
            if j==u or j==v:
                q=walk(float(nearest([x,y])),10.198,4.366)
                m.tube('Metal',q-4.465*Z,q+Z*.151,.035,'454038',7)
                scene.block(q,(.044,.044))
                festoon(m,A[-1],q,.471,rng,True)
        if u==4:
            m.pipe('Rubber',arr(A)-Z*.411,.008,'312c2b',n=5)
    m.bake(flags=3,maxD=133)
def orchard(scene):
    rng=seed('Golge')
    un=rng.uniform
    import Golge
    beds=Golge.hedge(scene,rng)
    for x,y,scale in [(-39.,-2.14,.82),(-36.6,17.449,.98),(-40.07,32.52,1.05),(-35.31,48.8,.95),(-38.76,58.83,1.108),(-36.88,67.8,1.156),(-35.9,77.215,.942),(-45.58,67.24,.88),(-43.073,81.42,1.306),(-35.15,7.51,.718)]:
        p=atgrade([x,y],.118)
        scene.place('Chenar%02d'%rng.randrange(8),p,un(0.,360.),scale,maxD=236.)
        scene.place('TreeBase',p,90,maxD=82.)
        scene.block(p,(.41,.39))
    for x,y,a in [(-35.291,23.16,51),(-35.62,24.49,-94),(-38.03,36.11,111),(-37.338,43.186,-152),(-38.319,47.763,-68),(-37.7,47.22,152),
                  (-33.04,63.735,59),(-33.99,63.956,21),(-32.7,65.,-132),(-35.88,16.442,-23),(-34.84,16.151,173),(-39.34,52.,-77)]:
        scene.resident(atgrade([x,y],.119),a)
def build():
    scene=Layout('Terminal')
    sunday(scene)
    orchard(scene)
    scene.save()
if __name__=='__main__':build()
