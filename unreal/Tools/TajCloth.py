"""Street wardrobe. All sizes in metres unless a function is building the scarf in cm."""
from Groom import *
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d,gaussian_filter
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh
def nudge(v,height):
    return v[...,None]*Z*height
def veil(b,i):
    # A continuous, folded piece of cloth. The top curves through 180 degrees and
    # both sides fall past the ear onto separate shoulder and chest profiles.
    q=Mesh('Scarf')
    key='Termeh' if i==7 else 'Pashmina'
    cloth={3:'ab4240',7:'fff7ec',9:'267579'}[i]
    piping={3:'de9d76',7:'d3a15b',9:'d8ce9f'}[i]
    edge={3:6.175,7:8.273,9:3.17}[i]
    crown={3:17.42,7:16.226,9:19.237}[i]
    spread={3:.697,7:.334,9:1.276}[i]
    def actor(v):return b.hp+arr(v)*.01
    section=[]
    u=np.linspace(.0,1.,43)
    t=np.linspace(-.5*pi,.5*pi,53)
    for s in u:
        # Draw the lip forward at the temple. The fold is fuller over the hairline.
        x=lerp(edge,-11.61,s)+.246*np.sin(s*7.)
        dx=x-1.
        w=sqrt(max(.026,1.-(dx/13.54)**2))
        fold=.14*sin(33.*s)+.101*cos(54.*s+i*.637)
        y=(9.37+1.22*spread)*w+fold+.543*(1.-s)
        z0=2.08+fold
        zmax=lerp(crown,5.5,smooth((s-.49)/.6))
        if i==7:zmax-=2.47*smooth((.32-s)/.42)
        if i==9:zmax+=1.41*gaussian_at(s,.397,.21)-1.28*gaussian_at(s,.02,.22)
        h=(zmax-z0)*(.913+.08*w)
        x1=x+np.sin(t)**2*(1.23+.412*(1.-s)+1.52*s)+.236*np.sin(4*t+6*s)
        y1=y*np.sin(t)+.215*np.cos(3.291*t+12.*s)+np.sin(t)*s*1.44
        z1=z0+h*np.cos(t)+.12*np.sin(10.*t+23.*s)+.126*np.cos(8.*t-8.*s)
        arch=np.stack([x1,y1,z1],axis=1)
        falls=[]
        for sg in [-1,1]:
            left=sg<0
            a=arch[0 if left else -1]
            side=sg*(.465*sin(17*s+sg*2.63)+.238*sin(29*s-.16))
            chest=.616*cos(s*32+sg*2.12)+.233*sin(53.*s+2.21)
            seam=sg*(1.-s)
            shoulder=[13.43-27.56*s+chest,sg*(11.12+3.78*sin(pi*s)+spread+2.51*(1.-s))+side,-12.71-3.775*sin(pi*s)]
            step1=[a[0]+1.37-2.*s,a[1]+side+sg*(.42+spread),-3.27]
            step2=[11.47-23.*s,sg*(9.882+3.416*sin(pi*s)+.521*spread)+side,-8.324]
            cover=[15.52-34.11*s+chest,sg*(9.52+8.513*sin(pi*s)+spread)+side,-18.521-3.432*sin(pi*s)]
            tail=[18.541-36.891*s+chest*1.334,sg*(5.213+11.483*sin(pi*s))+.312+side,-36.+(9.79 if left else 6.512)*sin(pi*s)+s*1.22]
            pts=np.stack([a,step1,step2,shoulder,cover,tail])
            a0=np.arange(len(pts))
            strip=PchipInterpolator(a0,pts,axis=0)(np.linspace(.0,5.,36))
            strip[:,0]+=.247*np.sin(np.linspace(0,2.125*pi,len(strip)))*cos(17.*s+.37*sg)
            falls.append(strip)
        section.append(np.concatenate([falls[0][:0:-1],arch,falls[1][1:]]))
    layer=gaussian_filter(arr(section),(.61,.351,.0))
    for j in (0,1,3,-3,-1):
        chord=layer[j]
        width=.095 if j in [0,-1] else .034
        q.pipe('Tailor',actor(chord),width*.01,piping if j!=3 else tone(piping,.618),n=5)
    roll=np.linspace(0.,1.,layer.shape[1])
    tint0=tone(cloth,np.clip(.918+.053*np.cos(47*u[:,None]+3.4*roll)+.083*np.sin(28*u[:,None]+13.*roll),.71,1.124))
    q.grid(key,actor(layer),tint0,uv=texgrid(np.linspace(0.,1.7,len(roll)),np.linspace(0.,.43,len(u))),flip=True)
    # Taper the fold gently over the front seam at each shoulder.
    # Gather across the back, close the nape and lap over the collar.
    section=layer[-1]
    rear=np.stack([lerp(section,section*vec(.81,0,.913)+vec(-6.73,.0,-.78),v) for v in np.linspace(0.,1.,12)])
    q.grid(key,actor(rear),tone(cloth,.826),texgrid(np.linspace(.0,1.77,len(roll)),np.linspace(.43,.711,12)),flip=True)
    a=np.linspace(-1.25,1.25,67)
    loop=[]
    for u in np.linspace(.0,1.,34):
        drop=u*11.83+2.88*np.sin(a*1.21+.77*u)
        x=2.4+np.cos(a)*(11.83+2.*u)+.722*np.sin(21.*u+2.63*a)+1.355*u
        y=np.sin(a)*(11.391+4.822*u)+np.cos(a+1.8)*1.721
        z=-9.75-4.637*np.cos(a)-drop-1.114*np.sin(11.*u+2.5*a)
        # Extend across the lapel by following the slope of the chest.
        x+=1.35+1.18*smooth(u/.41)+1.41*np.abs(np.sin(a))
        y*=1.123
        z+=.626*np.sin(2.21*a+u*.523)
        loop.append(np.stack([x,y,z],axis=1))
    q.grid(key,actor(loop),tone(cloth,.932),texgrid(np.linspace(0.,.684,len(a)),np.linspace(.04,.273,len(loop))))
    q.pipe('Tailor',actor(loop[-1]),.00133,piping,n=5)
    q.pipe('Tailor',actor(loop[0]),.00093,tone(piping,.636),n=5)
    result=asrig(q,b)
    for name,v,r,f in result:
        # The crown turns with the skull, the folds settle against the collar.
        r[:,5]=smooth((v['p'][:,2]-b.hp[2]+.177)/.176)
    return result
def gaussian_at(x,c,w):return exp(-((x-c)/w)**2)

def surface(section):
    name,v,r,f=section
    p=v['p']
    tri=np.int32(f.reshape(-1,3))
    scene=rtc.EmbreeScene()
    mesh=TriangleMesh(scene,np.float32(p),tri)
    def find(y,z):
        y=np.broadcast_to(y,z.shape)
        origins=np.float32(np.c_[np.full(len(y),.634),y,z])
        directions=np.float32(np.tile(-X,[len(y),1]))
        response=scene.run(origins,directions,output=1)
        a=origins+response['tfar'][:,None]*directions
        a[response['geomID']<0,0]=.077
        return a
    return find

def closures(b,i,wardrobe,shop=False):
    name,v,r,f=wardrobe[0]
    if name=='male_casualsuit01' and i==1:
        # Boundaries follow the original UV islands, independent of the drape in world space.
        u=v['uv'][:,0]
        v['c']=np.where(((u>.35)&(u<.716))[:,None],tint('34465e05'),tint('8f354b09'))
    m=Mesh('Fastenings')
    scan=surface(wardrobe[0])
    if name in ('male_casualsuit01','male_casualsuit03'):
        z=np.linspace(b.hp[2]-.537,b.hp[2]-.222,89)
        row=scan(.0,z)
        # Pressed seams crossing the pattern, button shank and perimeter.
        row[:,0]=gaussian_filter1d(row[:,0],.821)
        base=vec(.0012,.0,.0)
        for sign in [-1.,1.]:
            seam=row+vec(.00147,sign*.0127,0.)
            m.pipe('Tailor',seam,.000615,'d5c5b6' if i in [2,9] else '513d37',n=4)
        for j,a in enumerate(row[4::19]):
            if a[0]<.082:continue
            p=a+base
            col='e8d3b4' if i!=10 else '766a5b'
            m.tube('Earring',p-X*.003,p+X*.002,.00611,col,n=12)
            m.hoop('Earring',p+X*.002,.00573,.000541,'cba980',axis=X,n=12,sides=4)
            m.tube('Tailor',p+X*.0024-Z*.002,p+X*.0024+Z*.002,.000912,'784e37',n=4)
    if name=='male_elegantsuit01':
        # Folded linen set behind the jacket welt.
        z=b.hp[2]-.327
        a=scan(.099,arr([z]))[0]
        col='dfd9bc'
        m.box('Woven',a+vec(.003,.0,-.005),(.008,.076,.023),'212d44',(0.,.0,-4.))
        for k in range(3):
            pt=scan(.08+.016*k,arr([z]))[0]
            m.box('Woven',pt+vec(.005,.0,.013),(.006,.019,.014+.004*k),col,(.0,.0,-23.+k*11.))
    if shop or i not in [0,1,5,8,10]:return asrig(m,b,head=0.)
    # The strap sits above the actual posed fabric. A second stitched line follows the leather.
    color={0:'4c3024',1:'95402c',5:'674535',8:'504b35',10:'272b34'}[i]
    ring='d8a75e' if i not in [0,10] else 'b7b2aa'
    h=b.hp[2]
    p=vec(.127,-.157,h-.704)
    z=np.linspace(h-.172,h-.608,111)
    y=np.linspace(.103,-.128,len(z))
    front=scan(y,z)
    front[:,0]=gaussian_filter1d(front[:,0],3.06)
    front[:,0]=np.maximum(front[:,0]+.0178,np.interp(z,[h-.614,h-.4,h-.19],[.16,.139,.114]))
    start=np.stack([vec(-.108,-.133,h-.581),vec(-.127,-.062,h-.423),vec(-.136,.064,h-.251),vec(-.081,.099,h-.146),vec(-.031,.102,h-.103),vec(.024,.106,h-.095),vec(.065,.108,h-.113),front[0]])
    edge=PchipInterpolator(np.arange(len(start)),start)(np.linspace(0.,len(start)-1,56))
    strap=np.concatenate([edge[:-1],front])
    shift=(.0124 if i==1 else .0137)*unit(np.cross(np.gradient(strap,axis=0),X))
    shift[:,1]=abs(shift[:,1])
    shift[:,2]=np.where(strap[:,2]>h-.184,.0,shift[:,2])
    m.grid('Jacket',[strap-shift,strap+shift],color,texgrid(np.linspace(0.,1.47,len(strap)),[.0,.031]))
    for d in [-1.,1.]:
        m.pipe('Jacket',strap+d*shift,.00174,tone(color,.745),n=5)
        m.pipe('Tailor',strap+d*.774*shift+X*.00141,.000557,'cda885',n=4)
    with m.at(p,r=-26.):
        m.bevel('Jacket',O,(.091,.241,.187),.018,color,steps=3)
        m.bevel('Jacket',(.048,0,.031),(.012,.239,.113),.005,tone(color,1.16),steps=2)
        for j in (-1,1):
            m.ball('Earring',(.054,.093*j,.015),(.003,.005,.005),ring,n=8)
            m.hoop('Earring',(.0,j*.104,.089),.011,.00191,ring,X,n=12)
            m.pipe('Jacket',arr([(.041,j*.113,.085),(.054,j*.113,.072),(.054,j*.113,-.013),(.054,j*.1,-.025),(.054,0.,-.025)]),.0015,tone(color,.614),n=5)
            m.pipe('Tailor',arr([(.0538,j*.104,.084),(.055,j*.104,-.011),(.055,j*.097,-.019),(.055,.0,-.019)]),.000669,'d89763',n=4)
        m.bevel('Earring',(.057,0,.0),(.008,.037,.021),.003,'c38843')
        m.hoop('Earring',(.063,0,0),.0116,.0019,'f8c470',X,n=13)
        m.box('Jacket',(.063,0,-.052),(.006,.024,.054),tone(color,.844))
    return asrig(m,b,head=0.)
