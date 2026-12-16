"""Derive far-only facades for the Tajrish street baker.

Standalone art job. Read original geometry and scanned material statistics,
write separate files under Studio/_work/Horizon, never alter the input stack.
"""
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
import argparse
import json
import struct
import time

import numpy as np
from PIL import Image
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

ROOT=next(d for d in Path(__file__).resolve().parents if (d/'Tajrish.uproject').is_file())
WORK=ROOT/'_work'
DEST=WORK/'Horizon'
SCANS=ROOT/'Art'/'Scans'
RECORDS=json.loads((SCANS/'source.json').read_text(encoding='utf8'))
VERTEX=np.dtype([('p','<f4',3),('n','<f4',3),('uv','<f4',2),('c','u1',4)])
assert VERTEX.itemsize==36
ALL=tuple(f'Dokan{i:02d}' for i in range(35))+tuple(f'Imarat{i:02d}' for i in range(20))
PILOT=('Dokan03','Dokan12','Imarat06','Imarat12')
TRIM='HorizonMasonry'
# Textured, emissive or reflective surfaces retain the original material
# AND every authored vertex and UV. This includes both scripts on signs.
PRESERVE={'RangeLight','Sign','Vitrine0','Vitrine1','Vitrine2','Vitrine3',
          'ShopGlass','Light','InteriorGlass','Far'}
HARDWARE={'Metal','Solid','Silk','DarkGlass','Cabinet','Ledger','PaleStone'}

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def read(path):
    """Read a single original mesh or a screen-size stack, retaining order."""
    levels=[]
    with path.open('rb') as f:
        def get(n=2):
            return struct.unpack('<'+'I'*n,f.read(4*n))
        magic,n=get()
        stack=magic==0x34344a54
        bands=np.fromfile(f,'<f4',n) if stack else np.array([1.],dtype='<f4')
        assert 1<=len(bands)<=4 and bands[0]==1. and np.all(np.diff(bands)<0)
        for _ in bands:
            if stack:magic,n=get()
            assert magic==0x34314a54 and 0<n<=128,path
            pieces={}
            for _ in range(n):
                size,nv,ni=get(3)
                key=f.read(size).decode('ascii')
                v=np.fromfile(f,VERTEX,nv)
                t=np.fromfile(f,'<u4',ni).reshape(-1,3)
                assert 0<len(t) and t.max()<len(v)==nv and key not in pieces
                assert np.isfinite(v['p']).all() and np.isfinite(v['uv']).all()
                pieces[key]=(v,t)
            levels.append(pieces)
        assert f.read(1)==b'',path
    return bands,levels

def section_bytes(key,v,t):
    return (struct.pack('<III',len(key),len(v),t.size)+key.encode('ascii')+
            v.astype(VERTEX,copy=False).tobytes()+t.astype('<u4',copy=False).tobytes())

def lod_bytes(pieces):
    return struct.pack('<II',0x34314a54,len(pieces))+b''.join(
        section_bytes(key,v,t) for key,(v,t) in pieces.items())

def publish(path,bands,levels):
    assert len(levels)==len(bands)
    temp=path.with_suffix('.partial')
    with temp.open('wb') as f:
        f.write(struct.pack('<II',0x34344a54,len(levels)))
        np.asarray(bands,'<f4').tofile(f)
        for level in levels:f.write(lod_bytes(level))
    temp.replace(path)

def original(name):
    master=WORK/'Objects'/(name+'.tj')
    stack=WORK/'Levels'/(name+'.tj')
    if name.startswith('Dokan'):
        if stack.with_suffix('.sha').read_text().strip()!=digest(master):
            raise ValueError('Stale screen-size stack for '+name)
        return stack
    assert not stack.exists(),'Review new Imarat LOD data before deriving facades.'
    return master

@lru_cache(None)
def average(key,channel):
    """Read the mip-scale energy of the source scan, with no image writes."""
    path=SCANS/RECORDS[key]['maps'][channel]['file']
    with Image.open(path) as im:
        pixels=np.asarray(im,dtype=np.uint8)
        assert pixels.ndim==3 and pixels.shape[2]>=3,path
        # A histogram avoids converting an entire 4K texture to floats.
        values=np.arange(256)/255.
        if channel=='D':
            values=np.where(values<=.04045,values/12.92,((values+.055)/1.055)**2.4)
        return np.array([values@np.bincount(pixels[:,:,i].ravel(),minlength=256)/pixels[:,:,i].size
                         for i in range(3)])

def coat(key,src):
    """Pack diffuse, roughness, metal and a small emissive term in vertex data."""
    v=src.copy()
    old=src['c'][:,3].astype(np.float64)/255.
    tint=np.ones(3)
    rough=.68*old
    metal=0.
    glow=0.
    if key in RECORDS:
        ao,roughness,_=average(key,'A')
        tint=1.05*average(key,'D')*(.87+.13*ao)
        rough=old*roughness
    elif key=='PaleStone':
        dust=average('Dust','D')
        tint=(.56+.54*average('Stone','D'))*(.72+.72*dust)
        rough=old*(.432+.29*dust[0])
    elif key=='Metal':rough=.40*old;metal=.65
    elif key=='Silk':rough=.48*old;metal=.05
    elif key=='DarkGlass':rough=.125*old;metal=.56;glow=.09
    elif key=='Cabinet':
        dust=average('Dust','D')
        tint=(1.+(.412-.219*old[:,None])*(dust-.536))*np.array([1.017,.995,.949])
        rough=np.clip(.822*old+.182*dust[0],.163,.889)
        glow=.245
    elif key=='Ledger':
        dust=average('Dust','D')
        tint=.836+.317*dust
        rough=.26+.249*dust[0]
        metal=.571
        glow=.053
    elif key!='Solid':raise ValueError('Unclassified material '+key)
    v['c'][:,:3]=np.clip(np.rint(src['c'][:,:3]*np.power(tint,1./2.2)),0,255)
    v['c'][:,3]=int(round(glow*255.))
    v['uv'][:,0]=np.clip(rough,.07,1.)
    v['uv'][:,1]=metal
    return v

def islands(v,t):
    """Join coincident face corners for classification, never for rendering."""
    p=v['p']
    unique,remap=np.unique(np.rint(p*1e5).astype(np.int32),axis=0,return_inverse=True)
    remap=remap.ravel()
    tri=remap[t]
    start,end=tri.ravel(),np.roll(tri,-1,axis=1).ravel()
    graph=csr_matrix((np.ones(len(start)),(start,end)),shape=(len(unique),len(unique)))
    n,ids=connected_components(graph,directed=False)
    ix=ids[remap]
    low=np.full((n,3),np.inf)
    high=-low
    np.minimum.at(low,ix,p)
    np.maximum.at(high,ix,p)
    group=ix[t[:,0]]
    a,b,c=p[t].transpose(1,0,2)
    area=.5*np.linalg.norm(np.cross(b-a,c-a),axis=1)
    surface=np.bincount(group,weights=area,minlength=n)
    # Only closed, axis-aligned solids qualify as permanent occluders.
    sizes=high-low
    expected=2.*(sizes*np.roll(sizes,1,axis=1)).sum(axis=1)
    closed=(np.bincount(group,minlength=n)==12)&(np.bincount(ids,minlength=n)==8)
    closed&=np.isclose(surface,expected,rtol=1e-5,atol=1e-7)&(sizes.min(axis=1)>.018)
    off_corner=np.all(np.minimum(np.abs(p-high[ix]),np.abs(p-low[ix]))<.00001,axis=1)
    closed[ix[~off_corner]]=False
    return group,low,high,surface,closed

def cut(v,t,keep):
    ids,index=np.unique(t[keep].ravel(),return_inverse=True)
    return v[ids],index.reshape(-1,3).astype('<u4')

def buried(p,t,minimum,maximum):
    """Cull an entire triangle only when one solid strictly contains it."""
    result=np.zeros(len(t),dtype=bool)
    if len(minimum)==0:return result
    tri=p[t]
    lows=tri.min(axis=1)
    highs=tri.max(axis=1)
    for i in range(0,len(t),256):
        span=slice(i,i+256)
        inside=np.ones((len(lows[span]),len(minimum)),dtype=bool)
        for j in range(3):
            inside&=lows[span,j,None]>minimum[:,j]+.0004
            inside&=highs[span,j,None]<maximum[:,j]-.0004
        result[span]=inside.any(axis=1)
    return result

def reduce(pieces,band):
    # Keep textured display glass, rooms, emissive signs and surrounding
    # city blocks in their native slots, with no replacement artwork.
    preserved={k:part for k,part in pieces.items() if k in PRESERVE}
    remaining={}
    mins=[];maxs=[]
    bounds=np.vstack([v['p'] for v,t in pieces.values()])
    lo,hi=bounds.min(axis=0),bounds.max(axis=0)
    for key,(v,t) in pieces.items():
        if key in PRESERVE:continue
        if key not in HARDWARE and key not in RECORDS:raise ValueError(key)
        group,low,high,area,box=islands(v,t)
        size=np.sort(high-low,axis=1)
        small=np.zeros(len(low),dtype=bool)
        if key in ('Metal','Solid','Silk') and band>0:
            # Fins on condensers, flower heads, and the tiny collars on
            # drainpipes are subpixel here. Long mullions remain intact.
            fine=band==1
            small=(size[:,2]<(.119 if fine else .205))
            small|=((size[:,2]<(.732 if fine else 1.04))&
                    (size[:,0]<(.049 if fine else .098))&
                    (area<(.087 if fine else .163)))
            # Never remove an extremity from the authored silhouette.
            extreme=((low<=lo+.0001)|(high>=hi-.0001)).any(axis=1)
            small[extreme]=False
        box&=~small
        if np.any(box):
            mins.append(low[box]);maxs.append(high[box])
        remaining[key]=(v,t,~small[group])
    minimum=np.vstack(mins) if mins else np.empty((0,3))
    maximum=np.vstack(maxs) if maxs else np.empty((0,3))
    vertices=[];faces=[];n=0
    tally={'subpixel':0,'buried':0}
    for key,(v,t,keep) in remaining.items():
        tally['subpixel']+=int((~keep).sum())
        hidden=buried(v['p'],t,minimum,maximum)
        tally['buried']+=int((hidden&keep).sum())
        keep&=~hidden
        if not keep.any():continue
        a,b=cut(v,t,keep)
        vertices.append(coat(key,a));faces.append(b+n)
        n+=len(a)
    return {TRIM:(np.concatenate(vertices),np.vstack(faces)),**preserved},tally

def extents(level):
    p=np.vstack([v['p'] for v,t in level.values()]).astype(np.float64)
    lo,hi=p.min(0),p.max(0)
    radius=np.max(np.linalg.norm(p-.5*(lo+hi),axis=1))
    return lo,hi,float(radius)

def integrated(name):
    source=original(name)
    bands,levels=read(source)
    shop=name.startswith('Dokan')
    assert len(levels)==(3 if shop else 1)
    radius=extents(levels[0])[2]
    near=2 if shop else 1
    stack=levels[:near]
    if shop:
        assert np.allclose(bands,[1.,.244,.071])
    else:
        # A 76 degree horizontal FOV at 16:9 gives a vertical projection
        # coefficient of 2.275. Unreal evaluates thresholds on diameter.
        bands=np.asarray([1.,radius*2.275/115.,radius*2.275/190.],dtype='<f4')
    stats=[]
    for band in ((0,) if shop else (1,2)):
        far,tally=reduce(levels[-1],band)
        stack.append(far)
        stats.append(tally)
    target=DEST/'Meshes'/('Horizon'+name+'.tj')
    publish(target,bands,stack)
    saved,final=read(target)
    assert np.array_equal(saved,bands)
    for i in range(near):assert lod_bytes(final[i])==lod_bytes(levels[i]),name
    for level in final[near:]:
        src=levels[-1]
        assert len(level)<len(src)
        for key in set(src)&PRESERVE:
            assert section_bytes(key,*level[key])==section_bytes(key,*src[key]),(name,key)
        for a,b in zip(extents(level)[:2],extents(src)[:2]):
            assert np.allclose(a,b,rtol=0.,atol=1e-5),(name,a,b)
    def totals(lev):return [len(lev),sum(len(t) for v,t in lev.values())]
    summary={'original':name,'source':source.relative_to(ROOT).as_posix(),
             'input':digest(source),'output':digest(target),'radius':round(radius,4),
             'thresholds':[round(float(b),8) for b in saved],
             'unchanged_levels':near,'baseline':totals(levels[-1]),
             'lods':[totals(level) for level in final],
             'materials':sorted({key for level in final for key in level}),
             'preserved':sorted(set(levels[-1])&PRESERVE),'removed':stats}
    print(name,summary['baseline'],'to',summary['lods'][near:],flush=True)
    return summary

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all',action='store_true',help='Stage the full 55-mesh set.')
    args=parser.parse_args()
    first=time.perf_counter()
    (DEST/'Meshes').mkdir(exist_ok=True,parents=True)
    meta={'Horizon'+name:integrated(name) for name in (ALL if args.all else PILOT)}
    file=DEST/('manifest.json' if args.all else 'pilot.json')
    temp=file.with_suffix('.partial')
    temp.write_text(json.dumps(meta,indent=2)+'\n',encoding='utf8')
    temp.replace(file)
    print(len(meta),'checked stacks in',round(time.perf_counter()-first,1),'seconds')
    for tag in ('Imarat','Dokan'):
        rows=[r for r in meta.values() if r['original'].startswith(tag)]
        def count(lev):
            return np.array([lev(r) for r in rows]).sum(axis=0).tolist()
        print(tag,'far slots, triangles',count(lambda r:r['baseline']),'to',
              count(lambda r:r['lods'][-1]))

if __name__=='__main__':main()
