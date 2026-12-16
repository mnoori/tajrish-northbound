"""First-person driver's hands. MakeHuman CC0 underlying joint weights.
Right hand coordinates in mm from its rim contact at 3 o'clock. +X away from
the eye, +Y outward along the spoke, +Z tangential toward the index finger.
"""
from PortraitFit import *
from scipy.interpolate import PchipInterpolator

def bend_hand():
    p=game(shaped('male',.19,.153,.091))*1000.
    def j(name,tail=False):return p[joints[name+'.R____'+('tail' if tail else 'head')]].mean(0)
    J=np.array([[j(f'finger{i}-{b}') for b in range(1,4)]+[j(f'finger{i}-3',True)] for i in range(1,6)])
    K=J[1:,0,:]
    w=j('wrist')
    f=unit(K.mean(0)-w)
    y=unit(np.cross(K[0]-K[-1],f));z=np.cross(f,y)
    frame=np.column_stack([f,y,z]);rest=(p-w)@frame
    L=(J-w)@frame
    # Four phalange chains encircle a 35 mm cross section. Determine each subtended
    # angle from the length of the underlying phalanx, preserving its length.
    radius=178.0
    arcR=30.15
    shape=rest.copy()
    shift=vec(-96.,32.,-5.5)
    out=rest+shift
    for i in range(5):
        if i==0:
            target=np.array([[-61.,22.,24.],[-43.,-1.,38.],[-24.,-28.,54.5],[1.,-35.,42.]])
            for k in range(3):
                target[k+1]=target[k]+unit(target[k+1]-target[k])*dist(L[i,k+1]-L[i,k])
        else:
            a=radians([0.,80.,79.,88.,104.][i])
            def arc():
                return [cos(a)*arcR,sin(a)*arcR]
            nz=[0.,31.6,8.98,-12.02,-32.2][i]
            target=[np.r_[arc(),nz]]
            for k in range(3):
                step=dist(L[i,k+1]-L[i,k])
                ng=([0.,.5,.1,-.266,-1.78][i])*(1.-k*.236)
                a-=2.*asin(sqrt(step**2-ng**2)/(arcR*2.))
                nz+=ng
                target.append(np.r_[arc(),nz])
            target=np.array(target)
        # Smooth skinning is applied in the canonical bone frame for this digit.
        for k in range(3):
            T=axisrot2(L[i,k+1]-L[i,k],target[k+1]-target[k])
            wt=arr(weights[f'finger{i+1}-{k+1}.R'])
            ix=wt[:,0].astype(int)
            pose=(rest[ix]-L[i,k])@T.T+target[k]
            out[ix]+=wt[:,1:2]*(pose-rest[ix]-shift)
        if i>0:
            wt=arr(weights[f'metacarpal{i}.R']);ix=wt[:,0].astype(int)
            b=(j(f'metacarpal{i}')-w)@frame
            T=axisrot2(L[i,0]-b,target[0]-b-shift)
            pose=(rest[ix]-b)@T.T+b+shift
            out[ix]+=wt[:,1:2]*(pose-rest[ix]-shift)
    # Bend the palm along the big radius of the torus, preserving the contact angle.
    a=out[:,2]/radius
    shape[:,0]=out[:,0]
    shape[:,1]=(radius+out[:,1])*np.cos(a)-radius
    shape[:,2]=(radius+out[:,1])*np.sin(a)
    # Orient the wrist down towards the thigh. The hand behind the cuff is sealed.
    a=smooth((20.-rest[:,0])/95.)
    shape[:,1]-=a*.18*(20.-rest[:,0])
    shape[:,2]-=a*.48*(20.-rest[:,0])
    # Clip triangles in the forearm beneath the cuff.
    take=((BW[:,8]+BW[:,7])>.1)&(rest[:,0]>-100.)
    tri=F[take[F[:,:,0]].all(1)]
    # Split seam vertices only after subdivision.
    i,f=np.unique(tri[:,:,0],return_inverse=True)
    j,t=np.unique(tri[:,:,1],return_inverse=True)
    v,f=subdiv(shape[i],f.reshape(-1,3),2)
    u,t=subdiv(UV[j],t.reshape(-1,3),2)
    norm=normals3(v,f)
    index,inv=np.unique(np.stack([f.ravel(),t.ravel()],axis=1),axis=0,return_inverse=True)
    I,U=index.T
    vtx=v[I]
    # One to two mm of believable contact flattening. Keep the skin out of the leather.
    r0=np.hypot(radius+vtx[:,1],vtx[:,2])
    r=np.hypot(vtx[:,0],r0-radius)
    a=np.arctan2(vtx[:,2],radius+vtx[:,1])
    center=np.stack([np.zeros_like(a),radius*(np.cos(a)-1.),radius*np.sin(a)],axis=1)
    cut=np.clip(18.62-r,0.,12.6)
    vtx+=cut[:,None]*unit(vtx-center)
    rough=(.71+.29*smooth((r-17.)/28.))
    # A few freckles and prominent veins come from the hand texture.
    return vtx,norm[I],u[U],inv.reshape(-1,3),tone('f6ded1',rough)

def sleeve(m,side):
    # Sleeve and rolled liner, articulated seam at both ends. All dimensions in mm.
    color='27333c';hot='35434e';thread='71634d'
    def cuff(head,tail,lo,hi,mat,color,wrinkle=0.):
        a=np.linspace(0,tau,57)[None,:]
        b=np.linspace(head,tail,19)[:,None]
        d=(b-head)/(tail-head)
        ridge=.7*np.cos(a*8+b*.013)+.88*np.sin(b*.15+2.5*np.cos(a*3.))
        pinch=1.-smooth((b+187.)/35.)
        r=lerp(lo,hi,d)+wrinkle*(ridge*pinch+.48*np.sin(a*4.-b*.015)+.22*np.sin(a*7.+b*.169))
        q=b+np.zeros_like(a)
        shell=np.stack([q,34.+.17*(b+96.)+np.cos(a)*.868*r,-10.+(b+96.)*.559+np.sin(a)*r*1.124],axis=-1)
        uv=np.stack([q,a*41.+b*.0],axis=-1)/167.
        m.grid(mat,shell*.001,color,uv=uv,flip=tail<head)
        return shell
    cuff(-329.,-142.,57.,37.2,'Cuff',color,3.14)
    a=cuff(-153.,-113.,45.,38.2,'Cuff',hot,.47)
    b=cuff(-121.,-109.,37.3,36.9,'Cuff','b3ad95',.27)
    for i in [1,17]:m.pipe('Cuff',a[i]*.001,.00046,thread,n=5)
    for i in [1,18]:m.pipe('Cuff',b[i]*.001,.00063,'e9e9da',n=4)
    for j in [7,9]:
        m.pipe('Cuff',a[:,j,:]*.001,.00046,thread,n=5)
    for i in [0,1]:
        p=a[11,8]*.001
        q=unit(vec(-.189,1.,.921))
        m.tube('Cuff',p+.0016*(i-1)*q,p+.0016*(i+1)*q,.006 if i==0 else .005,'24221b' if i==0 else '876944',n=20)
        m.tube('Cuff',p+.0032*q,p+.00331*q,.0039,'3b3530',n=16)
def build():
    v,n,u,f,c=bend_hand()
    for side,name in [(-1,'LeftGrip'),(1,'RightGrip')]:
        m=Mesh(name)
        with m.at([0,side*.178,0],s=[1.,side,1.]):
            m.raw('Grip',v*.001,f,c,n=n,uv=u)
            sleeve(m,side)
        print(name,m.save())
if __name__=='__main__':build()
