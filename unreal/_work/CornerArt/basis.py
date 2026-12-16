"""Decorative Survey overlay. All outputs, including bake inputs, stay here."""
from __future__ import annotations
import sys
from pathlib import Path
STAGE=Path(__file__).resolve().parent
ROOT=STAGE.parents[1]
sys.path[:0]=[str(STAGE),str(ROOT/'Tools'/'Corridor'),str(ROOT/'Tools')]
import shapely as shp
from shapely import Polygon,LineString,MultiPoint, Point
from collections import defaultdict,Counter
from world import *
from Form import qq,quv,dt,opacity,axisrot
from Signsmith import script

MESH=STAGE/'Meshes'
MOBILE=STAGE/'Mobile'
ORIGINAL=ROOT/'_work'/'MobileSurvey'/'data'/'survey'
SIGNALS=np.array([[-1803.003783,-1103.389577],[-1813.022010,-1093.490118]])
VANAK=json.loads((ART/'scene.json').read_text('utf8'))['vanak']
CENTER=arr(VANAK['center'])
RAD=VANAK['radiusM']
def letters(m,line,p,width,height,c='fff7e8',right=-X,material='White',weight=753):
    script(m,line,p,width,height,c,right,Z,material,.0,'Vazirmatn',weight,detail=3)

def read_mesh(name):
    buf=(MESH/(name+'.tj')).read_bytes()
    stamp,count=struct.unpack_from('<II',buf,0)
    assert stamp==0x34314a54
    off=8;result=[]
    for i in range(count):
        n,nv,ni=struct.unpack_from('<III',buf,off);off+=12
        k=buf[off:off+n].decode('ascii');off+=n
        v=np.frombuffer(buf,dtype=dt,count=nv,offset=off);off+=nv*dt.itemsize
        f=np.frombuffer(buf,dtype='<u4',count=ni,offset=off);off+=4*ni
        assert f.max()<nv
        result.append((k,v,f.reshape(-1,3)))
    assert off==len(buf)
    return result

def pack(m):
    arrays=list(m.flat());assert arrays
    payload=bytearray(struct.pack('<II',0x34314a54,len(arrays)))
    for k,v,f in arrays:
        assert (ROOT/'Content'/'Tehran'/'Materials'/('M_'+k+'.uasset')).is_file(),k
        assert len(v) and f.max()<len(v)
        payload+=struct.pack('<III',len(k),len(v),f.size)+k.encode('ascii')+v.tobytes()+f.tobytes()
    p=MESH/(m.name+'.tj')
    write(p,payload)
    return dict(hash=filehash(p),bytes=len(payload),triangles=sum(len(f) for _,v,f in arrays),
        vertices=sum(len(v) for _,v,f in arrays),materials=[k for k,v,f in arrays])

def ground(r,q,z=0.):
    a=arr(q)
    return np.concatenate([a,(r.grade(a)+z)[...,None]],axis=-1)

def angle(v):
    return math.degrees(math.atan2(v[1],v[0]))

def ramp(r,q,yaw):
    f=rot(yaw)[:2,0];t=rotate(f)
    def slope(direction):
        return math.degrees(math.atan((r.grade(q+direction)-r.grade(q-direction))*.5))
    return (yaw,slope(f),-slope(t))

def polygon(points):
    return Polygon(points).buffer(0.)

def ribbon(r,a,b,left,right,step=.44):
    s=stations(a,b,step)
    edge=lambda d:r.xy(s,d(s) if callable(d) else d)
    return polygon(np.vstack([edge(left),edge(right)[::-1]]))

def flatmesh(m,r,key,outline,z,c,step=1.47,uvsize=None):
    """Continuous constrained triangles including holes, densified in small patches."""
    if outline.is_empty:return
    if uvsize is None:uvsize=tiles.get(key,1.)
    # One grade sample per 1–2 m. Prevent the broad corners of adjoining
    # plazas from falling through the inclined cross street.
    bounds=np.asarray(outline.bounds)
    lo=bounds[:2];hi=bounds[2:]
    uv=np.arange(lo[0],hi[0]+step,step)
    vv=np.arange(lo[1],hi[1]+step,step)
    squares=shp.box(uv[:-1,None],vv[None,:-1],uv[1:,None],vv[None,1:])
    parts=shp.get_parts(shp.intersection(squares.ravel(),outline))
    parts=parts[shp.area(parts)>1.e-5]
    if not len(parts):return
    q=shp.get_coordinates(shp.constrained_delaunay_triangles(parts)).reshape(-1,4,2)[:,:3]
    reverse=np.cross(np.pad(q[:,1]-q[:,0],((0,0),(0,1))),
                    np.pad(q[:,2]-q[:,0],((0,0),(0,1))))[:,2]<0
    q[reverse]=q[reverse,::-1]
    xy,fs=np.unique(np.round(q.reshape(-1,2),6),axis=0,return_inverse=True)
    elevation=z(xy) if callable(z) else z
    colors=c(xy) if callable(c) else c
    m.raw(key,ground(r,xy,elevation),fs,colors,uv=(xy-lo)/uvsize)

class Layer:
    def __init__(self):
        self.r=r=Survey()
        self.O=r.center(r.east);self.azimuth=float(r.az(r.east))
        self.T=np.stack([r.tangent(r.east),r.right(r.east)])
        self.scene=Layout('Corners')
        self.meshes={};self.report={};self.positions=[]
        self.road_samples=stations(1500.,11520.,.35)
        self.near=cKDTree(r.center(self.road_samples))
        self.previous=(RUNTIME/'Survey.plan').read_text(encoding='utf8').splitlines()
        self.cut=MultiPoint(np.vstack([r.xy(s,np.array([-r.inside(s)-.024,r.outside(s)+.03]))
                    for v in [r.east,r.north] for s in [v-CROSS,v+CROSS]])).convex_hull
        self.p_roi=shp.union_all([self.cut,*[ribbon(r,a,b,lambda t:-r.inside(t)-.024,
                         lambda t:r.outside(t)+.03,.25) for a,b in [(2160.,2680.),(10465.,10970.)]]])
        self.v_roi=ribbon(r,6750.,7130.,lambda t:-r.inside(t)-.024,lambda t:r.outside(t)+.03,.25)
    def tolocal(self,p):return (arr(p)[...,:2]-self.O)@self.T.T
    def parkway(self,u,v):return self.O+np.stack(np.broadcast_arrays(u,v),axis=-1)@self.T
    def ph(self,u,v,z=0.):return ground(self.r,self.parkway(u,v),z)
    def bake(self,m,limit=0.,shadow=True,kind='normal',**meta):
        assert m.name.startswith('Corner') and m.name not in self.meshes
        self.meshes[m.name]=dict(**pack(m),kind=kind,**meta)
        if limit:
            self.scene.place(m.name,maxD=limit,flags=2 if shadow else 3)
    def place(self,n,p,r=0.,s=1.,limit=149.,flags=0):
        assert n in self.meshes or (cache/(n+'.tj')).is_file(),n
        assert np.isfinite(p).all()
        self.scene.place(n,p,r,s,maxD=limit,flags=flags)
        self.positions.append((n,*arr(p)))
    def project(self,p):
        xy=arr(p)[...,:2]
        s=self.road_samples[self.near.query(xy)[1]]
        for _ in range(2):s=s+np.sum((xy-self.r.center(s))*self.r.tangent(s),axis=-1)
        return s,np.sum((xy-self.r.center(s))*self.r.right(s),axis=-1)
    def finish(self):
        lines=self.scene.lines
        bases=Counter(l.split()[0] for l in lines)
        assert not set(self.meshes)-set(bases),set(self.meshes)-set(bases)
        assert not self.scene.blocks and not self.scene.lamps and not self.scene.actors
        write(STAGE/'Corners.plan','\n'.join(lines)+'\n')
        result={'meshes':self.meshes,'placements':len(lines),'models':bases,
                'base':{n:filehash(RUNTIME/n) for n in ['Survey.plan','Survey.road','Curbs.tsv','Survey.tsv']},
                'plan':filehash(STAGE/'Corners.plan'),'notes':self.report}
        write(STAGE/'manifest.json',encoded(result,True))
        print('Corners',len(self.meshes),'new meshes,',sum(v['triangles'] for v in self.meshes.values()),
              'triangles,',len(lines),'placements',flush=True)
