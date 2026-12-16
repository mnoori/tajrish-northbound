"""Budget the street layers visible to the car mirrors."""
from pathlib import Path
from collections import Counter
import numpy as np
import struct, json,re
root=Path(__file__).resolve().parents[1]
cache=root/'_work'/'Objects'
folder=root/'Content'/'Drive'
def inventory(path):
    name=path.stem
    sections=[]
    with path.open('rb') as f:
        magic,n=struct.unpack('<II',f.read(8))
        if magic==0x34344a54:f.seek(4*n,1)
        if magic in (0x34334a54,0x34344a54):magic,n=struct.unpack('<II',f.read(8))
        assert magic in (0x34314a54,0x34324a54)
        size=92 if magic==0x34324a54 else 36
        for _ in range(n):
            bytes_,nv,ni=struct.unpack('<III',f.read(12))
            mat=f.read(bytes_).decode()
            f.seek(size*nv+4*ni,1)
            sections.append([mat,ni//3])
    return sections
def study():
    lookup={}
    for leg in ['Shared','DriveSouth','SquareTurn']:
        rows=[l.split('\t') for l in (folder/(leg+'.plan')).read_text().splitlines()]
        rows=[r for r in rows if len(r)>12]
        tally=Counter(v[0]for v in rows)
        lod={}
        for name,count in tally.items():
            if name not in lookup:lookup[name]=inventory(cache/(name+'.tj'))
            lod[name]=dict(sections=lookup[name],count=count)
        (root/'_work'/(leg+'.draws.json')).write_text(json.dumps(lod))
    print('checked',len(lookup),'masters')
if __name__=='__main__':study()
