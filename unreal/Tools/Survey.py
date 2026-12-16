"""Level inspection. Cast rays against the static art before baking. All inputs in metres."""
from Form import *
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh
from functools import lru_cache
import struct
@lru_cache(80)
def strips(label):
    with (cache/(label+'.tj')).open('rb') as f:
        def number():return struct.unpack('<I',f.read(4))[0]
        if number()!=0x34314a54:return []
        meshes=[]
        for i in range(number()):
            n,count,elements=number(),number(),number()
            mat=f.read(n).decode('ascii')
            vertices=np.fromfile(f,dt,count)
            indices=np.fromfile(f,'<u4',elements)
            if len(indices):
                p=vertices['p']
                meshes.append((mat,p.copy(),np.int32(indices.reshape(-1,3)),p.min(0),p.max(0)))
        return meshes
class Survey:
    def __init__(self,low,high,labels=[],ignore=[],opaque=True):
        self.ray=rtc.EmbreeScene()
        self.tiles=[];self.meta=[]
        self.low=arr(low);self.high=arr(high)
        if not labels:labels=(data/'districts.txt').read_text().splitlines()
        for label in labels:
            lines=(data/(label+'.plan')).read_text(encoding='utf8').splitlines()
            for row in lines:
                part,*vals=row.split()
                if part.startswith(tuple(ignore)):continue
                b=np.array(vals[:9],dtype=float)
                if np.any(b[:3]) and dist(b[:3]-.5*(self.high+self.low))>dist(self.high-self.low)*.5+53.:continue
                for mat,p,f,lo,hi in strips(part):
                    if opaque and mat in ('Glass','Shadow','Halo','Flare','ShowWindow','Windscreen'):continue
                    r=rot(*b[3:6])*b[6:9]
                    corners=arr([lo,hi])@r.T+b[:3]
                    if not np.any(b[3:6]) and (np.any(self.low>corners.max(0)) or np.any(self.high<corners.min(0))):continue
                    world=np.float32(p@r.T+b[:3])
                    active=np.all((world>=self.low)&(world<=self.high),axis=1)
                    if not active.any():continue
                    ids=f[active[f].any(1)]
                    use,inv=np.unique(ids.ravel(),return_inverse=True)
                    if not len(use):continue
                    self.tiles.append(TriangleMesh(self.ray,world[use],np.int32(inv.reshape(-1,3))))
                    self.meta.append((label,part,mat))
        self.meta.append(('?','?','?'))
    def check(self,p,d,groups=False):
        p,d=np.broadcast_arrays(arr(p),arr(d))
        orig=np.ascontiguousarray(p.reshape(-1,3),np.float32)
        direction=np.ascontiguousarray(d.reshape(-1,3),np.float32)
        hits=self.ray.run(orig,direction,output=1)
        r=np.where(hits['geomID']<0.,np.nan,hits['tfar'])
        if groups:return (orig+direction*r[:,None]).reshape(p.shape),np.asarray(self.meta)[hits['geomID']].reshape(p.shape)
        return r.reshape(p.shape[:-1])
def north():
    area=Survey([43.,-7.,1.2],[262.,155.,56.],ignore=['Aftab','Chenar','Tree','Garden','Plane','Cypress','Courtyard','Zard','Citrus','Barbar'])
    y=np.arange(.0,123.,5.)
    q=np.stack([np.full_like(y,34.),y,np.full_like(y,9.)],axis=-1)
    pts,surface=area.check(q,X,True)
    for i in range(len(y)):print(y[i],round(pts[i,0],2),' '.join(surface[i]))
if __name__=='__main__':north()
