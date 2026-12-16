"""Original neighbourhood street furniture, murals and occupied counters."""
from basis import *

def planting(w):
    for i,hue in enumerate(['f69942','ef696a','fae9a0']):
        rng=seed('Sweet alyssum '+str(i));u=rng.uniform
        m=Mesh('CornerBloom%d'%i)
        # Low, spreading glaucous foliage, then raised loose flowerheads.
        for j in range(8):
            a=math.tau*j/8+u(-.18,.18)
            x=math.cos(a);y=math.sin(a)
            b=vec(x*u(.17,.39),y*u(.18,.41),u(.075,.22))
            v=vec(x,y,0);t=vec(-y,x,0)
            col=rng.choice(['7b9442','59934f','658b49','9da445'])
            for s in [-1.,1.]:
                end=b+v*u(.14,.31)+t*s*.13+Z*u(.044,.16)
                mid=end*.53+Z*u(.047,.117)
                m.raw('Stone',[O,mid-t*.095,mid+Z*.058,mid+t*.095,end],
                    [[0,1,2],[0,2,3],[1,4,2],[2,4,3]],
                    np.stack([tint('263e26'),tone(col,.88),tone(col,1.33),tint(col),tone(col,1.18)]),n=Z)
            tip=b+Z*u(.13,.3)
            m.tube('Stone',b-Z*.16,tip,.018,'7b8139',n=3,caps=False)
            a1=u(.062,.125);cv=tone(hue,u(.82,1.12))
            m.ball('Solid',tip,(a1,a1,.059),cv,n=5,v=2)
            m.disc('Solid',tip+Z*.056,.034,'e9bf5c',n=6)
        w.bake(m,kind='tiny')
    m=Mesh('CornerAgave')
    rng=seed('Teal agave along the retaining wall')
    for j in range(21):
        a=j*2.38;length=.47+.29*(j/21)
        v=vec(math.cos(a),math.sin(a),0);t=vec(-v[1],v[0],0)
        high=1.-j/27
        y=Z*high*.95+v*length;mid=y*.54+Z*.116
        c=rng.choice(['708e7b','799576','789772','889b73'])
        points=[-Z*.066,mid-t*.103,mid-Z*.052,mid+t*.103,y]
        shades=np.stack([tint('284538'),tone(c,1.27),tint(c),tone(c,1.24),tint('bfcb85')])
        m.raw('Stone',points,[[0,1,2],[0,2,3],[1,4,2],[2,4,3]],shades,n=Z)
    w.bake(m,kind='tiny')
    # Pedestrian refuge with small local cast-iron rings and sheared cap.
    m=Mesh('CornerPost')
    m.lathe('Metal',O,[(-.04,.1),(.053,.1),(.082,.063),(.699,.057),(.745,.069),
                            (.785,.071),(.817,.048),(.83,.0)],'235a55',n=8)
    for z,c in [(.1,'e9c674'),(.597,'f0edd6'),(.654,'eeab47')]:
        m.tube('Solid',Z*z,Z*(z+.041),.064,c,n=8,caps=False)
    w.bake(m,kind='tiny')

def kiosk(w,style):
    hero,shade,paper,title,sub=[
        ('286862','143c42','f3deb3','گل بهار','گل و گیاه'),
        ('a93932','652c23','fff0ce','آب انار','آبمیوه طبیعی'),
        ('235272','142e4a','ffca65','مطبوعات','روزنامه و مجله')][style]
    m=Mesh('CornerKiosk%d'%style)
    rng=seed('Kiosks along Valiasr '+str(style))
    # The front opening faces local negative Y. Side walls have wraparound glazing.
    m.box('Stone',Z*-.039,(5.06,2.92,.56),'a18b70')
    m.box('Granite',Z*.23,(5.19,3.18,.138),'d8cdb6')
    m.box('Metal',Z*.64,(4.84,2.65,.77),hero)
    m.box('Metal',(0,1.25,1.74),(4.81,.139,1.81),shade)
    m.box('Brick',(0,1.15,1.72),(4.51,.074,1.71),'eee2ba')
    for y in [-1.217,.11,1.192]:
        for sign in [-1.,1.]:
            m.box('Metal',(sign*2.369,y,1.82),(.122,.123,1.86),hero)
        if y<1.:
            for sign in [-1.,1.]:
                m.box('DarkGlass',(sign*2.341,y+.607,1.75),(.058,1.187,1.419),'54817f')
    for v in [1.069,2.479]:
        for sign in [-1.,1.]:
            m.box('Metal',(sign*2.366,0,v),(.134,2.57,.08),'b5bbb5')
    for z in [.327,.928]:
        m.box('Metal',(0,-1.349,z),(4.85,.041,.053),'c9a56d')
    for j in range(23):
        m.box('Metal',((j-11)*.21,-1.334,.632),(.061,.057,.529),shade)
    m.box('Granite',(0,-1.249,1.021),(4.98,.625,.092),'dfceb1')
    m.box('Metal',Z*2.611,(5.073,2.938,.295),hero)
    m.box('Stone',Z*2.776,(5.22,2.994,.108),'ead9ba')
    m.box('Metal',Z*2.883,(4.846,2.69,.155),shade)
    for i in [-1.,1.]:
        m.box('Light',(i*1.25,-.926,2.461),(1.411,.112,.038),'ffedc6')
    # Striped folding weather hood, rolled valance and small brass brackets.
    for i in range(19):
        col=paper if i%2 else hero
        x=(i-9)*.279
        m.box('Solid',(x,-1.692,2.467),(.279,1.314,.053),col,r=(0,0,-17.))
        m.box('Solid',(x,-2.301,2.204),(.279,.082,.17),col)
        m.disc('Solid',(x,-2.347,2.137),.134,col,-Y,n=10)
    for q in [-2.3,2.3]:
        m.tube('Metal',(q,-1.253,1.749),(q,-2.255,2.28),.028,'be985e',n=6)
    for q in [-1.91,1.91]:
        m.box('Metal',(q,-.72,3.167),(.059,.073,.8),shade)
    m.bevel('Metal',(0,-.762,3.364),(4.44,.204,.988),.076,'bba071')
    m.box('Solid',(0,-.869,3.366),(4.272,.052,.86),hero)
    letters(m,title,(0,-.906,3.4),3.663,.721,paper)
    m.box('Solid',(0,-1.393,.638),(2.56,.074,.426),hero)
    letters(m,sub,(0,-1.438,.651),2.345,.347,paper,weight=656)
    # Hanging brass advertising medallion visible on the approaches.
    for s in [-1,1]:
        m.tube('Metal',(s*2.44,-.813,2.561),(s*2.44,-1.229,3.041),.025,'af8951',n=6)
        m.tube('Metal',(s*2.395,-1.145,3.086),(s*2.49,-1.145,3.086),.405,'c59554',n=20)
        m.disc('Solid',(s*2.508,-1.145,3.086),.371,hero,s*X,n=20)
        m.disc('Solid',(s*2.514,-1.145,3.086),.212,paper,s*X,n=16)
        m.disc('Solid',(s*2.525,-1.145,3.086),.152,hero,s*X,n=16)
    hues=['fc7459','eeb548','bd5152','fbdfb8','376d69','9a9264','e59336','689679']
    for k in range(3):
        z=1.031+k*.432
        m.box('Timber',(0,.86,z),(4.32,.521,.061),'b38459')
        for j in range(16):
            col=rng.choice(hues);x=(j-7.5)*.26
            if style==1:
                h=rng.uniform(.21,.34)
                m.tube('Solid',(x,.791,z+.03),(x,.791,z+h),.081,col,n=6)
                m.tube('Solid',(x,.791,z+h),(x,.791,z+h+.048),.058,paper,n=6)
            else:
                m.box('Solid',(x,.791,z+.177),(.214,.242,.293),col)
                m.box('White',(x,.664,z+.207),(.178,.018,.068),paper)
    if style==0:
        # Enamel buckets at three heights. Finished bouquets carry distinct hues.
        for j in range(7):
            x=(j-3)*.626
            high=.29+(j%3)*.16
            y=-1.68-.152*(j%2)
            m.tube('Metal',(x,y,.177),(x,y,high+.335),.233,'688c84',n=8,r2=.269)
            for i in range(7):
                a=i*2.38
                p=vec(x+.225*math.cos(a),y+.221*math.sin(a),high+rng.uniform(.69,.979))
                m.tube('Solid',(x,y,high+.237),p,.032,'3f754c',n=4,caps=False)
                m.ball('Solid',p,(.148,.14,.137),rng.choice(['ffdc98','f2a24c','d45246','fb8c82','fff3ce','ec5488']),n=5,v=3)
    elif style==1:
        m.box('Metal',(1.37,-1.16,1.181),(.677,.49,.242),'54736e')
        m.tube('Metal',(1.37,-1.16,1.295),(1.37,-1.16,1.91),.192,'a2998b',n=10,r2=.236)
        m.tube('Rubber',(1.37,-1.16,1.91),(1.37,-1.16,1.969),.239,'262929',n=10)
        m.box('Metal',(-1.35,-1.17,1.326),(1.451,.4,.193),'445755')
        m.box('Solid',(-1.35,-1.386,1.329),(1.37,.027,.137),'221d1b')
        letters(m,'۱۲۵۰',(-1.35,-1.408,1.333),1.23,.126,'fa6442',material='Light',weight=620)
        for j in range(3):
            x=(j-1)*1.32
            m.box('Timber',(x,-1.798,.54),(1.241,.784,.676),'a97646')
            for i in range(3):
                m.box('Timber',(x,-2.198,.359+.208*i),(1.279,.045,.124),'dfb575')
            for i in range(14):
                p=vec(x+(i%5-2)*.219,-1.824+(i//5-1)*.216,.911+rng.random()*.071)
                m.ball('Solid',p,.124,tone(['ad3434','ffa62e','99ba49'][j],rng.uniform(.91,1.13)),n=6,v=3)
    else:
        # Tilted magazine boards and loosely stacked broadsheets.
        for j in range(4):
            with m.at(((j-1.5)*1.138,-1.624,.148),(0,0,-17.)):
                m.box('Metal',Z*.469,(1.098,.093,.97),shade)
                for k in range(3):
                    for i in range(3):
                        x=(i-1)*.343;z=.195+k*.31
                        m.box('Solid',(x,-.099,z),(.333,.078,.286),rng.choice(['e2e1cc','e2cfb7','dbd8c9']))
                        m.box('Solid',(x,-.141,z+.076),(.269,.018,.06),rng.choice(hues))
                        m.box('Solid',(x+.063,-.141,z-.042),(.127,.018,.124),rng.choice(['2b3a40','84634b','2b6e72']))
        for j in range(6):
            m.box('Solid',((j-2.5)*.607,-1.193,1.165+rng.uniform(-.086,.044)),(.523,.412,.235),
                  'd9cdb5',rng.uniform(-5.,5.))
    w.bake(m,kind='stall')

def mural(w,style):
    """Painted ceramic landscape, original vector artwork on chipped plaster."""
    m=Mesh('CornerMountain%d'%style)
    rng=seed('Summer ridge in the Alborz'+str(style));un=rng.uniform
    base,top,shadow,ridge,field,sun=[
        ('ffd095','4fa098','24495b','496c86','247468','f49f43'),
        ('f1b088','576885','2a414e','45607a','327576','ffd765')][style]
    m.box('Stucco',(0,0,1.214),(18.,.604,4.362),'d4bf99')
    m.box('Stone',(0,0,3.462),(18.32,.771,.204),'e0ccab')
    m.box('Stone',(0,-.391,.052),(18.041,.371,.728),'847e6c')
    m.box('Stone',(0,-.551,.445),(18.104,.223,.136),'d3b79b')
    m.box('Solid',(0,-.312,1.913),(17.791,.047,2.946),shadow)
    m.quad('Solid',[(-8.68,-.34,.615),(8.68,-.34,.615),(8.68,-.34,3.181),(-8.68,-.34,3.181)],
        np.stack([tint(base),tint(base),tint(top),tint(top)]))
    x0=2.57 if not style else -3.41
    m.disc('Solid',(x0,-.354,2.241),.807,sun,-Y,36)
    m.disc('Solid',(x0,-.361,2.241),.66,'ffdd91',-Y,30)
    for j in range(10):
        x=un(-7.2,7.25);z=un(2.24,3.08)
        m.rect('Solid',(x,-.365,z),un(.49,2.04),un(.016,.059),un(.51,.85)*tint('ffefe1'),right=X)
    for j,c in enumerate([ridge,shadow,field]):
        a=np.linspace(-8.68,8.68,[31,24,19][j])
        heights=1.725-.28*j+.325*np.sin(1.148*a+j)+np.array([un(-.19,.18) for x in a])
        if not j:
            q=10 if not style else 21;heights[q-2:q+3]=[2.04,2.32,2.986,2.36,2.134]
        y=-.374-j*.033
        low=np.full_like(a,.618)
        pts=np.stack([np.c_[a,np.full_like(a,y),low],np.c_[a,np.full_like(a,y),heights]])
        m.grid('Solid',pts,color_field([tone(c,.83),c],pts.shape[:2]))
        if not j:
            for i in range(1,len(a)-1):
                h=heights[i]
                if h<heights[i-1] or h<heights[i+1] or h<1.966:continue
                p=vec(a[i],y-.008,h)
                l=vec(a[i-1],y-.008,heights[i-1]);r=vec(a[i+1],y-.008,heights[i+1])
                m.raw('Solid',[p,l*.78+p*.22,p+vec(-.061,0,-.146),r*.71+p*.29,p+vec(.203,0,-.332)],
                      [[0,1,2],[0,2,3],[2,4,3]],'ffecca',n=-Y)
    # Minaret-free stepped neighbourhood skyline and evergreen silhouettes.
    for k in range(33):
        x=un(-8.36,8.36);h=un(.13,.426)
        m.rect('Solid',(x,-.451,.653+h*.5),un(.21,.58),h,
               rng.choice(['cb9d63','f3c796','e5b276','bed0ae']),right=X)
    for x in [-8.13,-7.6,-6.33,-5.85,-5.52,4.19,4.97,5.26,6.86,7.63,7.99]:
        h=un(.58,1.816)
        p=vec(x,-.465,.633)
        q=np.array([p,p+vec(.209,0,h*.25),p+Z*h,p+vec(-.201,0,h*.319)])
        m.quad('Solid',q,'154c45')
        m.raw('Solid',q[[1,2,0]]-Y*.003,[[0,1,2]],'1a5b4f')
    for x,z in [(-.93,2.733),(-.43,2.557),(-1.44,2.45),(.73,2.789),(1.29,2.602)]:
        a=vec(x,-.481,z)
        m.raw('Solid',[a,a+vec(-.219,0,.135),a+vec(-.056,0,.016),
                     a+vec(.183,0,.153),a+vec(.072,0,.036)],
              [[0,2,1],[0,3,4]],'223846',-Y)
    for sign in [-1.,1.]:
        for z in [.573,3.246]:
            m.box('Solid',(0,-.442,z),(17.633,.062,.084),'f2d692')
        for i in range(10):
            z=.656+i*.27
            m.box('Solid',(sign*8.794,-.443,z),(.169,.037,.203),
                '47a299' if i%2 else 'db9258',(0,35.,0))
    for i in range(23):
        x=(i-11)*.746
        m.box('Solid',(x,-.486,.819),(.013,.004,.407),'647363')
        m.box('Solid',(x,-.487,2.949),(.012,.004,.46),'68847d')
    # Small chips in the coating and exposed joints, concentrated at the edges.
    for i in range(71):
        x=un(-8.633,8.612)
        z=un(.67,1.018) if i%7 else un(2.071,3.079)
        dx=un(.017,.082);dz=un(.014,.05)
        m.quad('Stone',[(x-dx,-.481,z-dz),(x+dx*.71,-.481,z-dz*.79),
                   (x+dx,-.481,z+dz*.55),(x-dx*.41,-.481,z+dz)],
                   rng.choice(['bfb093','9d8268','b9ab91']))
    m.box('Solid',(0,-.513,1.668),(4.106,.062,1.151),'204f55')
    for z in [1.098,2.24]:
        m.box('Solid',(0,-.55,z),(4.137,.04,.044),'d4ae6a')
    letters(m,'تهران' if not style else 'شمیران',(0,-.563,1.738),3.658,.834,'ffe3a3',weight=795)
    w.bake(m,kind='mural')

def market_block(w,q,yaw,base,shops,scale=1.,z=.117):
    """Two existing detailed shop fronts under one occupied apartment bay."""
    r=w.r
    p=ground(r,q,z)
    h=scale if np.ndim(scale)==0 else scale[0]
    s=(h,.953,1.) if np.ndim(scale)==0 else scale
    w.place(base,p,yaw,s,393.)
    for side,index in zip([-1.,1.],shops):
        place=ground(r,q+rot(yaw)[:2,0]*side*2.998*h,z)
        scale0=(h*1.053,1.,(4.21+p[2]-place[2])/4.18)
        w.place('Dokan%02d'%index,place,yaw,scale0,142.)

def create(w):
    planting(w)
    for i in range(3):kiosk(w,i)
    for i in range(2):mural(w,i)
