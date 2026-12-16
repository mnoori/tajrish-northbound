"""Valiasr building kit. A shop bay, the building above it and street tenants are interchangeable."""
from Route import *
from Fanous import kit as build_shops
from Civil import gap,crossings
base=11.92
bay=base/2
floor=4.36
def apartment_window(m,p,w,h,n,c=W,power=.08):
    x,y,z=p
    # Each pane is behind a reveal and a metal sash.
    uv=((n%4)*.25+.006,(n//4)*.25+.008,.238,.234)
    m.rect('InteriorGlass',p,w,h,opacity(c,power),uv,right=-X)
def awning(m,w,hue,rng):
    size=rng.uniform(1.21,1.67);drop=rng.uniform(.29,.56)
    n=2*rng.randint(6,10)+1
    alt=rng.choice(['ebdcb2','fceacc','e5d2a9',hue])
    for i in range(n):
        lo=-w*.5+i*w/n;hi=lo+w/n
        tint0=hue if i%2==0 else alt
        m.quad('Silk',[(lo,-.184,3.073),(lo,-size,3.07-drop),(hi,-size,3.07-drop),(hi,-.184,3.073)],tint0)
        q=arr([(lo,-size,3.07-drop),(hi,-size,3.07-drop),(hi,-size,2.932-drop),((hi+lo)/2,-size,2.883-drop),(lo,-size,2.932-drop)])
        m.raw('Silk',q,[(0,1,2),(0,2,3),(0,3,4)],tint0,-Y)
    for side in (-1,1):
        m.tube('Metal',(side*w*.479,-.11,2.61),(side*w*.479,-size,2.989-drop),.022,'54493b',6)
    m.tube('Metal',(-w*.5,-size+0.06,3.05-drop),(w*.5,-size+.06,3.05-drop),.034,'cebaa1',7)
def balcony(m,x,z,w,style,rng):
    m.box('Cement',(x,-.57,z),(w+.27,1.29,.15),'ded6c8')
    m.box('Stone',(x,-1.22,z-.025),(w+.39,.105,.21),'cac7bc')
    for j in [-1,1]:
        m.box('Metal',(x+j*w*.499,-.625,z+.98),(.049,1.09,.055),'323236')
    if style==1:
        m.box('DarkGlass',(x,-1.102,z+.52),(w,.065,.84),'455d64')
        m.box('Stone',(x,-1.122,z+.216),(w,.135,.28),'ddd3bf')
    elif style==2:
        m.box('Brick',(x,-1.071,z+.5),(w,.15,.81),'ddc1a9')
    else:
        for k in np.linspace(-.5*w,.5*w,round(w/.15)):
            m.box('Metal',(x+k,-1.107,z+.522),(.026,.044,.88),'313233')
    for k in np.linspace(-.5*w,.5*w,4):
        m.box('Metal',(x+k,-1.15,z+.53),(.055,.068,1.01),'242732')
    m.box('Metal',(x,-1.135,z+1.03),(w+.12,.069,.062),'45474d')
    if rng.random()<.8:
        m.box('Wood',(x+.06,-1.23,z+1.02),(w*.61,.27,.245),'b58660')
        for k in np.linspace(x-w*.26,x+w*.26,8):
            a=(k,-1.212,z+rng.uniform(1.12,1.27))
            m.ball('Solid',a,(.19,.13,.173),rng.choice(['596e38','3d582c','455d2f','406739']),n=6,v=4)
            if rng.random()<.53:m.ball('Silk',arr(a)+vec(.02,-.09,.098),(.074,.067,.09),rng.choice(['ff8476','f1db91','c55047','fac78d']),n=5,v=3)
def ac(m,x,z,w,rng):
    with m.at([x,-.27,z],0,w):
        m.box('Solid',O,(1.,.46,.662),rng.choice(['bfc9bd','bfb6ae','cecab8','bcc7cb']))
        m.disc('Solid',(.143,-.246,0),.27,'2a2e30',-Y,n=14)
        for r in [.083,.155,.235,.268]:m.hoop('Metal',vec(.143,-.254,0),r,.008,'848580',axis=-Y,n=13,sides=4)
        for i in (-1,1):
            m.box('Metal',(i*.35,.01,-.39),(.06,.50,.101),'626669')
        m.box('Solid',(-.32,-.239,.20),(.18,.023,.071),'355c69')
def rooftops(m,y,h,j,rng):
    # Common rooftop fittings and split-level parapets.
    m.box('Stucco',(.0,.38,h+.33),(base+.06,.37,.68),'d4c5b1')
    m.box('Cement',(.0,.33,h+.707),(base+.23,.53,.124),'dccfbf')
    x=rng.uniform(-2.8,2.8)
    m.box('Plaster',(x,4.1,h+1.18),(4.23,4.91,2.36),'d6c6b1')
    m.box('Cement',(x,4.04,h+2.38),(4.6,5.17,.16),'aca398')
    m.box('Shutter',(x-.72,1.58,h+1.1),(1.18,.12,2.14),'a0aaa3')
    for a in range(j%3):
        cx=3.21+1.14*a
        m.box('Metal',(cx,1.85,h+.87),(.84,.84,.92),'708d96')
        for w in [-.32,.32]:m.box('Metal',(cx+w,1.7,h+.38),(.04,.18,.67),'9a9080')
        for r in np.arange(.56,1.13,.092):m.box('Solid',(cx,1.414,h+r),(.674,.076,.037),'464d4a')
    if j%2:
        x=-4.73
        m.tube('Metal',(x,2.2,h+.12),(x,2.2,h+3.71),.033,'686967',6)
        for i in range(4):
            z=h+2.86+.24*i
            m.tube('Metal',(x-.77,2.2,z),(x+.77,2.2,z),.018,'62696b',5,caps=False)
    if j%3==1:
        for x in [-3.1,4.6]:
            m.ball('Metal',(x,.92,h+1.11),(.48,.055,.48),'c4c6c0',r=(30,0,22),n=14)
            m.tube('Metal',(x,.92,h),(x,.92,h+1.1),.044,'55565b',6)
def apartment(j,stories):
    rng=seed('Shemiran flats'+str(j))
    m=Mesh('Imarat%02d'%j)
    palettes=[
        ('Ochre','fff3de','b59879','4d4c43'),('Brick','d9d1c3','ddd4c0','393c39'),('Facade','cfb8a4','756b59','292b2c'),
        ('Stucco','f2e4ca','efe0ce','4d473c'),('Stone','edd0ad','d7d1bf','413c34'),('Ochre','cfa67d','9f8f82','423835'),
        ('Cement','dfd7c8','50646a','2b3237'),('Plaster','c3c3b1','f7dfc3','365156')]
    mat,wall,trim,frames=palettes[j%len(palettes)]
    dh=rng.uniform(2.95,3.46)
    heightTotal=floor+dh*stories
    # A thicker base bridges the grade while the door and each step stay locally level.
    m.box('Cement',(0,7.62,1.46),(base,12.12,5.9),'aaa092')
    m.box('Stone',(0,.46,-.36),(base,.82,1.1),trim)
    for x in [-base*.5+.175,0,base*.5-.175]:
        m.box('Stone',(x,.23,1.98),(.35,1.47,4.68),trim)
        m.box('Cement',(x,-.534,.48),(.36,.117,.96),'878276')
        m.box('Metal',(x,-.549,2.5),(.026,.042,2.9),'bcb9ae')
    if stories:
        m.box('Far',(0,7.19,floor+dh*stories*.5),(base-.03,13.88,dh*stories),'ece3d6')
        m.box(mat,(0,.155,floor+dh*stories*.5),(base,.48,dh*stories),wall)
    m.box('Cement',(0,-.03,floor-.087),(base+.16,1.43,.25),trim)
    m.box('Stone',(0,-.76,floor-.013),(base+.22,.12,.25),'e9d7b9')
    m.box('Metal',(0,-.68,floor-.22),(base,.059,.047),'54514b')
    if j%3!=2:
        m.box('Stone',(0,-.14,heightTotal+.03),(base+.25,.51,.17),'f3eddc')
        m.box('Cement',(0,.15,heightTotal+.214),(base+.12,.64,.16),'b8ad9c')
    windows=[3,4,5,4,3,3,4,5][j%8]
    colStep=base/windows
    balconyCol=rng.randrange(windows)
    for row in range(stories):
        z=floor+row*dh
        if row and j%4!=0:m.box('Cement',(0,-.128,z),(base+.035,.159,.131),trim)
        for bayI in range(windows):
            x=-base*.5+(bayI+.5)*colStep
            hasBalcony=(bayI==balconyCol and j%5!=2)
            w=colStep*(.78 if j%3 else .71)
            h=dh*(.68 if hasBalcony or j%6==4 else .49)
            sill=.25 if hasBalcony else .824
            mid=z+sill+h*.5
            if j%4 in [1,3]:
                m.box('Stone',(x,-.173,mid),(w+.329,.201,h+.34),trim)
            m.box('Solid',(x,-.23,mid),(w+.145,.196,h+.146),frames)
            paneColor=rng.choice(['394c54','223341','415964','2e3941','29323a','293d4c','42545c','23333e','484f4e'])
            warm=rng.random()<.099
            m.box('DarkGlass',(x,-.332,mid),(w,.039,h),paneColor)
            paneid=[4,12,6,15,9,5][(j+bayI*2+row)%6] if warm else (j*7+row*5+3*bayI)%16
            roomcolor=['faf5e3','dee5ea','cbc6c5','cccbd1','f8f9ff'][(row+bayI*7)%5]
            apartment_window(m,(x,-.364,mid),w,h,paneid,roomcolor,.79 if warm else .094)
            m.box('Stone',(x,-.384,z+sill-.067),(w+.32,.391,.119),trim)
            if j%3==0:m.box('Cement',(x,-.257,mid+h*.5+.155),(w+.297,.403,.12),trim)
            # In different flats the curtains are drawn to different positions.
            if not warm and rng.random()<.53:
                size=rng.uniform(.24,.78)*w
                fabric=rng.choice(['928879','817969','7a8581','a19d8f','657474'])
                if j%3==0:
                    m.box('Shutter',(x,-.371,mid+.32*h),(w,.014,h*.361),fabric)
                    m.box('Metal',(x,-.386,mid+.14*h),(w,.031,.04),frames)
            for p in np.linspace(-w*.5,w*.5,3+(j%2)):
                m.box('Metal',(x+p,-.405,mid),(.047,.074,h+.10),frames)
            m.box('Metal',(x,-.40,mid+h*.24),(w+.072,.068,.049),frames)
            if hasBalcony:balcony(m,x,z+.15,w+.43,j%3,rng)
            elif rng.random()<.20:ac(m,x+.16,z+.41,.92,rng)
            if j%7==1:
                for r in [0,.18,.36]:
                    m.box('Metal',(x,-.54,z+sill+r),(w+.25,.047,.037),'41413c')
        if j%4==2:
            m.box('Wood',(0,-.262,z+dh-.199),(base+.022,.32,.369),'926f56')
    if stories:
        for i in range(windows+1):
            x=-base*.5+colStep*i
            if j%3==0 or (j%5==0 and i in [0,windows]):
                m.box('Stone',(x,-.225,(floor+heightTotal)*.5),(.24,.48,heightTotal-floor),trim)
        p=bay-.31
        m.tube('Metal',(p,-.322,.43),(p,-.322,heightTotal+.09),.063,'918579',8)
        for t in range(stories+1):m.tube('Metal',(p,-.322,4.07+t*dh),(p,-.322,4.14+t*dh),.085,'524d46',8)
    rooftops(m,.5,heightTotal,j,rng)
    return m

def terrace(i):
    m=Mesh('Hayat%d'%i)
    rng=seed('boundary'+str(i))
    col=rng.choice(['cfb69e','ead1bb','c7b3ab','e4cfb3'])
    mat=rng.choice(['Brick','Ochre','Stucco','Brick','Plaster'])
    w=base;h=rng.uniform(1.83,2.64)
    m.box(mat,(0,.34,h*.5-.35),(w+.1,.60,h+.7),col)
    m.box('Stone',(0,.018,.17),(w+.16,.204,.51),'978579')
    for t in np.linspace(-w/2,w/2,4):
        m.box('Stone',(t,.22,h*.5-.06),(.408,.794,h+.38),'d4c2a1')
        m.box('Cement',(t,.18,h+.123),(.51,.83,.146),'dfcfb7')
    m.box('Cement',(0,.288,h+.038),(w+.15,.738,.137),'e1d1b5')
    if i%2==0:
        for x in np.arange(-w*.5+.18,w*.5,.17):
            m.box('Metal',(x,.207,h+.45),(.032,.032,.89),'465149')
        m.box('Metal',(0,.207,h+.77),(w,.049,.06),'353b36')
    if i!=0:
        m.box('Metal',(0,-.082,1.218),(3.26,.154,2.56),rng.choice(['4e675f','5d5552','71462f','2c4c49']))
        for x in np.arange(-1.52,1.52,.24):m.box('Metal',(x,-.178,1.167),(.04,.061,2.26),'635846')
        m.box('Metal',(0,-.179,1.17),(.078,.061,2.48),'433936')
        for z in [.34,2.149]:m.box('Metal',(0,-.202,z),(3.15,.039,.087),'766957')
        for x in [-1.847,1.847]:
            m.box('Ochre',(x,-.155,1.36),(.37,.521,2.952),'e3b575')
            m.box('Cement',(x,-.16,2.775),(.53,.731,.161),'c1b7a7')
            m.box('White',(x,-.432,2.45),(.137,.066,.229),'efbf79')
    return m
levels=[3,2,4,2,3,1,5,4,2,1,2,5,4,3,4,2,1,0,3,2]
def context(scene):
    # Side faces behind the first row, and shops/walls that close the view along a lane.
    rng=seed('neighbourhood')
    for j in range(12):
        m=Mesh('Backlot%d'%j,scene)
        for s in np.arange(j*L/12,(j+1)*L/12,13):
            if s>1035 or s<37:continue
            A=az(s)
            for band in range(2):
                if s<167 or s>943:continue
                hi=rng.uniform(10,26)
                if in_square(s):hi*=.76
                d=31+band*24+rng.uniform(-3,5)
                w=rng.uniform(14,29)
                with m.at(walk(s,d),A+rng.uniform(-11,11)):
                    if 488.<s<598. and band==0:hi*=.43 if 519.<s<579. else .76
                    col=rng.choice(['c9b8aa','ecd6ce','ebd5ae','c5cad0','a49788','bcc7cd','e4d9c6'])
                    m.box('Far',(0,5.,hi/2-5),(w,18.,hi+10),col,omit=(5,))
                    m.box('Stucco',(.27*w,1.5,hi+.68),(3.8,6.,1.48),col)
                    m.box('Solid',(0,-4.,hi-.057),(w+.18,.43,.195),'e6decf')
            if 494.<s<590. or 1022.<s<1048.:continue
            with m.at(walk(s,16.),A):
                m.box('Plaster',(0,3.,.25),(19.,3.,6.25),'ad9e86')
        if m.sections:m.bake(flags=2,maxD=335.)
    m=Mesh('Terraces',scene)
    # Paved extensions bridge the immediate frontages and side-street mouths.
    for idx in range(12):
        s=np.linspace(idx*L/12,(idx+1)*L/12,61)
        s=s[(s>21.)&(s<1044.)]
        if len(s)<2:continue
        q=arr([walk(s,d,z) for d,z in [(11.,-.17),(14.,-.15),(28,-.4),(99,-1.2)]])
        m.grid('Dust',q,'93806c',uv=texgrid(s*.2,np.array([0,-.6,-3.4,-17.62])),n=Z)
    m.bake(flags=3)
def place(scene):
    rng=seed('Address');un=rng.uniform
    # Extra room at the western garden for a path to a fountain and the final encounter.
    spans=[(12.,78.,5),(80.7,120.,3),(124.,180.,5),(183.,226.,4),(230.,269.,3),(271.,311.,3),
       (315.,382.,5),(384.8,455.5,6),(460.,497.,3),(590.,626.,3),(630.,702.,6),(707.,775.,6),
       (779.,815.,3),(819.,859.,3),(866.,935.,6),(938.,985.,4),(991.,1040.,4)]
    shopIndex=0;records=[];k=0
    important={0:(4,2),1:(3,18),2:(1,3),3:(0,5),4:(6,8),5:(28,26),6:(17,7),8:(10,14),9:(15,12),10:(29,16)}
    # Fixed open stretches between clusters, with gardens behind brick walls.
    gardens=[(121,150),(190,207),(239,258),(278,342),(385,421),(448,490),(600,633),(660,682),(700,755),(810,845),(941,980),(1030,1043)]
    sequence=[2,6,13,12,3,11,18,15,19,0,1,7,17,5,9,16,4,8,14,10]
    for aa,bb,count in spans:
        edges=np.linspace(aa,bb,count+1)
        for a,b in zip(edges[:-1],edges[1:]):
            # Keep the north-east corner for OSM way 640059041.
            # Preserve indices in the surrounding shop seed.
            if a>1027. and b==1040.:
                k+=1
                continue
            if a>1015. and 1027.<b<1028.:b=1026.809
            st=(a+b)*.5
            if k==0:
                k+=1
                shopIndex+=2
                continue
            d=un(10.77,11.82) if st>79 else (11.42 if st>27 else 12.18)
            if st>1100:d=un(11.54,13.34)
            A=az(st)
            scale=dist(xy_at(b,d)-xy_at(a,d))/base
            # Facades generally share a party wall. Taller volumes set back from the retail line.
            x=walk(st,d,.03)
            g=any(pa<st<pb for pa,pb in gardens)
            if g:
                scene.place('Hayat%d'%rng.randrange(5),x,A,(scale*1.05,1.,1.),maxD=221)
                for h in np.linspace(a+.9,b-.9,3):
                    scene.place('Chenar%02d'%rng.randrange(8),walk(h,13.8),un(-180,180),s=un(.64,.92),maxD=158.)
                    scene.place('Shrub%d'%rng.randrange(3),walk(h,d-.41),A,s=un(.57,1.12),maxD=77.)
            else:
                id=sequence[k%len(sequence)] if k<18 else rng.randrange(len(levels))
                if in_square(st):id=rng.choice([7,15,8,13,5,3,16])
                scene.place('Imarat%02d'%id,x,A,(scale,un(.83,1.14),1.),maxD=259.)
                for row in range(2):
                    Xo=scale*(row-.5)*bay
                    tp=x+polar(radians(A),Xo)
                    if k in important:j=important[k][row]
                    else:j=rng.choice([32,33,34]) if rng.random()<.28 else (shopIndex*11+9)%32
                    if 189.6<nearest(tp)<192.2:j=2
                    # Each bay has its own level threshold. The common lintel absorbs the small step.
                    tp[2]=float(height(tp[1]))+.159+float(camber(4.82))
                    scene.place('Dokan%02d'%j,tp,A,(scale,1.,(4.18+x[2]-tp[2])/4.18),maxD=143.)
                    st2=nearest(tp)
                    records.append(dict(address=k*2+row,shop=int(j),station=float(st2),xyz=list(tp),yaw=float(A),scale=float(scale)))
                    if j<32:
                        p=tp+rot(A)@vec(0,-.94,2.7)
                        scene.light(p,'ffd493',68,4.1)
                    shopIndex+=1
            scene.block(x+polar(radians(A+90),4.56),(scale*base*.5,4.94),A)
            k+=1
    (root/'_work'/'addresses.json').write_text(json.dumps(records,indent=1))
def build():
    scene=Layout('Frontage')
    for i,n in enumerate(levels):scene.tris+=apartment(i,n).save()
    scene.tris+=build_shops(range(35))
    for i in range(5):scene.tris+=terrace(i).save()
    place(scene)
    context(scene)
    scene.save()
if __name__=='__main__':build()
