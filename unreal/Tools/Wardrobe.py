"""Festival wardrobe. Jacket cloth follows the same arm weights as the animated body.
The closures, lining, piping, seams, belt, pull tab and metal sun are modeled features.
"""
from Groom import *
from scipy.interpolate import PchipInterpolator
import trimesh
def fitcurve(rows,x):return PchipInterpolator(arr(rows)[:,0],arr(rows)[:,1:],extrapolate=True)(x)
def connect(a,b,n):return lerp(arr(a),arr(b),np.linspace(.0,1.,n)[:,None])
def trim(m,key,q,r,c,each=0.,n=6):
    if not each:m.pipe(key,q,r,c,n=n);return
    L=np.r_[0.,np.cumsum(dist(np.diff(q,axis=0)))]
    n=max(2,round(L[-1]/each))
    row=PchipInterpolator(L,q)(np.linspace(.0,L[-1],n*2))
    for j in range(0,2*n,2):m.tube(key,row[j],row[j+1],r,c,n=4)
def fit(b,m,head=False):
    for key,v,f in m.flat():
        p=v['p']*.001
        w=np.zeros((len(p),14));w[:,13 if head else 12]=1.
        b.parts.append((key,p,w,v['uv']*.001,np.stack([f,f],axis=-1),v['c']))
def jawline(body):
    # MetaHuman already includes the neck. Keep the hand and enough wrist under the fitted cuff.
    label,q,w,uv,t,col=body.parts[-1]
    mask=(w[:,2]+w[:,8])>.009
    t=t[mask[t[:,:,0]].all(1)]
    body.parts[-1]=(label,q,w,uv,t,col)
def adjust(b):
    jacket='d08136';lining='713c24';stitch='ffce89';trimtone='743a20';dark='19262b'
    # Separate individual pattern pieces by connectivity, seat the waist higher on the trousers.
    kit='male_casualsuit05'
    p,w,drop,uv,ff=dress(b.v,'clothes',kit)
    coords=1000*b.rest(p,w)
    groups=trimesh.graph.connected_components(trimesh.geometry.faces_to_edges(ff[:,:,0]),min_len=80)
    x,y,z=coords.T
    hooks=[]
    for ix in groups:
        faces=ff[np.isin(ff[:,0,0],ix)]
        q=coords.copy()
        if len(ix)==886:
            # Indigo high-waisted denim.
            fac=smooth((z-2.)/66.)
            q[:,2]+=fac*52.
            q[:,0]+=fac*11.
            q[:,1]*=1.-.068*fac
            b.parts.append((kit,q*.001,w,uv,faces,'46526104'))
        if len(ix)==1659:
            # Short jacket. Shape the central fabric independently of sleeves.
            arm=partfit((w[:,:3]+w[:,6:9]).sum(1))
            body=1.-smooth(arm*3.)
            fold=np.exp(-((z-169)/117)**2)*body
            v=smooth((297.-z)/276.)*body
            q[:,2]=z+v*(101.+.049*y)
            q[:,0]=x-(x-47.)*.117*fold
            q[:,1]=y*(1.-.096*fold)
            # Open centre seam to expose the knit panel, including the turned lapels.
            open=smooth((x-79.)/62.)*smooth((129.-abs(y))/78.)*body
            q[:,1]+=open*np.sign(y)*(24.+smooth((z-293.)/186.)*7.)
            q[:,0]+=open*(6.-.003*(z-242.))
            cuff=.85*smooth((180.-z)/127.)*arm
            q[:,1]=lerp(q[:,1],np.sign(y)*243.,.28*cuff)
            # Gather soft leather into small folds at the elbows and on the sleeve heads.
            space=q-b.pivots[1]*1000.
            right=y>0.
            space[right]=q[right]-b.pivots[7]*1000.
            drape=2.5*np.sin(z*.088+y*.045)+1.7*np.sin(z*.172-x*.043)
            gather=arm*np.exp(-((z-264.)/126.)**2)
            q[:,:2]+=unit(space[:,:2])*((drape+1.)*gather)[:,None]
            q[:,0]=lerp(q[:,0],61.,.32*cuff)
            q[:,2]+=cuff*16.
            # Compress the original patch-pocket bellows. Restore the highlights of folded leather.
            u=np.abs(q[:,1])
            zz=q[:,2]
            patch=smooth((q[:,0]-96.)/51.)*smooth((u-67.)/26.)*smooth((157.-u)/31.)*body
            patch*=smooth((zz-85.)/52.)*smooth((386.-zz)/59.)
            q[:,0]-=3.95*patch
            wrinkle=smooth((u-114.)/37.)*body*np.exp(-((zz-227.)/75.)**2)
            phase=.117*zz+.066*u+.041*q[:,0]
            q[:,1]+=np.sign(y)*wrinkle*(3.73*np.sin(phase)+1.87*np.sin(phase*2.41))
            q[:,0]+=wrinkle*2.1*np.cos(phase)
            # Soften the round sleeve cap, keep the full shoulder seam over the arm socket.
            q[:,1]-=np.sign(y)*arm*4.2*smooth((u-203.)/42.)*smooth((zz-296.)/108.)
            rgb=mix('a85923','f0a551',smooth((z-23.)/22.))
            rgb=mix(rgb,'b97139',smooth((abs(y)-260.)/20.)*.51)
            rgb=mix(rgb,'9f4e20',.163*patch+.182*wrinkle*(.55+.45*np.sin(phase)))
            rgb=mix(rgb,'9f512a',.57*arm*smooth((100.-q[:,2])/66.))
            b.parts.append(('Jacket',q*.001,w,uv,faces,rgb))
            continue
        if len(ix)==277:
            q[:,1]+=np.sign(y)*smooth((x-43.)/85.)*smooth((147.-abs(y))/80.)*27.
            q[:,0]+=smooth((x-99.)/45.)*8.
            b.parts.append(('Jacket',q*.001,w,uv,faces,'d78542'))
    # Project the pressed edge and the outer fold onto the stitched jacket.
    from embreex import rtcore_scene as rtc
    from embreex.mesh_construction import TriangleMesh
    from scipy.ndimage import gaussian_filter1d
    sc=rtc.EmbreeScene()
    groups=[TriangleMesh(sc,np.float32(rest*1.e3),np.int32(fac[:,:,0])) for name,rest,wt,uv1,fac,cols in b.parts if name=='Jacket']
    def press(pts,extra):
        src=pts.copy()
        src[:,0]=265.
        hits=sc.run(np.float32(src),np.float32(np.tile(-X,[len(src),1])),output=1)
        front=265.-hits['tfar']
        w=smooth((pts[:,2]-160.)/104.)
        snug=np.where(hits['geomID']>=0,np.maximum(0.,front-pts[:,0]+extra),.0)
        pts[:,0]+=w*(gaussian_filter1d(snug,.896)+.487*extra)
        return pts
    # Sample the actual dress form, including the waist and both pocket volumes.
    # Rays that run through the open front to the back must not pull the lining inside out.
    def gauge(q,offset=0.,smoothing=.0):
        pts=q.copy()
        a=pts.reshape(-1,3)
        src=a.copy();src[:,0]=268.
        def cast(src):
            impact=sc.run(np.float32(src),np.float32(np.tile(-X,[len(src),1])),output=1)
            return np.where(impact['geomID']<0,-120.,268.-impact['tfar'])
        f=cast(src)
        gaps=f<55.
        for shift in [5.,12.,19.,26.,33.]:
            if not gaps.any():break
            other=src[gaps].copy()
            other[:,1]+=np.sign(other[:,1])*shift
            f[gaps]=cast(other)
            gaps=f<55.
        f=np.where(f>55.,f,a[:,0])
        if smoothing:f=gaussian_filter1d(f,smoothing)
        a[:,0]=f+offset
        return a.reshape(pts.shape)
    # Knit front, short stand-up collar band and back, brass edge stitching.
    m=Mesh('Closures')
    U,T=np.meshgrid(np.linspace(-1.,1.,41),np.linspace(0.,1.,64))
    top=424.+107.*abs(U)**1.08
    Z0=94.+T*(top-94.)
    Y0=U*(106.+8.*np.cos(11.*T))
    def depth(zz,yy):
        front=np.interp(zz,[60.,147.,216.,301.,349.,385.,420.,470.,501.,553.],[146.,151.,151.,154.,171.,153.,128.,104.,82.,67.])
        amt=np.interp(zz,[63.,145.,275.,316.,346.,417.,463.,510.],[37.,29.,27.,9.,3.,5.,16.,15.])
        return front-(yy/116.)**2*amt
    X0=depth(Z0,Y0)+2.21*np.cos(13.*T+U*3.)+1.2*np.sin(U*22.+T*1.3)
    X0+=np.exp(-((T-.181)/.178)**2)*(3.48*np.sin(45.*T+4.7*U)+1.7*np.sin(62.*T-6.58*U))
    knit=arr([X0,Y0,Z0]).transpose(1,2,0)
    m.grid('Woven',knit,tone('f4edd9',.965+.035*np.sin(Y0*2.78)))
    trim(m,'Woven',knit[-1],2.85,'eadfbd')
    trim(m,'Woven',knit[-1]+X*1.6-Z*3.25,.51,'b4a384',3.75)
    # Closure rails follow a curved, pressed line. Each side has a separate line of teeth.
    for sg in [-1,1]:
        inner=curve([[160.,sg*64.,88.],[163.,sg*57.,143.],[167.,sg*49.5,196.],[176.,sg*44.,243.],
                     [181.,sg*42.,300.],[184.,sg*46.,350.],[170.,sg*60.,409.],[146.,sg*72.,458.],
                     [114.,sg*68.,502.],[82.,sg*73.,531.],[48.,sg*65.,550.]],121)
        seated=gauge(inner,5.39,1.28)
        blend=smooth((542.-inner[:,2])/42.)[:,None]
        inner=lerp(inner,seated,blend)
        w=np.linspace(0.,1.,12)
        surface=inner[:,None,:]+Y*sg*w[None,:,None]*29.
        off=5.39+2.81*np.sin(w*pi)-7.45*smooth((w-.43)/.57)
        for j in range(1,len(w)):
            su=surface[:,j]
            real=gauge(su,off[j],1.03)
            surface[:,j]=lerp(su-X*8.*w[j],real,blend)
        surface[:,:,0]=gaussian_filter1d(surface[:,:,0],.76,axis=1)
        tinting=mix('cb7532','e49142',.97*smooth(w/.5))
        m.grid('Jacket',surface,np.tile(tinting,(len(inner),1)),flip=sg<0)
        trim(m,'Jacket',inner,3.02,'82421c')
        trim(m,'Jacket',surface[:,2]+X*2.25,.54,stitch,4.97)
        trim(m,'Jacket',surface[:,6]+X*1.57,.46,'92532d',4.8)
        # Brass teeth run from the pin to the lapel turn. A turned seam continues above.
        closed=inner[inner[:,2]<=366.]
        trim(m,'Earring',closed-Y*sg*3.37+X*.44,1.51,'f8bc71',3.86)
        trim(m,'Tailor',closed-Y*sg*2.61,1.76,'5a2c18')
        trim(m,'Earring',closed-Y*sg*3.07+X*.64,.89,'bb7e38')
        with m.at(closed[3]+X*3.1-Y*sg*1.7):
            m.bevel('Earring',O,(6.,8.,13.7),1.15,'d39b64')
            if sg==1:
                m.tube('Earring',(2.,0.,1.),(5.,0.,-8.),2.02,'ffe6ae',n=9)
                m.bevel('Tailor',(6.,0.,-16.),(3.42,8.8,18.),1.39,'79391a')
                m.ball('Earring',(7.8,0.,-15.),(.85,2.,2.),'fbd580',n=8)
        # Asymmetric lapel with two folded edges, copper stud.
        lap=curve([[182.,sg*54.,348.],[161.,sg*82.,397.],[105.,sg*127.,472.],[95.,sg*106.,497.],[77.,sg*121.,514.],[37.,sg*67.,553.]],31)
        ref=curve([[182.,sg*54.,348.],[172.,sg*59.,401.],[136.,sg*68.,460.],[113.,sg*73.,488.],[91.,sg*71.,520.],[37.,sg*67.,553.]],31)
        lap=press(lap,5.4)
        ref=press(ref,4.6)
        su=np.linspace(0.,1.,9)[None,:,None]
        turned=lerp(ref[:,None,:],lap[:,None,:],su)
        turned[:,:,0]+=6.6*np.sin(su[0,:,0]*pi)
        for j in range(1,8):turned[:,j]=press(turned[:,j],3.81)
        m.grid('Jacket',turned,'df8d47',flip=sg<0)
        trim(m,'Tailor',lap-X*1.41,1.84,'8d4a31')
        trim(m,'Jacket',ref,1.43,'be682e')
        trim(m,'Jacket',lap,1.67,'d58337')
        trim(m,'Jacket',lap+X*2.1-Y*sg*3.8,.44,'ffce89',5.1)
        m.ball('Earring',lap[17]+X*5.-Y*sg*6.,(3.4,5.,5.),'ffcf73',n=12)
        # Work the existing patch pockets into the cut, including the pressed welt,
        # topstitch and the recessed centre of the polished snap.
        for height,ycenter,width,dip in [(183.,111.,32.,8.),(313.,106.,34.,7.)]:
            t=np.linspace(-1.,1.,35)
            yy=sg*(ycenter+width*t)
            zz=height+4.78*t-dip*(1.-abs(t)**1.36)
            base=arr([np.full(len(t),158.),yy,zz]).T
            lip=gauge(base,2.89,.71)
            back=gauge(base+Z*18.,1.16,.77)
            top=gauge(base+Z*22.,-3.2,.73)
            bandgrid=np.array([lip-X*3.9-Z*.53,lip-Z*.86,lip+X*.83,lip+Z*1.66+X*.94,back,top])
            m.grid('Jacket',bandgrid,'e89d50',flip=sg<0)
            trim(m,'Tailor',lip-Z*1.42-X*.87,1.37,'6f341c')
            trim(m,'Jacket',lip+X*1.3+Z*1.74,.51,'ffd487',4.06)
            trim(m,'Jacket',back+X*.75-Z*2.15,.45,'ffd487',4.22)
            at=gauge(base[17:18]+Z*9.,4.05)[0]
            with m.at(at):
                m.ball('Earring',O,(2.01,4.89,4.89),'edb968',n=12)
                m.hoop('Earring',(1.3,0,0),3.71,.49,'ffd585',X,n=12)
                m.ball('Tailor',(2.1,0.,0.),(.39,1.11,1.11),'894b23',n=6)
        # Double row of perimeter stitching above the hem.
        foot=curve([[161.,sg*75.,98.],[158.,sg*121.,101.],[133.,sg*144.,104.]],27)
        trim(m,'Jacket',gauge(foot,1.12,.85),.69,'fcc37d',5.11)
        trim(m,'Jacket',gauge(foot+Z*3.16,1.14,.85),.51,'8a401c',5.11)
    # Shaped waist band with a brass buckle.
    m.lathe('Tailor',(32.,0.,0.),[(80.,124.,168.),(93.,123.,165.),(116.,123.,162.),(121.,114.,162.)],'35241f',n=40)
    m.bevel('Earring',(159.,0.,101.),(6.,63.,38.),2.8,'d9a363')
    m.box('Tailor',(163,0,101),(4.,54.,27.),'583224')
    m.box('Earring',(166,0,101),(3.,27.,3.8),'e0af65')
    # Fine chain and enameled pendant on the collarbone.
    chain=curve([[15.,-53.,543.],[59.,-53.,525.],[92.,-40.,484.],[107.,-22.,464.],[117.,0.,454.],[107.,22.,464.],[92.,40.,484.],[59.,53.,525.],[15.,53.,543.]],44)
    trim(m,'Earring',chain,.82,'f9bf5c')
    with m.at(vec(120.,0.,445.)):
        m.hoop('Earring',O,9.,1.15,'fbcd73',X,n=26)
        m.ball('Pearl',O,(2.28,6.51,6.51),'129b9b',n=16)
        m.ball('Earring',(2.,0.,0.),(2.,1.96,1.96),'febe42',n=12)
        for az in samples(9)[:-1]:m.ball('Earring',(0,9.6*cos(az),9.6*sin(az)),(1.4,1.4,1.4),'e99f38',n=6)
    fit(b,m)
def lalehActor():
    b=geometry()
    b.h=1.722
    b.wear('clothes','shoes02','shoes02','fffce9')
    adjust(b)
    b.face('ffeadb')
    jawline(b)
    b.finalize()
    a=Likeness(b)
    pieces=[b.section(*p) for p in b.parts]
    pieces.extend([a.face(),*a.eyes3d(),*a.dentition(),*silk(b),*feature(a),*pendant(b)])
    saveactor('Laleh',pieces)
if __name__=='__main__':lalehActor()
