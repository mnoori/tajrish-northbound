"""Geometry diagnostics and decoder smoke test for this layer only."""
from wedge import *
from forecourt import stage
from device_check import unpacked
import subprocess
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector

def desktop(w):
    transforms=defaultdict(list)
    for l in w.scene.lines:
        f=l.split();transforms[f[0]].append(arr(f[1:11]))
    for n,t in transforms.items():
        if n.startswith('Corner'):
            parts=packed(n) if n.startswith('CornerVanak') else read_mesh(n)
        else:parts=[(k,v,f.reshape(-1,3)) for k,v,_,f in Levels.read(n)[0]]
        for k,v,f in parts:
            yield n,v['p'],f,t

def phone(w):
    previous={h[0]:len(p) for h,b,p in unpack(BASE_PACKET)}
    for h,b,p in unpack(PHONE):
        n=h[0];t=p[previous[n]:]
        if not len(t):continue
        v,k,rgb,f=unpacked(h,b)
        yield n,v,f,t

def runs(w,device):
    groundv=[];groundf=[];ids=0;warnings=Counter();count=0
    shp.prepare(w.safe)
    for n,v,f,t in device(w):
        if n.startswith(('Chenar','Cypress','Shrub','CourtyardTree')):continue
        q=np.vstack([v,v[f].mean(1)])
        for row in t:
            p=q@(axisrot(row[3:6])*row[6:9]).T+row[:3]
            count+=len(p)
            mask=shp.contains_xy(w.safe,*p[:,:2].T)
            if mask.any():
                pts=p[mask];high=pts[:,2]-w.r.grade(pts[:,:2])>.011
                if high.any():warnings[n]+=int(high.sum())
            if n not in ('JoubCross','TreeBase'):continue
            groundv.append(p[:len(v)]);groundf.append(f.astype('i4')+ids);ids+=len(v)
    print(device.__name__,count,'sampled',warnings)
    mesh=trimesh.Trimesh(vertices=np.concatenate(groundv),faces=np.concatenate(groundf),process=False)
    bvh=RayMeshIntersector(mesh)
    x,y=np.meshgrid(np.arange(-12.2,2.6,.058),np.arange(96.,102.6,.058))
    z,labels=grade.streets(w,True)(x,y)
    xy=np.stack([x,y],-1)[np.char.startswith(labels.astype(str),'AtlasValley')]
    q=ground(w.r,xy+CENTER,.514);v=np.tile(-Z,(len(q),1))
    hits=bvh.intersects_first(q,v);miss=hits<0
    print('Geometry covering the lane end',len(q),'samples',int(miss.sum()),'open')
    if miss.any():
        print('Uncovered bounds',xy[miss].min(0),xy[miss].max(0))
        for ry in np.arange(96.,102.5,.45):
            rr=xy[miss&(abs(xy[:,1]-ry)<.23)]
            if len(rr):print(round(ry,1),np.round([min(rr[:,0]),max(rr[:,0])],3))
    return dict(points=count,crossings=warnings,open=int(miss.sum()),total=len(q))

def overlap(w):
    spots=[(f[0],g) for f,g in w.sites if g is not None]
    warnings=[]
    for line in w.scene.lines:
        f=line.split();n=f[0];g=footprint(f);q=arr(f[1:3])-CENTER
        if g is None:continue
        for k,b in spots:
            if not g.intersects(b):continue
            a=b.intersection(g).area
            if a>.075:warnings.append([n,k,round(float(a),4),np.round(q,2).tolist()])
        spots.append((n,g))
    for line in w.scene.lines:
        f=line.split();n=f[0];q=arr(f[1:3]);g=Point(q)
        if not n.startswith(('Chenar','RingLamp','Cypress','CornerVanakGuest','CornerVanakCycle','CornerBloom','Shrub','CornerAgave')):continue
        for k,b in spots:
            if b.distance(g)<.162:warnings.append([n,k,'touch',np.round(q-CENTER,2).tolist()])
        if w.safe.distance(g)<.291:warnings.append([n,'lane','near',np.round(q-CENTER,2).tolist()])
    print('Overlaps',warnings)
    return warnings

def decoder():
    src=(HERE.parent/'CornerArt'/'verify.mjs').read_text('utf8')
    src=src.replace("const keyviews=[2299","const keyviews=[6808,6844,6862,6879,6881,6892,6905,6914,6929,2299")
    src=src.replace("const data=path.resolve(stage,'../MobileSurvey/data/survey')","const data=path.resolve(web,'data/survey')")
    write(HERE/'verify.mjs',src)
    subprocess.run(['node',str(HERE/'verify.mjs')],cwd=HERE,check=True)

def check():
    w=stage()
    assert (HERE/'Wedge.plan').read_text('utf8').splitlines()==w.scene.lines
    reports={'warnings':overlap(w),'desktop':runs(w,desktop),'phone':runs(w,phone)}
    write(HERE/'checks.json',encoded(reports,True))
    decoder()

if __name__=='__main__':check()
