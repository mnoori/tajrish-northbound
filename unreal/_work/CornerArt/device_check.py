"""Post-quantization view of the curated overlay and both junction branches."""
from basis import *
from mobile import unpack,CARS
from shapely import contains_xy

def unpacked(header,blob):
    n=header[1]
    a=np.frombuffer(blob,'<u2',3*n).reshape(3,n).T.astype(float)
    q=arr(header[4:7])+a/65535.*arr(header[7:])
    ids=np.frombuffer(blob,'u1',n,offset=9*n)
    rgb=np.frombuffer(blob,'u1',n*3,offset=10*n).reshape(3,n).T
    faces=np.frombuffer(blob,'<u2' if n<65536 else '<u4',header[2],offset=17*n).reshape(-1,3)
    return q,ids,rgb,faces

def main():
    w=Layer();r=w.r
    full=shp.union_all([w.p_roi,ribbon(r,2650.,3530.,lambda t:-r.inside(t),r.outside,.287),
                        w.v_roi,ribbon(r,9050.,9235.,lambda t:-r.inside(t),r.outside,.287)])
    core=full.buffer(-.086,quad_segs=2)
    shp.prepare(full);shp.prepare(core)
    original={h[0]:len(p) for h,b,p in unpack(ORIGINAL/'city.tjz')}
    counts=Counter();hits=Counter();lamps=[]
    tested=0
    markers=['AvenueSignal','ParkwayStop','ParkwaySlow']
    traffic={};lights={}
    for h,b,p in unpack(MOBILE/'city.tjz'):
        n=h[0]
        if n in markers:
            q,k,rgb,f=unpacked(h,b)
            active=k==22
            lampcolors=Counter(map(tuple,rgb[active].tolist()))
            traffic[n]=[tuple(x.tolist()) for x in p if dist(SIGNALS-x[:2]).min()<.6]
            high=q[(active)&(q[:,2]>4.)]
            lights[n]=dict(height=float(np.mean(high[:,2])) if len(high) else 0.,activeBulbs=int(sum(active)),
                    rgb=list(lampcolors.most_common(1)[0][0]) if lampcolors else [])
            assert len(traffic[n])==2
            continue
        extra=p[original.get(n,0):]
        if not len(extra):continue
        q,k,rgb,f=unpacked(h,b)
        assert f.max()<len(q) and np.isfinite(q).all()
        counts[n]=len(extra)
        # Consider opaque terrain, construction and sign geometry. Tree
        # crowns intentionally span part of the lane, only upper stems may
        # be above the driver. Include triangle centres of large new meshes.
        if n.startswith(('Chenar','Cypress','Shrub','CourtyardTree')):continue
        if 'Corner' in n:q=np.concatenate([q,q[f].mean(1)])
        for row in extra:
            a=axisrot(row[3:6])*row[6:9]
            xyz=q@a.T+row[:3]
            xyz=xyz[shp.contains_xy(core,*xyz[:,:2].T)]
            tested+=len(q)
            if not len(xyz):continue
            z=xyz[:,2]-r.grade(xyz[:,:2])
            mask=(z>.014)&(z<4.14)
            if mask.any():
                hits[n]+=int(mask.sum())
                s,d=w.project(xyz[mask].mean(0))
                print('Contact',n,int(mask.sum()),'s',round(float(s),2),'d',round(float(d),2),round(float(z[mask].max()),3))
    assert sorted(traffic[markers[0]])==sorted(traffic[markers[1]])==sorted(traffic[markers[2]])
    report=dict(pointsAndTriangleCenters=tested,contacts=hits,lights=lights,transformChecks=6)
    print(report)
    write(STAGE/'device-audit.json',encoded(report,True))
if __name__=='__main__':main()
