"""بساط • a little second business on the pavement outside Tajrish post office.
Hanging shawls share a shaped brass rail. Free fibre ends carry squared length
in alpha to flutter about the fixed fold. Clothes, prices and shop are fiction.
"""
from Pishtaz import *
import Levels
from Fanous import access
from scipy.interpolate import CubicSpline
A='SilkRack'
WOOL=['af4134','245059','ba9143','f1e5ca','213970','697f63','ce7350','2d2727',
      '8d3151','69999e','c9b191','776583','3b494c','b3362d','436b7b','b79041']
SPICE=['efe1bc','c09d58','d0b595','592831','dd8c59','dfa46d','8a2b37','dfa974']
def wool(c,key=.0):return opacity(c,key)
def front(m,x,y,z):return level(*m.point((x,y,.0))[:2])+z
def iron(m,a,b,r=.0125,c='837c73',n=7):detail(m,a,b,c,r,LED,n)
def feet(m,x,y):
    h=front(m,x,y,0.)
    iron(m,(x,y,h+.041),(x,y,h+.131),.014,IRON)
    m.tube('Rubber',(x,y-.016,h+.041),(x,y+.016,h+.041),.043,'201e1e',n=12)
    iron(m,(x,y-.019,h+.041),(x,y+.019,h+.041),.019,AL,10)
    return h
def path(m,p,c,r=.008):m.pipe(LED,p,r,c,7)
def caster(m,w,d,h):
    for s in (-1,1):
        y=w*.5*s
        z=front(m,0,y,.104)
        a,b=feet(m,-.5*d,y),feet(m,.5*d,y)
        iron(m,(-.5*d,y,a+.117),(.5*d,y,b+.117),.018)
        iron(m,(0,y,z),(0,y,h+.047),.017,AL,11)
        for k in (-1,1):
            iron(m,(.5*d*k,y,z),(0,y,z+.24),.008,BROWN)
        for height in (.3,h-.3,h):
            iron(m,(0.,y,height-.039),(0.,y,height+.038),.022,IRON,11)
    for height in (.263,h):iron(m,(0,-w*.5-.037,height),(0,w*.5+.037,height),.017,AL,10)
def cloth(m,y,z,w,h,j,key,palette,rng,full):
    # The hanger is fixed, the selvedges and the two sides of the fold are independent.
    m.hoop(LED,vec(0.,y,z+.014),.038,.0034,axis=Y,c='b1a068',n=16,sides=5,arc=(.12,pi*1.667))
    path(m,[(.021,y,z+.024),(.0,y,z-.053),(.0,y-w*.433,z-.094),(.0,y+w*.433,z-.094),(.0,y,z-.053)],'b3a589',.0041)
    z-=.094
    colour=WOOL[palette%len(WOOL)]
    alt=SPICE[(palette+1)%len(SPICE)]
    bend=rng.uniform(-.013,.013)
    for side in (1,-1):
        length=h if side==1 else h*rng.uniform(.69,.932)
        angle=rng.uniform(.0,tau)
        u=np.linspace(-1.,1.,19 if full else 8)
        t=np.r_[.0,.008,.018,.029,.042,np.linspace(.06,1.,22 if full else 8)]
        u0,v=np.meshgrid(u,t)
        col=tint(colour)
        # Extra thickness at the curved ridge, alternating flat and crimped selvages.
        wave=.62*np.sin(u0*6.4+angle+.872*v)+.379*np.sin(u0*9.5+v*4.+angle)
        fall=np.sqrt(smooth(v/.042))
        x=side*(.027*fall+.004)*(.82+.767*v)+.021*wave*(.36+fall)+.012*v*np.cos(v*6.76+key)
        yy=y+u0*w*(.356+.151*fall-.023*v)+v*bend
        zz=z-v*length+(.016*np.cos(11.*v+key)+.017*np.sin(u0*2.3+angle))*v*v
        p=np.stack([x,yy,zz],axis=2)
        base=(.873+.103*wave+.064*fall-.27*(1.-fall))[...,None]
        c=base*col[None,None,:]
        c[:,:,3]=255.*v*v*.51
        uv=np.stack([u0*.5+.5+2*(j+2),v],axis=2)
        # Hems vary by weave. UV islands select the corresponding original herringbone or rosette.
        m.grid(A,p,c,uv,flip=side>0)
        if not full:continue
        for i in (-1,0):
            dye=np.repeat(tint(alt)[None],len(t),0)
            dye[:,3]=t*t*131
            m.pipe(A,p[:,i],.0015,dye,4)
        for j0 in (1,2,3):
            pp=p[-j0]+X*.001*side
            m.pipe(A,pp,.0027,wool(alt,t[-j0]**2*.51),5)
        for point in p[-1][::2]:
            twist=rng.uniform(-.005,.005)
            size=rng.uniform(.042,.066)
            m.pipe(A,[point,point+vec(twist,-.002,-.023),point+vec(twist*1.6,.003,-size)],.0018,wool(alt,.51),4)
def shawls(m,rng,full):
    w=2.162
    h=front(m,0.,0.,1.913)
    caster(m,w,.571,h)
    count=14
    names=[3,9,5,1,11,6,2,7,0,4,12,15,10,13]
    for j in range(count):
        r=seed('shawl'+str(j))
        y=(w-.137)*(j+.5-count*.5)/count
        cloth(m,y,h,.147,r.uniform(1.03,1.329),j%5,j*1.837,names[j],r,full)
    for s in (-1,1):
        m.ball(LED,(0.,w*.5*s,h+.041),.027,AL,n=10)
    # Clip-on price card on the outside post.
    for y in (-.235,.235):iron(m,(0,y,h),(.0,y,h+.208),.0068,IRON)
    m.box('Cabinet',(.017,0.,h+.18),(.02,.682,.255),'eee2bf')
    m.box(LED,(.033,0.,h+.117),(.007,.583,.008),'a33826')
    tiny(m,'شال و روسری',(.035,.0,h+.206),.584,.137,'8e241c',861)
    m.box(LED,(.0,.12,h+.299),(.081,.049,.05),'332923')

def glove(m,c,w,full):
    # Curved knitted mittens hang by their ribbed cuffs.
    rows=[(.002,.021,.036),(.042,.022,.04),(.091,.025,.041),(.132,.033,.044),(.195,.024,.047),(.225,.019,.046)]
    m.lathe(A,O,rows,wool(c,.05),10 if full else 7,e=.71)
    m.ball(A,(.017,-.043,.098),(.023,.022,.061),wool(c,.05),(0,0,-29),n=9)
    for j in range(4):
        y=(j-1.5)*.019
        l=[.054,.081,.089,.076][j]
        m.ball(A,(.002,y,-l*.266),(.016,.011,l*.682),wool(c,.057),(0,-7,4*(j-2)),n=8 if full else 6,e=.72)
    m.bevel(A,(.0,.0,.207),(.053,.103,.055),.012,wool(w))
    if full:
        for j in range(7):m.box(A,(.028,.012*(j-3),.209),(.004,.004,.039),wool(tone(w,.762)))
        m.box('Cabinet',(.03,0.,.15),(.003,.056,.043),'dfddce')
        m.box('Solid',(.032,0.,.151),(.002,.04,.017),'353435')
def pairSocks(m,c,j,full):
    # Thick heel, overlocked toes, a paper brand band and reinforced cuffs.
    p=[(.0,.0,.271),(.0,.0,.209),(.0,.0,.116),(.0,-.001,.061),(.0,.003,.013),(.0,.016,-.003),(.0,.082,-.039),(.0,.122,-.048)]
    r=[.041,.039,.042,.034,.037,.036,.034,.025]
    with m.at(s=(.58,1.,1.)):
        m.pipe(A,p,r,wool(c,.078),8 if full else 6,caps=True)
        m.ball(A,(0.,.122,-.048),(.032,.037,.028),wool(WOOL[(j+7)%16],.084),n=8)
    for i in range(2):m.box(A,(.0,0.,.237+i*.017),(.046,.079,.007),wool(CREAM))
    m.bevel('Cabinet',(.001,.0,.183),(.051,.094,.069),.011,tone('e8e1c3',.96))
    m.box(MAT,(.028,.0,.183),(.004,.076,.021),'23515a')
    if full:
        for i in range(5):
            m.box(MAT,(.031,.009*(i-2),.152),(.002,.006,.008),'8c7568')
def gloves(m,rng,full):
    h=front(m,.0,.0,2.316)
    w=1.697
    for s in (-1,1):
        y=s*w*.5
        a=feet(m,-.14,y);b=feet(m,.147,y)
        iron(m,(.0,y,a+.106),(.0,y,h+.049),.017,AL)
        iron(m,(-.147,y,a+.114),(.147,y,b+.114),.019,AL)
    for a in np.arange(.39,h-.12,.123):
        iron(m,(.0,-w*.5,a),(.0,w*.5,a),.003,'6c6563',5)
    for j in np.arange(-w*.5,w*.5,.144):iron(m,(0.,j,.39),(.0,j,h-.214),.003,'6c6563',4)
    for row in range(5):
        z=h-.174-.389*row
        iron(m,(.0,-w*.511,z),(.0,w*.511,z),.013,IRON,7)
        n=11 if row<2 else 9
        for i in range(n):
            y=(i+.5-n*.5)*(w-.081)/n
            iron(m,(.0,y,z),(.189,y,z),.0049,AL)
            col=rng.choice(['9e2d26','e4d4be','416570','342d2c','24353f','a0a098','cbb592','363333','39302c','604b3c'])
            with m.at((.14,y,z-(.24 if row<2 else .274)),(rng.uniform(-11.,11.),0.,rng.uniform(-4.,4.))):
                if row<2:glove(m,col,tone(col,.68),full)
                else:pairSocks(m,col,row+i,full)
            m.box('Cabinet',(.133,y,z-.009),(.054,.014,.051),'413833')
    m.box(LED,(.021,.0,h+.011),(.051,w+.153,.243),'173943')
    tiny(m,'جوراب و دستکش',(.053,.0,h+.002),1.462,.178,'ffeeb4',791,'White')

def roof(m,w,h,rng,full):
    # Light blue canvas canopy on two articulated arms. Valleys between ribs.
    n=max(4,round(w/1.15))
    c='163a48'
    for j in range(n):
        u=np.linspace(-.5,.5,24 if full else 9)
        v=np.linspace(.0,1.,18 if full else 7)
        x,y=np.meshgrid(u,v)
        step=w/n
        waves=.027*np.cos(5.*pi*x-.16)*y+.055*y**2
        drop=.42*y+.027*np.cos(x*pi)*np.sin(pi*y)+.057*np.cos(pi*x)+waves
        q=np.stack([.243+2.087*y,step*(x+j+.5-.5*n),h-drop],axis=2)
        dye=tint(c)*(.91-.046*np.sin(x*5.*pi))[...,None]
        dye[:,:,3]=0.
        m.grid(A,q,dye,flip=True)
        for pts in (q[0],q[:,0],q[:,-1],q[-1]):
            m.pipe(A,pts,.011,wool('729999'),6)
        fr=q[-1]
        low=fr-Z*(.141+.048*(.5+.5*np.cos(u*6*pi)))[:,None]
        edge=arr([fr,.25*fr+.75*low,low])
        shade=np.repeat(tint(c)[None,None,:],len(edge),axis=0)
        shade=np.repeat(shade,len(u),axis=1)
        shade[0,:,3]=.0;shade[1,:,3]=18.;shade[2,:,3]=41.
        m.grid(A,edge,shade)
        m.pipe(A,low,.005,wool('eece81',.161),5)
    for s in (-1,1):
        y=w*.488*s
        iron(m,(.162,y,h-.061),(2.322,y,h-.514),.021,AL)
        iron(m,(.245,y,h-.94),(2.223,y,h-.534),.014)
        iron(m,(.229,y,h+.149),(.229,y,h-1.236),.024,IRON)
        m.box(LED,(.212,y,h-.361),(.221,.111,.711),'5a5b56')
    iron(m,(.303,-.51*w,h-.064),(.303,.51*w,h-.064),.059,IRON)
    iron(m,(2.312,-.5*w,h-.517),(2.312,.5*w,h-.517),.021,AL)
    for j in range(9):
        y=w*.109*(j-4)
        z=h-.589-rng.uniform(.0,.128)
        iron(m,(2.074,y,h-.412),(2.072,y,z),.005,IRON)
        m.tube('Rubber',(2.072,y,z+.006),(2.072,y,z-.068),.038,IRON,9)
        m.ball('Light',(2.072,y,z-.094),(.046,.046,.061),'ffda8f',n=10)
def folding(m,top,w,d):
    for s in (-1,1):
        y=s*w*.443
        for k in (-1,1):
            x=k*d*.417
            iron(m,(x,y,front(m,x,y,.022)),(-x,y,top-.037),.021)
            m.box('Rubber',(x,y,front(m,x,y,.027)),(.046,.064,.074),IRON)
            if s>0:m.box(LED,(x,0.,top-.062),(.058,w*.912,.062),'8d8d82')
        m.box(LED,(0,y,top-.039),(d*.937,.046,.043),'846b53')
        iron(m,(.0,y-.036,top-.448),(.0,y+.036,top-.448),.022,AL)
    m.box(WOOD,(.0,.0,top-.015),(d,w,.057),'694b35')
    m.bevel(A,(.0,.0,top+.007),(d+.026,w+.029,.033),.016,wool('78313e'))
    u=np.linspace(-w*.497,w*.497,66)
    z=top-.009
    edge=arr([np.stack([.5*d+.021+.011*v*np.sin(u*34.),u,z-v*(.332+.051*np.sin(u*5.))],axis=1) for v in (.0,.2,.8,.947,1.)])
    C=np.zeros((*edge.shape[:2],4))
    C[:,:,:3]=tint('84302f')[:3]
    C[:,:,3]=np.arange(5)[:,None]**2*1.4
    m.grid(A,edge,C,flip=True)
    for i in (2,3):m.pipe(A,edge[i],.006,wool('ecbd72',i*.021),5)
def folded(m,c,rng,full):
    # Model the turn and layered ends of a folded scarf rather than a rigid slab.
    w=rng.uniform(.137,.159)
    d=rng.uniform(.174,.197)
    phase=rng.uniform(.0,6.28)
    n=26 if full else 12
    u=samples(n)
    v=np.linspace(-w,w,11 if full else 6)
    a,b=np.meshgrid(u,v)
    for layer in range(3 if full else 1):
        h=.013 if full else .038
        z=.023*(layer-1) if full else .0
        length=d+rng.uniform(-.013,.013)
        xr=spow(np.cos(a),.397)
        yr=b
        zr=spow(np.sin(a),.713)
        x=length*xr+.003*np.cos(phase+36.*yr)+.005*np.sin(yr*17.91+phase)
        z0=z+h*zr+.003*np.sin(phase+19.*yr)+.003*np.cos(phase*.71+37.*x)+.002*np.sin(52.*x+27.*yr)
        p=np.stack([x,yr,z0],axis=-1)
        color=tint(wool(c))[None,None,:]*(.954+.073*zr[...,None]-.087*(1.-np.abs(xr[...,None])))
        color[:,:,:3]=np.clip(color[:,:,:3],0.,255.)
        m.grid(A,p,color,flip=True)
        for j in (0,-1):
            m.grid(A,[p[j],np.broadcast_to(p[j].mean(0),(len(u),3))],wool(tone(c,.72)))
            if full and j==0:m.pipe(A,p[j],.0019,wool(tone(c,.892)),5)
    if full:
        # Narrow paper strip holding a bundle shut.
        for j in (.047,.076):
            p=np.column_stack([length*spow(np.cos(u),.45),np.full(len(u),j),.041*spow(np.sin(u),.612)+.002*np.cos(phase+u)])
            m.pipe(A,p,.0024,wool('c6a477'),5)
def deliveries(m,rng,full):
    z=ground(m)
    for i in range(3):
        with m.at((.43*(i==1),-.56*(i==1),z+[.193,.173,.546][i]),[1.,-11.,6.][i]):
            w=.577-i*.029;h=.373-i*.039
            m.bevel('Cabinet',O,(.534,w,h),.009,['bf915e','b68d62','cd996a'][i])
            m.box('Cabinet',(0.,.0,.501*h),(.531,.072,.005),'daaa73')
            m.box('Cabinet',(.269,0.,0.),(.006,.072,h),'d6a267')
            for y in (-.13,.13):
                m.box('Solid',(.271,y,.027),(.004,.202,.146),'efe5ca')
                m.box('Solid',(.276,y,.061),(.002,.163,.012),'523629')
                if full:
                    for j in range(12):
                        m.box('Solid',(.274,y-.059+.009*j,.0),(.002,rng.uniform(.002,.007),.053),IRON)
            m.box('Solid',(0.,.5*w+.004,.0),(.335,.009,.132),'ae7948')
            with m.at((0.,.5*w+.009,.0),90.):
                tiny(m,'شال و روسری',(.01,0.,0.),.309,.085,'592b1e',771)
    # Insulated tea flask and enamel cap.
    with m.at((-.051,.034,z+.691)):
        m.lathe(LED,O,[(.0,.055),(.009,.064),(.217,.063),(.257,.053),(.277,.04)],'296464',18)
        for dz in (.011,.219,.251):m.hoop('Metal',(0.,0.,dz),.063 if dz<.23 else .052,.005,AL,n=16,sides=5)
        m.tube('Metal',(0.,0.,.263),(0.,0.,.307),.046,'aaa99c',14)
        m.pipe('Rubber',[(.0,.046,.224),(.0,.09,.23),(.0,.106,.204),(.0,.103,.107),(.0,.086,.072),(.0,.046,.068)],.011,IRON,8)
        m.tube(LED,(.139,0.,0),(.139,0.,.063),.041,'f7e8d1',14)
        m.disc(MAT,(.139,0.,.064),.036,'733719',Z,14)
        m.hoop('Metal',(.139,.046,.037),.024,.006,CREAM,X,14,5)

def counter(m,rng,full):
    top=front(m,.0,.0,.784)
    w=2.316
    folding(m,top,w,.843)
    # Folded bales, tied pairs of socks, striped cap and an open tea glass.
    for j in range(6):
        count=rng.randint(3,6)
        y=-.875+.348*j
        for i in range(count):
            col=WOOL[(i+3*j+16)%16]
            with m.at((-.159+rng.uniform(-.035,.035),y,top+.062+.073*i),rng.uniform(-6,5)):
                folded(m,col,seed('wrapped %d %d'%(j,i)),full)
        for k in range(3):
            with m.at((.212,y+.1*(k-1),top+.073),rng.uniform(-3.,3.)):
                col=WOOL[(j*7+k)%len(WOOL)]
                m.tube(A,(-.136,0.,0.),(.143,0.,0.),.052,wool(col),12)
                m.tube('Cabinet',(-.039,.0,.0),(.046,.0,.0),.053,wool('cfc3a0'),12)
                m.hoop(A,(.142,.0,.0),.034,.009,wool(tone(col,.841)),X,13,6)
    m.bevel('Cabinet',(.39,.05,top+.126),(.031,.442,.226),.009,'f8edc8',(0,13,0))
    with m.at((.39,.05,top+.126),(0,13,0)):
        tiny(m,'سه جفت',(.018,.0,.052),.415,.081,'6e1d19')
        tiny(m,'صد تومن',(.018,.0,-.038),.41,.073,'222123')
def junctionBox(m,rng):
    # Street-side cabinet with opposing pressed louvers and a separate footing.
    z=ground(m)
    m.box('Cement',(0.,0.,z+.007),(.599,.913,.322),'d9d7c5')
    m.bevel(LED,(0.,.0,z+.756),(.465,.814,1.264),.027,'989a94',steps=2)
    m.box('Rubber',(0.,0.,z+1.372),(.478,.829,.041),'3f4c51')
    m.bevel('Metal',(.0,0.,z+1.414),(.529,.88,.058),.013,'b7b6b1')
    for s in (-1,1):
        with m.at((.235*s,0.,z+.716),0 if s>0 else 180):
            m.box('Rubber',(.0,.0,.0),(.019,.775,1.135),'383936')
            m.bevel(LED,(.011,.0,0.),(.046,.76,1.117),.012,'b1b3ae')
            for i in range(12):
                h=.478-i*.031 if i<6 else -.101-i*.032
                for y in (-.186,.186):
                    m.box('Rubber',(.036,y,h),(.008,.286,.019),'373838')
                    m.box(LED,(.044,y,h+.009),(.022,.291,.021),'9c9e9d',(0,-22,0))
            for dz in (-.296,.275):m.box(LED,(.043,.369,dz),(.028,.035,.114),'78756d')
            m.box(LED,(.046,-.326,.003),(.032,.044,.142),'484846')
            detail(m,(.041,-.33,.054),(.066,-.33,.054),AL,.014)
            m.box(LED,(.04,.0,.14),(.016,.291,.141),'22476d')
            tiny(m,'منطقه ۱',(.056,.0,.146),.241,.081,'fffbdf',780)
            with m.at((.041,.181,-.1),(0,0,-4)):
                m.box('Solid',(.0,0.,0.),(.003,.167,.094),'f1dfbd')
                tiny(m,'باربری',(.003,.0,.0),.152,.057,'651f17',835)
            for j in range(7):
                y=rng.uniform(-.199,.231);t=rng.uniform(-.251,.047)
                m.box('Solid',(.038,y,t),(.002,rng.uniform(.019,.052),rng.uniform(.012,.041)),rng.choice(['938679','e3d7bc','c7c2ab']),(0,0,rng.uniform(-25,25)))
def lay(m,scene,full):
    # The open side street leaves the tactile strip along Valiasr clear.
    with m.at((-8.584,B,0.),90.):
        roof(m,5.12,4.176,seed('October awning'),full)
    for fn,x,y,a,extent in [(deliveries,-10.261,B+.961,82.,(.793,.769)),(shawls,-4.329,B+1.68,62.,(.37,1.114)),
        (gloves,-7.346,B+.745,90.,(.219,.934)),
        (counter,-7.761,B+2.019,90.,(.464,1.235)),
        (junctionBox,-1.064,B+3.054,1.,(.316,.477))]:
        with m.at((x,y,0.),a):
            if fn==junctionBox:fn(m,seed('utilities'))
            else:fn(m,seed(fn.__name__),full)
        if full:block(scene,(x,y,.0),extent,a)
    if full:
        scene.light(world((-3.633,B+2.924,2.659)),'ffe0bc',29.,2.41)
        for dx in (-1.72,.0,1.72):scene.light(world((-8.51+dx,B+1.64,3.382)),'ffdeb8',54.,3.186)
def build():
    scene=Layout('Shal')
    stack=[]
    for full in (True,False):
        m=Mesh('ShalRack')
        lay(m,scene,full)
        if full:scene.tris+=m.save()
        lev=[(k,v,None,ix.ravel()) for k,v,ix in m.flat()]
        access(lev,21 if full else 11)
        stack.append(lev)
    far=[]
    for key,v,r,f in stack[-1]:
        if key in ('Light','White'):far.append((key,v,r,f));continue
        row=Levels.prune((key,v,r,f),.061,.032)
        if len(row[3]):far.append(Levels.cut(row,.217))
    Levels.publish('ShalRack',stack+[far],[1.,.279,.149])
    scene.place('ShalRack',origin,yaw,maxD=89.)
    for x,y,heading in [(-8.597,B+1.133,64.),(-5.965,B+2.622,-55.)]:
        scene.resident(world((x,y,level(x,y)+.004)),yaw+heading)
    scene.save()
    path=data/'districts.txt';ids=path.read_text().split()
    if scene.tag not in ids:path.write_text('\n'.join(ids+[scene.tag])+'\n')
if __name__=='__main__':build()
