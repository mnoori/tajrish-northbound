"""Build the contact surface from the triangles that are actually drawn.
Three sections of the main circuit share the same interchange. The side
roads have an independent surface at crossings. Survey edges are retained
to avoid bridging the pavement, stream channels, medians and drain slots.
"""
from Form import *
import Levels,re
def bed(name):
    tag='Shared' if name=='Junctions' else name
    out=[]; count=0
    for row in (data/(tag+'.plan')).read_text().splitlines():
        label,*dims=row.split()
        if name=='Junctions':
            if label!='Junctions':continue
        elif label!='ValiasrGuide0729' and not re.fullmatch(r'(Pavement|Valiasr)\d+',label):continue
        assert np.allclose(arr(dims[:9]),[0]*6+[1]*3)
        parts=Levels.read(label)[0]
        k='Tar' if name=='Junctions' else 'Road'
        for key,v,r,f in parts:
            if key!=k:continue
            count+=1
            p=v['p'][f.reshape(-1,3)]
            a,b,c=p.transpose(1,0,2)
            area=np.cross(b-a,c-a)[:,2]
            assert np.all(np.isfinite(p))
            out.append(p[abs(area)>1.e-8])
    rows=np.asarray(np.vstack(out),dtype='<f4')
    assert len(rows)>500
    print(name,count,len(rows),'triangles',np.round(rows[:,:,2].min(),3),np.round(rows[:,:,2].max(),3))
    return rows
def build():
    for name in ('Shared','SquareTurn','DriveSouth','Junctions'):
        t=bed(name)
        (data/(name+'.road')).write_bytes(struct.pack('<II',0x31475254,len(t))+t.tobytes())
if __name__=='__main__':build()
