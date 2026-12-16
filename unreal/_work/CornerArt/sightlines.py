"""Check that the landscaping leaves both active signal heads visible to drivers."""
from visibility import *
from basis import *

def main():
    r=Survey();records={}
    for label,file in [('base',ORIGINAL/'city.tjz'),('added',MOBILE/'city.tjz')]:
        data=scene(file)
        vertices=[];faces=[];ids=0;keys=[];names=[]
        ref=r.center(r.east)
        for n,q,f,p,mid,rad,far in data:
            if n=='AvenueSignal':continue
            dist0=dist(p[:,:2]-ref)
            mask=dist0<(113.+p[:,6:9].max(1)*(rad+dist(mid[:2])))
            for j in np.flatnonzero(mask):
                row=p[j];a=axisrot(row[3:6])*row[6:9]
                if dist(row[:2]+a[:2]@mid-ref)>107.+rad*row[6:9].max():continue
                vertices.append(q@a.T+row[:3]);faces.append(f.astype('i4')+ids)
                keys.append(np.full(len(f),len(names),dtype=np.int32))
                names.append(n);ids+=len(q)
        bvh=RayMeshIntersector(trimesh.Trimesh(vertices=np.concatenate(vertices),
                                              faces=np.concatenate(faces),process=False))
        group=np.concatenate(keys)
        report={}
        for arm,(label0,s,pose) in enumerate(zip(['east','north'],[r.east,r.north],
             json.loads((STAGE/'phone.json').read_text('utf8'))['signals'])):
            eyes=[];targets=[];spec=[]
            for offset in np.arange(16.,84.,2.):
                for lane in [-2.94,.13]:
                    for eye in [1.21,1.61,2.24]:
                        origin=r.pos(s-offset,lane,eye)
                        diff=arr(pose[:2])-origin[:2]
                        if np.dot(unit(diff),r.tangent(s-offset))<.717:continue
                        for head,y,z,scale in [('overhead',-5.19,6.35,1.),('pole',0.,3.12,.68)]:
                            for delta in [-.332,0.,.332]:
                                target=arr(pose[:3])+rot(pose[3])@vec(-.238 if scale==1. else -.189,y,z+scale*delta)
                                eyes.append(origin);targets.append(target)
                                spec.append((offset,lane,eye,head,delta))
            eyes=arr(eyes);targets=arr(targets)
            delta=targets-eyes
            hit,ray,point=bvh.intersects_id(eyes,unit(delta),return_locations=True,multiple_hits=False)
            before=dist(point-eyes[ray])<dist(delta[ray])-.044
            count=Counter(names[group[j]] for j in hit[before])
            row=dict(rays=len(eyes),occluded=int(sum(before)),by=count,blockedTargets=[spec[j] for j in ray[before]])
            report[label0]=row
            print(label,label0,row['rays'],row['occluded'],row['by'])
        records[label]=report
        del bvh,vertices,faces,data
    for key in ['east','north']:
        before=set(records['base'][key]['blockedTargets'])
        after=set(records['added'][key]['blockedTargets'])
        print('New occlusions',key,len(after-before))
    write(STAGE/'sightlines.json',encoded(records,True))
if __name__=='__main__':main()
