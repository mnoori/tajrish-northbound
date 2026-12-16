"""Vanak-only visual layer. Existing CornerArt and project inputs stay untouched."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
PREV=HERE.parent/'CornerArt'
sys.path[:0]=[str(HERE),str(PREV)]
from basis import *
sys.path.insert(0,str(HERE))
from stalls import market_block
from audit import footprint
from mobile import alias
from collections import Counter

TARGET=HERE/'Meshes'
PHONE=HERE/'Mobile'/'city.tjz'
BASE_PACKET=PREV/'Mobile'/'city.tjz'
BASE_PLAN=PREV/'Corners.plan'
def baseguard():
    assert filehash(BASE_PACKET)=='451fd14d4b16cde68577acd5c8c444f15c8c3df3e741471c8f89cfb944146544'
    assert filehash(BASE_PLAN)=='e3ad6ddad519d0dc2e90ca810c824077757dbf37c54d2986c2770d9eb49d7102'

def xy0(x,y):
    return CENTER+np.stack(np.broadcast_arrays(x,y),axis=-1)

def polygon0(*points):
    return polygon(arr(points)+CENTER)

def ph(w,x,y,z=.173):
    return ground(w.r,xy0(x,y),z)

def packed(n):
    data=(TARGET/(n+'.tj')).read_bytes()
    magic,count=struct.unpack_from('<II',data)
    assert magic==0x34314a54
    off=8;arrays=[]
    for _ in range(count):
        length,nv,ni=struct.unpack_from('<III',data,off);off+=12
        k=data[off:off+length].decode('ascii');off+=length
        v=np.frombuffer(data,dt,nv,off);off+=nv*dt.itemsize
        f=np.frombuffer(data,'<u4',ni,off).reshape(-1,3);off+=ni*4
        assert f.max()<len(v)
        arrays.append((k,v,f))
    assert off==len(data)
    return arrays

class Vanak(Layer):
    def __init__(self):
        super().__init__();baseguard()
        self.scene=Layout('Vanak')
        self.previous+=BASE_PLAN.read_text('utf8').splitlines()
        self.safe=shp.union_all([self.v_roi,
            Point(CENTER).buffer(RAD+6.215,quad_segs=126),
            ribbon(self.r,7026.,7110.,-12.79,-4.3,.386),
            ribbon(self.r,6795.,6876.,-13.11,-4.3,.386)])
        self.sites=[]
        for row in self.previous:
            f=row.split()
            if dist(arr(f[1:3])-CENTER)>144.:continue
            shape=footprint(f)
            if shape is None:continue
            self.sites.append((f,shape))
    def bake(self,m,limit=0.,shadow=True,kind='normal',**meta):
        assert m.name.startswith('CornerVanak') and m.name not in self.meshes
        assert not (PREV/'Meshes'/(m.name+'.tj')).exists()
        arrays=list(m.flat());assert arrays
        payload=bytearray(struct.pack('<II',0x34314a54,len(arrays)))
        for k,v,f in arrays:
            assert (ROOT/'Content'/'Tehran'/'Materials'/('M_'+k+'.uasset')).is_file(),k
            assert len(v) and f.max()<len(v)
            payload+=struct.pack('<III',len(k),len(v),f.size)+k.encode('ascii')+v.tobytes()+f.tobytes()
        path=TARGET/(m.name+'.tj')
        write(path,payload)
        self.meshes[m.name]=dict(hash=filehash(path),bytes=len(payload),
            vertices=sum(len(v) for _,v,f in arrays),triangles=sum(len(f) for _,v,f in arrays),
            materials=[k for k,v,f in arrays],kind=kind,**meta)
        if limit:self.scene.place(m.name,maxD=limit,flags=2 if shadow else 3)
    def place(self,n,p,r=0.,s=1.,limit=145.,flags=0):
        assert n in self.meshes or (cache/(n+'.tj')).is_file() or (PREV/'Meshes'/(n+'.tj')).is_file(),n
        self.scene.place(n,p,r,s,maxD=limit,flags=flags)
        self.positions.append((n,*arr(p)))
    def put(self,tag,x,y,a=0.,z=.174,scale=1.,limit=152.,align=True):
        p=ph(self,x,y,z)
        self.place(tag,p,ramp(self.r,p[:2],a) if align else a,scale,limit)
    def save(self):
        assert not self.scene.blocks and not self.scene.actors and not self.scene.lamps
        models=Counter(x.split()[0] for x in self.scene.lines)
        assert not set(self.meshes)-set(models)
        write(HERE/'Vanak.plan','\n'.join(self.scene.lines)+'\n')
        manifest={'meshes':self.meshes,'models':models,'placements':len(self.scene.lines),
                  'plan':filehash(HERE/'Vanak.plan'),'previousPlan':filehash(BASE_PLAN),
                  'previousPacket':filehash(BASE_PACKET),'notes':self.report}
        write(HERE/'manifest.json',encoded(manifest,True))
        print(len(self.meshes),'new Vanak meshes,',sum(v['triangles'] for v in self.meshes.values()),
              'triangles,',len(self.scene.lines),'placements',flush=True)
