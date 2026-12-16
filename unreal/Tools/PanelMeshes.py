"""Derive deformable, three-band vehicle meshes. Run with the art Python venv.

Only writes _work/Crush. Bake those files with Tools/Editor.ps1 Bake paneldamage.
The source street meshes stay byte-identical. One model is processed at a time.
"""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import struct
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'_work'
OUT=WORK/'Crush'
MODELS=('Aftab','Pearl','Dena','Cedar','Citrus','SkyBlue','Oxblood','Slate','Barbar')
COMPACT=('Pearl','SkyBlue','Oxblood')
VERTEX=np.dtype([('p','<f4',3),('n','<f4',3),('uv','<f4',2),('c','u1',4)])
assert VERTEX.itemsize==36

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def read_mesh(path):
    with path.open('rb') as f:
        def header(size=2):
            return struct.unpack('<'+'I'*size,f.read(4*size))
        magic,count=header()
        assert magic==0x34344a54 and count==3,path
        bands=np.fromfile(f,'<f4',count)
        assert bands[0]==1. and np.all(np.diff(bands)<0) and bands[-1]>0.
        levels=[]
        for band in bands:
            magic,n=header()
            assert magic==0x34314a54 and 0<n<=128,path
            lod={}
            for _ in range(n):
                size,nv,ni=header(3)
                key=f.read(size).decode('ascii')
                v=np.fromfile(f,VERTEX,nv)
                t=np.fromfile(f,'<u4',ni).reshape(-1,3)
                assert len(v)==nv and len(t)*3==ni and t.max()<nv and key not in lod
                assert all(np.isfinite(v[col]).all() for col in ('p','n','uv'))
                lod[key]=(v,t)
            levels.append(lod)
        assert f.read(1)==b''
    return bands,levels

def write_mesh(path,bands,levels):
    temp=path.with_suffix('.tmp')
    with temp.open('wb') as f:
        f.write(struct.pack('<II',0x34344a54,len(levels)))
        bands.tofile(f)
        for lod in levels:
            f.write(struct.pack('<II',0x34314a54,len(lod)))
            for key,(v,t) in lod.items():
                f.write(struct.pack('<III',len(key),len(v),t.size))
                f.write(key.encode('ascii'))
                v.astype(VERTEX,copy=False).tofile(f)
                t.astype('<u4',copy=False).tofile(f)
    temp.replace(path)

def pick(v,t):
    ids,remap=np.unique(t.ravel(),return_inverse=True)
    return v[ids],remap.astype('<u4').reshape(-1,3)

def strips(v,t,limit):
    # A long, thin triangle in a moulding or rocker rail needs one
    # narrow strip, not progressively nested fans of skinny triangles.
    # Dyadic runs match the edge positions of the full surface split.
    p=v['p'][t]
    d=np.linalg.norm(p-p[:,[1,2,0]],axis=2)
    select=(d.min(axis=1)<.88*limit)&(d.max(axis=1)>limit)
    if not select.any():return v,t,[]
    k=d[select].argmin(axis=1)
    a,b,c=t[select][np.arange(len(k))[:,None],(k[:,None]+np.arange(3))%3].T
    left=np.exp2(np.ceil(np.log2(np.maximum(1,np.linalg.norm(v['p'][a]-v['p'][c],axis=1)/limit)))).astype(int)
    right=np.exp2(np.ceil(np.log2(np.maximum(1,np.linalg.norm(v['p'][b]-v['p'][c],axis=1)/limit)))).astype(int)
    first=len(v)
    blocks=[v]
    faces=[]
    for la,lb in np.unique(np.stack((left,right),axis=1),axis=0):
        group=(left==la)&(right==lb)
        def section(edge,count):
            nonlocal first
            run=np.empty((group.sum(),count+1),dtype='<u4')
            run[:,0]=c[group];run[:,count]=edge[group]
            if count==1:return run
            u=np.arange(1,count,dtype='float64')[None,:,None]/count
            middle=np.empty((group.sum(),count-1),dtype=VERTEX)
            start=v[c[group]][:,None]
            end=v[edge[group]][:,None]
            for col in ('p','uv','c','n'):
                q=start[col]*(1.-u)+end[col]*u
                if col=='n':
                    norm=np.linalg.norm(q,axis=-1,keepdims=True)
                    q=np.where(norm<1e-6,start['n'],q/np.maximum(norm,1e-6))
                middle[col]=np.rint(q) if col=='c' else q
            blocks.append(middle.ravel())
            run[:,1:count]=np.arange(first,first+middle.size).reshape(middle.shape)
            first+=middle.size
            return run
        L,R=section(a,la),section(b,lb)
        i=j=1
        faces.append(np.stack((L[:,i],R[:,j],L[:,0]),1))
        while i<la or j<lb:
            if (i+1)*lb<=(j+1)*la and i<la or j==lb:
                faces.append(np.stack((L[:,i+1],R[:,j],L[:,i]),1))
                i+=1
            else:
                faces.append(np.stack((L[:,i],R[:,j+1],R[:,j]),1))
                j+=1
    return np.concatenate(blocks),t[~select],faces

def bisect(v,t,limit):
    # Bisect the longest edge. A shared edge is split at precisely the
    # same positions from both sides, including across material boundaries.
    # Each face can keep its own normal, livery, UV seam and winding.
    v,t,ready=strips(v,t,limit)
    for iteration in range(32):
        p=v['p'][t]
        edges=p-p[:,[1,2,0]]
        d=np.einsum('ijk,ijk->ij',edges,edges)
        active=d.max(axis=1)>limit*limit
        ready.append(t[~active])
        if not active.any():break
        k=d[active].argmax(axis=1)
        a,b,c=t[active][np.arange(len(k))[:,None],(k[:,None]+np.arange(3))%3].T
        code=(np.minimum(a,b).astype('uint64')<<32)|np.maximum(a,b)
        _,ii,inv=np.unique(code,return_index=True,return_inverse=True)
        first,last=v[a[ii]],v[b[ii]]
        middle=np.empty(len(ii),dtype=VERTEX)
        for key in ('p','uv'):
            middle[key]=(first[key]+last[key])*.5
        n=first['n']+last['n']
        lens=np.linalg.norm(n,axis=1,keepdims=True)
        middle['n']=np.where(lens<1e-5,first['n'],n/np.maximum(lens,1e-5))
        middle['c']=(first['c'].astype('uint16')+last['c']+1)//2
        m=(len(v)+inv).astype('<u4')
        v=np.concatenate((v,middle))
        t=np.concatenate((np.stack((a,m,c),1),np.stack((m,b,c),1)))
    else:
        raise RuntimeError('Did not converge while subdividing a body')
    return v,np.concatenate(ready)

def wheels(model,lod,name,v,t,body):
    if name in ('Sidewalls','Shadow'):return np.ones(len(t),dtype=bool)
    if lod==0:
        # The coachbuilder writes Body, appends wheel faces then writes
        # the parked variant. Validate that ordering rather than guessing.
        original,faces=body[name]
        assert np.array_equal(v[:len(original)],original) and np.array_equal(t[:len(faces)],faces)
        assert len(t)==len(faces) or t[len(faces):].min()>=len(original)
        return np.arange(len(t))>=len(faces)
    if name!='Varnish':return np.zeros(len(t),dtype=bool)
    # A distant parked wheel shares the reduced Varnish draw with trim.
    # Isolate its axle volume in the undeformed coordinates.
    truck=model=='Barbar'
    offset=.1525 if truck else 0.
    half=1.4325 if truck else 1.22 if model in COMPACT else 1.327
    radius=.371 if truck else .302
    track=.704 if truck else .721 if model in COMPACT else .743
    x,y,z=v['p'][t].mean(axis=1).T
    inside=(np.abs(x-offset)-half)**2+(z-radius)**2<(radius+.026)**2
    rubber=np.abs(v['uv'][t,0].mean(axis=1)-.871)<.0005
    return rubber|(inside&(np.abs(np.abs(y)-track)<.17))

COATS={'Rubber':(.84,.04),'Metal':(.4,.65),'Solid':(.68,0.),'Chrome':(.22,.86)}
NAMES={'Car':'CrushPaint','TaxiDoor':'CrushTaxi','HaulerEnamel':'CrushHauler',
       'Windscreen':'CrushWindow','Glass':'CrushLens','Ink':'CrushInk','Signs':'CrushSigns',
       'Varnish':'CrushBand','Melon':'Melon'}
def surface(key,v):
    # Reuse the street LOD signal codes from Levels.coach so brake and
    # indicator CPD continue to work on both sides of every LOD switch.
    if key in COATS:
        rough,metal=COATS[key]
        v['uv'][:,0]=v['c'][:,3]*(rough/255.)
        v['uv'][:,1]=metal
        v['c'][:,3]=0
        return 'CrushTrim'
    if key in ('TurnStrip','StopStrip'):
        v['uv'][:]=(.268,0.)
        v['c'][:,3]=120 if key=='StopStrip' else np.where(v['c'][:,3]>127,221,171)
        return 'CrushTrim'
    if key in ('Light','White'):
        if key=='White':v['c'][:,3]=np.rint(v['c'][:,3]*(.75/3.7))
        return 'CrushLight'
    return NAMES[key]

def area(lod):
    total=0.
    for v,t in lod.values():
        p=v['p'][t].astype('float64')
        total+=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1).sum()
    return total*.5

def make_lod(model,index,lod,body,parked):
    groups=defaultdict(list)
    for name,(v,t) in lod.items():
        if parked:
            fixed=wheels(model,index,name,v,t,body)
            if fixed.any():groups[name].append(pick(v,t[fixed]))
            if fixed.all():continue
            if fixed.any():v,t=pick(v,t[~fixed])
        v=v.copy()
        key=surface(name,v)
        if key.startswith('Crush'):
            # Keep hood, radiator grille, chrome, plate and lamp layers
            # on the same displacement field. The undeformed tyres never
            # need the additional triangles.
            v,t=bisect(v,t,(.113,.225,.43)[index]*(1.5 if model=='Barbar' else 1.))
        groups[key].append((v,t))
    result={}
    for name,parts in groups.items():
        offsets=np.cumsum([0]+[len(v) for v,t in parts])[:-1]
        result[name]=(np.concatenate([v for v,t in parts]),
                      np.concatenate([t+int(start) for (v,t),start in zip(parts,offsets)]))
    if parked:
        assert ('Sidewalls' if index==0 else 'Varnish') in result
    assert abs(area(lod)-area(result))<.0002,(model,index,'changed surface area')
    return result

def run():
    OUT.mkdir(parents=True,exist_ok=True)
    manifest={}
    for model in MODELS:
        for parked in (False,True):
            source=model if parked else model+'Body'
            path=WORK/'Levels'/(source+'.tj')
            if digest(WORK/'Objects'/path.name)!=path.with_suffix('.sha').read_text().strip():
                raise ValueError('Stale LOD stack for '+source+'; run Levels.py motor first.')
            bands,levels=read_mesh(path)
            if not parked:body=levels[0]
            result=[make_lod(model,i,lod,body,parked) for i,lod in enumerate(levels)]
            out=OUT/('Crush'+path.name)
            write_mesh(out,bands,result)
            check,readback=read_mesh(out)
            assert np.array_equal(check,bands)
            counts=[sum(len(t) for v,t in lod.values()) for lod in readback]
            assert counts[0]>counts[1]>counts[2]
            manifest[out.stem]={'input':digest(path),'mesh':digest(out),'triangles':counts,
                'materials':sorted(set().union(*readback))}
            print(out.stem,counts,flush=True)
    tmp=OUT/'manifest.tmp'
    tmp.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
    tmp.replace(OUT/'manifest.json')

if __name__=='__main__':run()
