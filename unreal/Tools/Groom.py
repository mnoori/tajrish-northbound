"""Guide curves in the actor's pre-scale coordinate frame, expanded into 3-D tapered locks,
per-strand ribbons and flyaways. Each root gets a frame transported along the guide.
"""
from PortraitFit import *
def rigPoint(b,p):return (arr(p)*.001+b.offset)*b.scale
def feature(a):
    b=a.b
    m=Mesh('FaceDetails')
    # Individual lash filaments driven by the same closed-lid arc as face vertices.
    r=seed('Nightfall')
    for sg in [-1.,1.]:
        lo=np.array([17.6,20.,24.,28.,31.,35.,38.,41.,42.])
        height=CubicSpline(lo,[673.6,676.6,678.5,679.3,679.6,679.03,678.,675.5,675.1])
        depth=CubicSpline(lo,[124.1,124.8,126.6,128.,127.82,126.65,125.,122.,121.4])
        for k in np.linspace(19.,41.6,70):
            k+=r.uniform(-.145,.135);z=height(k);root=vec(depth(k),k*sg,z)
            s=sat((k-18.)/17.)**.68
            length=r.uniform(3.7,6.55)*(.46+s*.73)
            dirs=vec(.84,(.64+s*.52)*sg,.34+r.uniform(.0,.36))
            h=np.linspace(0.,1.,6)
            pts=root+h[:,None]*length*dirs+Z*h[:,None]**2*length*.5
            base=a.warp(root[None,:])[0][0]
            q=rigPoint(b,pts-root+base)
            lift=np.interp(k,[17.,21.,25.,30.,34.,38.,40.,41.6],[.03,.66,.97,1.,1.,.65,.32,.02])
            m.pipe('GazeLine',q,np.linspace(.000152,.000037,len(h)),opacity('1b100e',lift),n=3)
    return asrig(m,b,mode='lash')
def pendant(b,variant=0):
    m=Mesh('SunStud')
    for sg in [-1,1]:
        with m.at(rigPoint(b,[59,73*sg,635]),r=-14*sg):
            m.ball('Earring',O,vec(.0042,.004,.0048),'ffcb78',n=14)
            m.hoop('Earring',(0,.001*sg,-.018),.014,.00143,'f7bc66',axis=X,n=26)
            for a1 in np.linspace(-.82,.82,7):
                p=vec(0,.013*sin(a1),-.018-.013*cos(a1))
                m.ball('Earring',p,(.0019,.0019,.0019),'ffd792',n=8)
            m.ball('Pearl',(.001,0,-.039),(.0038,.00465,.0073),'07cbb6',n=12,e=.91)
            m.tube('Earring',(0,0,-.031),(0,0,-.036),.0013,'e3a653',n=9)
    return asrig(m,b)
def curve(d,n=36):
    D=arr(d);t=np.r_[0,np.cumsum(dist(np.diff(D,axis=0)))]
    return CubicSpline(t/t[-1],D,bc_type='natural')(np.linspace(0,1,n+1))
def longGuide(sg,t,r,rng,style=0):
    # A slight off-centre part and alternating S curves. The innermost layer is dense.
    bend=pi*t
    front=(1.-t)
    a=-.31+t*1.55
    rad=85.
    shade=sin(pi*t)
    sep=-7.-4.*sin(3.*t)
    rootX=124.-178.*t
    rootY=sep+sg*(.52+max(t-.82,0.)*218)
    top=678.+103.*sqrt(max(.26,1.-((rootX-38.)/108.)**2-(rootY/77.)**2))
    center=54.+61.*front-130.*t**.84
    edge=133.-191.*sin(.5*pi*t)**1.16
    frontX=111.-182.*sin(pi*.5*t)**1.31
    # x of temple path must stay outside the ear at 650 mm.
    wave=cos((t+.09)*3.22)
    bulge=10.5*r+rng.uniform(-2.55,2.55)
    rearT=sat((t-.61)/.41)
    ry=sg*(1.-.93*rearT**1.44)
    root=vec(rootX,rootY,top-6.+r*3.)
    root[1]*=.78
    broad=sg*(1. if sg==1 else 1.05)
    wisps=1.6*r
    top1=vec(129.-176.*t,sep*.82+broad*(22.-8.*t),top+6.+bulge*.26+1.9*sin(pi*t))
    top2=vec(edge+4.+5.*r*cos(bend),broad*(37.+17.*t),753.+19.*shade+bulge*.72-9.*front**7)
    ear1=vec(112.-171.*sin(.5*pi*t)**1.5+6.*r*cos(bend),ry*(66.+7.*shade+bulge-9.*front**10),720.+17.*shade+bulge)
    ear2=vec(frontX+7*r*cos(bend),ry*(83.+8.*shade+bulge-15.*front**8),676.+5.*shade+rng.uniform(-4.,5.))
    ear3=vec(frontX+4.+7.*cos(5.*t)+9.*r*cos(bend),ry*(92.+bulge-8.*front**8+4.*sin(4.*t)),632.)
    part=.25 if sg==1 else .31
    flow=t<part
    turn=(t/part if flow else (t-part)/(1.-part))
    drop=8.*cos(t*11.1+r*3.2)
    endZ=(322. if flow else 290.)+rng.uniform(-32.,44.)+52.*max(r,0.)+drop+22.*sg
    if flow:
        # Locks pass in front of the collar; the edge turns out at the shoulder.
        e1=vec(100.+31.*(1.-turn)+bulge,sg*(65.+46.*turn+drop),593.)
        e2=vec(142.+12.*(1.-turn)+bulge,sg*(82.+39.*turn+drop),548.)
        e3=vec(161.+15.*(1.-turn)+bulge,sg*(79.+43.*turn+drop),499.)
        e4=vec(174.+14.*(1.-turn)+bulge,sg*(66.+40.*turn+drop),449.)
        e5=vec(192.+11.*(1.-turn)+bulge,sg*(77.+35.*turn+drop),405.)
        e6=vec(205.+8.*(1.-turn)+bulge,sg*(87.+34.*turn+drop+rng.uniform(-13.,9.)),endZ)
    else:
        # Back sections separate over the shoulders.
        dep=sin(.5*pi*turn)
        side=sg*(.065+.945*cos(1.56*turn))
        e1=vec(-16.-63.*dep-bulge,side*(106.+bulge+drop),593.)
        e2=vec(-69.-43.*dep-bulge,side*(112.+bulge+drop),535.)
        e3=vec(-98.-39.*dep-bulge,side*(124.+bulge+drop),486.)
        e4=vec(-120.-20.*dep-bulge,side*(111.+bulge+drop),446.)
        e5=vec(-122.-18.*dep-bulge,side*(120.+bulge+drop),397.)
        e6=vec(-129.-14.*dep-bulge,side*(139.+bulge+drop),endZ)
    pts=curve([root,top1,top2,ear1,ear2,ear3,e1,e2,e3,e4,e5,e6],46)
    k=np.linspace(0,1,len(pts))[:,None]
    phi=13.*t+r*2.+rng.uniform(-.4,.4)
    fly=np.sin(k*27.+phi)*vec(3.,6.,1.)+np.cos(k*18.+phi)*vec(2.,-5.,.6)
    pts+=fly*(.1+smooth(k*3.)*(.66+r*.19))
    from scipy.ndimage import gaussian_filter1d
    pts=lerp(pts,gaussian_filter1d(pts,1.38,axis=0,mode='nearest'),smooth(k*4.)*.85)
    pts[:,2]+=(5.*np.exp(-((pts[:,0]-36.)/76.)**2)*smooth((pts[:,2]-734.)/52.))
    pts[:,1]-=sg*9.*smooth((pts[:,2]-738.)/45.)*smooth(k[:,0]*15.)
    pts[:,1]-=sg*10.4*(1.-smooth(k[:,0]*8.))*(.8+.2*r)
    cap=795.+3.*r-((pts[:,0]-34.)**2*.00465)-.0041*pts[:,1]**2
    pts[:,2]=np.minimum(pts[:,2],cap)
    return pts,flow
def axesFor(q,sg,flow,spin):
    T=unit(np.gradient(q,axis=0))
    C=q-vec(34,0,671)
    C[:,2]=np.clip(C[:,2],0.,108.)
    n=unit(C)
    W=unit(np.cross(T,n))
    N=unit(np.cross(W,T))
    # Keep successive lateral vectors on the same side even at a high-twist root.
    for j in range(1,len(W)):
        if np.dot(W[j],W[j-1])<0.:
            W[j]*=-1;N[j]*=-1
    h=np.linspace(0.,1.,len(q))[:,None]
    angle=spin*np.sin(h*4.+sg)+.35*np.cos(9.*h)
    from scipy.ndimage import gaussian_filter1d
    W=unit(gaussian_filter1d(W,2.25,axis=0))
    N=unit(np.cross(W,T))
    w=W*np.cos(angle)+N*np.sin(angle)
    n=unit(np.cross(w,T))
    return T,w,n
def ribbon(m,name,b,q,n,w,color,idx,size,fold=.12,clip=False):
    u=np.linspace(-1.,1.,5 if not clip else 2)[None,:,None]
    t=np.linspace(0.,1.,len(q))[:,None,None]
    width=size*(.078+.96*smooth(t*6.))*(1.-.89*smooth((t-.64)/.37))
    qq=q[:,None,:]+width*(w[:,None,:]*u-n[:,None,:]*u*u*fold)
    ns=unit(n[:,None,:]+2.*fold*w[:,None,:]*u)
    edges=[(.029,.248),(.27,.49),(.515,.739),(.753,.978)]
    x0,x1=edges[idx]
    uv=texgrid(np.linspace(x0,x1,u.shape[1]),np.linspace(.008,.993 if idx else .965,len(q)))
    c=tone(color,.66+.4*smooth(t[:,:,0]*5.)+.15*t[:,:,0],a=None)
    c=np.tile(c,(1,u.shape[1],1));c[:,:,3]=(t[:,:,0]**1.5)*255.
    m.grid(name,rigPoint(b,qq),c,uv,ns)
def silk(b,style=0):
    r=seed('Almond Tree 917')
    m=Mesh('Hair')
    for sg in [-1.,1.]:
        for layer,count in enumerate([32,31,28,24,27]):
            for i in range(count):
                t=np.clip((i+r.uniform(-.27,.27))/(count-1),0.,1.)
                level=(layer-1)*.396+r.uniform(-.155,.153)
                point,front=longGuide(sg,t,level,r,style)
                _,w,n=axesFor(point,sg,front,r.uniform(-.405,.405))
                width=r.uniform(11.,14.1) if layer<2 else r.uniform(5.9,10.3)
                idx=(0 if layer<1 else r.choice([0,0,1]) if layer<3 else r.choice([1,2,2]) if layer==3 else 3)
                base=r.choice(['e9c6b4','e1bfa7','e7d6c6','ebd9bb','ffddb2','edcabb'])
                if idx>=2:base=r.choice(['987870','9b8175','8d796e','a88c7c'])
                ribbon(m,'Locks',b,point,n,w,base,idx,width,fold=r.uniform(.12,.27))
                if layer>=2:
                    for _ in range(3 if layer>2 else 2):
                        h=np.linspace(0.,1.,len(point))[:,None]
                        radius=r.uniform(.086,.194)
                        delta=r.uniform(-1.,1.)*width
                        wave=r.uniform(-3.,3.)
                        pos=point+w*(delta+2.7*np.sin(h*17.+wave))+n*(4.8+r.uniform(.3,4.8)*np.sin(h*16.+wave)+wave)
                        strand=r.choice(['38251c','432c24','2a1918','462623','2e2321','654131','562c22'])
                        ribbon(m,'FineHair',b,pos,n,w,strand,0,radius,.0,True)
    # Fine side-part following the curvature of the skull. The carrier ribbon is split
    # into slim groups so that wind and small bends are visible against the sky.
    for sg in (-1.,1.):
        for i in range(41):
            a=i/40.
            x=121.-123.*a
            cap=797.-.00438*(x-40.)**2
            q=curve([[x-8.,-6.-sg*5.7,cap-11.],[x,-6.+sg*2.5,cap-3.2],
                     [x+3.,-6.+sg*17.,cap+.5],[x-9.,sg*43.,cap-11.5],
                     [x-17.,sg*65.,cap-29.],[x-16.,sg*79.,cap-56.4]],23)
            q[:,2]+=r.uniform(-2.,2.)*np.sin(np.linspace(0,pi,len(q)))
            _,w,n=axesFor(q,sg,True,r.uniform(-.22,.22))
            ribbon(m,'Locks',b,q,n,w,r.choice(['cba994','c2a18d','d9b9ad']),r.choice([0,1]),r.uniform(4.15,8.05))
        for i in range(94):
            a=r.uniform(0.,1.)
            start=vec(128.-5.*a,-6.+8.*sg*a,745.+r.uniform(-5.,8.))
            q=curve([start,[132.-a*5.,sg*21.,751.+17.*a],[123.-a*11.,sg*48.,739.+a*15.],[114.-10.*a,sg*63.,712.+a*23.],
                     [126.-17.*a,sg*(69.+14.*a),677.],[133.-17.*a,sg*(64.+14.*a),638.],[124.-7.*a,sg*81.,599.],[139.,sg*75.,564.]],38)
            h=np.linspace(0.,1.,len(q))
            q+=np.sin(h*12.+r.uniform(0,6.))[:,None]*vec(6.,5.,1.)
            _,w,n=axesFor(q,sg,True,r.uniform(-.39,.41))
            ribbon(m,'FineHair',b,q,n,w,r.choice(['321b13','382323','7e4d3c','533420']),0,r.uniform(.071,.134),.0,True)
    return asrig(m,b,mode='hair')
def dressTest():
    a,s=actor()
    s+=silk(a.b)+feature(a)+pendant(a.b)
    saveactor('Laleh',s)
if __name__=='__main__':dressTest()
