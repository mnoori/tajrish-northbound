"""Audit the overlay against Survey geometry and the unmodified drive data."""
from basis import *
from corners import PIERS
from mobile import CARS

def footprint(f):
    n=f[0]
    shape=None
    if n.startswith(('AtlasOffice','Imarat')):shape=[-5.99,.066,5.99,13.49]
    if n.startswith('Hayat'):shape=[-5.976,-.211,5.976,4.88]
    if n.startswith('CornerKiosk'):shape=[-2.467,-1.961,2.467,1.338]
    if n.startswith('CornerMountain'):shape=[-9.06,-.561,9.06,.351]
    if n in CARS:shape=[-2.278,-1.083,2.278,1.083]
    if n=='HaftShelter':shape=[-3.04,-.018,3.04,2.275]
    if n=='QueueBench':shape=[-1.184,-.253,1.184,.318]
    if not shape:return None
    row=arr(f[1:11]);a=axisrot(row[3:6])*row[6:9]
    x,y,X1,Y1=shape
    q=np.array([[x,y],[X1,y],[X1,Y1],[x,Y1]])@a[:2,:2].T+row[:2]
    return Polygon(q)

def audit():
    w=Layer();r=w.r
    rows=[line.split() for line in (STAGE/'Corners.plan').read_text('utf8').splitlines()]
    manifest=json.loads((STAGE/'manifest.json').read_text('utf8'))
    assert manifest['plan']==filehash(STAGE/'Corners.plan')
    for n,sha in manifest['base'].items():assert filehash(RUNTIME/n)==sha,n
    old=[]
    for line in w.previous:
        f=line.split();n=f[0];q=arr(f[1:4])
        if min(dist(q[:2]-w.O),dist(q[:2]-CENTER))>119. or q[2]-r.grade(q[:2])>4.8:continue
        footprint0=footprint(f)
        if footprint0 is not None:old.append((n,footprint0))
    for u,v in PIERS:
        old.append(('Pier',Point(w.parkway(u,v)).buffer(1.411)))
    collides=0;obs=0
    for n,f in enumerate(rows):
        lot=footprint(f)
        if lot is None:continue
        center=arr(lot.centroid.coords[0])
        compact=w.tolocal(center) if dist(center-w.O)<185. else center-CENTER
        lane=min(w.p_roi.distance(lot),w.v_roi.distance(lot))
        if lane<.91:
            print('Clearance',f[0],np.round(compact,2),round(lane,3));collides+=1
        for name,body in old:
            if not body.intersects(lot):continue
            area=body.intersection(lot).area
            if area<.27:continue
            bc=arr(body.centroid.coords[0])
            pc=w.tolocal(bc) if dist(bc-w.O)<185. else bc-CENTER
            print('Overlap',n+1,f[0],np.round(compact,2),name,np.round(pc,2),round(area,3))
            obs+=1
        old.append((f[0],lot))
    # Use the full curve sampled every 0.287m for sweeps through the banks.
    full=shp.union_all([w.p_roi,ribbon(r,2650.,3530.,lambda t:-r.inside(t),r.outside,.287),
                        w.v_roi,ribbon(r,9050.,9235.,lambda t:-r.inside(t),r.outside,.287)])
    shp.prepare(full)
    tags=Counter();solid=0;raw=0
    for name,meta in manifest['meshes'].items():
        assert filehash(MESH/(name+'.tj'))==meta['hash']
        if meta['kind']=='far':continue
        arrays=read_mesh(name);points=np.concatenate([v['p'] for k,v,f in arrays])
        if meta['kind']=='tiny':
            points=points[::3]
        for f in rows:
            if f[0]!=name:continue
            row=arr(f[1:11]);a=axisrot(row[3:6])*row[6:9]
            p=points@a.T+row[:3];raw+=len(p)
            sel=shp.contains_xy(full,*p[:,:2].T)
            if not sel.any(): continue
            p=p[sel];above=p[:,2]-r.grade(p[:,:2])
            mask=above>.015
            if not mask.any():continue
            tags[name]+=int(mask.sum())
            if above.max()>.21:solid+=int(sum(above>.21))
            q=p[mask].mean(0)
            s,d=w.project(q)
            print('Road contact',name,int(mask.sum()),'max height',round(float(above.max()),3),
                  's,d',round(float(s),2),round(float(d),3))
    print('Static elements',raw,'samples;',dict(tags),'solid',solid,'overlaps',obs,'clearance alerts',collides)
    report={'overlayVerticesTested':raw,'roadContacts':tags,'solidContacts':solid,'overlapAlerts':obs,'clearanceAlerts':collides}
    write(STAGE/'audit.json',encoded(report,True))
    return report
if __name__=='__main__':audit()
