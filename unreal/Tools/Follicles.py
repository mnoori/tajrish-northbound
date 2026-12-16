"""Resolve the brow and lash follicles below one screen pixel.
This computes a new optical-depth field by integrating neutral-rest curves
on the moving actor's triangular skin. No source colour textures are read.
"""
import struct,zlib
from Milliner import *
from scipy.ndimage import gaussian_filter
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh

def channel_map(path,signal):
    """Write a three-component linear field without a color profile."""
    rows,cols,channels=signal.shape
    assert channels==3
    def block(tag,payload):
        return struct.pack('>I',len(payload))+tag+payload+struct.pack('>I',zlib.crc32(tag+payload))
    raw=np.zeros((rows,cols*channels+1),dtype=np.uint8)
    raw[:,1:]=np.rint(np.clip(signal,0.,1.).reshape(rows,-1)*255.)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+block(b'IHDR',struct.pack('>IIBBBBB',cols,rows,8,2,0,0,0))+
        block(b'IDAT',zlib.compress(raw.tobytes(),4))+block(b'IEND',b''))

def arch(s,q):
    """Compress the natural arc at the tail before binding to the skin."""
    y=np.abs(q[...,1])
    z=q[...,2]-s.front[2]
    if s.female:
        center=1.39+.674*np.exp(-((y-3.84)/1.931)**2)-.19*smooth((y-4.72)/1.093)
        return .761*(z-.198)+.239*center+.036*np.sign(q[...,1])
    return .891*z+.109*(1.15+.585*np.exp(-((y-3.412)/1.92)**2))
def groom(s,sc,name,points=14):
    # Local barycentric projection also supplies the weights for the animated hairs.
    geom=rtc.EmbreeScene()
    tri=TriangleMesh(geom,np.float32(s.pos),np.int32(sc.tri))
    for n,uv,p,r,root,delta,N,idx,w in sc.conform(name):
        t=np.linspace(0,1.,points)
        x=root[:,None]+t[None,:]*(n[:,None]-1.)
        k=np.int32(np.floor(x+1.e-9));j=np.minimum(k+1,root[:,None]+n[:,None]-1)
        v=x-k
        q=p[k]+v[:,:,None]*(p[j]-p[k])+delta[:,None]
        q=q[:,:1]+(q-q[:,:1])*(.866 if s.female else .943)
        q[:,:,2]=s.front[2]+arch(s,q)
        src=q.reshape(-1,3).copy()
        src[:,0]=19.
        H=geom.run(np.float32(src),np.float32(np.full_like(src,[-1,0,0])),output=1)
        ix=H['primID']
        weights=np.stack([1.-H['u']-H['v'],H['u'],H['v']],axis=1)
        tex=(sc.uv[ix]*weights[:,:,None]).sum(1)
        tex[:,1]=1.-tex[:,1]
        tex=tex.reshape(len(n),points,2)
        elev=(19.-H['tfar']).reshape(len(n),points)
        valid=(H['geomID']>=0).reshape(len(n),points).all(1)&(abs(elev-q[:,:,0]).max(1)<1.49)
        q[:,:,0]=elev+.113*smooth((t-.096)/.53)*(.68+.32*np.sin(np.arange(len(n))*.18)[:,None])-.018*smooth((.294-t)/.294)
        roots=sc.tri[ix.reshape(len(n),points)[:,0]]
        W=weights.reshape(len(n),points,3)[:,0]
        yield q[valid],tex[valid],roots[valid],W[valid]
def field(s,sc,style=None,strength=1.):
    h,w=1024,2048
    origin=np.array([.25,.23])
    pitch=np.array([2.,5.])*[w,h]
    def pixels(uv):
        return (uv-origin)*pitch
    def integrate(xy,flux):
        x,y=xy.T
        good=(x>2)&(x<w-3)&(y>2)&(y<h-3)
        x=x[good];y=y[good]
        F=flux[good]
        c=np.int32(x);b=np.int32(y)
        data=np.zeros((h,w))
        for j in (0,1):
            for i in (0,1):
                np.add.at(data,(b+j,c+i),F*(1.-abs(x-(c+i)))*(1.-abs(y-(b+j))))
        return data
    rng=np.random.default_rng(7841 if s.female else 14562)
    depth=np.zeros((h,w))
    if not style:style='Eyebrows_M_SlightArch' if s.female else 'Eyebrows_M_Full'
    for q,st,ix,weights in groom(s,sc,style,18):
        xy=pixels(st)
        delta=np.diff(xy,axis=1)
        curve=np.linalg.norm(delta,axis=2)
        # Eight samples for each segment including its local tilt and diameter.
        n=16
        u=np.linspace(.5/n,1.-.5/n,n)
        sample=xy[:,:-1,None,:]+delta[:,:,None,:]*u[None,None,:,None]
        t=(np.arange(curve.shape[1])[:,None]+u[None,:])/curve.shape[1]
        rad=(.885 if s.female else 1.09)*rng.uniform(.708,1.45,len(q))[:,None,None]
        rad=rad*(.61+.39*smooth(t/.147))*(.082+.918*smooth((1.-t)/.538))
        density=curve[:,:,None]*rad/n
        depth+=integrate(sample.reshape(-1,2),density.ravel())
    depth*=strength
    width=gaussian_filter(depth,.591)
    base=gaussian_filter(depth,6.817)
    smoke=gaussian_filter(depth,15.4)
    # The deep layer is bounded so dense crossings retain strand texture.
    scatter=1.-np.exp(-1.894*width)
    undertone=base/(.815+base)
    shadow=smoke/(.643+smoke)
    line=np.zeros_like(depth)
    for lengths,uv,p,r,root,d,N,idx,wgt in sc.conform('Eyelashes_L_SlightCurl' if s.female else 'Eyelashes_S_Fine'):
        upper=(p[root]+d)[:,2]-s.front[2]>.0
        coords=np.stack([uv[:,0],1.-uv[:,1]],axis=1)
        line+=integrate(pixels(coords),np.where(upper,47.,7.))
    liner=1.-np.exp(-1.446*gaussian_filter(line,3.812))
    mid=1.-np.exp(-2.09*base)
    # Red is optical density, green is the volume beneath the hairs, blue follows eyelids.
    combined=np.stack([.757*scatter+.243*mid,.524*undertone+.238*shadow+.238*mid,liner],axis=2)
    peak=combined.max(axis=(0,1))
    print(s.tag,'optical maxima',peak.round(3),'mean',combined.mean(axis=(0,1)).round(4))
    assert .54<peak[0]<=1.0001 and peak[2]>.19
    channel_map(char/(s.tag+'Follicles.png'),combined)
if __name__=='__main__':
    from Acting import refine
    for who in ['Laleh','Roham']:
        s=calibrated(who)
        refine(s)
        field(s,Scalp(s))
