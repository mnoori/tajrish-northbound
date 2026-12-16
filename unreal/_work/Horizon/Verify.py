"""Offline geometric and material integrity checks for the Horizon facade variants."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh
from Author import DEST,ROOT,ALL,PILOT,PRESERVE,TRIM,read,digest,lod_bytes,section_bytes,extents

class Geometry:
    def __init__(self,level):
        pts=[];tri=[];ids=[];n=0
        for key,(v,t) in level.items():
            pts.append(v['p'])
            tri.append(t+n)
            ids.append(np.full(len(t),key in PRESERVE))
            n+=len(v)
        self.p=np.ascontiguousarray(np.concatenate(pts),dtype=np.float32)
        self.t=np.ascontiguousarray(np.vstack(tri),dtype=np.int32)
        self.protected=np.concatenate(ids)
        self.scene=rtc.EmbreeScene()
        self.surface=TriangleMesh(self.scene,self.p,self.t)
    def sample(self,origins,rays):
        result=self.scene.run(origins,rays,output=1)
        visible=result['geomID']>=0
        return visible,result['tfar'],self.protected[np.where(visible,result['primID'],0)]

def unit(p):return p/np.linalg.norm(p)

def rays(g,angle,distance,pixels):
    # Screen-space occupancy from the near edge of the new band.
    # All casts use a driver's eye rather than elevated orthographic views.
    centre=.5*(g.p.max(axis=0)+g.p.min(axis=0))
    a=np.deg2rad(angle)
    eye=centre.astype(np.float64)+distance*np.array([np.sin(a),-np.cos(a),0.])
    eye[2]=1.57
    front=unit(centre-eye)
    side=unit(np.cross(front,[0.,0.,1.]))
    up=np.cross(side,front)
    basis=np.stack((side,up,front))
    projected=(g.p-eye)@basis.T
    focal=.5*pixels/np.tan(np.deg2rad(38.))
    plane=focal*projected[:,:2]/projected[:,2,None]
    a,b=np.floor(plane.min(axis=0)).astype(int)-1
    c,d=np.ceil(plane.max(axis=0)).astype(int)+1
    x,y=np.meshgrid(np.arange(a,c)+.5,np.arange(b,d)+.5)
    directions=front+(x.reshape(-1,1)*side+y.reshape(-1,1)*up)/focal
    return np.ascontiguousarray(np.broadcast_to(eye,directions.shape),dtype=np.float32),np.ascontiguousarray(directions,dtype=np.float32)

def compare(source,target,angle,distance,pixels):
    orig,direction=rays(source,angle,distance,pixels)
    old,z1,s1=source.sample(orig,direction)
    new,z2,s2=target.sample(orig,direction)
    count=int(old.sum())
    assert count>20 and not (new&~old).any()
    overlap=old&new
    lost=int((old&~new).sum())
    depth=int((np.abs(z1-z2)[overlap]>.04).sum())
    signs=int((old&s1&~(new&s2)).sum())
    return count,lost,depth,signs

def totals(rows):
    out={}
    for family in ['Imarat','Dokan','all']:
        subset=[r for r in rows if family=='all' or r['model'].startswith(family)]
        if not subset:continue
        group={}
        for unit in ('slots','triangles'):
            old=sum(row['base_'+unit] for row in subset)
            new=sum(row['far_'+unit] for row in subset)
            group[unit]={'original':old,'far':new,'saved':old-new,'reduction_pct':round(100*(1-new/old),3)}
        group['models']=len(subset)
        group['disk_bytes']=sum(row['disk_bytes'] for row in subset)
        out[family]=group
    return out

def write_table(path,rows):
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t')
        w.writeheader()
        w.writerows(rows)

def validate(name,row,pixels):
    source=ROOT/row['source']
    alias='Horizon'+name
    target=DEST/'Meshes'/(alias+'.tj')
    assert digest(source)==row['input'] and digest(target)==row['output']
    old_bands,old=read(source)
    new_bands,new=read(target)
    baseline=old[-1]
    near=row['unchanged_levels']
    for level in range(near):
        assert old_bands[level]==new_bands[level]
        assert lod_bytes(old[level])==lod_bytes(new[level])
    for key in row['materials']:
        if key!=TRIM:assert (ROOT/'Content'/'Tehran'/'Materials'/('M_'+key+'.uasset')).is_file(),key
    reference=Geometry(baseline)
    measures=[]
    for band in range(near,len(new)):
        parts=new[band]
        assert set(parts)==({TRIM}|(set(baseline)&PRESERVE)),name
        assert np.all((parts[TRIM][0]['uv']>=0.)&(parts[TRIM][0]['uv']<=1.))
        for key in set(baseline)&PRESERVE:
            assert section_bytes(key,*baseline[key])==section_bytes(key,*parts[key]),(name,key)
        for a,b in zip(extents(parts)[:2],extents(baseline)[:2]):
            assert np.max(np.abs(a-b))<.00001
        candidate=Geometry(parts)
        start=2.275*row['radius']/float(new_bands[band])
        for angle in (-84,-52,0,52,84,133,180):
            count,lost,depth,signs=compare(reference,candidate,angle,start,pixels)
            measures.append(dict(model=name,band=band,yaw=angle,start_m=round(start,3),visible_px=count,
                                 outline_lost_px=lost,lost_pct=round(100.*lost/count,4),
                                 depth_change_px=depth,changed_pct=round(100.*depth/count,4),
                                 protected_lost_px=signs))
    base_slots,base_tris=row['baseline']
    final_slots,final_tris=row['lods'][-1]
    first_slots,first_tris=row['lods'][near]
    summary=dict(model=name,alternate=alias,unchanged_lods=near,base_slots=base_slots,
                 first_far_slots=first_slots,far_slots=final_slots,saved_slots=base_slots-final_slots,
                 base_triangles=base_tris,first_far_triangles=first_tris,far_triangles=final_tris,
                 saved_triangles=base_tris-final_tris,disk_bytes=target.stat().st_size,
                 worst_outline_lost_pct=max(m['lost_pct'] for m in measures),
                 worst_depth_delta_pct=max(m['changed_pct'] for m in measures))
    return summary,measures

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all',action='store_true')
    parser.add_argument('--width',type=int,default=1920)
    args=parser.parse_args()
    full=args.all
    index=json.loads((DEST/('manifest.json' if full else 'pilot.json')).read_text(encoding='utf8'))
    summary=[];measures=[]
    for name in (ALL if full else PILOT):
        result,tests=validate(name,index['Horizon'+name],args.width)
        summary.append(result)
        measures.extend(tests)
    prefix='' if full else 'pilot_'
    write_table(DEST/(prefix+'savings.tsv'),summary)
    write_table(DEST/(prefix+'visibility.tsv'),measures)
    report=totals(summary)
    report['visibility']={'camera_width':args.width,'views':len(measures),
                          'total_covered_pixels':sum(m['visible_px'] for m in measures),
                          'missing_silhouette_pixels':sum(m['outline_lost_px'] for m in measures),
                          'protected_lost_pixels':sum(m['protected_lost_px'] for m in measures),
                          'max_outline_loss_pct':max(m['lost_pct'] for m in measures),
                          'max_depth_delta_pct':max(m['changed_pct'] for m in measures)}
    (DEST/(prefix+'statistics.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(json.dumps(report,indent=1))
    assert report['visibility']['max_outline_loss_pct']<.5
    assert report['visibility']['protected_lost_pixels']==0
    assert report['visibility']['max_depth_delta_pct']<5.

if __name__=='__main__':main()
