"""Original Iranian art editions. The four screen prints also appear away from the shop."""
from District import *
from Signsmith import script
titles=['پرواز سیمرغ','عصرهای ولیعصر','انار و بلبل','بام تهران']
hues=['191830','133b37','6a1815','112b57']
foil='ffdc91'
paper='ecdfc1'
edges=['af4f29','1c5152','86253b','123153','a45047','d9cba0','282828','66877b','c89143','902c2e','eedbbb','3e4049']
def jacket(m,k,gold=True):
    # Origin at the center of the front cover. Front +X, screen right -Y.
    m.rect('ArtPrint',O,1.,1.,'fffffff2',(.5*(k%2)+.002,.5*(k//2)+.002,.496,.496),right=-Y)
    if gold:
        script(m,titles[k],(.003,0,.386),.812,.145,foil,right=-Y,depth=0.,mat='Sign',detail=4,stroke=2.)
        for d in [-1,1]:
            m.hoop('Lustre',vec(.004,d*.421,.389),.0173,.0038,'f3c77f',axis=X,n=12,sides=4)
def edition(k):
    m=Mesh('Hardback%d'%k)
    with m.at((.019,0,.159),0,.318):
        jacket(m,k)
        m.box('Timber',(-.069,0.,0.),(.116,.961,.969),'ceba98')
        for i in range(6):m.box('Solid',(-.021-.01747*i,0,-.484),(.00271,.944,.0035),'a3937b')
        m.box('Solid',(-.007,0.,0.),(.011,1.,1.),hues[k])
        m.box('Solid',(-.137,0.,0.),(.013,1.,1.),hues[k])
        m.box('Timber',(-.067,-.488,0.),(.137,.028,1.),hues[k])
        for z in [-.423,-.413,.414,.438]:m.box('Metal',(-.067,-.501,z),(.119,.014,.012),foil)
        for x in [-.037,-.081,-.092,-.103]:
            m.box('Solid',(x,0,.488),(.0042,.964,.004),'c1aa7b')
    return m
def slab(m,g,width,height,rng,k):
    n=rng.randint(7,13)
    sw=width/n
    for j in range(n):
        w=sw*rng.uniform(.726,.982)
        h=rng.uniform(.168,height)
        d=rng.uniform(.123,.189)
        p=arr(g)+Y*(-width*.5+(j+.5)*sw)+Z*h*.5
        c=rng.choice(edges)
        m.box('Solid',p+X*d*.5,(d,w,h),c)
        if j%3:m.box('Lustre',p+X*d+Z*h*.266,(.003,w*.837,.006),foil)
        if (j+k)%4==0:m.box('Timber',p+X*d-Z*h*.283,(.005,w*.863,.027),rng.choice([paper,foil,'44282d']))
def display(scene,m,w,j,rng):
    # Facing a double window from outside. Inset case lit from above.
    for side,k in [(-1,1-j),(1,2+j)]:
        y=side*w*.25
        for a in [-.63,.63]:
            m.tube('Metal',(.533,y+a,2.184),(.533,y+a,2.85),.006,'986932',n=5)
        p=vec(.533,y,2.063)
        m.box('Timber',p,(.064,1.22,1.221),'54372c')
        m.box('Lustre',p+X*.036,(.024,1.136,1.139),'c89247')
        m.box('Solid',p+.052*X,(.009,1.089,1.089),'f3deb0')
        with m.at(p+.064*X,0.,.927):jacket(m,k)
        for d in [-1,1]:
            m.box('Timber',(.641,y+d*.89,.819),(.524,.055,1.081),'885939')
        for h in [.356,.692,1.012,1.338]:
            m.box('Timber',(.631,y,h),(.552,1.859,.049),'ae764b')
            m.box('Lustre',(.903,y,h),(.006,1.827,.009),foil)
            if h>1.2 or k==2 and h==.692:continue
            for n in range(4):
                slab(m,[.592,y+(n-1.5)*.41,h+.029],.405,.275,rng,n)
        for n in range(5):
            if n==2:continue
            q=vec(.853,y+(n-2.)*.34,1.371)
            with m.at(q,(0.,18.,0.),.714):
                scene.place('Hardback%d'%((k+n)%4),m.point(O),(degrees(atan2(*m.R[:2,0][::-1])),18,0.),.714,maxD=65.)
def table(scene,m,g,yaw):
    rng=seed('Poets')
    with m.at(g,yaw):
        m.bevel('Timber',.811*Z,(.532,1.937,.064),.017,'a16038')
        m.box('Shadow',.011*Z,(.677,2.08,.011),'181412da')
        for d in [-1,1]:
            for a in [-1,1]:m.box('Timber',(d*.217,a*.916,.404),(.062,.062,.827),'795131')
        for j in range(4):
            p=Y*(j-1.5)*.449+Z*.849
            thickness=.145*.318
            for n in range(3+j%2):
                q=p+Z*(.027+thickness*n)+X*rng.uniform(-.011,.014)+Y*rng.uniform(-.008,.008)
                scene.place('Hardback%d'%j,m.point(q),(yaw+rng.randrange(-7,6),90.,0.),maxD=75.)
            h=thickness*(3+j%2)+.006
            scene.place('Hardback%d'%j,m.point(p+h*Z+X*.074),(yaw,23.,0.),maxD=77.)
            m.box('Metal',p+vec(-.032,0,h+.081),(.041,.196,.176),'ae8342')
        m.box('EnamelPaint',(.257,0,.612),(.056,1.841,.309),'13464d')
        script(m,'تازه‌های نشر',(.291,0,.609),1.524,.233,'ffce83',depth=.004,detail=4)
    scene.block(g,(.284,.986),yaw)
    scene.light(g+Z*1.68+rot(yaw)[:,0]*.483,'ffe7b5',15.,1.67)
def windowset(scene,m,center,yaw,width):
    rng=seed('Last copy')
    for j in range(4):scene.tris+=edition(j).save()
    for j in range(2):
        g=arr(center)+rot(yaw)[:,1]*((j-.5)*width*.5)
        g=atgrade(g[:2],.119)
        with m.at(g,yaw):display(scene,m,width*.5,j,rng)
    gg=arr(center)+rot(yaw)@vec(1.971,.593,0.)
    table(scene,m,atgrade(gg[:2],.123),yaw)
