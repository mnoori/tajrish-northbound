"""Wardrobe and weighted driving poses for the couriers. Unit metre.
Rig constants and the moving meshes are a pair, see Saddle.ush.
"""
from Peyk import *

TWILL='MotoDenim'; JACKET='MotoShell'; TRIM='MotoCuff'
RENDS=[
    ('Peyk','f7c234','a17019','153551','1f2d3d','171822','ffe9c8','da5928'),
    ('Sadaf','184a53','123d3c','9dcaba','42414a','67321d','742826','ead3a4'),
    ('Karaj','512e2a','332224','402222','344362','443326','271e21','b78143'),
    ('Anar','325a90','2d4663','624238','1a2024','39373c','e2e4da','19232d')]
def tag(c,i):
    c=tint(c).copy()
    c[...,3]=round(255*i)
    return c

def helm(m,small,base,jewel):
    # Full face shell centred on the rider's neck pivot.
    prof=[(-.06,.092,.102,.02,0),(-.05,.161,.133,.04,0),(-.003,.186,.142,.029,0),(.074,.189,.147,.016,0),(.132,.181,.145,.008,0),(.185,.165,.137,.004,0),(.218,.141,.122,-.004,0),(.249,.104,.091,-.008,0),(.269,.058,.057,-.012,0),(.274,0.,0.,-.013,0)]
    m.lathe('Car',O,prof,base,48,e=.811)
    m.lathe('Rubber',O,[(-.066,.134,.113,.036,0),(-.063,.146,.123,.039,0),(-.054,.162,.135,.04,0),(-.042,.168,.137,.037,0)],'1b1b1f',38,e=.798)
    for s in pair(m):
        # Two fasteners above the ear and a split band following the curved back.
        for j in range(2):
            rr=.008+j*.027
            pts=curve([(-.175,0,.054+rr),(-.147,.093,.063+rr),(-.096,.138,.08+rr),(-.014,.148,.107+rr),(.059,.149,.143+rr)],20)
            m.pipe('Car',pts,.008 if not j else .0031,jewel,7)
        m.ball('Rubber',(.052,.149,.114),(.037,.008,.042),INK,n=16,e=.82)
        bright(m,(.053,.149,.116),(.053,.159,.116),.029,'6a6963',18)
        end(m,(.053,.157,.116),(.053,.166,.116),.015,BLACK,8)
        end(m,(.053,.165,.116),(.053,.167,.116),.008,AL,6)
        pts=curve([(-.154,.001,.199),(-.135,.058,.204),(-.092,.084,.221),(-.031,.087,.234),(.08,.075,.22),(.132,.067,.19)],18)
        m.pipe('Car',pts,.009,jewel,8)
        m.bevel('Rubber',(.11,.041,.214),(.067,.03,.014),.006,INK,(8,-32,8))
        m.bevel('Car',(.105,.042,.22),(.039,.016,.009),.004,base,(8,-32,8))
        m.ball('Rubber',(.19,.044,.014),(.034,.015,.007),INK,(-24,12,0),n=12)
    # Double-curvature mirrored visor with internal gasket and small lower tab.
    y=samples(32,-1.384,1.384)
    g=np.cos(y)
    grid=arr([np.stack([.05+r*np.cos(y),w*np.sin(y),z+g*dz],axis=1) for z,dz,r,w in [
        (.066,-.031,.168,.151),(.07,-.028,.177,.157),(.099,-.006,.178,.161),(.127,.012,.165,.161),(.143,.019,.154,.154),(.146,.023,.141,.151)]])
    m.grid('DarkGlass',grid,'2a3c42' if small else '283442')
    for p in (grid[0],grid[-1]):m.pipe('Rubber',p,.007,INK,8)
    m.pipe('Chrome',grid[1],.002,'475353',6)
    m.bevel('Rubber',(.227,-.02,.038),(.015,.036,.014),.005,'202323')
    m.bevel('Rubber',(.216,0,.006),(.017,.067,.027),.007,'2a2727',(0,10,0))
    for i in range(4):m.box('Metal',(.226,-.021+i*.014,.007),(.004,.007,.017),INK,(0,10,0))
    m.bevel('Metal',(-.162,0,.119),(.018,.073,.036),.008,'c5bba9',(0,4,0))
    for i in range(6):
        m.box('Solid',(-.173,-.019+i*.008,.119),(.002,.003,.018),BLACK)
    m.pipe('Rubber',[(-.131,-.113,.17),(-.167,-.061,.168),(-.173,0,.163),(-.167,.061,.168),(-.131,.113,.17)],.009,INK,6)
def boot(m,c):
    # Sole 78 mm below ankle. The ball of the foot rests over the tread.
    def ring(profile,col):
        m.lathe(TRIM,O,profile,tag(col,1.),24,e=.736)
    ring([(-.072,.136,.049,.059,0),(-.078,.148,.057,.058,0),(-.071,.152,.061,.058,0),(-.049,.153,.063,.058,0),(-.045,.143,.057,.058,0)],'222127')
    ring([(-.054,.155,.064,.059,0),(-.047,.157,.064,.059,0),(-.039,.157,.063,.059,0)],'cfbc97')
    ring([(-.039,.155,.063,.057,0),(-.015,.154,.063,.055,0),(.006,.139,.059,.044,0),(.016,.124,.054,.036,0),(.022,.092,.05,.021,0),(.041,.071,.048,.007,0),(.084,.062,.044,.004,0),(.086,.0,.0,.0,0)],c)
    ring([(.059,.067,.05,.003,0),(.071,.068,.051,.003,0),(.077,.061,.047,.003,0)],'2a2521')
    for i in range(5):
        p=vec(.106-i*.014,0,.024+i*.0053)
        m.pipe(TRIM,[p-Y*.04-Z*.016,p+Z*.002,p+Y*.04-Z*.016],.0031,tag('ac9476',1.),5)
        m.box(TRIM,(.04*i-.008,0,-.077),(.017,.104,.004),tag('141417',1.))
    m.box(TRIM,(-.093,0,.017),(.011,.018,.102),tag('373439',1.),(0,-7,0))
    for k in (1,-1):
        pts=curve([(-.091,.016,.014),(-.036,.054,.011),(.04,.062,-.012),(.148,.05,-.007),(.206,.01,-.018)],12)
        m.pipe(TRIM,pts*vec(1,k,1),.002,tag('956b46',1.),5)
def glove(m):
    # Arm-mesh alpha .12 is the exact grip transform.
    def v(c):return tag(c,.12)
    m.ball(TRIM,(-.008,0,.022),(.055,.049,.032),v('1d1f23'),n=18,e=.766)
    for j in range(4):
        y=(j-1.5)*.021
        pts=curve([(-.012,y,.045),(.023,y,.04),(.037,y,.013),(.029,y,-.012),(.011,y,-.026)],8)
        m.pipe(TRIM,pts,np.linspace(.013,.009,len(pts)),v('292626'),n=7,caps=True)
        m.ball(TRIM,(.016,y,.048),(.017,.01,.009),v('403c3c'),n=10)
    m.pipe(TRIM,[(-.046,-.016,.028),(-.026,-.05,.018),(-.009,-.043,-.008),(.009,-.029,-.019)],.016,v('2d2522'),n=9)
    m.ball(TRIM,(-.009,0,.047),(.021,.04,.011),v('3b3a3e'),n=14,e=.61)
    for i in (-1,1):
        m.box(TRIM,(-.009,.009*i,.056),(.038,.005,.005),v('5d5956'))

def sweep(m,way,radius,tags,mat,col,key,n=47,around=22,arms=False):
    """Parallel transport at the elbow and knee keeps the cloth's grain continuous."""
    way=arr(way);q=np.r_[0.,np.cumsum(dist(np.diff(way,axis=0)))]
    u=np.linspace(0.,q[-1],n)
    centers=PCH(q,way)(u)
    radii=PCH(q,radius)(u)
    bind=PCH(q,tags)(u)
    x=unit(np.gradient(centers,axis=0));y=unit(np.cross(x,Y));z=np.cross(x,y)
    theta=samples(around)
    g=smooth((u-u[0])/.04)*smooth((u[-1]-u)/.05)
    S,T=np.meshgrid(theta,u)
    R=radii[:,None]
    # Short, compressed folds near each joint, longer falling out toward the hem.
    J=q[len(q)//2]
    fold=np.exp(-((u-J)/.122)**2)
    scale=.42+.65*fold+.53*np.exp(-((u-u[-1]+.053)/.094)**2)
    rho=.0061*np.sin(T*83+S*2+1.31*np.cos(S*3+T*25)+key)+.0038*np.sin(T*151-3*S+.92*np.sin(T*31)+key)
    rho+=.0023*np.sin(S*7+1.84*np.cos(T*16))
    mask=R+rho*g[:,None]*scale[:,None]
    p=centers[:,None]+(np.cos(S)[...,None]*y[:,None]+np.sin(S)[...,None]*z[:,None])*mask[...,None]
    uv=np.stack([S*.073,T],axis=2)
    val=1.+np.minimum(0.,rho*24)+.029*np.sin(S*4.0+T*15)
    dye=tint(col)[None,None]*np.concatenate((np.broadcast_to(val[...,None],(*val.shape,3)),np.zeros_like(val[...,None])),axis=2)
    dye[:,:,3]=255.*bind[:,None]
    dp=np.gradient(p,axis=1);dp[:,0]=dp[:,-1]=p[:,1]-p[:,-2]
    normal=unit(np.cross(dp,np.gradient(p,axis=0)))
    m.grid(mat,p,dye,uv,normal)
    shades=tag(tone(col,.66),0.)
    cols=np.broadcast_to(shades,(len(p),4)).copy()
    cols[:,3]=bind*255
    i=3*around//4
    for edge in (i,i+1):
        m.pipe(mat,p[:,edge]+normal[:,edge]*.00084,.00117,cols,4)
    # Reflective trim just above the cuff of the sleeve.
    if arms:
        for j in (n-11,n-10):
            m.pipe(TRIM,p[j]+normal[j]*.001,.0027,tag('dedaca',bind[j]),5,closed=True)
    return p,normal,bind
def leggings(m,small,blue,leather):
    for s in pair(m):
        hip=vec(-.224,.108,.891)
        knee=vec(.181,.159,.672) if small else vec(.171,.226,.653)
        ankle=vec(-.036,.137,.311) if small else vec(-.105,.221,.341)
        path=[hip-vec(.081,.026,-.027),hip,lerp(hip,knee,.46),lerp(hip,knee,.83),knee,lerp(knee,ankle,.159),lerp(knee,ankle,.43),lerp(knee,ankle,.76),ankle+Z*.031,ankle+Z*.016]
        radii=[.072,.109,.102,.089,.083,.08,.081,.063,.069,.068]
        tags=[.219,.22,.227,.249,.514,.754,.783,.805,.808,.826]
        p,n,bind=sweep(m,path,radii,tags,TWILL,blue,s*9,n=56,around=24)
        for i in (-1,-3):m.pipe(TWILL,p[i],.00232,tag(tone(blue,.74),bind[i]),6,closed=True)
        with m.at(ankle):boot(m,leather)
    m.ball(TWILL,(-.249,0.,.894),(.159,.177,.113),tag(blue,.0),n=28,e=.76)

def shoulders(m,small,main,shade,stripe,id,player=False):
    shell=[(.886,.15,.189,-.237,0),(.90,.164,.198,-.232,0),(.964,.157,.201,-.225,0),(1.013,.138,.181,-.207,0),(1.067,.148,.187,-.189,0),(1.185,.157,.208,-.146,0),(1.265,.141,.221,-.128,0),(1.322,.116,.199,-.108,0),(1.36,.096,.129,-.098,0),(1.381,.071,.087,-.095,0)]
    interp=PCH([a[0] for a in shell],[a[1:4] for a in shell])
    heights=np.linspace(.886,1.381,52)
    rx,ry,cx=interp(heights).T
    theta=samples(48)
    a,z=np.meshgrid(theta,heights)
    fold=.0091*np.sin(a*3.0+z*66+1.68*np.sin(z*27-2*a))+.0052*np.sin(6*a-22*z+sin(id+2))+.0036*np.sin(7*a+121*z+1.84*np.cos(3*a))
    fold*=.56+.48*np.cos((z-.991)*9.)
    q=spow(np.cos(a),.84)
    p=np.stack([cx[:,None]+(rx[:,None]+fold)*q,(ry[:,None]+fold)*spow(np.sin(a),.84),z],axis=2)
    dye=tint(main)*(1.+np.minimum(0.,19.*fold))[...,None]
    dye[:,:,3]=0
    uv=np.stack([a*.18,z],axis=2)
    dp=np.gradient(p,axis=1);dp[:,0]=dp[:,-1]=p[:,1]-p[:,-2]
    nr=unit(np.cross(dp,np.gradient(p,axis=0)))
    m.grid(JACKET,p,dye,uv,nr)
    for j in (1,2,44,45):
        m.pipe(TRIM,p[j]+nr[j]*.001,.005,tag(shade if j<10 else stripe,0),6,closed=True)
    for k in (7,17,31,41):
        m.pipe(JACKET,p[:,k]+nr[:,k]*.001,.0022,tag(shade,0),5)
    # Collar, elasticated lower hem, raised zip, shoulder yoke, chest tabs and hood.
    m.lathe(JACKET,O,[(1.306,.094,.101,-.092,0),(1.35,.112,.112,-.088,0),(1.419,.089,.099,-.081,0),(1.438,.083,.081,-.079,0),(1.441,0.,0.,-.079,0)],tag(shade,0),32)
    # On the playable jacket the elastic finishes just inside the chin piece.
    top=1.413 if player else 1.487
    m.lathe(TRIM,O,[(1.367,.075,.076,-.082,0),(top-.018,.066,.071,-.072,0),(top,.074,.077,-.071,0)],tag('28232a',0),18)
    m.lathe(JACKET,O,[(.854,.150,.179,-.235,0),(.865,.164,.193,-.237,0),(.901,.168,.204,-.234,0),(.912,.159,.191,-.23,0)],tag(shade,0),32,e=.84)
    m.pipe(TRIM,p[:,0]+X*.002,.0098,tag(shade,0),7)
    m.pipe(TRIM,p[:,0]+X*.009,.0035,tag('e1d5bc',0),5)
    m.bevel(TRIM,p[-8,0]+X*.014,(.009,.013,.032),.003,tag('c5b999',0))
    for s in pair(m):
        u=6
        m.pipe(TRIM,p[6:26,u]+nr[6:26,u]*.002,.006,tag(shade,0),7)
    if id!=2:
        path=curve([(-.101,-.126,1.324),(-.213,-.141,1.304),(-.265,-.11,1.25),(-.294,0.,1.222),(-.265,.11,1.251),(-.213,.141,1.309),(-.101,.126,1.324)],29)
        m.pipe(JACKET,path,.051,tag(main,0),12)
        m.pipe(JACKET,path+Z*.047,.007,tag(shade,0),6)
        m.pipe(JACKET,path-X*.045,.005,tag(stripe,0),6)
    else:
        # Maroon jacket with subdued inset along the back.
        m.pipe(TRIM,p[34][17:32]+nr[34][17:32]*.002,.006,tag(stripe,0),7)
    for s in pair(m):
        hand=vec(.264,.323,1.045)-Z*(.022 if small else .0)
        wrist=hand+vec(-.076,-.022,.028)
        shoulder=vec(-.116,.206,1.263)
        elbow=vec(-.07,.302,1.004)
        start=shoulder+vec(-.017,-.07,.059)
        path=[start,shoulder,lerp(shoulder,elbow,.38),lerp(shoulder,elbow,.74),elbow,
              lerp(elbow,wrist,.22),lerp(elbow,wrist,.49),lerp(elbow,wrist,.91),wrist]
        radii=[.05,.092,.082,.074,.073,.077,.071,.059,.054]
        tags=[.0,.0,.008,.018,.043,.059,.092,.117,.12]
        sweep(m,path,radii,tags,JACKET,main,s*3,around=20,arms=True)
        m.ball(JACKET,shoulder,(.097,.089,.09),tag(main,0.),n=20)
        end(m,wrist-X*.012,wrist+X*.042,.054,tag(shade,.12),16,TRIM,.044)
        with m.at(hand,21):glove(m)
    m.bevel(TRIM,(.012,-.092,1.193),(.011,.068,.034),.004,tag(stripe,0),(-16,1,0))
    for i in range(3):
        m.box(TRIM,(.022+i*.002,-.10+i*.012,1.194),(.004,.005,.016),tag(BONE,0),(-16,17,0))

def tuck(m,small):
    # Keep the seat of the trousers under the jacket and leave enough
    # ease in the outside of the thigh at the side split.
    for p,n,uv,c,f in m.sections[TWILL]:
        z=p[:,2]-.022*small
        weight=smooth((z-.802)/.071)
        if weight.max()<.001:continue
        centre=np.stack([-.239+.376*np.maximum(z-.89,.0),z*.0],axis=1)
        r=p[:,:2]-centre
        radius=np.maximum(.001,(np.abs(r/vec(.131,.159))**2.25).sum(axis=1)**(1./2.25))
        points=1.-weight*(1.-1./np.maximum(1.,radius))
        p[:,:2]=centre+r*points[:,None]
        p[:,2]-=.011*smooth((z-.849)/.092)
        fresh=normals3(p,f)
        n[:]=unit(n+weight[:,None]*fresh)
def buildRiders():
    for i,(id,main,shade,stripe,blue,leather,base,jewel) in enumerate(RENDS):
        small=i%2
        m=Mesh(id+'Rider')
        with m.at((0.,0.,.022*small)):
            leggings(m,small,blue,leather)
            shoulders(m,small,main,shade,stripe,i)
        tuck(m,small)
        count=m.save()
        m=Mesh(id+'Helmet')
        helm(m,small,base,jewel)
        print(id,count,m.save())
if __name__=='__main__':buildRiders()
