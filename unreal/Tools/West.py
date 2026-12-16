"""West • curved glass by Arg, Giahi and the street shops above the taxi plaza.
Per building silhouettes are based on a public polygon. New architecture and fictional tenants.
"""
from District import *
from Maleki import facing,iron,brass,teal,cream,channel,apartment_window,lamp,ac
from Letters import label,window,shops
from Souk import festoon
from Frontage import awning
from scipy.ndimage import gaussian_filter1d
def outline(n,tol=.67):
    return orient(Polygon(ways[n][0]).buffer(0.).simplify(tol),sign=-1.)
def stoneband(m,poly,h,depth,height,color,mat='PaleStone'):
    k=poly.buffer(depth,join_style='mitre')
    if not isinstance(k,Polygon):return
    wallRim(m,k,h+height*.5,h-height*.5,mat,color,1./tiles.get(mat,1.3))
    roof(m,k,h+height*.5,color)
def arg(scene,rng):
    # Low angle reveals the outward lean of perforated aluminum sheathing. Sections fan across the arc.
    m=Mesh('ArgCrescent',scene)
    poly=outline(438495302,.69)
    z=float(altitude(104,-137.))
    base=z+7.873;roofZ=z+42.718
    w=poly.buffer(-1.51,join_style='round')
    wallRim(m,w,base+4.12,z-17.,'Stone','b6b7bb',.264)
    wallRim(m,w,roofZ,z+4.21,'Spandrel','798b9c',.342)
    roof(m,w,roofZ,'c6c6c6')
    u=arr(poly.exterior.coords)
    lens=cumulative(u)
    total=ceil(lens[-1]/2.093)
    steps=np.linspace(0.,lens[-1],total+1)
    y=np.stack([np.interp(steps,lens,axis) for axis in u.T],axis=1)[:-1]
    path=gaussian_filter1d(y,1.334,axis=0,mode='wrap')
    def close(p):return np.concatenate([p,p[:1]],axis=0)
    along=unit(np.roll(path,-1,axis=0)-np.roll(path,1,axis=0))
    out=np.stack([-along[:,1],along[:,0]],axis=1)
    v=np.linspace(.0,1.,17)[:,None,None]
    a=steps[:-1]*tau/lens[-1]
    law=(np.cos(a*3+.736)+.44*np.sin(4*a-1.541))
    lo=base+law*2.556
    hi=roofZ+.913+.924*np.sin(a*4.0)
    S=2.12+1.77*np.sin(1.57*v)+1.18*law[None,:,None]*(v-.214)
    q=path[None,:,:]+out[None,:,:]*S
    elev=lerp(lo[None,:,None],hi[None,:,None],v)
    shell=np.concatenate([q,elev],axis=2)
    shell=np.concatenate([shell,shell[:,:1]],axis=1)
    uv=texgrid(np.arange(total+1),np.linspace(15.,0.,len(v)))
    c=mix('647c8f','b9c3c6',smooth((v[:,:,0]-.51)*2.95+.25*close(law)[None,:]))
    c[:,:,3]=255.*(1.-smooth((v[:,:,0]-.53)*3.56+.64*close(law)[None,:]))
    m.grid('Spandrel',shell,c,uv,flip=True)
    m.grid('Metal',[shell[0],np.c_[close(path)-close(out)*1.68,close(lo)]],'544f48',flip=True)
    m.grid('Metal',[np.c_[close(path)-close(out)*1.67,close(hi)],shell[-1]],'bcc5c5',flip=True)
    for k in range(total):
        col='9da5a9' if rng.random()<.82 else '717c86'
        m.pipe('Metal',shell[:,k],.049,col,n=5)
        vtx=shell[0,k]
        m.tube('Metal',vtx-3.611*np.r_[out[k],0.],vtx,.125,'605d5a',n=6)
        if k%3==0:
            m.tube('PaleStone',vtx-20*Z-.9*np.r_[out[k],0.],vtx-.9*np.r_[out[k],0.],.438,'aa9681',n=8)
    for k in range(0,17,2):
        m.pipe('Metal',shell[k],.083,'9ba4aa',n=6)
    for k,col in [(0,'ffcc82ae'),(16,'fff3d488')]:
        m.pipe('Light',shell[k]+Z*(.12 if k else -.154),.046,col,n=5)
    with m.at((93.638,-87.132,roofZ-5.81),82.):
        channel(m,'ارگ',vec(.0,0.,.0),11.,5.54,'faf5ed','bcb2a4',.229,'Sign')
    # Stepped approach and serrated rooftop service screen.
    for j in range(12):
        with m.at((87.413,-89.671,z),81.):
            m.box('Cement',(5.3-.428*j,0.,.17*j-4.341),(.494,22.,2.65),'c3bdac')
    for center,w,h,direction in [((96.,-116.),14.,25.,-2.),((134.,-177.),36.,19.,22.),((98.,-151.),17.,24.,13.)]:
        with m.at(np.r_[center,roofZ],direction):
            m.box('Cement',Z*1.45,(w,h,2.92),'837e76')
            for y0 in np.arange(-.48*h,.49*h,2.37):
                m.box('Metal',(.0,y0,2.31),(w+.34,.263,1.48),'969698')
    m.bake(flags=2,maxD=661.)
def arch(m,p,w,h,color,gold=False):
    # High pointed archivolt with two offset centres and a mosaic inset.
    with m.at(p):
        x=np.linspace(-1.,1.,35)
        f=np.sqrt(np.maximum(0.,2.25-(abs(x)+.5)**2))/sqrt(2.)
        y=x*.5*w
        z=h*(.591+.409*f)
        front=np.stack([np.zeros_like(y),y,z],axis=1)
        base=front-Z*z[:,None]
        m.grid('DarkGlass',[base,front],'1b4661')
        uv=texgrid(np.linspace(0.,w*.62,35),[1.,0.])
        m.grid('Glaze',[front+.045*X,front+.045*X+.245*Z],'f6edd3',uv)
        m.pipe('Metal',front+X*.061,.062,'aa7d48' if gold else color,n=6)
        for d in [-1,1]:
            m.box('PaleStone',(.021,d*w*.5,.327*h),(.27,.25,.67*h),color)
        for t,lim in zip(x[::5],z[::5]):
            m.box('Metal',(.037,w*.5*t,lim*.5),(.044,.049,lim),'af9c79')
        for z in np.arange(.761,.67*h,.63):
            m.box('Metal',(.041,0,z),(.043,w,.045),'d5b673')
def giahi(scene,rng):
    m=Mesh('Giahi',scene)
    poly=outline(1193958979)
    z=float(altitude(49.,-68.))
    wallRim(m,poly,z+10.36,z-7.,'Ochre','d9c3a3',.278)
    stoneband(m,poly,z+10.483,.389,.356,'e2d9be')
    stoneband(m,poly,z+9.801,.254,.813,'fff3b6','Glaze')
    wallRim(m,poly.buffer(.19),z+1.23,z-4.687,'Stone','a08c7d',.451)
    pts=arr(poly.exterior.coords)
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        w,angle=facing(a,b)
        p=np.r_[.5*(a+b),z]
        count=max(1,int(w/4.522))
        with m.at(p,angle):
            for t in range(count):
                off=w*((t+.5)/count-.5)
                arch(m,vec(.058,off,1.664),min(w/count*.76,3.7),6.321,'d7c1a0',True)
                m.box('Brick',(.108,off+w/count*.5,4.981),(.527,.579,10.132),'c69968')
    n=pts[-2];u=pts[-1];w,angle=facing(n,u)
    with m.at(np.r_[n+.331*(u-n),z-.573],angle):
        m.box('Ochre',(.621,0,5.087),(2.74,9.16,13.252),'e7d2ac')
        m.box('Glaze',(2.001,0,6.131),(.361,8.56,10.762),'ffefdd')
        arch(m,vec(2.238,0,0),6.061,9.042,cream,True)
        m.box('EnamelPaint',(2.27,0.,10.287),(.331,8.69,1.533),'17606b')
        channel(m,'مسجد گیاهی',vec(2.493,0,10.342),6.83,.965,'fff3d5','a58745',.074,'Sign')
    m.bake(flags=2,maxD=448.)

# One tenant index points to the same window and merchandise family in all districts.
def stock(k):
    # 0 juice, 1 confectionery, 2 books, 3 clothes, 4 florists, 5 produce,
    # 6 herbs, 7 kiosk, 8 bakery, 9 photo, 10 fabrics, 11 music.
    return [0,1,2,3,0,8,11,10,8,6,2,4,5,7,2,3,6,1,2,10,8,6,11,10,5,8,9,3,0,1,9,4][k%32]
def inventory(k):
    if k in [3,7,15,19,23,27]:return 'Counter',window(2)
    if k in [2,10,14,18,30]:return 'Counter',window(3)
    return ('Room','Stall','PastryShop')[stock(k)//4],window(stock(k)%4)
def merch(m,w,style,rng):
    # Recessed glass bay topped by a striped or solid folding shade.
    k=style%32
    trim=rng.choice(['34332b','65493b','d8cfc1','4a524e','464344'])
    m.box('PaleStone',(.555,0,.134),(1.251,w,.438),'cbbba1')
    m.box('Cement',(1.164,0,.059),(.661,w,.369),'aa9c88')
    m.box('EnamelPaint',(1.132,0,3.65),(.331,w-.01,1.129),'484338')
    label(m,k,(1.312,0,3.638),w-.151,1.009,right=-Y,backlit=True)
    if k%9==0:
        m.box('Shutter',(1.118,0,1.698),(.135,w-.03,2.938),'b6ae94')
    else:
        mat,frame=inventory(k)
        m.rect(mat,(.105,0,1.7),w-.08,2.81,opacity('ffecc8',rng.uniform(.361,.687)),frame,right=-Y)
        m.box('Cement',(.53,0,2.991),(1.26,w,.249),'8a6c4e')
        m.box('Light',(.904,0,2.834),(.152,w-.573,.066),'ffde9ca3')
        m.rect('ShowWindow',(1.048,0,1.575),w-.046,2.615,'b4c9cc31',right=-Y)
        for y in np.linspace(-w*.5,w*.5,5):
            m.box('Metal',(1.073,y,1.53),(.071,.056,2.79),trim)
        for z in [.375,2.404,2.836]:
            m.box('Metal',(1.055,0,z),(.111,w,.087),trim)
        m.box('Metal',(1.121,-.173,1.312),(.116,.03,.693),'ab9874')
        for s in [-1,1]:m.box('Timber',(.533,s*(w*.5-.11),1.664),(1.064,.19,2.91),'8b653c')
        if rng.random()<.511:
            with m.at((1.178,0,0),90.):awning(m,w-.113,rng.choice([shops[k][2],'e2b44d','943228','305656']),rng)
    for s in (-1,1):m.box('Stucco',(.619,s*(w*.5-.024),1.764),(1.215,.145,4.507),'e5d7bd')
    m.box('Cement',(.675,0,4.28),(1.612,w+.068,.186),'e4d0af')
def edge(m,scene,a,b,storeys,roofZ,rng,j,hero=False,shopsOn=True,clad=0):
    w,yaw=facing(a,b)
    if w<2.6:return
    n=polar(radians(yaw))
    if shopsOn:
        count=max(1,round(w/5.774))
        for k in range(count):
            p=atgrade(lerp(a,b,(k+.5)/count),.119)
            with m.at(p,yaw):
                merch(m,w/count,(j+k*7)%32,rng)
                if hero:
                    scene.block(m.point([.0,0.,.0]),(1.29,.522*w/count),yaw)
                    scene.light(m.point([1.875,0.,2.616]),'ffd399',35.,3.9)
    if storeys==0:return
    baseZ=roofZ-storeys*3.239
    count=max(1,round(w/3.812))
    with m.at(np.r_[.5*(a+b),baseZ],yaw+90):
        for row in range(storeys):
            z=row*3.239
            m.box('PaleStone',(0,-.269,z+.089),(w+.077,.777,.207),'d1c9b8')
            for i in range(count):
                x=(i+.5)*w/count-w*.5
                wd=w/count*(.67 if not clad else .906)
                ht=1.75 if not clad else 2.487
                axis=1.72+z
                warm=rng.random()<.191
                bulk='454643' if not clad else '35454a'
                m.box('PaleStone',(x,-.133,axis),(wd+.303,.381,ht+.344),'baa287' if not clad else '846c54')
                m.box('Metal',(x,-.315,axis),(wd+.123,.203,ht+.127),bulk)
                if not clad or (i+row)%3==0:apartment_window(m,(x,-.428,axis),wd,ht,rng.randrange(16),rng.choice(['c7d6e4','a69c87','cfc9b8']),.481 if warm else .071)
                else:m.box('Spandrel',(x,-.415,axis),(wd,.079,ht),'8a99a4c1')
                for f in [-.5,-.124,.212,.5]:
                    m.box('Metal',(x+f*wd,-.458,axis),(.048,.074,ht+.16),bulk)
                m.box('Metal',(x,-.466,axis+.241*ht),(wd+.085,.074,.065),bulk)
                if not clad:
                    m.box('PaleStone',(x,-.437,axis-.512*ht),(wd+.208,.458,.141),'dbccb6')
                    if (i+3*j+11*row)%7==0:ac(m,x,z+.472,.893,rng)
                if clad==2:
                    for k in range(3):
                        m.box('Timber',(x-.5*wd+.213*k,-.657,z+1.63),(.133,.46,3.342),'916742',-17.)
            if clad!=2 and w>=8 and row%2:
                m.box('Cement',(0,-.34,z+3.133),(w,.375,.171),'b8a891')
def roof_set(m,poly,z,rng):
    loc=poly.representative_point()
    with m.at([loc.x,loc.y,z]):
        m.box('Stucco',Z*1.231,(4.815,5.11,2.561),'c6b6a1')
        m.box('PaleStone',Z*2.538,(5.27,5.74,.146),'bcae9c')
        for k in range(rng.randint(2,4)):
            f=vec(1.51,1.72-k*1.301,3.116)
            m.box('EnamelPaint',f,(1.036,.917,1.11),rng.choice(['7596a1','a7a59a','9cabbf']))
            for d in [-1.,1.]:m.box('Shutter',f+X*(d*.53),(.061,.742,.696),'558084')
        pole=vec(-1.88,-1.583,2.544)
        m.tube('Metal',pole,pole+Z*3.41,.047,'514a45',n=6)
        for j in range(5):
            m.tube('Metal',pole-X*.771+Z*(2.351+.203*j),pole+X*.771+Z*(2.351+.203*j),.02,iron,n=5)
def precinct(scene,title,poly,stories,rng,edges=None,clad=0,hue='d8c8af',key=11,hero=False,shopsOn=True):
    m=Mesh(title,scene)
    poly=orient(poly.simplify(.51),sign=-1.)
    pts=arr(poly.exterior.coords)
    lo=atgrade(pts,.113)[:,2]
    h=float(np.median(lo)+4.519+3.239*stories)
    wallRim(m,poly,h,lo.min()-1.3,['Ochre','Cement','Plaster'][clad],hue,.511)
    if edges==None:edges=range(len(pts)-1)
    for i in range(len(pts)-1):
        if i in edges:edge(m,scene,pts[i],pts[i+1],stories,h,rng,key+i*5,hero,shopsOn,clad)
        elif dist(pts[i]-pts[i+1])>7. and stories:
            w,yaw=facing(pts[i],pts[i+1])
            with m.at(np.r_[.5*(pts[i]+pts[i+1]),h],yaw):
                m.box('Far',(.01,0.,-.5*(3.239*stories+5.14)),(.092,w-.07,3.239*stories+5.14),hue)
    stoneband(m,poly,h,.327,.285,'e2cda9')
    stoneband(m,poly,h+.47,.171,.688,'cbbca2','Stucco')
    stoneband(m,poly,h+.858,.216,.137,'ded5c3')
    if stories:roof_set(m,poly,h+.819,rng)
    m.bake(flags=2,maxD=427.)

def sites(scene,rng):
    old=outline(595218124).intersection(box2(13,-109,87,-31)).difference(masks().buffer(3.23)).buffer(0.)
    precinct(scene,'WardGiah',old.simplify(1.47),3,rng,[5,6,7,8],hue='eed9b8',clad=0,key=11)
    precinct(scene,'WardMaleki',outline(1193958977),2,rng,[1,2,3,4,5],hue='cebfa1',hero=True,clad=2,key=16)
    precinct(scene,'WardCommercial',outline(1193958976),4,rng,[2,3,4],hue='e6c4a1',clad=0,key=13)
    precinct(scene,'WardTandis',outline(679451707),6,rng,[3,4],hue='d7b296',clad=1,key=12)
    m=Mesh('WardFascia',scene)
    p=vec(42.226,-13.978,10.218)
    with m.at(p,240.):
        m.box('Timber',(-.461,0,.0),(1.084,8.19,1.486),'985d31')
        m.box('EnamelPaint',(.071,0,.0),(.046,8.034,1.304),'243641')
        channel(m,'سرای شمیران',vec(.119,0.,.0),6.971,.948,'ffd7a9',brass,.127,'Light')
    m.bake(flags=2,maxD=263.)
def curb(m,a,b,scene,width=.311,d=.29,painted=False,collision=False):
    a,b=arr(a)[:2],arr(b)[:2]
    w=dist(b-a)
    count=max(ceil(w/(.977 if painted else 2.74)),1)
    for j in range(count):
        x,y=atgrade(lerp(a,b,j/count),.081),atgrade(lerp(a,b,(j+1)/count),.081)
        r=(degrees(atan2((y-x)[1],(y-x)[0])),degrees(atan2((y-x)[2],dist((y-x)[:2]))),0)
        p=(x+y)*.5
        m.box('Cement',p+Z*(d*.5-.1),(dist(x-y)+.005,width,d+.157),'d4c6ac' if not painted or j%2==0 else '458878',r)
        if collision:scene.block(p,(dist(x-y)*.5,width*.5),r[0])
def trees(scene,rng,places,d=236):
    for p in places:
        xy=atgrade(p,.091)
        s=p[2] if len(p)>2 else rng.uniform(.711,1.151)
        scene.place('Chenar%02d'%rng.randrange(8),xy,rng.uniform(0,360),s,maxD=d)
        scene.block(xy,(.391,.376))
        scene.place('TreeBase',xy,rng.randrange(4)*90.,s=s*1.19,maxD=108.)
def alleys(scene,rng):
    m=Mesh('WardMalekiPark',scene)
    island=Polygon([[15.536,-1.839],[17.012,-3.827],[19.254,-7.265],[24.975,-14.466],[26.23,-15.973],[24.816,-12.536],[21.371,-3.381],[20.57,-1.473],[19.41,-1.069]])
    island=island.buffer(.214).difference(masks().buffer(.307)).simplify(.176)
    for part in shapely.get_parts(island):
        if part.area<2.:continue
        wallRim(m,part,.363,-.05,'PaleStone','c1b9ac')
        floorface(m,part,'Soil',.289,'776c4c',1.68,chop=2.66)
        pts=arr(part.exterior.coords)
        for a,b in zip(pts,pts[1:]):curb(m,a,b,scene,.24,.41,True,True)
        inside=part.buffer(-.434)
        for _ in range(118):
            p=vec(rng.uniform(15.,25.),rng.uniform(-13.6,-1.14))
            if inside.contains(Point(p)):
                scene.place('Shrub%d'%rng.randrange(3),atgrade(p,.361),rng.randrange(360),(.881,.756,.776),maxD=145.)
    trees(scene,rng,[(18.862,-4.,.916),(21.163,-8.231,.813),(36.441,-5.32,.991),(39.839,-2.289,.86),(45.28,-4.518,.68),
                   (53.023,-5.13,.75),(61.053,-6.9,.747),(71.736,-6.61,.835),(75.355,4.274,.702),
                   (52.147,-26.844,.78),(61.047,-32.724,.832),(68.204,-36.964,.862),
                   (25.09,-41.83,.882),(32.245,-38.096,.788),(16.465,-28.226,.841),
                   (33.7,-66.56,.72),(32.57,-74.05,.836),(43.46,-91.,.823)])
    # Rear garden boundary, flower bar, slopes running toward Saadabad.
    for i,p in enumerate([(34.05,-2.145),(39.1,-4.6),(48.13,-4.48),(56.198,-7.43),(66.36,-8.31)]):
        if i==0:old=p;continue
        curb(m,old,p,scene,.61,.445,False,True)
        for c in np.linspace(old,p,7):scene.place('Shrub%d'%rng.randrange(3),atgrade(c,.471),rng.randrange(360),(.657,.571,.614),maxD=102.)
        old=p
    # Median markers taper to one thin divider as the two survey axes converge.
    other=LineString(trace('Maleki')[0])
    median=[]
    for i in range(25,129,3):
        p,_=axis('FromMaleki',i)
        b=arr(other.interpolate(other.project(Point(p[:2]))).coords[0])
        median.append(.5*(p[:2]+b))
    for i,(a,b) in enumerate(zip(median,median[1:])):
        curb(m,a,b,scene,.365,.271,True)
        p=atgrade(a,.351)
        if i%6==0:
            scene.place('AvenuePole',p,r=degrees(atan2((b-a)[1],(b-a)[0])),s=.918,maxD=253.)
        elif i%2==1:
            m.tube('Metal',p,p+.876*Z,.029,'959e9a',7)
            m.box('EnamelPaint',p+.781*Z,(.085,.109,.387),'334d45',-36)
            m.box('Light',p+.799*Z,(.093,.12,.136),'fff5c263',-36)
    for i in range(42,131,9):
        for side,n in [(1,'Maleki'),(-1,'FromMaleki')]:
            q,_=axis(n,i,side*(7.32 if i<70 else 6.86))
            if near.query(q[:2])[0]<23:continue
            scene.place('Chenar%02d'%rng.randrange(8),q,rng.randrange(360),rng.uniform(.665,1.14),maxD=294.)
    for j,i in enumerate([32,58,83,105]):
        p,_=axis('FromMaleki',i,-6.47);q,_=axis('Maleki',i,6.41)
        for x in [q,p]:
            m.tube('Metal',x,x+7.927*Z,.092,'555651',8)
        festoon(m,p+7.664*Z,q+7.749*Z,1.273,rng,j%2==1)
    for x,y,t in [(38.68,-3.21,-151.),(37.51,-3.65,29.),(40.15,-8.567,174.),(38.81,-9.28,35.),(46.731,-5.672,-14.1),(54.637,-6.742,-96.)]:
        scene.resident(atgrade([x,y],.119),t)
    m.bake(flags=2,maxD=244.)
def build():
    scene=Layout('West')
    rng=seed('Shemiran looking uphill')
    arg(scene,rng);giahi(scene,rng);sites(scene,rng);alleys(scene,rng)
    scene.save()
if __name__=='__main__':build()
