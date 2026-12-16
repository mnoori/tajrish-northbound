"""Compare projected facade sections along a recorded drive and the survey alignment.

This is a deterministic geometric estimate before occlusion, not a GPU timing.
It reads the manifest and original street sets. All reports stay beside this file.
"""
import argparse,csv,json,os
from pathlib import Path
import numpy as np
from Author import ROOT,DEST,ALL,extents,read,digest
from Verify import write_table

DRIVE=ROOT/'Content'/'Drive'
SHOT=Path(os.environ.get('LOCALAPPDATA',''))/'Tajrish'/'Work'/'Northbound'/'Bench30.street.tsv'
ASPECT=16./9.

def table():
    stack=json.loads((DEST/'manifest.json').read_text(encoding='utf8'))
    db={}
    for name in ALL:
        r=stack['Horizon'+name]
        source=ROOT/r['source']
        if digest(source)!=r['input']:raise RuntimeError('Outdated stack for '+name)
        bands,levels=read(source)
        lo,hi,radius=extents(levels[0])
        db[name]=(r,.5*(lo+hi),radius,len(bands))
    return db

def sites(db,names):
    coords=[];limits=[];radii=[];groups=[];shops=[]
    sizes=[];base=[];new=[];cost=[]
    ids={}
    for layer,plan in enumerate(names):
        p=DRIVE/(plan+'.plan')
        if not p.exists() and plan=='Northbound':continue
        with p.open(encoding='utf-8-sig') as f:
            for row in csv.reader(f,delimiter='\t'):
                if len(row)<13 or row[0] not in db:continue
                key=row[0]
                m,loc,rad,old=db[key]
                x,y,z,yaw,pitch,roll,sx,sy,sz,limit=map(float,row[1:11])
                assert pitch==roll==0 and not int(row[12])&2
                c=np.cos(np.deg2rad(yaw))
                s=np.sin(np.deg2rad(yaw))
                a,b,h=loc*[sx,sy,sz]
                coords.append([x+a*c-b*s,y+a*s+b*c,z+h])
                radii.append(rad*max(abs(sx),abs(sy),abs(sz)))
                limits.append(limit)
                group=(layer,key,round(limit*100),int(row[12]))
                if group not in ids:
                    ids[group]=len(ids)
                    cost.append({0:([v[0] for v in m['lods']] if old==3 else [m['baseline'][0],0,0]),
                                 1:[v[0] for v in m['lods']]})
                    cost[-1][0][old-1]=m['baseline'][0]
                groups.append(ids[group])
                assert old in (1,3) and len(m['lods'])==3
                shops.append(old==3)
                sizes.append(m['thresholds'][1:])
                base.append([v[1] for v in m['lods'][:old-1]]+[m['baseline'][1]]*(4-old))
                new.append([v[1] for v in m['lods']])
    costs=np.asarray([[row[i] for row in cost] for i in (0,1)]).reshape(2,-1)
    return [np.asarray(x) for x in (coords,limits,radii,groups,shops,sizes,base,new,costs)]

def sample(point,yaw,speed,grade,buildings):
    xyz,limits,radii,groups,shops,thresholds,original,alternate,totals=buildings
    # The chase rig from FStreet::View, with no free-look, boom obstruction or spring lag.
    fast=np.clip((abs(speed)-3.)/21.,0.,1.)
    fast=fast*fast*(3.-2.*fast)
    angle=np.deg2rad(yaw)
    forward=np.array([np.cos(angle),np.sin(angle),0.])
    right=np.array([-forward[1],forward[0],0.])
    pitch=np.arctan(grade)*.84
    rise=np.array([0.,0.,1.])
    f=forward*np.cos(pitch)+rise*np.sin(pitch)
    up=rise*np.cos(pitch)-forward*np.sin(pitch)
    eye=point-(6.28+.61*fast)*f+(2.44+.11*fast)*up
    look=point+(3.44+.47*fast)*f+1.055*up
    forward=(look-eye)/np.linalg.norm(look-eye)
    sky=np.cross(forward,right)
    horizontal=np.tan(np.deg2rad((72.6+8.7*fast)*.5))
    vertical=horizontal/ASPECT
    delta=xyz-eye
    range2=np.einsum('ij,ij->i',delta,delta)
    depth=delta@forward
    visible=((range2<limits**2)&(depth>-radii)
         &(np.abs(delta@right)<depth*horizontal+radii*np.hypot(1.,horizontal))
         &(np.abs(delta@sky)<depth*vertical+radii*np.hypot(1.,vertical)))
    rows=np.flatnonzero(visible)
    size=radii[rows]/np.maximum(1.,np.sqrt(range2[rows]))/vertical
    lod=(size[:,None]<thresholds[rows]).sum(axis=1)
    old=np.where(shops[rows],lod,0)
    prev=groups[rows]*3+old
    post=groups[rows]*3+lod
    stats={}
    for name,mask in (('shop',shops[rows]),('apartment',~shops[rows]),('all',np.ones(len(rows),dtype=bool))):
        stats[name+'_instances']=int(mask.sum())
        stats[name+'_base_sections']=int(totals[0,np.unique(prev[mask])].sum())
        stats[name+'_new_sections']=int(totals[1,np.unique(post[mask])].sum())
        stats[name+'_base_triangles']=int(original[rows[mask],old[mask]].sum())
        stats[name+'_new_triangles']=int(alternate[rows[mask],lod[mask]].sum())
    return stats

def trace(path):
    records=np.genfromtxt(path,delimiter='\t',names=True,usecols=(0,2,4,5,6,7,9))
    points=np.stack((records['X'],records['Y'],records['z']),axis=1)
    for i,r in enumerate(records):
        delta=points[min(i+10,len(points)-1)]-points[max(i-10,0)]
        grade=np.clip(delta[2]/max(.25,np.hypot(*delta[:2])),-.13,.13)
        yield int(r['frame']),r['station'],points[i],r['yaw'],r['v'],grade

def survey(step,speed):
    path=DRIVE/'Corridor'/'Survey.tsv'
    a=np.loadtxt(path,delimiter='\t',usecols=(0,1,2,3))
    assert np.all(np.diff(a[:,0])>0)
    distance=np.arange(0.,a[-1,0],step)
    def coords(x):return np.stack([np.interp(x,a[:,0],v) for v in a[:,1:].T],axis=1)
    points=coords(distance)
    slope=coords(distance+2.)-coords(distance-2.)
    yaw=np.rad2deg(np.arctan2(slope[:,1],slope[:,0]))
    grade=slope[:,2]/np.maximum(.25,np.hypot(slope[:,0],slope[:,1]))
    for i,d in enumerate(distance):yield i,d,points[i],yaw[i],speed,grade[i]

def estimate(seq,tag,placement):
    rows=[]
    for frame,location,pos,yaw,speed,grade in seq:
        summary=sample(pos,yaw,speed,grade,placement)
        rows.append(dict(sample=frame,station_m=round(location,3),**summary))
    write_table(DEST/(tag+'.tsv'),rows)
    summary=dict(samples=len(rows),placed=len(placement[0]),last_station_m=rows[-1]['station_m'])
    for family in ('shop','apartment','all'):
        output=summary[family]={}
        for unit in ('sections','triangles'):
            before,after=(np.array([r[family+'_'+p+'_'+unit] for r in rows]) for p in ('base','new'))
            output[unit]=dict(original_mean=round(float(before.mean()),2),alternate_mean=round(float(after.mean()),2),
                              reduction_pct=round(100.*(1.-float(after.sum())/max(1,int(before.sum()))),2),
                              samples_increased=int((after>before).sum()),worst_saved=int((before-after).min()),
                              best_saved=int((before-after).max()))
    return summary

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--recording',type=Path,default=SHOT)
    parser.add_argument('--step',type=float,default=10.,help='Survey interval in metres.')
    parser.add_argument('--speed',type=float,default=13.9,help='Survey reference speed, metres per second.')
    args=parser.parse_args()
    db=table()
    report={'scope':'Pre-occlusion geometric estimate for the two facade families, no GPU or wall timing.'}
    if args.recording.is_file():
        report['recording']=args.recording.name
        report['trace']=estimate(trace(args.recording),'trace',sites(db,['Shared','Northbound','DriveSouth']))
    path=DRIVE/'Corridor'/'Survey.tsv'
    if path.is_file():
        report['survey_spacing_m']=args.step
        report['survey_speed_mps']=args.speed
        report['survey']=estimate(survey(args.step,args.speed),'survey',sites(db,['Corridor/Shared','Northbound','Corridor/Survey']))
    if 'trace' not in report and 'survey' not in report:raise RuntimeError('No camera path available.')
    (DEST/'projection.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    for label in ('trace','survey'):
        if label in report:print(label,report[label]['all'])

if __name__=='__main__':main()
