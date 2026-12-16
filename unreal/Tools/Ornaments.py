"""Reconstructed ornamental vocabulary of the Cinema Museum entrance.
Profiles estimated from public views. The actual relief and glazing patterns are
new. Positions in metres, local -X is the facade normal on the garden side.
"""
from Form import *
alabaster='f4ebde';soft='e6dbcb';detail='fff5ea';tint2='dbcebc';cream='fff6ef'
tiles['Gach']=.646
def floret(m,p,r,k=11):
    # Standard circular gypsum stamp, faces -X. Each petal has a raised midrib.
    with m.at(p,0,r):
        m.disc('Gach',O,.856,alabaster,-X,n=24)
        m.hoop('Plaster',-.07*X,.925,.055,soft,axis=X,n=28,sides=7)
        m.hoop('Plaster',-.082*X,.713,.066,detail,axis=X,n=28,sides=6)
        for a in samples(k)[:-1]:
            A=vec(.0,cos(a),sin(a))
            m.ball('Plaster',-.143*X+.379*A,(.131,.38,.35*pi/k),detail,(.0,.0,-degrees(a)),n=8,v=4)
        m.ball('Plaster',-.191*X,(.171,.217,.217),cream,n=12)
def leaf(m,p,scale,rz,facecolor=detail):
    with m.at(p,rz,scale):
        v=np.linspace(.0,1.,15)
        u=arr([-1.,-.52,-.07,0.,.07,.52,1.])
        width=(np.sin(v*pi)**.8)*(.203+.05*np.cos(v*8*pi))
        midX=.091*(np.sin(pi*v)**2)+.171*v**1.14-.154*v**9
        midZ=v-.171*v**9
        surface=np.stack([midX[:,None]+width[:,None]*(.37*abs(u)**.83+.206*np.exp(-(u/.206)**2)),width[:,None]*u,np.broadcast_to(midZ[:,None],(len(v),len(u)))],axis=-1)
        c=tone(facecolor,(.651+.383*np.sin(v*pi*.92))[:,None]*np.broadcast_to(1.,(15,7)))
        m.grid('Plaster',surface,c)
        m.grid('Plaster',surface-[.036,0,.024],soft,flip=True)
        m.pipe('Plaster',surface[:,3],.021,cream,n=4)
def hanging(m,p,heading,rng,scale):
    # Grapes alternate around the stem, each row half a pitch from the next.
    with m.at(p,heading,scale):
        m.pipe('Plaster',arr([(0,0,.057),(.032,.019,.011),(.057,.023,-.039),(.075,.0,-.073)]),.013,soft,n=5)
        for j,n in enumerate([4,5,4,2,1]):
            for a in samples(n)[:-1]+j*1.15:
                m.ball('Plaster',polar(a,(n-1)*.012,-.055-.044*j)+vec(.073,.0,.0),rng.uniform(.029,.036),rng.choice([cream,alabaster,detail]),n=6,v=4)
        for sign in [-1,1]:leaf(m,vec(.019,sign*.018,-.056),.181,(sign*39.,-20.,sign*37.))
def capital(m):
    # Transition from a round neck to a flared, near-square abacus.
    m.lathe('Plaster',O,[(4.53,.322),(4.558,.381),(4.594,.396),(4.642,.394),(4.685,.344),(4.731,.36),(4.758,.404),(4.774,.394),(4.799,.353)],alabaster,n=48)
    m.lathe('Gach',O,[(4.79,.354),(4.922,.362),(5.127,.398),(5.359,.442),(5.467,.531),(5.523,.544)],detail,n=48,e=.76)
    for j in range(16):
        q=22.5*j
        leaf(m,polar(radians(q),.31,4.749),.374,(q,0.,0.))
        r=q+11.25
        leaf(m,polar(radians(r),.375,4.95),.536,(r,0.,0.),cream)
    for j in range(4):
        with m.at(O,j*90.):
            floret(m,vec(-.49,.0,5.289),.182)
            for s in (-1.,1.):
                t=np.linspace(0.,1.,36)
                a=t*2.67*pi
                rad=.123*(1.-.91*t)
                p=arr([vec(-.476,.0,4.905),vec(-.538,.197*s,5.02),vec(-.563,.265*s,5.118)])
                q=np.stack([-.567-.024*t,s*(.361-rad*np.cos(a)),5.288+rad*np.sin(a)],axis=-1)
                m.pipe('Plaster',np.vstack([p,q]),np.r_[.052,.059,.056,.063-.049*t],detail,n=7)
    for z,w,h in [(5.451,1.139,.128),(5.557,1.219,.089),(5.614,1.241,.047),(5.68,1.295,.097)]:
        m.bevel('Plaster',Z*z,(w,w,h),.015,alabaster)
def plinth(m):
    m.bevel('Stone',Z*.127,(.946,.951,.254),.025,'f4eade')
    m.bevel('Plaster',Z*.518,(.797,.796,.653),.019,detail)
    for a in range(4):
        with m.at(O,a*90):
            m.box('Gach',vec(-.401,0,.518),(.075,.633,.451),detail)
            floret(m,vec(-.457,.0,.517),.185,10)
    for z,w,h in [(.311,.921,.061),(.763,.844,.076),(.851,.951,.128)]:
        m.bevel('Plaster',Z*z,(w,w,h),.017,cream)
    m.lathe('Plaster',O,[(.916,.462),(.946,.46),(.989,.401),(1.033,.391),(1.074,.421),(1.12,.431),(1.166,.364),(1.22,.341)],detail,n=43)
def vine(m,sign):
    m.lathe('Gach',O,[(1.188,.368),(1.297,.363),(1.763,.339),(3.614,.311),(4.597,.304)],detail,n=48)
    rng=seed('Autumn vineyard')
    def pos(t,z=0.,pitch=.0,r=.351):return polar(tau*(t*1.47)*sign+pitch,r-.046*t,1.13+t*3.552+z)
    t=np.linspace(.0,1.,123)
    for phase in [0,pi]:
        for z,w,rad in [(-.069,.021,.401),(-.032,.029,.412),(.0,.053,.387),(.069,.021,.398)]:
            m.pipe('Plaster',arr([pos(u,z,phase,rad) for u in t]),w,detail,n=9)
        for j,u in enumerate(np.linspace(.06,.953,28)):
            yaw=degrees(tau*(u*1.47)*sign+phase)
            if j%2==0:hanging(m,pos(u,-.063,phase,.358),yaw,rng,.877)
            leaf(m,pos(u,.011,phase,.356),.247,(yaw,0.,20.*sign),cream)
def reed(m):
    m.lathe('Gach',O,[(1.181,.369),(1.26,.371),(1.83,.337),(3.814,.329),(4.576,.314)],detail,n=44)
    for j in range(14):
        a=j*tau/14.
        m.pipe('Plaster',[polar(a,r,z) for z,r in [(1.119,.361),(1.337,.366),(1.796,.352),(3.944,.336),(4.571,.315)]],[.035,.047,.054,.046,.035],detail,n=7)
        if j%2==0:
            for k in range(5):
                with m.at(O,degrees(a)):
                    floret(m,vec(-.354,.0,1.47+k*.661),.109,8)
def sculpt():
    count=0
    for idx,name in enumerate(['VineA','VineB','Reeds']):
        m=Mesh(name);plinth(m)
        if idx==2:reed(m)
        else:vine(m,(1,-1)[idx])
        capital(m)
        count+=m.save()
    print('Grape columns',count,'tris')
def arch(m,p,w,h,depth=.13,thick=.131,mat='Plaster',col=detail,n=36):
    r=w*.5;spring=h-r
    a=samples(n,0.,pi)
    lo=vec(0,0,spring)
    with m.at(p):
        band=arr([vec(0.,r,.0),vec(0.,r,spring),vec(0.,-r,spring),vec(0.,-r,.0)])
        def trace(rr,x):
            arc=np.stack([np.full_like(a,x),np.cos(a)*rr,spring+np.sin(a)*rr],axis=-1)
            return np.vstack([vec(x,rr,0),arc,vec(x,-rr,0)])
        profiles=[(0,0),(.0,depth*.831),(.136,depth),(1.,depth),(1.14,.827*depth),(1.14,.0)]
        strip=np.array([trace(r+thick*du,-x) for du,x in profiles])
        m.grid(mat,strip,col)
def walnut(m,p,w,h,lower=False,secondary=False):
    r=w*.5;spring=h-r
    heart='683f31' if lower else '552e27'
    with m.at(p):
        m.box('Wood',vec(.026,.0,spring*.5),(.198,w,spring),'412b24')
        m.disc('Wood',vec(-.072,0,spring),r,'4c302b',-X,n=56)
        arch(m,vec(-.056,.0,0),w,h,.094,.073,'Wood','774633')
        for s in (-1.,1.):
            m.bevel('Wood',vec(-.129,s*(r-.073),spring*.5),(.131,.142,spring),.015,heart)
        m.bevel('Wood',vec(-.142,.0,spring*.5),(.107,.093,spring),.018,'653427')
        m.box('Timber',vec(-.122,0,spring-.031),(.137,w,.099),'613b28')
        m.box('Wood',vec(-.128,0,.076),(.112,w,.146),'694538')
        for j in (-1.,1.):
            y=j*r*.482;wide=.783*r;h1=(spring-.29)*.5
            for l in (0,1):
                mid=.124+h1*(l+.5)+.057*l
                c=vec(-.103,y,mid)
                if lower:
                    m.bevel('Wood',c,(.076,wide-.02,h1-.077),.031,'a75f33')
                    m.bevel('Wood',c-X*.048,(.083,wide-.142,h1-.198),.039,'b97e4e')
                    for k in range(4):
                        m.box('Timber',c-X*.092+Y*((k-1.5)*wide*.193),(.024,.012,h1-.165),'512e22')
                else:
                    m.box('Orsi',c,(.075,wide-.019,h1),'352c26ec' if not secondary else '362b22a2')
                    n=3 if secondary else 2
                    for v in range(1,n):
                        m.box('Wood',c-Y*(wide*(v/n-.5))-X*.056,(.047,.039,h1),'5f402d')
                    for v in range(1,4):
                        m.box('Wood',c+Z*(h1*(v/4-.5))-X*.054,(.046,wide,.035),'623e2f')
            if not lower and not secondary:
                arch(m,vec(-.148,y,.132),wide-.022,spring-.121,.074,.043,'Wood','854933',24)
            m.box('Wood',vec(-.157,y,.154+h1),(.08,wide+.047,.071),heart)
            if lower:
                m.hoop('Lustre',vec(-.25,.13*j,1.21),.071,.014,'a07b38',axis=X,n=16,sides=5)
                m.ball('Lustre',vec(-.223,.13*j,1.276),(.062,.041,.041),'c6a562',n=11)
        # Round fanlight, individual radial leaded cells. Warm stained glass catches the light.
        center=Z*spring-.119*X
        rng=seed('Orsi')
        palette=['c48746','f5deb6','81acc2','70aca2','d9bb76','a74d2a','598890','975347','809b74']
        for t in range(2 if secondary else 3):
            N=(6,12,18)[t];step=.41 if secondary else .285
            d=.052+step*t
            for i in range(N):
                p0=(i+.054)*pi/N;p1=(i+.946)*pi/N
                a=samples(3,p0,p1)
                q=arr([center+w0*r*(np.cos(a)[:,None]*Y+np.sin(a)[:,None]*Z) for w0 in [d,d+step*.945]])
                color=opacity(tone(rng.choice(palette),.831 if not secondary else .567),.722 if not secondary else .338)
                m.grid('Orsi',q,color,n=-X)
                m.pipe('Timber',q[1]-X*.035,.019,heart,n=5)
                if t==2 and not secondary:
                    mid=np.mean(q,axis=(0,1))-.046*X
                    m.pipe('Wood',[q[0,0]-.034*X,mid,q[0,-1]-.034*X],.016,'775132',n=4)
                    m.pipe('Wood',[q[-1,0]-.034*X,mid,q[-1,-1]-.034*X],.014,'71432c',n=4)
        for i in range(7):
            a=i*pi/6.
            m.tube('Wood',center-X*.059,center-X*.059+r*(Y*cos(a)+Z*sin(a)),.025,'643926',n=6)
def fenestrae():
    for name,w,h,typ in [('ShahNeshin',2.03,3.872,1),('FerdowsSash',1.145,2.634,2),('EastLight',1.215,2.17,3),('FrontDoors',1.683,2.718,0)]:
        m=Mesh(name)
        walnut(m,O,w,h,lower=typ==0,secondary=typ>1)
        arch(m,vec(-.099,.0,-.074),w+.18,h+.164,.158,.145 if typ<2 else .087,'Plaster',cream,n=41)
        m.bevel('Stone',vec(-.293,.0,-.071),(.691,w+.58,.152),.027,'cbc0ae')
        m.box('Plaster',vec(-.193,.0,-.171),(.386,w+.41,.091),'f0ebdd')
        if typ==1:
            arch(m,vec(-.192,0,-.074),w+.486,h+.313,.103,.187,'Gach',cream,n=42)
            floret(m,vec(-.31,.0,h+.384),.138,12)
        if typ!=0:
            for y in (-w*.378,w*.378):
                m.bevel('Plaster',vec(-.28,y,-.268),(.418,.195,.29),.041,alabaster)
        m.save()
def compile():
    sculpt();fenestrae()
if __name__=='__main__':compile()
