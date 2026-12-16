"""پست • The bend into Tajrish Square, way 640059041.
Original three-storey design around a street-facing rounded brick arris.
The frontage is licensed map geometry, the architecture and stories are fictional.
"""
from West import *
from Relief import channel
from Signsmith import script
from Frontage import ac,apartment_window
from scipy.interpolate import PchipInterpolator
from functools import lru_cache
# Local +X is the longer north-facing wall and +Y the return seen from the square.
corners=arr(outline(640059041).exterior.coords)[:4]
origin=vec(*np.mean(corners[:2],axis=0),0.)
yaw=degrees(atan2(*(corners[0]-corners[3])[::-1]))
B=float(dist(corners[0]-corners[1])*.5)
D=float(dist(corners[0]-corners[3]))
R=1.36
FA=B-R; EA=D-R
H=12.128
IRON='302f31'; BROWN='57463c';CREAM='f4e8cc';AL='b5b5b0';GOLD='d9ab57'
WHITE='f7f3df'
YELLOW='ffbd06';NAVY='123975';AZURE='1474b3'
LED='Ledger';MAT='Solid';WOOD='Timber'
def level(x,y):
    q=origin+rot(yaw)@vec(x,y,0.)
    return float(height(q[1]))+.155+float(camber(4.82))
def ground(m,a=.0):
    q=m.point([a,0,0])
    return level(*q[:2])-q[2]
def item(m,scene,far=238.,flags=0):
    scene.tris+=m.save()
    scene.place(m.name,origin,yaw,maxD=far,flags=flags)
def world(q):return origin+rot(yaw)@arr(q)
def block(scene,p,w,angle=.0):
    scene.block(world(p),w,yaw+angle)
def tiny(m,line,p,w,h,c=IRON,k=757,mat='Solid',style='Vazirmatn'):
    script(m,line,p,w,h,c,weight=k,mat=mat,style=style,detail=2)
def detail(m,a,b,c=AL,r=.009,mat='Metal',n=7):
    m.tube(mat,a,b,r,c,n)
def side(n):
    return (vec(0.,-R*.5,0.),.0,2.*B-R) if n==0 else (vec(-R-EA*.5,B,0),90.,EA)
def edge(s,pad=.0):
    # Distance s follows the whole north facade through the corner and onto the return.
    a=2.*B-R
    b=a+R*pi*.5
    s=np.asarray(s)
    theta=np.clip((s-a)/R,.0,pi*.5)
    x=-R+(R+pad)*np.cos(theta)-np.maximum(.0,s-b)
    y=B-R+(R+pad)*np.sin(theta)-np.maximum(.0,a-s)
    return np.stack([x,y,s*.0],axis=-1)
def panel(m,z0,z1,offset,mat,c,uvscale=1.,sz=28,cap=0.):
    length=2.*B-R+pi*R*.5+EA
    s=np.r_[.0,np.linspace(2.*B-R,2.*B-R+R*pi*.5,sz),length]
    q=edge(s,offset)
    m.grid(mat,[q+Z*z0,q+Z*z1],c,texgrid(s/uvscale,-arr([z0,z1])/uvscale))
    if cap>0.:
        for z,flip in ((z1,False),(z0,True)):
            m.grid(mat,[q+Z*z,edge(s,offset-cap)+Z*z],tone(c,.925),flip=flip)

def bricks(m,z0,z1,k,phase):
    # Baked curved bond. 221 x 57 mm pressed clay, 9 mm mortar bed.
    # Sampling each arris twice keeps the outer curve circular to within 0.2 mm.
    L=2.*B-R+pi*R*.5+EA
    random=np.random.default_rng(1405014+k)
    n=int(round((z1-z0)/.066))
    foot=np.arange(n)
    pos=np.arange(-1,ceil(L/.23))
    x,z=np.meshgrid(pos,foot)
    a=((x+.5*(z%2))*.23+.005).ravel();b=a+.221
    ok=(b>.003)&(a<L-.004)
    a=np.maximum(.0,a[ok]);b=np.minimum(b[ok],L)
    h=(z1-z0)/n
    low=(z0+z.ravel()[ok]*h)+.005
    high=low+h-.009
    # Opening areas covered by the opaque window linings still have continuous mortar.
    panel(m,z0,z1,.0,'Plaster','b09c7e',1.27)
    s=np.stack([a,b,b,a],axis=1)
    heights=np.stack([low,low,high,high],axis=1)
    t=np.clip((s-2.*B+R)/R,.0,pi*.5)
    norms=np.stack([np.cos(t),np.sin(t),t*.0],axis=2)
    stagger=random.uniform(.0018,.005,size=(len(a),1))
    # Arc: lift the chords very slightly to prevent losing their centre in the grout.
    arced=(s>2*B-R-.14)&(s<2*B-R+R*pi*.5+.14)
    p=edge(s,.005+stagger+.005*arced)+heights[:,:,None]*Z
    grain=random.uniform(.911,1.032,len(a))
    ragged=random.random(len(a))
    palette=np.array([tint(i) for i in ['e6bc7c','e9c584','edc885','edc680','e5b66f','ddb072','edc88a','e3bd79','d8ad68','e8c287','dec58d']])
    color=palette[random.integers(0,len(palette),len(a))].copy()
    stain=.16*np.exp(-np.square((low-z0)/.254))+.062*np.sin(a*2.22+np.cos(low)*.414)+.28*(ragged<.058)
    color[:,:3]*=(grain-stain)[:,None]
    # The underside picks up less sky light.
    C=color[:,None,:]*arr([.894,.897,1.011,1.018])[None,:,None]
    C=np.clip(C,0.,255.)
    C[:,:,3]=255
    uv=np.stack([s*.612,-heights*.612],axis=2)
    pairs=qq[None]+np.arange(len(a))[:,None,None]*4
    m.raw(MAT,p,pairs,C,n=norms,uv=uv)
    if k==0:
        # Low courses are visible from a few centimetres off the wall.
        for i,j in ((0,1),(1,2),(2,3),(3,0)):
            strip=arr([p[:,i],p[:,j],p[:,j]-.013*norms[:,j],p[:,i]-.013*norms[:,i]]).transpose(1,0,2)
            m.raw(MAT,strip,pairs[:,:,::-1],C*.716)
def cornice(m):
    # Rear mass stays inside both public outlines.
    m.box('Ochre',(-D*.5-.023,-R*.5,H*.5), (D-.046,B*2-R,H),'e1b677')
    m.box('Ochre',(-D*.5-R*.5,B-.5*R-.03,H*.5),(D-R,R+.01,H),'d2ad68')
    m.box('Cement',(-D*.5,-R*.5,H+.04),(D-.04,B*2-R+.09,.106),'b2a38a')
    m.box('Cement',(-D*.5-R*.5,B-.5*R,H+.04),(D-R,R+.04,.1),'b2a38a')
    for dz in (0.,.15):
        arc=edge(np.linspace(2.*B-R,2.*B-R+R*.5*pi,23),.07)
        m.grid('Cement',[arc+Z*(H+dz),np.full_like(arc,(-R,FA,H+dz))],'9c8d7c',flip=dz==0.)
    panel(m,.041,H,-.014,'Ochre','c5ac85',1.78)
    panel(m,.055,1.972,.045,'Stone','c2ac90',1.3,cap=.185)
    panel(m,1.948,2.051,.072,'Cement','9c8267',1.62,cap=.18)
    bricks(m,2.061,4.519,0,0)
    bricks(m,5.84,12.28,1,1)
    for i,z in enumerate((5.834,8.897,11.982,12.341)):
        pad=.094 if i in (1,2) else .163
        panel(m,z-.041,z+.071,pad,'Cement','ebd3a1',1.985,cap=pad+.179)
        panel(m,z+.07,z+.096,pad+.022,LED,'81776c',.851,cap=pad+.171)
    panel(m,11.926,12.373,-.211,'Ochre','e2c190',1.,cap=.131)
    # Low parapet, water cooler, small roof entrance, tanks and antenna wires.
    m.box('Plaster',(-8.33,-4.124,H+1.02),(4.29,4.12,2.241),'cabb92')
    m.box('Cement',(-8.33,-4.124,H+2.147),(4.56,4.37,.143),'a29480')
    for y in (-6.1,-1.64,4.1):
        m.box('Metal',(-6.183,y,H+.61),(1.293,1.541,1.106),'677c81')
        m.box('Metal',(-6.183,y,H+1.186),(1.356,1.59,.111),'c6c7b5')
        for n in range(11):
            m.box('Metal',(-5.531,y,H+.198+n*.083),(.027,1.309,.035),'334141')
        m.tube('Metal',(-6.39,y,H+1.174),(-6.39,y,H+1.57),.159,'837e77',12)
    for a in [-2.13,2.118]:
        p=vec(-6.26,a,H+.1)
        detail(m,p,p+Z*3.7,IRON,.023)
        for i in range(4):detail(m,p+vec(-.44,0.,3.09+.132*i),p+vec(.44,0.,3.09+.132*i),IRON,.011)
    detail(m,(-6.26,-2.13,H+3.1),(-6.26,2.118,H+3.1),BROWN,.014)
def pane(m,y,z,w,h,j,rng):
    # Aged aluminium mullions and a shallow, partly open rolling sun blind.
    with m.at((.0,y,z)):
        m.box('Stone',(.038,0,0),(.148,w+.166,h+.173),'e9cea2')
        m.box(LED,(.101,.0,0.),(.076,w+.049,h+.062),IRON)
        with m.at((.143,.0,.0),90.):
            apartment_window(m,O,w-.076,h-.077,j,'bdd0cc',.167 if rng.random()<.411 else .058)
        sill=rng.choice(['8d8171','9e9081','706357','564d48'])
        m.box('Stone',(.132,0,-h*.5-.063),(.34,w+.233,.107),'ddcdab')
        m.box(LED,(.295,0,-h*.5-.027),(.027,w+.21,.056),'c6b891')
        for t in (-.5,-.165,.165,.5):
            m.box(LED,(.165,w*t,0),(.084,.062,h+.026),sill)
            m.box('Metal',(.209,w*t-.019,0),(.013,.013,h+.021),AL)
        for a in (-.5,.19,.5):
            m.box(LED,(.162,0,h*a),(.081,w,.068),sill)
        count=rng.choice([0,0,1,2,3,5,7,8,12,16,18,21])
        m.box('Metal',(.216,0,h*.5-.02),(.212,w+.137,.178),'a19588')
        for i in range(count):
            m.box(LED,(.231,0,h*.5-.105-.067*i),(.036,w-.019,.064),tone('8f8981',.84+.117*sin(i*.38)),(0,7,0))
        if count>1:m.box(LED,(.227,0,h*.5-.074-.067*count),(.051,w+.006,.048),IRON)
        if rng.random()<.371:
            for z1 in [-.67,-.239,.289]:
                m.box(LED,(.392,0,z1),(.036,w+.163,.036),BROWN)
            for t in np.arange(-w*.51,w*.5+.051,.163):
                m.box(LED,(.392,t,-.278),(.019,.018,1.153),BROWN)
            for s in (-.5,.5):
                detail(m,(.0,w*s,.294),(.39,w*s,.294),BROWN,.023)
                detail(m,(.0,w*s,-.748),(.39,w*s,-.748),BROWN,.023)


def emblem(m,x,z,r,small=False):
    """Fictional radiating sun and folded envelope in a navy ring."""
    with m.at((x,.0,z),0,r):
        detail(m,-X*.045,X*.038,CREAM,.994,LED,48)
        m.hoop(LED,(.04,.0,.0),.916,.06,NAVY,X,44,7)
        for i in range(17):
            t=pi*(i/16.)
            with m.at((.06,.0,.0),(0,0,degrees(t))):
                m.box(LED,(0.,.708,.0),(.028,.211,.046),GOLD)
        m.disc(LED,(.057,.0,.136),.491,YELLOW,X,26)
        m.bevel(LED,(.085,.0,-.192),(.064,1.235,.747),.03,NAVY)
        m.pipe(MAT,[(.132,-.587,.111),(.132,0.,-.213),(.132,.587,.111)],.031,WHITE,6)
        for s in (1,-1):
            detail(m,(.132,.202*s,-.159),(.132,.574*s,-.483),WHITE,.027,MAT)
        if not small:
            for i in range(4):
                detail(m,(.05,.72*(-1)**i,.72*(-1)**(i//2)),(.066,.72*(-1)**i,.72*(-1)**(i//2)),AL,.025)
def windowRows(m,scene):
    rng=seed('Tajrish dispatch')
    for face in range(2):
        o,a,width=side(face)
        count=6 if face==0 else 4
        w=width/count
        with m.at(o,a):
            for n,z in enumerate((7.283,10.415)):
                for i in range(count):
                    y=(i-(count-1)*.5)*w
                    pane(m,y,z,w*.662,1.617,rng.randrange(16),rng)
                    if (i==2 and n==0) or (face==0 and i==0 and n==1):
                        with m.at((.113,y+.144,z-1.241),90.):
                            ac(m,0,0,.781,rng)
                        m.pipe('Rubber',[(.259,y+.41,z-1.312),(.229,y+.673,z-1.467),(.19,y+.967,z-1.477),(.11,y+1.089,z-1.462),(.089,y+1.091,z-.51)],.022,'685749',7)
                    if n or i==0:continue
                    m.pipe('Rubber',[(.134,y-.5*w,5.938),(.165,y-.17,5.961),(.151,y+.5*w,5.933)],.012,IRON,6)
            for y in (-width*.5+.122,width*.5-.144):
                detail(m,(.13,y,.47),(.13,y,12.29),BROWN,.059,LED,10)
                for z1 in (.996,2.33,3.791,6.291,8.887,11.897):
                    detail(m,(.128,y,z1-.02),(.128,y,z1+.049),AL,.074,LED,10)
    for n in range(3):
        t=pi*(.131+.122*n)
        with m.at(vec(-R,FA,0.)+polar(t,R+.079),degrees(t)):
            for z in (7.391,10.454):
                m.box(LED,(.0,.0,z),(.098,.369,1.962),IRON)
                for j in range(3):
                    m.box('DarkGlass',(.044,.0,z+.637*(j-1)),(.066,.299,.548),'344451')
                for y in (-.174,.174):
                    m.box('Metal',(.068,y,z),(.049,.027,1.962),AL)
def fascia(m,scene):
    panel(m,4.513,5.722,.376,'EnamelPaint',YELLOW,.62,cap=.49)
    for z,h,c,offset in ((4.41,.133,IRON,.32),(4.483,.085,AL,.398),
            (4.528,.016,'15845b',.398),(4.55,.025,WHITE,.398),(4.578,.016,'c9282f',.398),
            (5.709,.077,AL,.393),(5.776,.031,BROWN,.467),(4.643,.022,'e5a32a',.377)):
        panel(m,z,z+h,offset,LED,c,1.1,cap=.135)
    for k in range(2):
        o,a,w=side(k)
        with m.at(o,a):
            gap=2.159 if k==0 else 1.893
            for y in np.linspace(-.5*w,.5*w,1+round(w/gap)):
                m.box(LED,(.378,y,5.104),(.007,.012,1.067),'d89f36')
                for z in (4.693,5.645):detail(m,(.379,y,z),(.392,y,z),'97642a',.012)
            for s in (-1,1):
                m.box(LED,(.218,s*w*.501,5.091),(.428,.046,1.322),AL)
            emblem(m,.406,5.167,.431)
            channel(m,'POST',vec(.416,.265*w,5.153),.277*w,.669,NAVY,'162240',.054,LED,fa=False,w=846,spacing=46)
            channel(m,'پست',vec(.415,-.269*w,5.177),.283*w,.781,NAVY,'152442',.048,LED,w=890)
            for w0 in np.arange(-.5*w+.56,.5*w,.983):
                m.box('White',(.268,w0,4.391),(.097,.716,.031),'fff7ce')
            for w0 in (-.267*w,.0,.267*w):
                m.pipe(LED,[(.239,w0,5.855),(.966,w0,5.94),(.984,w0,5.846)],.022,'403b3c',8)
                m.bevel(LED,(.97,w0,5.784),(.17,.428,.098),.024,IRON,(0,26,0))
                m.box('Sign',(.936,w0,5.743),(.161,.346,.024),'ffe5b7',(0,26,0))
                scene.light(world(m.point((1.157,w0,4.213))),'ffda87',52.,4.312)
        # End return plates of the projecting pelmet.
        if k==1:continue
    t=pi*.25
    with m.at(vec(-R,FA,0)+polar(t,R+.384),45):
        m.bevel(LED,(.0,.0,5.143),(.142,1.456,.913),.067,NAVY,steps=3)
        tiny(m,'تجریش',vec(.077,0.,5.264),1.167,.419,'fff0ca',876,'Sign')
        tiny(m,'TAJRISH',vec(.077,0.,4.901),1.261,.182,WHITE,791,'White','Manrope')
def postbay(m,y,w,style,rng):
    z=groundAt(m,y)
    top=4.403
    h=top-z
    with m.at((.087,y,z)):
        if style==0:
            # A rolling steel shutter with a locked side channel.
            m.box(MAT,(.072,0,h*.5),(.151,w,h),IRON)
            n=round((h-.132)/.085)
            for i in range(n):
                m.box('Metal',(.168,.0,.122+(h-.131)*(i+.5)/n),(.034,w-.118,(h-.131)/n-.004),tone('8f8b84',.89+.038*sin(i*.933)),(0,5,0))
            for s in (-1,1):
                m.box(LED,(.178,w*.475*s,h*.5),(.16,.093,h+.03),BROWN)
            m.box('Metal',(.182,0,.148),(.072,w,.123),'827970')
            m.box(LED,(.204,0,.213),(.04,.173,.153),AL)
            m.bevel('Metal',(.248,.0,.172),(.04,.091,.084),.012,'a88a4b')
            m.hoop('Chrome',(.253,0,.224),.033,.007,AL,X,14,5)
            return
        m.box('Stone',(.137,.0,.04),(.304,w,.266),'b2ac92')
        m.box('Stone',(.167,.0,.204),(.364,w,.112),'decaae')
        m.box('Cabinet',(.004,0,h*.512),(.031,w,h*.978),'6a594d')
        # Notices, dispatch slots and envelopes behind a dusted screen.
        span=w-.111
        if style==1:
            # Public notices are authored in Persian and English. All numbers are invented.
            m.box(LED,(.068,.0,h*.562),(.096,span,.956*h),NAVY)
            m.box('Cabinet',(.12,0.,1.631),(.02,span-.169,2.147),'ece2ce')
            m.box('Cabinet',(.135,.0,2.55),(.016,span-.17,.31),NAVY)
            tiny(m,'اداره پست تجریش',vec(.148,.0,2.567),span-.231,.146,WHITE,786,'White')
            for j,l in enumerate(['ساعت کار','شنبه تا چهارشنبه','۸ تا ۱۵','پنجشنبه','۸ تا ۱۲']):
                tiny(m,l,vec(.151,.0,2.178-.299*j),span-.287,.137,NAVY if j else 'a73721',832)
                m.box('Solid',(.146,0.,2.019-.299*j),(.005,span-.312,.009),'a9a391')
            tiny(m,'ممنون که نوبت را رعایت می‌کنید',vec(.149,0.,.721),span-.223,.113,'9e3b2c')
        elif style==2:
            for i in range(8):
                m.box(LED,(.089,.0,.52+.291*i),(.174,w,.043),'74583e')
                count=6 if i%2 else 5
                step=(w-.14)/count
                for j in range(count):
                    col=rng.choice(['c69e70','8e653f','765537','bc9768','d7a875'])
                    hh=rng.uniform(.116,.265);u=(j+.5-count*.5)*step
                    m.box('Cabinet',(.111,u,.54+.291*i+hh*.5),(.111,step*.94,hh),col)
                    m.box('Cabinet',(.17,u,.54+.291*i+hh*.5),(.007,step*.17,hh),'e1be8b')
                    if rng.random()<.49:
                        m.box('Cabinet',(.173,u+.065,.544+.291*i+hh*.5),(.009,.114,.059),CREAM)
            m.box('Sign',(.159,0,h-.262),(.101,w*.72,.053),'fff1cb')
        else:
            m.box(LED,(.036,0,h*.535),(.065,span,h*.92),'281f1f')
            m.box('Cabinet',(.086,0,.506),(.05,span,.714),'26231d')
            m.box('Cabinet',(.169,.0,2.545),(.046,span,.263),'dfae45')
            tiny(m,'ارسال و تحویل مرسوله',vec(.199,.0,2.554),span-.3,.181,'141f43',751)
            for i in range(5):
                u=(i-2)*span*.184
                m.box('Cabinet',(.127,u,1.172),(.057,.21,.636),rng.choice(['eee5d7','f3e578','8ec5cb','f2d9a6']))
            m.box(LED,(.146,0,1.034),(.158,span,.056),'36404a')
            m.box('Cabinet',(.189,0.,1.682),(.083,span*.551,.293),NAVY)
            tiny(m,'پست پیشتاز',(.237,.0,1.711),span*.46,.155,WHITE,790,'White')
        m.rect('ShopGlass',(.251,0.,(h+.174)*.5),span,h-.206,'90b8c231',right=Y)
        for s in (-1,1):
            m.box(LED,(.262,w*.481*s,h*.48),(.131,.108,h*1.041),IRON)
            m.box('Metal',(.332,w*.481*s,h*.48),(.016,.036,h*1.041),'9c9689')
        for dz in (.269,h-.562,h-.157):
            m.box(LED,(.256,0.,dz),(.135,w,.068),IRON)
        if style==1:return
        m.box(LED,(.232,0,h*.5+.083),(.145,.045,h-.167),BROWN)
        # Welded square grille. Keep the writing on the counter legible between rails.
        n=max(5,round(span/.231))
        if n%2:n+=1
        for u in np.linspace(-span*.5,span*.5,n+1):
            if style==3 and abs(u)<span*.321:
                m.box('Metal',(.326,u,.631),(.024,.019,.772),'a7a193')
                m.box('Metal',(.326,u,(h+2.041)*.5),(.024,.019,h-2.041),'a7a193')
            else:
                m.box('Metal',(.326,u,(h+.226)*.5),(.024,.019,h-.226),'a7a193')
        for dz in np.arange(.32,h-.1,.219):
            if style==3 and 1.01<dz<2.017:
                for s in (-1,1):m.box('Metal',(.34,s*.415*span,dz),(.018,.177*span,.018),'918779')
            else:m.box('Metal',(.34,0.,dz),(.019,span,.018),'918779')
        if style==3:
            for s in (-1,1):
                m.pipe('Metal',[(.263,.148*s,1.039),(.432,.148*s,1.044),(.431,.148*s,1.468),(.299,.148*s,1.481)],.018,'c8bfa9',9)
        m.box(LED,(.304,0.,h-.048),(.286,w+.034,.111),'8a847e')
def groundAt(m,y):
    return level(*m.point([.343,y,.0])[:2])
def street(m,scene):
    rng=seed('stamp office')
    for j in range(2):
        o,a,w=side(j)
        with m.at(o,a):
            segments=[(2.244,0),(2.552,0),(3.056,2),(2.306,1),(2.991,3),(2.031,2)] if j==0 else [(2.51,2),(2.461,1),(2.66,0),(2.211,0)]
            pad=(w-sum(i[0] for i in segments))/(len(segments)+1)
            u=-w*.5+pad
            for width,k in segments:
                postbay(m,u+width*.5,width,k,rng)
                u+=width+pad
            scene.block(world(m.point([.131,0.,.0])),(.344,w*.5),yaw+a)
    # Folded stone return and a small blue corner plaque.
    with m.at(vec(-R,FA,0)+polar(pi*.25,R+.067),45):
        m.bevel('EnamelPaint',(.029,0.,3.597),(.095,1.025,.454),.036,'155497',steps=2)
        m.box('White',(.078,.0,3.592),(.006,.996,.008),'f4e3bd')
        tiny(m,'میدان تجریش',(.08,.0,3.698),.887,.159,WHITE,783,'White')
        tiny(m,'TAJRISH SQ.',(.08,.0,3.487),.923,.111,WHITE,801,'White','Manrope')
        scene.block(world(m.point([-.124,.0,0.])),(.219,1.061),yaw+45.)



def build():
    scene=Layout('Pishtaz')
    m=Mesh('PishtazHouse')
    cornice(m);windowRows(m,scene);fascia(m,scene)
    item(m,scene,422.)
    m=Mesh('PishtazCounter')
    street(m,scene)
    item(m,scene,129.)
    block(scene,vec(-.5*D,-.5*R,0.),(.5*D,B-.5*R))
    block(scene,vec(-.5*EA-R,B-.5*R,0.),(.5*EA,R*.5))
    # Decorations and sidewalk fittings use the same survey transformation.
    scene.save()
    path=data/'districts.txt'
    ids=path.read_text(encoding='utf8').split()
    if scene.tag not in ids:path.write_text('\n'.join(ids+[scene.tag])+'\n',encoding='utf8')

def survey():
    from District import properties
    import Frontage as F
    properties(Layout('district shell'))
    # Reuse the detailed shop kit instead of reauthoring all the other shops.
    scene=Layout('Frontage')
    F.place(scene)
    F.context(scene)
    scene.save()
    for p,q in zip(corners,[vec(0,B),vec(0.,-B),vec(-D,-B),vec(-D,B)]):
        print('outline residual %.4fm'%float(dist(p-world([*q,0.])[:2])))
    print('incline %.2f%%'%((level(.0,-B)-level(.0,B))/(2.*B)*100.))

if __name__=='__main__':
    import sys
    if '--survey' in sys.argv:survey()
    build()

