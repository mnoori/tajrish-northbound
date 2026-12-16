"""Reduce a selection of citizens into seated peripheral drivers with correct steering grip."""
from Form import *
from CardMaking import savelevels
from Cast import normals3
import struct
def packed(tag):
    with (cache/(tag+'.tj')).open('rb') as f:
        def uint():return struct.unpack('<I',f.read(4))[0]
        assert uint()==0x34334a54
        levels=[]
        for _ in range(uint()):
            assert uint()==0x34324a54
            pieces=[]
            for k in range(uint()):
                n,nv,ni=uint(),uint(),uint()
                name=f.read(n).decode('ascii')
                v=np.fromfile(f,dt,nv)
                rig=np.fromfile(f,'<f4',14*nv).reshape(nv,14)
                idx=np.fromfile(f,'<u4',ni)
                pieces.append((name,v,rig,idx))
            levels.append(pieces)
        assert f.read(1)==b''
    return levels
def pose(v,r,head,fac):
    # The wheel lies 42 cm in front of the driver. Its plane is raked toward the dash.
    # Solve the upper and lower arm angles in the sagittal plane. The fingers wrap the rim.
    p=(v['p']-head)*fac
    s=np.sign(p[:,1])
    a,b,c=[(r[:,6+2*j:8+2*j]*.01-head[[0,2]])*fac for j in range(3)]
    p0=p[:,[0,2]]
    desired=vec(.334,-.368)
    diff=desired-a
    d=np.linalg.norm(diff,axis=1)
    l0=np.maximum(.035,np.linalg.norm(b-a,axis=1))
    l1=np.maximum(.035,np.linalg.norm(c-b,axis=1))
    d=np.clip(d,.04,l0+l1-.003)
    ux=np.arctan2(diff[:,1],diff[:,0])
    ra=ux-np.arccos(np.clip((l0*l0+d*d-l1*l1)/(2.*l0*d),-1.,1.))
    rb=ux+np.arccos(np.clip((l1*l1+d*d-l0*l0)/(2.*l1*d),-1.,1.))
    ra-=np.arctan2((b-a)[:,1],(b-a)[:,0])
    rb-=np.arctan2((c-b)[:,1],(c-b)[:,0])
    def rotate(q,r):
        u=np.cos(r);t=np.sin(r)
        return np.stack([q[:,0]*u-q[:,1]*t,q[:,1]*u+q[:,0]*t],axis=1)
    fore=a+rotate(b-a,ra)
    upper=a+rotate(p0-a,ra)
    lower=fore+rotate(p0-b,rb)
    p[:,[0,2]]+=(upper-p0)*(r[:,0]-r[:,1])[:,None]+(lower-p0)*r[:,1:2]
    # Let hands turn around the circular rim. Hands tighten, the shoulder stays in place.
    f=smooth((r[:,1]-.04)/.96)
    p[:,1]+=s*f*lerp(-.026,-.116,smooth((p[:,0]-.04)/.322))
    v['p']=p
    r[:,:12]=0.
    r[:,12:14]=0.
def driver(i):
    tag='Local%02d'%i
    raw=packed(tag)
    full=[]
    for pieces in raw[1:]:
        level=[]
        theta=next(r for key,v,r,f in pieces if key.startswith('Portraiture'))
        pivot=vec(theta[0,12],.0,theta[0,13])*.01
        fac=.917 if i%2==0 else .961
        for name,v,r,f in pieces:
            if name in ['Parcel','Handset','Jacket','Earring','Tailor','Woven','Shawl','Waterline','Dentine','Shoe','Pearl','Enamel'] or name.startswith('shoes'):continue
            if name.startswith(('male','female','Adult','Young','Pashmina','Termeh')):
                pose(v,r,pivot,fac)
                f=f.reshape(-1,3)
                keep=(v['p'][:,2]>-.462)
                f=f[keep[f].any(1)]
                if not len(f):continue
                idx,t=np.unique(f.ravel(),return_inverse=True)
                v=v[idx];r=r[idx];f=t.reshape(-1,3)
                v['n']=normals3(v['p'],f)
            else:
                v['p']=(v['p']-pivot)*fac
                r[:,12:14]=0.
            level.append((name,v,r,f.ravel()))
        full.append(level)
    savelevels('Driver%02d'%i,full)
if __name__=='__main__':
    for i in [0,2,3,4,6,7,9,11]:driver(i)
