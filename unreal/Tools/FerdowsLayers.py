"""Allocate the street by spatial layers, preserving every original district.
A composed scene references the same kit surfaces, materials and LOD stacks.
Only the part of the old turn that would cut across the extended road is hidden.
"""
from FerdowsRoute import *
from FerdowsRegion import clearance
from collections import Counter
import shutil
fields=dict(plan='lines',obstacles='blocks',lights='lamps',residents='actors')
old={'Divider','Terraces','Fair0401','Fair0664','Cord0621','PaludehHouse','StopKiosk','PomegranateWall','PocketGarden'}
old.update('Backlot%d'%i for i in range(3,7))
old.update('Pavement%02d'%i for i in range(9,16))
def read(tag,ext):
    f=data/(tag+'.'+ext)
    if not f.exists():return []
    return [v for v in f.read_text(encoding='utf8').splitlines() if v.strip()]
def classify(tag,ext,records):
    n=len(records)
    if not n or tag not in ('Civil','Garden','Frontage','Sundown','Aftab','Surrounds'):return np.zeros(n,dtype=bool)
    entries=[line.split('\t') for line in records]
    i=int(ext=='plan')
    q=arr([[float(p[i]),float(p[i+1])] for p in entries])
    if tag=='Surrounds':
        return shapely.contains_xy(clearance,*q.T)
    st=core.nearest(q)
    lo,hi=((384.,704.) if tag=='Frontage' else (a,b))
    selected=(lo<st)&(st<hi)
    if i:
        pivot=(q==.0).all(axis=1)
        selected[pivot]=[r[0] in old for r,origin0 in zip(entries,pivot) if origin0]
    return selected
def assign():
    shared=Layout('Shared');turnset=Layout('SquareTurn');south=Layout('DriveSouth')
    for tag in (data/'districts.txt').read_text(encoding='utf8').split():
        for ext,feature in fields.items():
            records=read(tag,ext)
            selected=classify(tag,ext,records)
            for row,key in zip(records,selected):
                getattr(turnset if key else shared,feature).append(row)
    for tag in ['SouthCivil','Promenade','Orchard','Pelak','Screen','Salon','Steps','FerdowsEvening','Seven']:
        for ext,feature in fields.items():getattr(south,feature).extend(read(tag,ext))
    for subset in (shared,turnset,south):
        assert subset.lines
        assert len(set(subset.lines))>.98*len(subset.lines),[k for k,n in Counter(subset.lines).items() if n>1][:3]
        missing={row.split()[0] for row in subset.lines if not (cache/(row.split()[0]+'.tj')).is_file() and not (root/'Content'/'Tehran'/'Objects'/(row.split()[0]+'.uasset')).is_file()}
        assert not missing,missing
        subset.save()
    for ext in ['tsv','txt']:
        f=work/('avenue.'+ext)
        shutil.copyfile(f,data/f.name)
if __name__=='__main__':assign()
