"""برگ • Four small paper engineering studies of the district.
The pop-up cutouts are in millimetres in each hinge frame. Their shared origin,
pitch and paper thickness match Bindery.cpp. No pre-rendered frames or atlas.
"""
from Form import *
from Signsmith import script
import mapbox_earcut as tess
from shapely.geometry import Polygon, box as rect
import shapely
# Five print screens, three stocks, flecks of foil.
bone='fee6bc';silk='ffefcc';edge='c5a276';rose='fa633a';saffron='ffb832'
emerald='007a76';lagoon='14938a';cedar='075450';jade='8bc283';sky='69cbd8'
ink='142d42';violet='514481';mango='e58d1d';clay='bd5531';carmine='a52934'
indigo='193e6a';petal='ffad82';wine='773139';aurum='e6b257';cyan='c0ece6'
stock='LeavesOfPaper'
teal=emerald;gilt=aurum
def paper(m,shape,c,x=0.,t=.84,border=None,mat=stock):
    # Cut and laminate every silhouette. Earcut resolves counter shapes and
    # narrow slots. A pale edge is visible as the scenery falls flat.
    if not hasattr(shape,'geom_type'):shape=Polygon(shape)
    if not shape.is_valid:shape=shapely.make_valid(shape)
    for g in shapely.get_parts(shape):
        if g.area<.022 or g.geom_type!='Polygon':continue
        g=shapely.orient_polygons(g,exterior_cw=True)
        loops=[arr(r.coords)[:-1] for r in [g.exterior,*g.interiors]]
        p=np.vstack(loops)
        v=np.column_stack((np.zeros(len(p))+x,-p[:,0],p[:,1]))
        tri=tess.triangulate_float64(p,np.cumsum([len(r) for r in loops],dtype=np.uint32)).reshape(-1,3)
        if len(tri)==0:continue
        m.raw(mat,v,tri,c,X,p*.00331)
        if t<=0.:continue
        m.raw(mat,v-X*t,tri[:,::-1],tone(c,.742),-X,p*.00331)
        for pp in loops:
            closed=np.vstack([pp,pp[0]])
            path=np.column_stack([np.full(len(closed),x),-closed[:,0],closed[:,1]])
            m.grid(stock,[path,path-X*t],border or edge)
def panel(m,x,u,z,w,h,c,t=.81,rr=0.,mat=stock):
    if rr:
        b=min(rr,min(w,h)*.48)
        paper(m,rect(u-w*.5+b,z-h*.5+b,u+w*.5-b,z+h*.5-b).buffer(b,quad_segs=4),c,x,t,mat=mat)
    else:m.box(mat,(x-t*.5,-u,z),(t,w,h),c)
def oval(m,x,u,z,r,s,c,t=.7,n=28,mat=stock):
    a=samples(n)[:-1];paper(m,np.stack((u+r*np.cos(a),z+s*np.sin(a)),axis=-1),c,x,t,mat=mat)
def mark(m,x,uv,r,c,mat=stock):
    m.pipe(mat,[vec(x,-u,v) for u,v in uv],r,c,n=5,caps=True)
def line(m,x,u,z,U,Z0,r,c,mat=stock):
    m.tube(mat,(x,-u,z),(x,-U,Z0),r,c,n=6,caps=False)
def caption(m,x,u,z,text,w,h,c,font='Vazirmatn',style=795,depth=.184,mat=stock):
    script(m,text,(x,-u,z),w,h,c,style=font,mat=mat,weight=style,detail=3,stroke=.561,depth=depth,wall=edge)
def fleur(m,x,u,z,r,c,k=8):
    a=samples(4*k)[:-1]
    s=(.744+.255*np.cos(a*k))*r
    paper(m,np.stack((u+s*np.cos(a),z+s*np.sin(a)),axis=-1),c,x,.341)
    m.disc('Sign',vec(x+.083,-u,z),.287*r,saffron,X,n=9)
def arch(u,z,w,h):
    b=w*.5
    a=np.linspace(-1.,1.,19)
    top=h-w*.422*np.power(np.abs(a),1.361)
    return Polygon([(u-b,z),(u+b,z),*list(zip(u+b*a[::-1],z+top[::-1]))])
def bird(m,x,u,z,s,c):
    p=np.array([[-1.,.31],[-.42,.27],[-.046,-.016],[.375,.37],[.97,.53],[.438,.23],[.017,-.287],[-.41,.105]])
    paper(m,p*s+vec(u,z),c,x,.626)
def leaves(m,x,u,z,s,rng,tree=0):
    for j in range(3):
        h=s*(.378+.225*j)
        panel(m,x,u,z+h*.5,s*(.056-.0125*j),h,'613620')
    for j in [-1,1]:
        line(m,x,u,z+s*.302,u+s*.198*j,z+s*.582,.0183*s,'79442a')
    for k,(dx,dz,r) in enumerate([(-.156,.664,.202),(.164,.73,.186),(-.035,.853,.215),(.091,.602,.146),(-.109,.629,.114)]):
        p=u+s*dx;q=z+s*dz
        c=[[cedar,emerald,lagoon,jade,'448652'],[carmine,rose,saffron,mango,clay],[ink,cedar,emerald,lagoon,'387664']][tree]
        oval(m,x+.48*(k+1),p,q,r*s,r*s*1.015,c[k],.641,n=16)
        for i in range(3):
            a=rng.uniform(0.,tau);rr=r*s*.63;U=p+rr*cos(a);V=q+rr*sin(a)
            line(m,x+3.05,U,V,U+.127*rr,V+.218*rr,.0275*s*.28,cream0)
cream0='eec778'
def cypress(m,x,u,v,s):
    paper(m,arr([[-.017,0],[-.013,.19],[-.11,.30],[-.099,.61],[.0,1.],[.112,.6],[.119,.325],[.024,.19],[.017,0]])*s+vec(u,v),cedar,x)
    line(m,x+.31,u,v+s*.187,u,v+s*.841,.637,jade)
    for j in [-1,1]:
        for k in range(5):line(m,x+.37,u,v+(.317+k*.084)*s,u+j*.069*s,v+(.376+k*.084)*s,.6,jade)
def backdrop(m,rng,k):
    # The northern wall frames every scene in this concertina.
    sun=[184,-61,-151,124][k]
    z0=[196,224,178,215][k]
    for r,x,c in [(49,-3.,[mango,rose,rose,mango][k]),(37,-1.83,saffron)]:
        oval(m,x,sun,z0-18.,r,r,c,n=45)
    m.hoop('Lustre',vec(-2.17,-sun,z0-18.),54.,.9,aurum,axis=X,n=63,sides=5)
    for j in range(2):
        r=28.-j*13.
        m.hoop('Light',vec(-.78,-sun,z0-18.),r,.586,'ffe595',axis=X,n=41,sides=5)
    for a in samples(33)[:-1]:
        if sin(a)>-.467:
            line(m,-2.5,sun+58*cos(a),z0-18.+58*sin(a),sun+65*cos(a),z0-18.+65*sin(a),1.22,saffron)
    for j in range(2):
        x=-.35+3.*j
        pts=[]
        for i in range(33):
            u=(i-16.)*17.56
            z=93.+(1.-j)*47.+34.*sin(i*.468+1.8+1.4*j)+rng.uniform(5.,34.)
            pts.append((u,z))
        paper(m,[(-281.,0.),*pts,(281.,0.)],[[indigo,'3d7f98'],[violet,wine],[indigo,emerald],[violet,'567f93']][k][j],x,1.25)
        for i in range(1,32):
            a,b,c=arr(pts[i-1:i+2])
            if a[1]<b[1] and b[1]>c[1]:
                rw=rng.uniform(.581,1.24)
                paper(m,[b,a*.769+b*.231,b-[6.4,15*rw],b+[6,-52*rw],b+[7,-19*rw],c*.74+b*.26],(cyan if j==0 else sky),x+.51,.383)
                paper(m,[b,b+[8,-32*rw],c*.681+b*.319],(silk if j==0 else cyan),x+.927,.117)
    for i in range(3):bird(m,4.31,-106+i*34.,158+i*15.,17.-i*.95,bone)
    # Folds run on the neutral axis of each piece of card.
    panel(m,3.63,0,4,548.,8.,ink,1.227)
def skyline(m,rng):
    for j in range(17):
        u=(j-8)*31.84
        h=rng.uniform(38.,90.)
        c=rng.choice([rose,cyan,sky,saffron,emerald,petal,lagoon])
        panel(m,3.821,u,h*.5,31.4,h,c)
        panel(m,4.23,u,h-2,33.,4.,bone)
        for v in range(9,int(h-6),11):
            for i in range(3):
                panel(m,4.61,u+9*(i-1),v,5.67,7.14,rng.choice([silk,cedar,indigo]),.38)
def wheel(m,u,z,r):
    for x,w,c in [(1.,r,ink),(1.73,r*.62,bone),(2.44,r*.353,clay)]:
        oval(m,x,u,z,w,w,c,n=16)
def taxi(m):
    for u in [-22.,21.]:wheel(m,u,6.4,6.4)
    paper(m,[(-36,6),(-37,17),(-26,19),(-15,31),(12,31),(22,21),(37,18),(39,6)],saffron,.43,1.21)
    for j in [-1,1]:
        paper(m,[(1.8*j,20),(18*j,20),(11*j,28.),(1.8*j,28.)],indigo,.9,.256)
        panel(m,1.05,35*j,13,5.5,4.6,bone if j==1 else rose,.7)
    panel(m,.0,-1,32.4,11.4,4.25,bone)
    panel(m,1.,.0,16,60.,3.4,silk,.36)
    for i in range(14):
        panel(m,1.32,i*4.04-27.,16+(-1.)**i*.818,2.1,1.73,ink,.21)
def taxi_square(m,rng):
    skyline(m,rng)
    for s in [-1,1]:
        leaves(m,6.,s*233,0.,118.,rng,int(s>0))
        cypress(m,6.,s*174,.0,96.)
    for u,h in [(-121,110),(-84,93.),(28.,158.),(116.,106.)]:
        w=59.
        panel(m,8.3,u,h*.5,w,h,rng.choice([mango,petal,rose,cyan]))
        panel(m,8.92,u,h-2,w+3.,6.,ink)
        for j in range(18,int(h-9.),19):
            panel(m,8.98,u,j,w-6,12.,indigo)
            for i in [-2,-1,1,2]:panel(m,9.09,u+i*9.711,j,2.,12.,cream0)
    # Leaded rooftop of the corner building.
    paper(m,[(-155.,111.),(-138.,129.),(-109.,129.),(-89.,111.)],carmine,10.)
    panel(m,10.83,-119.,121.,9.,11.,indigo)
    panel(m,9.,37.,72.,76.,144.,emerald)
    for i in range(4):
        for j in range(5):
            panel(m,9.67,14.5+j*11.,23+i*31.,8.,23.,(indigo if (i+j)%4 else cyan))
    for i in [-1,1]:
        panel(m,16.,i*73,19.,4.,42.,ink)
    panel(m,16.,0.,57.,186.,48.,indigo,2.,8.)
    panel(m,17.,0.,57.,178.,42.,bone,1.,6.)
    caption(m,17.45,0.,65.,'میدان تجریش',144.,17.,indigo)
    caption(m,17.52,0.,47.,'TAJRISH SQ.',134.,10.14,indigo,'Manrope')
def water(m):
    # Double basin with brass rings and seven parabolic jets.
    for y in range(-3,4):
        t=np.linspace(.0,1.,23)
        u=32.*y*t;z=27.+4.*(51.-abs(y)*6.)*t*(1.-t)
        mark(m,1,list(zip(u,z)),1.661,sky)
        for j in range(3):oval(m,1.31,32*y*.517+j*3.,80.-6.*abs(y)+3*j,1.279,2.3,cyan,.214,n=8)
    for i in range(4):
        c=[indigo,sky,cyan,lagoon][i]
        panel(m,4.+i*.83,0.,8.+6.*i,244.-i*9.,9.,c,1.12,3.)
    for i in range(8):
        oval(m,8.,(i-3.48)*23.,14.,6.,4.33,bone,t=.71,n=8)
    for j in [-1,1]:
        for i in range(13):
            u=j*(122.+i*11.47)
            line(m,1.37,u,0.,u,24.+i%4*4.,1.4,cedar)
            fleur(m,4.2,u,19.+i%4*4.,8.52,[rose,bone,carmine,saffron][i%4])
        leaves(m,.52,j*228.,2.,81.,seed(str(j)),j+1)
def market(m,rng):
    # Rooftop, brick colonnade and vaults of the fruit market.
    for i in range(3):
        u=183.*(i-1)
        h=164.-abs(i-1)*36.
        for j,c in enumerate([wine,saffron,clay,bone,indigo,emerald,cedar,ink]):
            paper(m,arch(u,1.,182.-j*8.,h-j*6.),c,1.+j*.587,t=.65)
        for j in range(-3,4):fleur(m,7.,u+j*17.,h-59-j*j*3.,5.113,aurum)
        for s in [-1,1]:
            panel(m,7.,u+76*s,32.,16.,64.,rose)
            panel(m,8.,u+76*s,35.,11.,69.,petal)
            panel(m,9.,u+76*s,61.,17.,6.,bone)
    for j in [-1,1]:
        u=j*182.
        for k in range(11):
            y=(k-5)*12.+u
            paper(m,[(y-6.,78.),(y+6.,78.),(y+7.,57.),(y-7.,57.)],rose if k%2 else bone,11.)
            oval(m,12.,y,56.,7.,5.57,rose if k%2 else bone)
        panel(m,11.,u,22.,122.,44.,teal)
        caption(m,13.,u,26.,'انار' if j==-1 else 'گل',89.,28.,bone,'NotoNastaliqUrdu')
    mark(m,12.,[(u,134+36*(u/272.)**2) for u in range(-272,273,6)],1.12,wine)
    for j in range(-10,11):
        u=j*26.;h=134.+36*(u/272.)**2
        paper(m,[(u-10,h),(u+10,h),(u+3,h-21)], [saffron,emerald,rose][j%3],13.)
        oval(m,13.,u+11.,h-6.,2.44,3.21,bone,.61,8,mat='Light')
def fruit(m,rng):
    # Original flat-cut pomegranates in square trays.
    for i in range(-4,5):
        u=i*57.
        for j in range(3):
            y=u+(j-1)*15.3
            h=24.+rng.random()*14
            c=[rose,'d83626',saffron,petal,emerald][(i+j)%5]
            oval(m,1.+j,y,h,12.,13.4,c,n=15)
            line(m,1.15,y,h+12.,y-2.2,h+17.,1.831,cedar)
            oval(m,3.93,y+5.,h+14.,6.,2.4,jade,n=10)
            oval(m,4.,y-4.,h+5.,1.52,2.521,bone,.351,n=8)
        panel(m,7.,u,11.59,52.,20.62,clay)
        for k in [0,1]:panel(m,8.,u,5.+12*k,54.,8.1,cream0)
    for s in [-1,1]:
        for j in range(6):
            u=s*(109.+j*12.)
            h=48.+22.*sin(j*.886)
            line(m,9.,s*141.,14.,u,h,1.271,emerald)
            fleur(m,11.+j*.31,u,h,11.48,[saffron,rose,petal][j%3])
    caption(m,14.,0.,20.,'بازار تجریش',172.,21.,wine)
def sunbird(m):
    bird(m,.0,0.,0.,37.,clay)
    bird(m,.6,0.,2.,31.,saffron)
    bird(m,1.,0.,4.,22.,bone)
def alley(m,rng):
    # Cold-to-warm silhouettes. Street lights, clocks, the north portal.
    skyline(m,rng)
    for s in [-1,1]:
        for i in range(5):
            u=s*(47.+i*46.)
            leaves(m,6.+i,u,0.,58.+i*21.,rng,(i+int(s>0))%3)
        for j in range(2):
            q=(84.+119.*j)*s
            h=76.+j*44.
            panel(m,13.,q,h*.5,4.,h,ink)
            mark(m,13.,[(q,h-18.),(q-5*s,h-3.),(q-22*s,h)],1.53,ink)
            oval(m,13.,q-21*s,h,8.,4.,bone,mat='Light')
        for i in range(8):panel(m,1.,(i*2+1)*s,17.-2.*i,3.,1.6,bone,.3)
    # Mapped southern avenue signage, printed bilingual.
    panel(m,13.,0.,58.,144.,45.,'0c5941',1.314,4.)
    caption(m,14.,10.,67.,'خیابان ولیعصر',99.,14.47,silk)
    caption(m,14.,10.,50.,'VALIASR ST.',108.,9.44,silk,'Manrope')
    line(m,14.,-58.,48.,-58.,68.,1.6,silk)
    paper(m,[(-65.,63.),(-58.,73.),(-51.,63.)],bone,15.)
    panel(m,12.,0.,19.,3.,38.,ink)
def boulevard(m,rng):
    for s in [-1,1]:
        q=s*202.
        for i in range(3):leaves(m,5.+2*i,q+39*s*i,0.,76.+16.*i,rng,(i+1)%3)
        for i in range(7):
            panel(m,2.,s*(62.+i*21.),8.,20.5,12.,emerald if i%2 else bone)
            fleur(m,3.,s*(74.+i*21.),19.,5.,[rose,saffron,bone][i%3])
    for i in range(13):panel(m,.0,(i-6)*41.,3.,36.,2.98,cream0)
def redbus(m):
    panel(m,.0,.0,24.,139.,39.,rose,1.69,8.)
    panel(m,.94,0.,41.,132.,5.6,silk)
    panel(m,1.86,0.,27.,135.,18.4,ink)
    for i in range(9):
        panel(m,2.64,(i-4)*14.,27.,12.,15.,sky if i%5 else cyan)
        line(m,3.08,(i-4)*14.-4.,25.,(i-4)*14.+2.,33.,.814,bone)
    for i in [-1,1]:wheel(m,i*44.,7.,7.)
    caption(m,1.41,0.,12.,'تجریش',39.,8.,bone)
    for i in [-1,1]:panel(m,3.2,i*25,21.,12.,29.,ink)
def palace(m,rng):
    for s in [-1.,1.]:
        leaves(m,2.,s*229.,.0,139.,rng,int(s>0))
        cypress(m,5.,s*187.,.0,138.)
    panel(m,2.,0.,60.,342.,120.,bone)
    panel(m,2.84,0.,94.,329.,34.,wine)
    for i in range(-7,8):
        u=i*21.
        paper(m,arch(u,79.,15.,30.),indigo,4.)
        for j in [-1.,1.]:line(m,4.5,u+2.51*j,80.,u+2.51*j,101.,.771,gilt)
    for i in range(-6,7):
        u=i*26.
        paper(m,arch(u,13.,24.,56.),rose,3.)
        paper(m,arch(u,14.,20.,52.),indigo,4.)
        panel(m,5.,u,29.1,1.13,32.,gilt)
        for j in [-1,0,1]:
            panel(m,6.,u+j*6.,44.,4.5,5.,[rose,saffron,lagoon][j])
    for j in range(3):
        panel(m,6.,0.,115.+5.*j,348.+4.*j,4.83,[edge,rose,bone][j])
    for i in range(8):
        u=(i-3.5)*45.
        panel(m,6.,u,58.,9.,116.,silk)
        panel(m,7.26,u+2.69,58.,2.2,112.,edge)
        for z in [13.,107.,112.]:panel(m,8.,u,z,14.,4.,bone)
        fleur(m,8.43,u,107.,4.31,aurum)
    paper(m,[(-91.,126.),(0.,158.),(91.,126.)],rose,6.)
    paper(m,[(-73.,127.),(.0,152.),(73.,127.)],bone,7.)
    fleur(m,8.,0.,139.,9.,emerald)
    for i in range(4):panel(m,9.,0.,i*4.+3.,331.-i*9.,4.,edge if i%2 else bone)
def flowers(m):
    for j in [-1.,1.]:
        for i in range(6):
            cypress(m,2.+i,(82.+i*32.)*j,.0,49.+i*15.)
        for i in range(17):
            fleur(m,11.4+(.071*i),j*(68.+i*12.),12.+8.*sin(i),8.14,[rose,bone,saffron,carmine][i%4])
    panel(m,9.,.0,13.,142.,26.,emerald,1.161,3.)
    caption(m,10.,0.,13.,'باغ فردوس',111.,19.,bone)
def buildScene(scene,k):
    rng=seed('Barg-'+str(k))
    for layer,func in enumerate([lambda m:backdrop(m,rng,k),[lambda m:taxi_square(m,rng),lambda m:market(m,rng),lambda m:alley(m,rng),lambda m:palace(m,rng)][k],
               [water,lambda m:fruit(m,rng),lambda m:boulevard(m,rng),flowers][k],[taxi,sunbird,redbus,sunbird][k]]):
        m=Mesh('Folio%d%d'%(k,layer))
        with m.at(O,0,.001):func(m)
        scene.tris+=m.save()
def book(scene):
    # Text block sits on the leather desk pad. Gilt fore-edges, headbands,
    # exposed stitching and a triangular corner protect each cover.
    m=Mesh('BargEdition',scene)
    for j in [-1,1]:
        m.bevel('Leather',(.0,.166*j,.956),(.398,.327,.011),.004,wine,steps=3)
        m.bevel(stock,(.0,.164*j,.98),(.382,.312,.035),.005,edge,steps=2)
        for dy in [-.108,.0,.108]:
            m.box('Lustre',(.19,(.164+dy)*j,.968),(.001,.074,.002),aurum)
        for i in range(13):
            m.box(stock,(.191,(.164)*j,.966+.00237*i),(.002,.303,.001),[bone,edge,silk,edge][i%4])
            m.box(stock,(.0,.32*j,.966+.00237*i),(.375,.002,.001),[bone,edge,silk,edge][i%4])
        m.box(stock,(.0,.162*j,.998),(.38,.321,.002),bone)
        for dy in [.306,.311]:
            m.box('Lustre',(.0,j*dy,1.),(.36,.0016,.001),aurum)
        for dx in [.164,-.176]:
            m.box('Lustre',(dx,j*.168,1.),(.0012,.29,.001),aurum)
        for dx in [-.183,.183]:
            m.bevel('Metal',(dx,j*.312,.964),(.032,.033,.01),.002,gilt)
        for n in range(12):
            m.tube('Lustre',(-.164+n*.03,.008*j,1.),(-.142+n*.03,.008*j,1.),.00087,edge,5)
        text='قصه‌های تجریش' if j<0 else 'تـهـران  ۱۴۰۵'
        script(m,text,(.145,.16*j,1.0004),.237,.029,ink,right=-Y,up=-X,mat=stock,
            depth=.00029,style='Vazirmatn',weight=813,detail=4,stroke=.7)
        for dy in [.034,.29]:
            for i in range(4):
                m.box('Lustre',(.144,j*dy,1.0006),(.019,.003,.0011),gilt,i*45.)
    m.tube('Leather',(-.197,.0,.971),(.201,.0,.971),.018,wine,11)
    m.pipe('EnamelPaint',[(.088,0,1.),(.176,.0,1.),(.202,.0,.997),(.22,-.003,.969),(.234,.0,.949),(.303,.007,.968)],.0032,carmine,6)
    m.bake(p=scene.origin,r=scene.angle,maxD=36.,flags=2)
    m=Mesh('FolioSheet')
    m.box(stock,(0,.158,0),(.376,.316,.0016),bone)
    for s in [-1,1]:
        m.box(stock,(.0,.303,.0011*s),(.348,.0017,.00045),edge)
        m.box(stock,(.0,.019,.0011*s),(.348,.0017,.00045),edge)
        for dx in [-.173,.173]:
            m.box(stock,(dx,.161,.0011*s),(.0017,.282,.00045),edge)
        with m.at((0.,.157,.0012*s),(0.,90*s,0.),.001):
            for j in range(20):
                a=tau*j/20
                line(m,.133,56*cos(a),56*sin(a),80*cos(a),80*sin(a),1.14,aurum)
            fleur(m,.0,.0,.0,59.,teal,12)
            fleur(m,.343,.0,.0,36.,rose,8)
    scene.tris+=m.save()
def foley():
    import Resonance as R
    t=R.clock(1.078)
    # Palm, crisp creasing and the top edge landing. Peak energy near
    # mid-turn, keeping the high paper rustle clear of any dialogue.
    x=np.zeros_like(t)
    for i,(time,width,gain) in enumerate([(.064,.024,.21),(.188,.062,.22),(.337,.078,.51),(.486,.1,.56),(.671,.023,.73),(.739,.044,.25),(.877,.051,.118)]):
        env=np.exp(-(((t-time)/width)**2))
        x+=gain*env*(R.air(t,823,5891)*.26+R.air(t,212,679)*.384+R.air(t,3681,10982)*.131)
    for s in [.067,.68,.756]:
        x+=R.sine(96.,t)*np.exp(-((t-s)/.018)**2)*.624
    R.master('Page',R.room(x,.335,.068),-25.79)
def build():
    scene=Layout('Reading')
    r=list(map(float,(data/'Barg.tsv').read_text().split()))
    scene.origin=arr(r[:3]);scene.angle=r[3]
    book(scene)
    for k in range(4):buildScene(scene,k)
    scene.save()
    path=data/'districts.txt'
    rows=path.read_text().split()
    if scene.tag not in rows:path.write_text('\n'.join(rows+[scene.tag])+'\n')
    foley()
if __name__=='__main__':build()
