"""Isolated phone cockpit packer. Reads the original authored Cedar art only."""
from pathlib import Path
import gzip,hashlib,json,struct
import numpy as np
from scipy.spatial import cKDTree
import fast_simplification
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
ART=ROOT/'Art'
WORK=ROOT/'_work'
DATA=OUT/'data'
VERTEX=np.dtype([('p','<f4',3),('n','<f4',3),('uv','<f4',2),('c','u1',4)])
MATERIALS=('Rubber','Leather','Chrome','Silk','Metal','Solid','Light','Wood','Dial','White',
           'Signs','CedarReceiver','CedarCoat','Sign','Car','DarkGlass','Grip','Cuff','Mirror',
           'WingLeft','WingRight','DriverBlade','PassengerBlade','Pearl')
FILES={}
PROFILES={}
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def remember(p):
    FILES[p.relative_to(ROOT).as_posix()]=digest(p)
def source(name):
    p=WORK/('CedarCoach' if name.startswith('Cedar') else 'Objects')/(name+'.tj')
    remember(p)
    with p.open('rb') as f:
        magic,count=struct.unpack('<II',f.read(8))
        assert magic==0x34314a54
        parts={}
        for _ in range(count):
            n,nv,ni=struct.unpack('<III',f.read(12))
            mat=f.read(n).decode('ascii')
            assert mat in MATERIALS
            v=np.fromfile(f,VERTEX,nv)
            t=np.fromfile(f,'<u4',ni).reshape(-1,3)
            assert len(t) and t.max()<nv
            parts[mat]=v,t
        assert f.read(1)==b''
    return parts
def hand(v,t,material):
    # Weld UV seam duplicates. These use vertex tint on mobile. The contact
    # pose, sleeve shape and wrist coordinates all stay in wheel-local metres.
    _,keep,ids=np.unique(np.round(v['p']*1e6).astype('i4'),axis=0,return_index=True,return_inverse=True)
    p=v['p'][keep].astype('f8')
    tri=ids.ravel()[t].astype('i4')
    xyz,faces=fast_simplification.simplify(p,tri,target_count=3200 if material=='Grip' else 1350,agg=6.)
    nearest=cKDTree(v['p']).query(xyz)[1]
    result=v[nearest].copy()
    result['p']=xyz
    if material=='Grip':
        result['c'][:,:3]=np.rint(result['c'][:,:3]*[.913,.719,.588]).astype('u1')
        # The covered wrist narrows just inside the sleeve. A low-poly cuff
        # must still contain it throughout the full two-link elbow motion.
        x,y,z=result['p'].T
        blend=np.clip((-x-.105)/.039,0.,1.)
        blend=.58*blend*blend*(3.-2.*blend)
        y+=blend*(np.sign(y)*(.209+.148*(x+.11))-y)
        z+=blend*(-.020+.545*(x+.11)-z)
    assert len(faces)<len(t) and np.isfinite(xyz).all()
    return result,faces
def ambient(p,n,t):
    # Hemispherical occlusion from the static shell. Nearby folds have
    # stronger contact shading than the roof or the rear seats.
    scene=rtc.EmbreeScene()
    surface=TriangleMesh(scene,np.ascontiguousarray(p,dtype='f4'),np.ascontiguousarray(t,dtype='i4'))
    normal=n/np.maximum(.0001,np.linalg.norm(n,axis=1))[:,None]
    rigid=np.where((np.abs(normal[:,0])>.88)[:,None],np.array([0,1,0]),np.array([1,0,0]))
    u=np.cross(normal,rigid)
    u/=np.maximum(.00001,np.linalg.norm(u,axis=1))[:,None]
    v=np.cross(normal,u)
    start=np.ascontiguousarray(p+.0018*normal,dtype='f4')
    result=np.zeros(len(p))
    count=24
    for i in range(count):
        theta=i*2.3999632297
        radius=np.sqrt((i+.5)/count)
        ray=(np.cos(theta)*u+np.sin(theta)*v)*radius+normal*np.sqrt(1-radius*radius)
        hit=scene.run(start,np.ascontiguousarray(ray,dtype='f4'),output=1)
        result+=np.where(hit['geomID']>=0,np.maximum(0.,1.-hit['tfar']/.37),0.)
    return 1.-.46*result/count
def chunks(name,joint):
    parts=source(name)
    total=sum(len(t) for v,t in parts.values())
    vertices=[];triangles=[];codes=[];n=0
    for key,(v,t) in parts.items():
        if key in ('Grip','Cuff'):v,t=hand(v,t,key)
        if name=='CedarCabin':
            # The rear half of the cabin is never inside the forward camera.
            keep=(v['p'][t][:,:,0].max(axis=1)>-.36)&(v['p'][t][:,:,2].max(axis=1)>.245)
            if not keep.any():continue
            indices,new=np.unique(t[keep].ravel(),return_inverse=True)
            v,t=v[indices],new.reshape(-1,3)
        if name=='Rearview':
            # A smaller projected aperture holds the glass inside the
            # rounded frame even with the more distant phone eye position.
            v['p']*=[1.,.94,.90]
            v['p']+=[.343,-.114,1.301]
        if name=='WingGlass':
            s=joint
            angle=np.deg2rad(-9.*s)
            a,b=np.cos(angle),np.sin(angle)
            rotation=np.array([[a,b,0],[-b,a,0],[0,0,1.]])
            v['p']=(v['p']*[1.,.961,.961])@rotation+[.573,.855*s,.981]
            v['n']=v['n']@rotation
        if name=='Chime':v['p']*=.781
        if key not in ('Dial','CedarReceiver','Mirror'):v['uv']=0.
        vertices.append(v)
        triangles.append(t.astype('u4')+n)
        code=MATERIALS.index('WingLeft' if joint<0 else 'WingRight') if name=='WingGlass' else joint*32+MATERIALS.index(key)
        if name=='Rafteh':code=MATERIALS.index('DriverBlade' if joint==0 else 'PassengerBlade')
        tags=np.full(len(v),code,'u1')
        if name=='CedarCabin' and key in ('Rubber','Metal','Light'):
            x,y,z=v['p'].T
            mount=(x>.288)&(x<.389)&(y>-.25)&(y<.047)&(z>1.24)&(z<1.413)
            assert np.all(mount[t].all(axis=1)==mount[t].any(axis=1)),key
            tags[mount]+=224
        codes.append(tags)
        n+=len(v)
    v=np.concatenate(vertices);t=np.vstack(triangles);code=np.concatenate(codes)
    if name in ('CedarCabin','Steering'):
        ao=ambient(v['p'],v['n'],t)
        ao[np.isin(code%32,[6,8,11,12])]=1.
        v['c'][:,:3]=np.rint(v['c'][:,:3]*ao[:,None]).astype('u1')
    PROFILES[name+'-'+str(joint)]=dict(vertices=len(v),original_triangles=total,triangles=len(t))
    return v,t,code

def droplets(count=493):
    # The same glass rake and hinge offsets as Baran.py. Encode the exact
    # outbound clear time in red. Blue sets the independent wetting rate.
    random=np.random.default_rng(1405994)
    height=random.uniform(.048,.757,count)
    width=.770-(.787-.644)*height/.799
    lateral=random.uniform(-1.,1.,count)*width
    downslope=np.array([-.606,0.,.521])/np.hypot(.606,.521)
    right=np.array([0.,1.,0.])
    normal=np.cross(right,downslope)
    centers=np.array([.946,0.,.872])+height[:,None]*downslope+lateral[:,None]*right+.001*normal
    radius=.00087+.00194*random.random(count)**2
    xy=np.array([[-1.,-1.],[1.,-1.],[1.,1.],[-1.,1.]])
    quad=radius[:,None,None]*(xy[None,:,0,None]*right+1.19*xy[None,:,1,None]*downslope)
    cells=np.zeros((count,4),dtype=VERTEX)
    cells['p']=centers[:,None,:]+quad
    cells['n']=-normal
    cells['uv']=xy
    first=np.full(count,255,dtype='u1')
    for pivot in (-.061,.657):
        along=pivot-lateral
        theta=np.rad2deg(np.arctan2(height,along))
        radial=np.hypot(height,along)
        inside=(radial>.103)&(radial<.656)&(theta>=4.)&(theta<=76.5)
        first[inside]=np.rint(np.arccos(1.-2.*(theta[inside]-4.)/72.5)*251./np.pi).astype('u1')
    cells['c'][:,:,0]=first[:,None]
    cells['c'][:,:,1:3]=random.integers(0,255,(count,1,2),dtype='u1')
    faces=(4*np.arange(count,dtype='<u4')[:,None]+[0,1,2,0,2,3]).reshape(-1,3)
    PROFILES['droplets']=dict(glints=count,inside_sweep=int((first!=255).sum()),triangles=len(faces))
    return cells.ravel(),faces,np.full(count*4,MATERIALS.index('Pearl'),'u1')
def package(label,chunks):
    vertices=[];faces=[];codes=[];n=0
    for v,t,c in chunks:
        vertices.append(v);faces.append(t+n);codes.append(c)
        n+=len(v)
    v=np.concatenate(vertices);t=np.vstack(faces);tags=np.concatenate(codes)
    p=v['p'].astype('f8')
    lo=p.min(axis=0)
    span=np.maximum(.00001,p.max(axis=0)-lo)
    q=np.rint((p-lo)*65535./span).astype('<u2')
    diff=float(np.linalg.norm(lo+span*q/65535.-p,axis=1).max())
    assert diff<.000043
    normals=np.clip(np.rint(v['n']*127.),-127,127).astype('i1')
    assert np.isfinite(p).all() and len(v)<65536
    # Matches the mesh.js 17-byte SoA vertex format and 16-bit indices.
    payload=b''.join((q.T.tobytes(),normals.T.tobytes(),tags.tobytes(),v['c'][:,:3].T.tobytes(),
                      v['uv'].astype('<f2').T.tobytes(),t.astype('<u2').tobytes()))
    assert len(payload)==17*len(v)+t.size*2 and t.max()<len(v)
    print(label,len(v),'vertices',len(t),'triangles, max position error',round(diff*1e6,2),'um')
    return [label,len(v),t.size,0,*lo.tolist(),*span.tolist()],payload
def publish(name,payload):
    path=DATA/(name+'.tjz')
    temp=path.with_suffix('.partial')
    temp.write_bytes(gzip.compress(payload,compresslevel=9,mtime=0))
    assert gzip.decompress(temp.read_bytes())==payload
    temp.replace(path)
    print(path.name,path.stat().st_size,'bytes')
    return dict(bytes=path.stat().st_size,sha256=digest(path))
def main():
    DATA.mkdir(exist_ok=True)
    # Six moving rigid transforms plus the shell. Both instrument hands
    # share geometry but have separate pivot and angle data at runtime.
    chunkspec=[('CedarCabin',0),('Steering',1),('DialNeedle',2),('DialNeedle',3),
               ('Chime',4),('LeftGrip',5),('RightGrip',6)]
    cabin=package('CedarCabin',[chunks(*x) for x in chunkspec]+[chunks('Rafteh',0),chunks('Rafteh',1)])
    glass=package('CedarGlass',[chunks('Rearview',7),chunks('WingGlass',-1),chunks('WingGlass',1),droplets()])
    header=json.dumps([cabin[0],glass[0]],separators=(',',':')).encode()
    geo=publish('cedar-cabin',struct.pack('<I',len(header))+header+cabin[1]+glass[1])
    # The original PNGs travel byte-for-byte unchanged. One 1024-square
    # GPU atlas is composed once at load time from the originals.
    panels=[]
    for item in [ART/'Type'/'Dials.png',ART/'Type'/'Timepiece.png',WORK/'CedarCoach'/'CedarReceiver.png']:
        remember(item)
        data=item.read_bytes()
        panels.extend([struct.pack('<I',len(data)),data])
    panel=publish('cedar-fascia',b''.join(panels))
    meta=dict(source=FILES,parts=PROFILES,materials=MATERIALS,geometry=geo,fascia=panel,
              package_bytes=geo['bytes']+panel['bytes'],triangles=(cabin[0][2]+glass[0][2])//3,
              draws=2,texture_units=1)
    assert meta['package_bytes']<1.6*2**20
    (OUT/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()
