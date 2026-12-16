"""Small fabric and displays, each address composed from individual trays.
Local +X faces the pavement and -Y points to the reader's right.
"""
from Form import *
from Letters import label,window
from Relief import channel
from Parterre import bunch
from Sundown import halo,festoon
palms=['075b86','1448a0','086eaf','1554a4','0d5495','d6c798','27508c','c55628']
amber='ffdba4';ivory='fff3df';brass='dcaa54';zinc='aab2ad';iron='333431';wine='881e26';cyan='156b7a'
def lamp(m,p,drop=.24,col=amber,brim=False,glow=True):
    p=arr(p)
    m.tube('Rubber',p,p-Z*drop,.006,iron,5,caps=False)
    p=p-drop*Z
    m.tube('Metal',p,p-.084*Z,.033,brass if brim else zinc,8)
    if brim:
        m.lathe('Metal',p,[(-.123,.196),(-.119,.198),(-.104,.18),(-.042,.094),(-.026,.045),(-.016,.043)],'ca9252',n=18)
        m.disc('Light',p-Z*.12,.17,'ffc568b6',-Z,18)
    m.ball('Fire',p-.124*Z,(.057,.057,.073),col,n=10,v=6)
    if glow:halo(m,p-Z*.121,.55,col,.65)
def parasol(k):
    m=Mesh('Saayeh%d'%k)
    rng=seed(m.name)
    divisions=10 if k%2==0 else 12
    u=palms[k%len(palms)]
    m.tube('Metal',O,Z*3.076,.031,'4a483f',12)
    m.tube('Solid',Z*1.19,Z*1.42,.047,'43392c',8)
    m.tube('Metal',Z*2.133,Z*3.113,.026,zinc,12)
    m.ball('EnamelPaint',Z*3.081,(.078,.078,.049),u,n=12)
    # Radial struts, compression stays and sewn valance. A little stretch between the ribs.
    for i in range(divisions):
        a=tau*i/divisions
        x=polar(a);y=polar(a+tau/divisions)
        color=tone(u,(1.33 if k in (1,3,5,7) and i%2 else 1)*rng.uniform(.92,1.06))
        b=np.linspace(0.,1.,11)
        t=np.linspace(.007,1.,10)[:,None]
        radial=lerp(x,y,b[:,None])
        bulge=np.sin(pi*b)[None,:,None]
        arc=radial[None,:,:]*t[...,None]*(1.819-.054*bulge*t[...,None])
        H=3.044-.38*t-.302*t*t
        P=arc+Z*(H[...,None]-.049*bulge*t[...,None]**1.6)
        m.grid('Canvas',P,color,flip=True)
        m.pipe('Canvas',P[:,0,:]+Z*.001,.011,tone(color,1.34),n=5)
        m.pipe('Metal',P[:,0,:]-Z*.018,.012,'888a80',n=5)
        m.tube('Metal',Z*2.18,P[5,0,:]-.02*Z,.012,'bfc2b7',5)
        v=P[-1,:,:]
        w=v-(.131+.048*np.abs(np.sin(2*pi*b))[:,None])*Z
        m.grid('Canvas',[w,v],color)
        m.pipe('Canvas',w,.011,'b2d5d9' if k!=5 else 'fbefe3',n=6)
        if i%3==0 and k%3!=0:
            lamp(m,P[7,5],rng.uniform(.068,.147),rng.choice([ivory,amber,'fff9f8']))
    return m
def highbox(m,p,w,d,h,c,material='Timber',side=True):
    with m.at(p):
        m.box(material,(0,0,.019),(d,w,.038),tone(c,.8))
        for x in [-1,1]:
            for y in [-1,1]:
                m.box(material,(x*(d*.5-.033),y*(w*.5-.032),h*.54),(.05,.038,h),c)
        for i in range(3):
            z=h*(i+.57)/3
            for sign in [-1,1]:
                m.box(material,(sign*d*.5,0,z),(.028,w,h*.241),tone(c,.873+.061*i))
                m.box(material,(0,sign*w*.5,z),(d,.024,h*.244),tone(c,.863+.062*i))
                if sign==1 and side:
                    for y in [-1,1]:
                        m.disc('Metal',(d*.5+.0145,y*(w*.5-.034),z),.0063,'676765',X,6)
def produce(m,k,d,w,h,rng,rise=.068,full=True):
    # Warped tray top. Lower value at the edge and discrete fruit breaking the silhouette.
    xyz=texgrid(np.linspace(-.5,.5,15),np.linspace(-.5,.5,15))
    U=xyz[...,0];V=xyz[...,1]
    H=(1.-abs(U*2.)**1.7)*(1.-abs(V*2.)**1.7)
    noise=np.random.default_rng(rng.randrange(1<<26)).normal(0.,.003,H.shape)
    p=np.stack([U*d,V*w,h+rise*H+noise],axis=-1)
    q=texgrid(np.linspace(.004,.246,15),np.linspace(.246,.004,15))+.25*vec(k%4,k//4)
    m.grid('Harvest',p,tone('fffaee',.78+.302*H),q)
    if k>=8 or not full:return
    colors=['ff8e12','bc181f','f5d147','ac1821','85ae3b','bb916d','7c161b','ffd423']
    R=[.041,.038,.041,.048,.031,.025,.015,.033][k]
    # A few real rounded crowns over the packed produce; full fruit in foreground rows.
    for i in range(7 if k>3 else 12):
        x,y=rng.uniform(-.84,.98)*.5,rng.uniform(-.83,.83)*.5
        loc=vec(x*d,y*w,h+rise*(1.-abs(x*2)**1.7)*(1.-abs(y*2)**1.7))
        col=tone(colors[k],rng.uniform(.82,1.139))
        rr=rng.uniform(.9,1.123)*R
        m.ball('EnamelPaint',loc,(rr,rr,rr*.94),col,n=8,v=5)
        if i%3==1 and k<5:
            t=polar(i*2.06,.01,.026)
            m.tube('Solid',loc+Z*.026,loc+Z*rr+t*.46,.00236,'402b14',4)
            m.ball('Solid',loc+Z*(rr-.003)+t*vec(1.6,1.6,.0),(.024,.012,.0046),'3c721a',r=(i*118,-21,0),n=6,v=4)
def tray(m,x,y,z,kind,rng,w=.4,d=.422,tilt=0,high=.152,fancy=False,full=True):
    with m.at((x,y,z),(rng.uniform(-1.2,1.2),-tilt,0)):
        c=rng.choice(['ebcd8e','d8b883','d6b486','a77b49','d09c72','bbb198'])
        highbox(m,O,w,d,high,c)
        produce(m,kind,d-.012,w-.012,high-.013,rng,.053 if fancy else .087,full)
def spicepot(m,x,y,z,kind,rng,full=True):
    with m.at([x,y,z]):
        h=rng.uniform(.19,.29)
        c=rng.choice(['a8723e','daa95f','bb7744','d4bf8c','a9b6bb'])
        m.lathe('Metal',O,[(.0,.087),(.016,.104),(.028,.109),(.061,.11),(.095,.164),(h-.027,.196),(h-.011,.189),(h,.202)],c,n=28)
        m.hoop('Metal',Z*h,.204,.009,tone(c,1.31),n=26,sides=5)
        a=np.linspace(0,1.,9)[:,None]
        row=ring(24)
        q=row[None,:,:]*a[...,None]
        p=q*.199+Z*(h-.004+.143*(1.-a**1.29))[...,None]
        uv=vec((kind%4+.5)*.25,(kind//4+.5)*.25)+.117*q[:,:,:2]
        m.grid('Harvest',p,opacity('ffffff',.9),uv,flip=True)
        if full:
            x=polar(rng.random()*tau,.106,h+.056)
            m.tube('Timber',x,x+vec(-.043,.034,.206),.011,'d4b282',6)
            m.ball('Chrome',x+Z*.046,(.049,.033,.051),zinc,n=7,v=5)
def crock(m,p,rad,rng,k=0,form=0):
    with m.at(p,rng.randrange(360),rad):
        c=rng.choice(['b34f23','ca6737','b96838','cd7d51','994524','d77a46']) if not form else rng.choice(['034a4c','207893','d6d9bd','b58240','19554b'])
        h=rng.uniform(1.45,2.04) if not form else rng.uniform(1.85,2.47)
        m.lathe('EnamelPaint',O,[(0.,.654),(.084,.725),(h-.355,.961),(h-.352,1.03),(h,1.03),(h,.90),(h-.216,.87)],c,n=16)
        m.disc('Solid',Z*(h-.195),.90,'33231f',Z,14)
        for i in range(2 if form else 1):
            bunch(m,vec(0,0,h-.27+.3*i),k,rng.uniform(2.1,2.562) if not form else 3.071,rng)
def jug(m,p,c,r=1.):
    with m.at(p,0,r):
        m.lathe('EnamelPaint',O,[(0,.035),(.006,.045),(.022,.046),(.176,.046),(.195,.041),(.232,.018),(.251,.018)],c,n=9)
        m.lathe('Solid',O,[(.055,.047),(.13,.047)],'ded8b8',n=9)
        m.tube('Metal',Z*.249,Z*.272,.023,brass,8)
def display(index):
    m=Mesh('Besat%02d'%index)
    rng=seed(m.name)
    n=index%4
    base='157a71' if n==0 else '763327' if n==1 else '923426' if n==2 else '1b4663'
    m.box('Timber',(0,0,.356),(.884,2.722,.653),tone('98734d',.65))
    # Front slats on a trestle. Pinstriped canopy cloth.
    for y in np.linspace(-1.281,1.281,22):
        m.box('Timber',(.446,y,.355),(.041,.11,.673),tone('b58560',rng.uniform(.78,1.09)))
    for z in [.117,.59]:m.box('Metal',(.479,0,z),(.019,2.754,.034),brass)
    m.box('Timber',(.0,0,.721),(1.,2.836,.094),'edad68')
    m.box('Canvas',(.0,0,.776),(1.024,2.851,.019),base)
    m.box('Canvas',(.502,0,.704),(.024,2.852,.168),base)
    m.box('Canvas',(.517,0,.651),(.009,2.848,.016),'ffc381')
    m.rect('Shadow',(0.,0,.02),2.21,4.08,'0c0b0aff',right=X,up=Y)
    m.rect('Shadow',(0.,0,.021),1.64,3.64,'1b130eb3',right=X,up=Y)
    for sign in [-1.,1.]:
        for x in [-.39,.39]:m.box('Metal',(x,sign*1.321,.045),(.049,.049,.091),iron)
    if n in [0,1]:
        row=[0,1,2,3,4,7,0,3,1,2,4,6] if n==1 else [2,7,1,0,3,6,4,0,6,1,5,3]
        for i in range(6):
            y=-1.157+i*.462
            tray(m,.256,y,.834,row[(i+index)%12],rng,.422,tilt=11.)
            m.box('Timber',(-.213,y,.891),(.434,.419,.225),'937054')
            tray(m,-.211,y,1.066,row[(i+index+6)%12],rng,.425,tilt=14.)
        for k in [0,1]:
            with m.at((.78,.949-.58*k,.0),5*k-5):
                highbox(m,O,.535,.465,.252,'ba9167')
                tray(m,0,0,.262,row[k],rng,.538,.464,high=.242)
        with m.at((.76,-1.032,.003),-7):
            highbox(m,O,.514,.436,.262,'706344')
            highbox(m,Z*.278,.514,.436,.262,'af845e')
            tray(m,0,0,.548,3,rng,.53,.439,high=.236)
    elif n==2:
        for i in range(6):
            y=-1.16+i*.46
            spicepot(m,.253,y,.791,8+(i+1+index)%8,rng)
            m.box('Timber',(-.216,y,.89),(.441,.444,.201),'855736')
            spicepot(m,-.218,y,1.,8+(i+5+index)%8,rng)
        for i in range(4):
            with m.at((.783,.662-i*.463,.0),rng.uniform(-3,3)):
                m.tube('Canvas',O,Z*.419,.195,rng.choice(['dbc19a','c1916d','b99c7b']),14)
                m.hoop('Canvas',Z*.414,.182,.018,'dfc9a2',n=14,sides=6)
                spicepot(m,0,0,.322,(i+11)%16,rng)
    elif n==3:
        m.box('Timber',(-.246,0,.92),(.456,2.821,.298),'a47d53')
        for j in range(9):
            y=1.221-j*.303
            crock(m,(-.25,y,1.073),rng.uniform(.112,.138),rng,(3*j+index)%4,1)
            crock(m,(.233,y,.786),.136,rng,(j//2+1)%4)
        for i in range(7):
            p=vec(.754,-1.14+.38*i,0.)
            crock(m,p,.177,rng,(i+3)%4)
            m.rect('Shadow',p+.018*Z,.56,.58,'0a0b09e4',right=X,up=Y)
    return m
def make():
    for i in range(8):
        a=parasol(i);d=display(i)
        print(i,a.save(),d.save())
if __name__=='__main__':make()
