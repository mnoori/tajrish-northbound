"""Local curve workbench for the two principal performers. Source lengths in cm."""
from MetaMesh import *
def read_groom(name):
    def count():return int(np.fromfile(fh,'<i4',1)[0])
    def row(fmt,n):return np.fromfile(fh,fmt,count()*n).reshape(-1,n)
    sets=[]
    with (char/(name+'.curves')).open('rb') as fh:
        for idx in range(count()):
            number=row('<u2',1).ravel().astype('i4')
            uv=row('<f4',2)
            p=row('<f4',3)
            radius=row('<f4',1).ravel()
            assert number.sum()==len(p)
            sets.append((number,uv,p,radius))
    return sets
def inspect(name):
    for g,(n,uv,p,r) in enumerate(read_groom(name)):
        print(name,g,len(n),len(p),[n.min(),n.max()],p.min(0).round(1),p.max(0).round(1),len(uv),uv.min(0).round(2) if len(uv) else '-',uv.max(0).round(2) if len(uv) else '-', (r.min(),r.max())if len(r) else '-')
if __name__=='__main__':
    for name in char.glob('*.curves'):inspect(name.stem)

class Scalp:
    """Invert the UV parameterization on the artist sculpt with barycentric interpolation."""
    def __init__(self,s):
        v,vi,f=s.section(0)
        self.mesh=s;self.tri=vi[f]
        self.uv=v['uv'][f].astype(float)
        self.uv[:,:,1]=1.-self.uv[:,:,1]
        self.tree=cKDTree(self.uv.mean(1))
        self.tangent,self.bitangent=(self.uv[:,i]-self.uv[:,0] for i in (1,2))
    def lookup(self,uv):
        def det(p,q):return p[...,0]*q[...,1]-q[...,0]*p[...,1]
        best=[];ids=[]
        for a in range(0,len(uv),4000):
            loc=uv[a:a+4000]
            _,f=self.tree.query(loc,20)
            t,b=self.tangent[f],self.bitangent[f]
            v=loc[:,None]-self.uv[f,0]
            area=det(t,b)
            area[abs(area)<1.e-12]=1.e-12
            h=det(v,b)/area;k=det(t,v)/area
            w=np.stack([1.-h-k,h,k],axis=-1)
            error=np.maximum(0.,-w).sum(axis=-1)
            ii=(np.arange(len(f)),np.argmin(error,axis=1))
            w=np.clip(w[ii],.0,1.)
            w/=np.maximum(1.e-12,w.sum(1,keepdims=True))
            best.append(w);ids.append(self.tri[f[ii]])
        ix,w=np.concatenate(ids),np.vstack(best)
        p=(self.mesh.pos[ix]*w[:,:,None]).sum(1)
        n=unit((self.mesh.normals[ix]*w[:,:,None]).sum(1))
        return p,n,ix,w
    def conform(self,name):
        raw=read_groom(name)
        views=[]
        for j,(n,uv,p,r) in enumerate(raw):
            root=np.r_[0,n.cumsum()[:-1]]
            if not len(uv):raise ValueError('Requires scalp UVs')
            target,normal,ix,w=self.lookup(uv)
            # Hair editor source coordinates use Y forward and a different head.
            a=p[:,[1,0,2]].astype(float)
            delta=target-a[root]
            center=np.median(delta,axis=0)
            bad=dist(delta-center)>2.56
            if bad.any():
                q=cKDTree(a[root][~bad])
                near=q.query(a[root][bad],1)[1]
                delta[bad]=delta[~bad][near]
                normal[bad]=normal[~bad][near]
            views.append((n,uv,a,r,root,delta,normal,ix,w))
        return views
    def fitted(self,name,lockDrop=1.4):
        curves=self.conform(name)
        c0=np.vstack([p[root] for n,uv,p,r,root,d,N,i,w in curves])
        d0=np.vstack([d for n,uv,p,r,root,d,N,i,w in curves])
        print(name,'head translation',np.median(d0,0).round(2),'spread',np.percentile(dist(d0-np.median(d0,0)),[50,95,99]).round(2))
        # Extend the smooth change of skull shape to all the strands with compact field samples.
        from scipy.interpolate import RegularGridInterpolator
        from scipy.ndimage import gaussian_filter
        a0=np.min(c0,axis=0)-2.
        dims=np.ceil(np.max(c0,axis=0)-a0+2.).astype(int)
        bins=np.floor(c0-a0+.5).astype(int).T
        weights=np.zeros(tuple(dims))
        sums=np.zeros((*dims,3))
        np.add.at(weights,tuple(bins),1.)
        np.add.at(sums,tuple(bins),d0)
        delta=np.median(d0,0)
        gd=gaussian_filter(weights,1.3)
        field=(gaussian_filter(sums,(1.3,1.3,1.3,.0))+delta*.05)/(gd[...,None]+.05)
        grid=RegularGridInterpolator([np.arange(dim)+o for dim,o in zip(dims,a0)],field,bounds_error=False,fill_value=delta)
        alln=[];allu=[];allp=[]
        for n,uv,p,r,root,d,N,f,w in curves:
            gap=dist(p-np.repeat(p[root],n,0))
            bulk=grid(p)
            blend=smooth(gap/3.9)
            tipshift=bulk+np.repeat(d-grid(p[root]),n,0)*(1.-blend[:,None])
            q=p+tipshift
            q-=np.repeat(N,n,0)*(.059*(1.-smooth(gap/.4)))[:,None]
            # Gravity with clearance for the outer collar and shoulders.
            eye=self.mesh.front[2]
            if name.startswith('Hair_L_'):
                keep=smooth((eye-1.-q[:,2])/10.)
                q[:,2]-=lockDrop*(.64+.36*np.sin(q[:,1]*.46+.3))*keep
                ribs=7.+2.7*smooth((eye-10.-q[:,2])/9.)
                rr=dist(q[:,:2]*[1.,.92])
                factor=keep*np.maximum(0.,ribs-rr)/np.maximum(rr,1.)
                q[:,:2]*=1.+factor[:,None]
                q[:,0]-=2.54*keep*(1.-smooth((q[:,0]+1.7)/4.))
                q[:,1]*=1.+.031*keep
            orig=np.maximum(r,.00006)
            # Preserve tapered tips and the variation within a clump.
            diameter=np.clip(2.*orig,.00013,.0148)
            alln.append(n)
            allu.append(uv)
            allp.append(np.c_[q-self.mesh.pivot,diameter])
        N=np.concatenate(alln);V=np.vstack(allu);Q=np.vstack(allp)
        assert np.isfinite(Q).all()
        filename=char/(self.mesh.tag+'.locks')
        with filename.open('wb') as out:
            out.write(struct.pack('<iiif',0x31435254,len(N),len(Q),.0155 if self.mesh.female else .0134))
            N.astype('<i4').tofile(out);V.astype('<f4').tofile(out);Q.astype('<f4').tofile(out)
        print(filename.name,len(N),'strands',len(Q),'points',Q[:,:3].min(0).round(2),Q[:,:3].max(0).round(2),flush=True)
def calibrated(tag):
    s=Sculpt(tag)
    eyes=[]
    for k in [3,4]:
        q=s.pos[np.unique(s.f[s.mats==k])]
        # H ocular axis from the most anterior point, compensated for corneal curvature.
        tip=q[q[:,0].argmax()]
        sphere=q[q[:,0]<np.median(q[:,0])+.73]
        center=np.linalg.lstsq(np.c_[2*sphere,np.ones(len(sphere))],(sphere*sphere).sum(1),rcond=None)[0][:3]
        center[1:]=lerp(center[1:],tip[1:],.76)
        eyes.append(center)
    s.eyes=np.array(eyes)
    s.front=np.mean(s.eyes,axis=0);s.front[1]=.0
    s.pivot=s.front-(vec(7.42,0,3.18) if s.female else vec(8.38,0,4.04))
    return s
def coif(tag,name):
    s=calibrated(tag)
    print(tag,s.eyes.round(3),s.pivot.round(3),flush=True)
    Scalp(s).fitted(name)
