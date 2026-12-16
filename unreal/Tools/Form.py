"""Parametric hard-surface and organic geometry in metres. X forward, Y right, Z up.
Triangles authored using cross(dU,dV), winding reversed once on the Unreal boundary.
All colors are artist sRGB bytes. UVs default to measured scan dimensions.
"""
import numpy as np
from pathlib import Path
from collections import defaultdict
from contextlib import contextmanager
from math import *
from functools import lru_cache
import random as rnd,json,struct,os,hashlib
root=Path(__file__).resolve().parents[1];art=root/'Art'; cache=root/'_work'/'Objects'; data=root/'Content'/'Drive'
cache.mkdir(parents=True,exist_ok=True);data.mkdir(parents=True,exist_ok=True)
PBR=json.loads((art/'Scans'/'source.json').read_text(encoding='utf8'))
tiles={k:v['meters'][0] for k,v in PBR.items()}
tiles['Road']=4.7
tiles['Tar']=3.0
tiles['Bark']=1.8
tiles['Stone']=2.2
I3=np.eye(3);X,Y,Z=I3;O=np.zeros(3);W='ffffff'
def vec(*p):return np.array(p,dtype=float)
def arr(p):return np.asarray(p,dtype=float)
def unit(a):return arr(a)/np.maximum(1.e-11,np.linalg.norm(a,axis=-1,keepdims=True))
def dist(a):return np.linalg.norm(a,axis=-1)
def lerp(a,b,t):return a+(b-a)*t
def sat(a):return max(0,min(a,1))
def smooth(x):
    y=np.clip(x,0.,1.)
    return y*y*(3.-2.*y)
def spow(x,p):return np.sign(x)*abs(x)**p
def rot(yaw=0,pitch=0,roll=0):
    a,b,c=map(radians,[yaw,pitch,roll])
    sa,sb,sc=sin(a),sin(b),sin(c);ca,cb,cc=cos(a),cos(b),cos(c)
    return np.array([[ca*cb,ca*sb*sc-sa*cc,-(ca*sb*cc+sa*sc)],
                     [sa*cb,sa*sb*sc+ca*cc,ca*sc-sa*sb*cc],
                     [sb,-cb*sc,cb*cc]])
def axes(x=0,y=0,z=0):return vec(x,y,z)
def polar(angle,rad=1,z=0):return vec(cos(angle)*rad,sin(angle)*rad,z)
def frame(z,x=None):
    z=unit(z)
    if x is None or abs(np.dot(unit(x),z))>.998:x=X if abs(z[0])<.9 else Y
    y=unit(np.cross(z,x))
    return np.stack([np.cross(y,z),y,z],axis=1)
@lru_cache(maxsize=8192)
def named(c):
    h=c.strip('#')
    if len(h)==3:h=''.join(i*2 for i in h)
    if len(h)==6:h+='ff'
    assert len(h)==8,h
    return np.array(list(bytes.fromhex(h)),dtype=float)
def tint(c):
    if isinstance(c,str):return named(c)
    c=arr(c)
    if c.shape[-1]==3:c=np.concatenate([c,np.full((*c.shape[:-1],1),255.)],axis=-1)
    return c
def tone(c,k,a=None):
    co=tint(c)
    f=np.asarray(k)
    rgb=co[...,:3]*f[...,None]
    al=np.broadcast_to(co[...,3] if a is None else a,rgb.shape[:-1])
    return np.concatenate([np.clip(rgb,0,255),al[...,None]],axis=-1)
def mix(a,b,t):return lerp(tint(a),tint(b),np.asarray(t)[...,None])
def opacity(c,v):return tone(c,1,round(255*sat(v)))
@lru_cache(maxsize=1024)
def faces(N,M):
    # Grid Nv x Nu, positive cross(U,V).
    base=(np.arange(N-1)[:,None]*M+np.arange(M-1)[None,:]).ravel()
    return (base[:,None]+np.array([0,1,M+1,0,M+1,M])).reshape(-1,3).astype(np.int32)
def samples(n=24,start=0,end=tau):return np.linspace(start,end,n+1)
def ring(n=24,start=0,end=tau):
    a=samples(n,start,end)
    return np.column_stack((np.cos(a),np.sin(a),np.zeros_like(a)))
def texgrid(x,y):
    return np.stack(np.meshgrid(x,y),axis=-1)
def normals3(p,f):
    t=p[f]
    fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    n=np.zeros_like(p)
    for i in range(3):np.add.at(n,f[:,i],fn)
    return unit(n)
dt=np.dtype([('p','<f4',3),('n','<f4',3),('uv','<f4',2),('c','u1',4)])
qq=np.array([[0,1,2],[0,2,3]],dtype=np.int32)
quv=np.array([[0.,1],[1.,1],[1.,0],[0.,0]])
tri=np.array([[0,1,2]],dtype=np.int32)
def boxtemplate():
    result=[];norms=[]
    for j in range(3):
        for s in (1,-1):
            u=I3[(j+1)%3]*s;v=I3[(j+2)%3];w=I3[j]*s
            if j==1:u,v=-v,u
            result.extend([w-u-v,w+u-v,w+u+v,w-u+v]);norms.extend([w]*4)
    return arr(result)*.5,arr(norms),np.concatenate([qq+i*4 for i in range(6)]),np.tile(quv,(6,1))
bc,bn,bf,bu=boxtemplate()
def axisrot(r):
    if np.isscalar(r):return rot(r)
    if np.ndim(r)==1:return rot(*r)
    return r

class Mesh:
    def __init__(self,name='Part',scene=None):
        self.name=name;self.sections=defaultdict(list)
        self.R=I3;self.Rn=I3;self.P=O;self.neg=False
        self.scene=scene
    @contextmanager
    def at(self,p=O,r=0,s=1.):
        saved=self.R,self.Rn,self.P,self.neg
        R=axisrot(r)
        self.P=self.P+self.R@p
        self.Rn=self.Rn@(R/np.asarray(s))
        self.R=self.R@(R*np.asarray(s))
        self.neg=bool(np.linalg.det(self.R)<0)
        try:yield self
        finally:self.R,self.Rn,self.P,self.neg=saved
    def point(self,p):return self.R@p+self.P
    def raw(self,m,p,f,c=W,n=None,uv=None,flip=False):
        p=arr(p).reshape(-1,3);f=np.asarray(f,dtype=np.int32).reshape(-1,3)
        if n is None:n=normals3(p,f)*(-1 if flip else 1)
        else:n=arr(n).reshape(-1,3)
        if uv is None:uv=p[:,:2]/tiles.get(m,1.)
        if self.R is not I3:
            p=p@self.R.T+self.P;n=n@self.Rn.T
        if self.neg!=flip:f=f[:,[0,2,1]]
        self.sections[m].append((p,n,arr(uv).reshape(-1,2),tint(c).reshape(-1,4),f))
    def quad(self,m,pts,c=W,uv=None,n=None,flip=False):
        p=arr(pts)
        if uv is None:uv=quv*(np.array([dist(p[1]-p[0]),dist(p[3]-p[0])])/tiles.get(m,1.))
        elif np.shape(uv)==(4,):
            u,v,w,h=uv;uv=quv*(w,h)+(u,v)
        if n is None:n=unit(np.cross(p[1]-p[0],p[3]-p[0]))*(-1 if flip else 1)
        self.raw(m,p,qq,c,n,uv,flip)
    def grid(self,m,p,c=W,uv=None,n=None,flip=False):
        p=arr(p);a,b=p.shape[:2]
        if uv is None:
            u=np.r_[0,np.cumsum(dist(np.diff(p,axis=1)).mean(0))]
            v=np.r_[0,np.cumsum(dist(np.diff(p,axis=0)).mean(1))]
            uv=texgrid(u,-v)/tiles.get(m,1.)
        self.raw(m,p,faces(a,b),c,n,uv,flip)
    def box(self,m,p,size,c=W,r=0,uvs=1.,uvshift=(0,0),omit=()):
        R=axisrot(r) if np.any(r) else None
        size=arr(size)
        if np.any(size<=0):raise ValueError(str(size))
        v=bc*size;N=bn
        if R is not None:v=v@R.T;N=bn@R.T
        uv=bu*np.repeat(np.vstack([size[[1,2]],size[[0,2]],size[[0,1]]]),8,axis=0)*(uvs/tiles.get(m,1.))+uvshift
        f=bf if not omit else bf[[i//2 not in omit for i in range(12)]]
        self.raw(m,v+p,f,c,N,uv)
    def bevel(self,m,p,size,rad,c=W,r=0,steps=1):
        # Rounded box generated from a padded grid projected onto a Minkowski sum.
        h=arr(size)*.5
        radius=min(rad,np.min(h)*.985)
        with self.at(p,r):
            for j in range(3):
                for sign in (1,-1):
                    i=(j+1)%3;k=(j+2)%3
                    if j==1:i,k=k,i;d=-1
                    else:d=1
                    def seq(b):
                        a=np.linspace(-b,-b+radius,steps+1)
                        return np.r_[a,-a[::-1]]
                    u,v=np.meshgrid(seq(h[i]),seq(h[k]))
                    pts=(sign*d*u)[...,None]*I3[i]+v[...,None]*I3[k]+h[j]*sign*I3[j]
                    near=np.clip(pts,-h+radius,h-radius)
                    nr=unit(pts-near)
                    self.grid(m,near+radius*nr,c,np.stack([u,-v],axis=-1)/tiles.get(m,1.),nr)
    def ball(self,m,p,size,c=W,r=0,n=14,v=None,e=1.,arc=(-pi/2,pi/2),angle=(0,tau)):
        size=np.broadcast_to(arr(size),(3,))
        if v is None:v=max(5,n//2)
        u,w=np.meshgrid(samples(n,*angle),samples(v,*arc))
        q=np.stack([spow(np.cos(u),e)*spow(np.cos(w),e),spow(np.sin(u),e)*spow(np.cos(w),e),spow(np.sin(w),e)],axis=-1)
        norms=unit(spow(q,(2.-e)/e)/size)
        R=axisrot(r)
        uv=texgrid(np.linspace(0.,1.,n+1),np.linspace(1.,0.,v+1))
        self.grid(m,(q*size)@R.T+p,c,uv,norms@R.T)
    def tube(self,m,a,b,r,c=W,n=10,r2=None,caps=True,tex=1.,u=0):
        r2=r if r2 is None else r2
        a,b=arr(a),arr(b)
        if dist(b-a)<1e-7:return
        R=frame(b-a);v=ring(n)@R.T;h=dist(b-a)
        ring0=a+v*r;ring1=b+v*r2
        N=unit(v+R[:,2]*(r-r2)/h)
        cols=tint(c)
        uv=texgrid(np.linspace(0,tau*(r+r2)/2,n+1),[h+u,u])*tex/tiles.get(m,1.)
        if cols.shape==(2,4):col=np.repeat(cols[:,None,:],n+1,axis=1)
        else:col=cols
        self.grid(m,[ring0,ring1],col,uv,np.vstack([N,N]))
        if caps:
            if r>0:self.disc(m,a,r,cols if cols.ndim==1 else cols[0],-R[:,2],n)
            if r2>0:self.disc(m,b,r2,cols if cols.ndim==1 else cols[-1],R[:,2],n)
    def disc(self,m,p,r,c=W,normal=Z,n=24,uv=None,R=None):
        d=ring(n)[:-1]
        pts=d@frame(normal).T if R is None else d@R.T
        if uv is None:uv=d[:,:2]*(.5,-.5)+.5
        self.raw(m,pts*r+p,np.array([(0,i,i+1) for i in range(1,n-1)]),c,normal,uv)
    def pipe(self,m,path,r,c=W,n=8,caps=False,tex=1.,closed=False):
        p=arr(path);l=len(p);rad=np.broadcast_to(arr(r),(l,))
        if l<2:return
        tang=unit(np.gradient(p,axis=0))
        if closed:tang[-1]=tang[0]=unit(p[1]-p[-2])
        dirs=[frame(tang[0])]
        for z in tang[1:]:dirs.append(frame(z,dirs[-1][:,0]))
        if closed:dirs[-1]=dirs[0]
        Ns=ring(n)[None,:,:]@np.transpose(dirs,(0,2,1))
        pts=p[:,None,:]+Ns*rad[:,None,None]
        uv=texgrid(np.linspace(0,rad.mean()*tau,n+1),-np.r_[0,np.cumsum(dist(np.diff(p,axis=0)))])*tex/tiles.get(m,1.)
        cols=tint(c)
        if cols.shape==(l,4):cols=np.repeat(cols[:,None,:],n+1,axis=1)
        self.grid(m,pts,cols,uv,Ns)
        if caps:
            self.disc(m,p[0],rad[0],cols if cols.ndim==1 else cols[0,0],-tang[0],n)
            self.disc(m,p[-1],rad[-1],cols if cols.ndim==1 else cols[-1,0],tang[-1],n)
    def lathe(self,m,p,profile,c=W,n=24,r=0,e=1.,angle=(0,tau),tex=1.,flip=False):
        # Profile rings from bottom to top, entries (Z, radiusX[,radiusY[,centerX,centerY]]).
        a=samples(n,*angle)
        pts=arr([vec(q[3] if len(q)>3 else 0,q[4] if len(q)>4 else 0,q[0])+np.stack([q[1]*spow(np.cos(a),e),(q[2] if len(q)>2 else q[1])*spow(np.sin(a),e),np.zeros_like(a)],axis=1) for q in profile])
        cols=tint(c)
        if cols.shape==(len(profile),4):cols=np.repeat(cols[:,None,:],n+1,axis=1)
        dp=np.gradient(pts,axis=1)
        if angle==(0,tau):dp[:,0]=dp[:,-1]=pts[:,1]-pts[:,-2]
        normals=unit(np.cross(dp,np.gradient(pts,axis=0)))
        if flip:normals=-normals
        uv=texgrid(np.linspace(0.,tau*max(q[1] for q in profile),n+1),-np.r_[0,np.cumsum(dist(np.diff(pts,axis=0)).mean(1))])*tex/tiles.get(m,1.)
        with self.at(p,r):self.grid(m,pts,cols,uv,normals,flip)
    def hoop(self,m,p,r,width,c=W,axis=Z,n=28,sides=7,arc=(0,tau)):
        self.pipe(m,p+ring(n,*arc)@frame(axis).T*r,width,c,n=sides,closed=arc==(0,tau))
    def rect(self,m,p,w,h,c=W,uv=None,right=Y,up=Z):
        # The face normal is positive X when right=Y and up=Z. To read a
        # front plate from +X in Unreal use right=-Y for double-sided surfaces
        # or reverse the U range to keep the front normals on a one-sided face.
        a=arr(right)*(.5*w);b=arr(up)*(.5*h);p=arr(p)
        self.quad(m,[p-a-b,p+a-b,p+a+b,p-a+b],c,quv if uv is None else uv)
    def flat(self):
        for m,parts in self.sections.items():
            N=sum(len(a[0]) for a in parts)
            v=np.empty(N,dtype=dt);i=0;fm=[]
            for p,n,uv,c,f in parts:
                j=i+len(p)
                v['p'][i:j]=p;v['n'][i:j]=n;v['uv'][i:j]=uv;v['c'][i:j]=c
                fm.append(f+i);i=j
            f=np.concatenate(fm).reshape(-1,3)
            P=v['p'][f]
            keep=dist(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))>1.e-10
            f=f[keep]
            if len(f):
                if not np.isfinite(v['p']).all() or not np.isfinite(v['n']).all() or not np.isfinite(v['uv']).all():raise ValueError(self.name+' bad vertex')
                yield m,v,f.astype('<u4')
    def save(self,name=None):
        name=name or self.name
        arrays=list(self.flat());assert arrays,name
        b=bytearray(struct.pack('<II',0x34314a54,len(arrays)))
        for m,v,f in arrays:
            b+=struct.pack('<III',len(m),len(v),f.size)+m.encode('ascii')+v.tobytes()+f.tobytes()
        target=cache/(name+'.tj')
        if not target.exists() or target.read_bytes()!=b:target.write_bytes(b)
        return sum(len(f) for m,v,f in arrays)
    def bake(self,scene=None,**kw):
        s=scene if scene is not None else self.scene
        if s is not None:
            s.tris+=self.save()
            s.place(self.name,**kw)
        else:self.save()

def fmt(vals):return '\t'.join(str(i) if isinstance(i,str) else ('%.6f'%i).rstrip('0').rstrip('.') for i in vals)
class Layout:
    def __init__(self,tag):
        self.tag=tag;self.lines=[];self.tris=0;self.blocks=[];self.lamps=[];self.actors=[]
    def place(self,name,p=O,r=0,s=1.,maxD=0.,group='city',flags=0):
        # Flag bits 1 shadowless, 2 single, 4 no sun, 8 no reflection
        angles=[r,0.,0.] if np.isscalar(r) else r
        scale=np.broadcast_to(arr(s),(3,))
        self.lines.append(fmt([name,*p,*angles,*scale,maxD,group,flags]))
    def block(self,p,half,yaw=0):
        self.blocks.append(fmt([*p[:2],*half[:2],yaw]))
    def resident(self,p,yaw):
        self.actors.append(fmt([*p,yaw]))
    def light(self,p,c,power,radius):
        self.lamps.append(fmt([*p,*tint(c)[:3],power,radius]))
    def save(self):
        for ext,things in [('plan',self.lines),('obstacles',self.blocks),('lights',self.lamps),('residents',self.actors)]:
            (data/(self.tag+'.'+ext)).write_text('\n'.join(things)+'\n',encoding='utf8')
        print(self.tag,len(self.lines),'objects',self.tris,'unique triangles',len(self.blocks),'colliders',flush=True)
def seed(key):return rnd.Random(int.from_bytes(hashlib.sha256(key.encode()).digest()[:8],'little'))
