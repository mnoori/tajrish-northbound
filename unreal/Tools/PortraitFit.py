"""Anatomical controls for the lead faces. Units are rest-pose mm.
The source portrait is never altered. Texture coordinates are fitted on the mesh.
"""
from Cast import *
from scipy.interpolate import RBFInterpolator,CubicSpline
from scipy import sparse
def geometry(sex='female'):
    return Body(sex,.02,.08,.07)
def cuts(body,y0):
    p=body.p*1.e3
    q=F[:,:,0];q=q[(p[q,2]>520.).all(1)]
    pairs=np.unique(np.sort(q[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),1),axis=0)
    a,b=p[pairs[:,0]],p[pairs[:,1]]
    ids=((a[:,1]-y0)*(b[:,1]-y0)<=0.)&(abs(b[:,1]-a[:,1])>.0001)
    k=(y0-a[ids,1])/(b[ids,1]-a[ids,1])
    Q=lerp(a[ids],b[ids],k[:,None])
    ids=Q[:,0]>87.
    return Q[ids]
def lids(body):
    for y in np.arange(-11.1,-52.,-2.):
        sl=cuts(body,y)
        A=sl[(sl[:,2]>662.)&(sl[:,2]<687.)]
        A=A[np.argsort(-A[:,2])]
        if not len(A):continue
        print(round(y), ' '.join('%i/%i'%(v[2],v[0]) for v in A if v[0]>107))

def parts(body):
    group=F[(body.p[F[:,:,0],2]>.511).all(1)]
    ids=np.unique(group[:,:,0])
    return ids,np.searchsorted(ids,group[:,:,0]),body.p[ids]*1000
def surface(xy,p,f):
    # Orthographic mesh ray casts. Intersections in mm, no raster feedback.
    n=len(xy);depth=np.full(n,-1.e3);tri=np.full(n,-1,dtype=int)
    for i,t in enumerate(p[f]):
        x,y,z=t.T
        a=np.nonzero((xy[:,0]>y.min()-.001)&(xy[:,0]<y.max()+.001)&(xy[:,1]>z.min()-.001)&(xy[:,1]<z.max()+.001))[0]
        if not len(a):continue
        q=t[1:]-t[0]
        det=(q[0,1]*q[1,2]-q[0,2]*q[1,1])
        if abs(det)<.0001:continue
        u,v=(xy[a]-t[0,1:]).T
        b=(q[1,2]*u-q[1,1]*v)/det
        c=(-q[0,2]*u+q[0,1]*v)/det
        h=t[0,0]+b*q[0,0]+c*q[1,0]
        pick=(b>-.001)&(c>-.001)&(b+c<1.001)&(h>depth[a])
        depth[a[pick]]=h[pick];tri[a[pick]]=i
    return depth,tri
def eye_dims(body):
    ids,f,p=parts(body)
    xy=texgrid(np.arange(12.,48.,1),np.arange(664,686,.25)).reshape(-1,2)
    xy[:,0]*=-1.
    d,t=surface(xy,p,f)
    for yy in range(13,45):
        ok=xy[:,0]==-yy
        x=d[ok];z=xy[ok,1]
        j=np.where(abs(x[1:]-x[:-1])>2)[0]
        if len(j)>=2:print(yy,(z[j[0]],z[j[-1]]),np.round(x[j],2).tolist())
# Coded facial landmarks. d is horizontal distance to the nose centreline in mm.
# Each record maps an anatomical landmark in local rest space to source plate pixels.
archL=[
    (0.,781.,0.,-36.),(0,755,0,112),(0,741,0,193),(45,735,244,223),
    (68,697,354,480),(59,717,314,353),(73,665,387,657),(68,630,361,849),
    (57,608,300,958),(45,590,235,1053),(24,580,127,1148),(0,575,0,1185),
    (0,709,0,397),(0,690,0,510),(18,692,102,519),(34,695,191,497),(48,695,269,495),(58,690,318,532),
    (0,676,0,595),(10,677,55,594),(17.6,673.6,83,619),
    (21,677.3,106,595),(25,678.6,131,581),(30,679.3,164,575),
    (35,678.8,196,578),(38.5,677.6,219,588),(41,675.3,237,604),
    (38,672.7,216,616),(34.,671.33,189,624),(30,670.94,165,627),
    (26.,671.1,138,625),(22.,671.58,111,621),(19,672.35,93,619),
    (46,676,264,599),(33,664,183,666),(8,662,47,688),(53,653,287,732),
    (0,658,0,735),(0,646.5,0,803),(0,634.,0,871),
    (8.4,639.3,45,845),(13.9,640.2,73,844),(16.,639.,93.,850.),(17.7,644,98,818),
    (25,637,143,857),(36,625,204,913),(0,630,0,896),
    (0,623.,0,941),(6,623.9,35,934),(12,622,73,940),(17,619,104,948),(22.15,613.7,137,952),
    (0,614.7,0,980),(5.,615.,31,978),(10,616,61,975),(15,615.6,92,969),(19,614.6,116,961),
    (0,603.4,0,1045),(8,604.3,44,1039),(14,606,82,1019),(20,611,117,981),
    (0,597,0,1083),(0,586,0,1141),(10,590,61,1115),(37,596,204,1055),
    (37,614,204,963)]
def interpolate(a,b,t):return np.interp(t,a,b)
def surface_fit(X,F,L):
    # Thin plate spline on landmark *offsets* preserves fine topology.
    interp=RBFInterpolator(F,L-F,kernel='thin_plate_spline',smoothing=.53)
    return X+interp(X)
def subdiv(V,F,it=1):
    # Loop triangle subdivision as a linear sparse stencil on positions and weights together.
    for _ in range(it):
        nv=len(V)
        x=F[:,[0,1,2]].reshape(-1)
        y=F[:,[1,2,0]].reshape(-1)
        z=F[:,[2,0,1]].reshape(-1)
        edges=np.stack([np.minimum(x,y),np.maximum(x,y)],axis=1)
        u,inv,count=np.unique(edges,axis=0,return_counts=True,return_inverse=True)
        inv=inv.ravel()
        a,b=u.T
        inside=count==2
        edge=np.empty((len(u),V.shape[1]))
        edge=(V[a]+V[b])*(.5-.125*inside[:,None])
        np.add.at(edge,inv,.125*V[z]*inside[inv,None])
        M=sparse.coo_matrix((np.ones(len(u)*2),(np.r_[a,b],np.r_[b,a])),shape=(nv,nv)).tocsr()
        val=np.maximum(1.,M.sum(1).A.ravel())
        beta=np.where(val>3.,3./(8.*val),3./16.)
        border=np.unique(u[~inside])
        beta[border]=0.
        V=np.vstack([V+beta[:,None]*(M@V-val[:,None]*V),edge])
        e=inv.reshape(-1,3)+nv
        F=np.vstack([np.stack([F[:,j],e[:,j],e[:,j-1]],axis=1) for j in range(3)]+[e])
    return V,F
class Likeness:
    name='Laleh'
    picture='LalehPortrait'
    skin='Youngfemale'
    width=1122.;height=1402.
    centre=570.;level=598.;density=5.54
    align=archL
    z=675.
    eyes=165.
    pupil=597.
    def __init__(self,body):
        self.b=body
        a=arr(self.align)
        f=a[:,:2];dest=np.column_stack([a[:,2]/self.density,self.z+(self.level-a[:,3])/self.density])
        self.disp=RBFInterpolator(f,dest-f,kernel='thin_plate_spline',smoothing=.55)
    def warp(self,v):
        x,y,z=v.T
        p=np.column_stack([abs(y),z])
        local=p+self.disp(p)
        a=local[:,0]*self.density
        dx=-(np.sign(y)*a)
        dy=self.level-(local[:,1]-self.z)*self.density
        dx+=np.interp(dy,[385,590,765,898,988,1090,1180],[0.,.3,4.6,6.,6.,3.,0.])
        uv=np.column_stack([(self.centre+dx)/self.width,dy/self.height])
        # Taper at temporal region, temple, ears, throat and chin.
        edge=np.interp(dy,[0,141,210,350,527,659,770,885,953,1054,1123,1174,1210],[257,280,313,341,368,352,342,318,307,244,162,98,31])
        mask=smooth((x-52.)/38.)*smooth((z-566.)/15.)*smooth((789.-z)/28.)*smooth((edge-a)/52.)*smooth((1201.-dy)/44.)
        mask*=smooth((x-75.+.38*(z-618.).clip(-36.,0.))/23.)
        # Apply most of the fitted silhouette in geometry. Preserve cranial depth toward the ears.
        center=smooth((x-24.)/67.)*smooth((z-540.)/37.)*smooth((780.-z)/62.)
        A=lerp(p,local,center[:,None]*[.83,.84])
        q=np.column_stack([x,A[:,0]*np.sign(y),A[:,1]])
        # Refine nose, chin, malar volume.
        q[:,0]+=center*(2.35*np.exp(-((z-652)/27.)**2-((abs(y)-37)/17.)**2)
                     -3.76*np.exp(-((z-647)/13.)**2-(y/15.)**2)
                     +1.93*np.exp(-((z-605)/10.)**2-(y/13.)**2))
        return q,uv,mask
    def prep(self,pos):
        return pos
    def face(self,it=2):
        b=self.b
        keep=(b.p[:,2]>.504)|((b.p[:,2]>.427)&(abs(b.p[:,1])<.128))
        if b.gender=='male':keep=(b.p[:,2]>.611)|((b.p[:,2]>.548)&(abs(b.p[:,1])<.123))
        f=F[keep[F[:,:,0]].all(1)]
        base=b.rest(b.p,BW)*1.e3
        # For the facial region UV seams are hidden, but pass the original UVs for ears and nape.
        both,indices=np.unique(f.reshape(-1,2),axis=0,return_inverse=True)
        i,j=both.T
        src=self.prep(base)
        a=influence('jaw','oris01','oris07')
        v=np.column_stack([src[i],UV[j],BW[i,13],a[i],influence('oris03','oris05')[i],influence('oris01','oris07','jaw')[i],influence('oculi')[i]])
        v,f=subdiv(v,indices.reshape(-1,3),it)
        x,y,z=v[:,:3].T
        q,uv,mask=self.warp(v[:,:3])
        film=np.empty(len(q),dtype=dt)
        film['p']=(q*.001+b.offset)*b.scale
        film['n']=normals3(film['p'].astype(float),f)
        film['uv']=uv
        u=abs(y)
        lip=smooth((24.-u)/6.)*smooth((z-602.)/4.)*smooth((626.-z)/4.)*smooth((x-122.)/11.)
        k=UV
        film['c']=np.rint(255*np.column_stack([mask,lip,np.exp(-((z-655)/18.)**2-(u/16.)**2),np.ones(len(u))])).astype(np.uint8)
        rig=np.zeros((len(q),14),dtype='<f4')
        rig[:,5]=v[:,5]
        rig[:,8]=v[:,9]
        rig[:,9]=v[:,3];rig[:,10]=v[:,4]
        rig[:,12:14]=b.hp[[0,2]]*100
        wet=smooth((u-15.)/8.)*smooth((44.-u)/6.)*smooth((x-109.)/9.)
        hi=np.interp(u,[17,20,24,28,31,35,38,41,42],[673,676.4,678.3,679,679.4,678.75,678.,675.5,675.])
        lo=np.interp(u,[17,20,24,28,31,35,38,41,42],[673,672,671.4,671.,670.88,671.53,672.6,675.5,675.])
        blend=smooth((z-(lo+hi)*.5+1.4)/2.8)
        bend=np.clip(1.08*(hi-lo)/8.2,.03,1.12)*wet
        top=1.05*smooth((hi+9.-z)/7.)*blend
        bottom=-.17*smooth((z-lo+7.)/4.)*(1.-blend)
        blinkline=lo+1.21
        distUp=smooth((hi+9.9-z)/8.8)
        distDown=smooth((z-lo+6.9)/5.6)
        rig[:,6]=wet*distUp*distDown*np.clip((z-blinkline)/7.74,-.211,1.123)
        # Upper and lower lip meet at the same elevation but remain distinct in the topology.
        # Normalize corresponding lip weights BEFORE measuring the opening, so the corners
        # stay attached and the inner vermilion never moves through a tooth on the outer side.
        down=v[:,8]/np.maximum(v[:,7]+v[:,8],.0001)
        rim=smooth((x-114.)/9.)*smooth((27.-u)/8.)*smooth((z-591.)/11.)*smooth((637.-z)/11.)
        corner=smooth((u-12.)/11.)
        down=lerp(down,.455,corner*.89)
        rig[:,7]=lerp(v[:,6],down,rim)*smooth((z-537.)/27.)
        # Store a depth-based shadow mask on the inside of the actual lips.
        back=140.25-.0259*y*y-x
        occlusion=smooth((back+1.01)/4.35)*smooth((23.1-u)/5.54)*smooth((z-604.)/6.4)*smooth((626.-z)/6.8)*smooth((x-110.)/8.)
        rig[:,11]=occlusion
        return ('Portrait'+self.name,film,rig,f.ravel().astype('<u4'))
    def dentition(self):
        # Real depth and occlusion. Incisal edges recessed 4 mm from inner vermilion,
        # soft arch radius 22 mm. The lower arch travels with the mandible.
        out=[]
        for upper in [True,False]:
            m=Mesh('Dental')
            for sg in (-1.,1.):
                for k,(y,w) in enumerate([(3.65,7.26),(10.32,6.12),(15.54,5.19),(19.29,4.6)]):
                    z0=(611.34+[0,.42,.29,.92][k]) if upper else 614.9-[.0,.34,.57,.85][k]
                    bright=([1.,.871,.665,.385][k])*(1. if upper else .58)
                    x0=133.28-.0236*y*y-1.34*float(not upper)
                    h=7.92
                    z0+=3.96 if upper else -3.96
                    yaw=degrees(atan(.0472*sg*y))
                    m.bevel('Enamel',(x0,y*sg,z0),(3.38,w*sqrt(1.+(.0472*y)**2)+.042,h),.69,
                           tint('c5b3a4')[:3]*bright,(yaw,-4.*(1. if upper else -1.),0.),steps=2)
            if not upper:
                m.ball('Enamel',(116.,0.,611.),(13.,19.4,5.25),'512226',n=32)
            for key,v,f in m.flat():
                p=self.warp(v['p'].astype(float))[0]
                v['p']=(p*.001+self.b.offset)*self.b.scale
                rig=np.zeros((len(v),14),'<f4')
                rig[:,5]=1.;rig[:,7]=.0 if upper else .925
                rig[:,12:14]=self.b.hp[[0,2]]*100.
                out.append((key,v,rig,f.ravel().astype('<u4')))
        return out
    def eyes3d(self):
        b=self.b
        m=Mesh('Iris')
        for sg in [-1,1]:
            # Slightly aspheric cornea and visible sclera, extended into each socket.
            A,U=np.meshgrid(samples(56),np.linspace(.0,1.,23))
            y=np.cos(A)*U*14.7;z=np.sin(A)*U*9.
            Y0=29.65
            x=125.14-.027*y*y-.061*z*z+.71*np.exp(-((y/5.6)**2+(z/5.6)**2))-.17*y
            pos=np.stack([x,sg*(Y0+y),675.05+z],axis=2)
            qq,uv,k=self.warp(pos.reshape(-1,3))
            pts=(qq.reshape(pos.shape)*.001+b.offset)*b.scale
            ir=(pts-((self.warp(vec(125.,sg*Y0,675.58)[None,:])[0]*.001+b.offset)*b.scale)[0])
            coord=np.stack([.5-ir[:,:,1]/.01375,.5-ir[:,:,2]/.01375],axis=-1)
            normals=unit(np.stack([np.ones_like(x),sg*(.061*y+.05),.091*z],axis=2))
            m.grid('Cornea'+self.name,pts,W,coord,normals,flip=sg>0)
        return asrig(m,b)
def asrig(m,b,head=1.,mode='normal'):
    out=[]
    for name,v,f in m.flat():
        rig=np.zeros((len(v),14),'<f4')
        rig[:,5]=head
        rig[:,12:14]=b.hp[[0,2]]*100
        if mode=='hair':
            rig[:,5]=smooth((v['p'][:,2]-b.hp[2]+.217)/.155)
            rig[:,9]=v['c'][:,3]/255.
            v['c'][:,3]=255
        if mode=='lash':rig[:,6]=v['c'][:,3]/255.
        out.append((name,v,rig,f.ravel().astype('<u4')))
    return out
def saveactor(name,parts):
    chunks=bytearray(struct.pack('<II',0x34324a54,len(parts)))
    total=0
    for label,v,rig,f in parts:
        assert np.isfinite(v['p']).all() and np.isfinite(rig).all()
        assert len(v) and len(f)
        f=np.ascontiguousarray(f,dtype='<u4').ravel()
        chunks+=struct.pack('<III',len(label),len(v),len(f))+label.encode('ascii')+v.tobytes()+rig.astype('<f4').tobytes()+f.tobytes()
        total+=len(f)//3
    (cache/(name+'.tj')).write_bytes(chunks)
    print(name,total,'triangles',len(parts),'materials',flush=True)
def actor():
    b=geometry()
    b.wear('clothes','male_casualsuit05','male_casualsuit05',fabric('efba68'))
    b.wear('clothes','shoes02','shoes02')
    b.face('fff5ea')
    b.finalize()
    a=Likeness(b)
    # De-couple tessellation of the face from the rest of the outfit.
    label,q,w,uv,t,col=b.parts[-1]
    b.parts[-1]=(label,q,w,uv,t[(q[t[:,:,0],2]<.513).any(1)],col)
    sections=[b.section(*p)for p in b.parts]
    sections.extend([a.face(),*a.eyes3d()])
    return a,sections
if __name__=='__main__':
    a,s=actor()
    saveactor('Laleh',s)
    print('heights',a.b.hp,a.b.scale,a.b.offset)
