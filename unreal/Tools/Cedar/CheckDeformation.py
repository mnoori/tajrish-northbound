"""Evaluate the production deformation field on the full moving bodies.

The offline probe is deliberately independent of Unreal and does not
replace a view of the baked material in the actual lighting environments.
"""
import ctypes as ct
import csv
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PanelMeshes import WORK,OUT,read_mesh,MODELS,COMPACT

BENCH=WORK/'Cedar'
kernel=ct.CDLL(str(BENCH/'PanelProbe.dll')).PanelMoves
kernel.argtypes=(ct.c_size_t,ct.c_void_p,ct.c_void_p,ct.c_void_p)
kernel.restype=None

def move(p,damage):
    a=np.ascontiguousarray(p,dtype='float32')
    m=np.empty_like(a)
    code=np.array(damage,dtype='float32')
    assert code.shape==(9,) and a.shape[1]==3
    kernel(len(a),a.ctypes.data,code.ctypes.data,m.ctypes.data)
    assert np.isfinite(m).all()
    return m

def geometry(model):
    folder=WORK/'CedarCoach' if model=='CedarRoad' else OUT
    _,levels=read_mesh(folder/('Crush'+model+'Body.tj'))
    p=[];t=[];n=0
    for name,(v,f) in levels[0].items():
        if not name.startswith('Crush'):continue
        p.append(v['p']);t.append(f+n);n+=len(v)
    return np.vstack(p),np.vstack(t)

def areas(p,t):
    a,b,c=p[t].transpose(1,0,2)
    return np.cross(b-a,c-a)

def check(p,t,code):
    m=move(p,code)
    dest=p+m
    before,after=areas(p,t),areas(dest,t)
    flip=np.sum(before*after,axis=1)<0
    area=np.linalg.norm(before,axis=1)
    displacement=np.linalg.norm(m,axis=1)
    axle=1.327 if code[-1]==0 else 1.22 if code[-1]==-1 else 1.4325
    offset=.1525 if code[-1]==1 else 0.
    radius=.371 if code[-1]==1 else .302
    def tyre_distance(q):
        return np.sqrt((np.abs(q[:,0]-offset)-axle)**2+(q[:,2]-radius)**2)
    # Do not count backing plates that were authored inside an arch.
    crossed=(tyre_distance(p)>radius+.023)&(tyre_distance(dest)<radius)&(abs(dest[:,1])>.64)
    return {'max_shift_m':displacement.max(),'nose_fold_m':m[:,2].max(),
            'sag_m':m[:,2].min(),'inverted_percent':100*area[flip].sum()/area.sum(),
            'new_tread_intrusions':int(crossed.sum()),
            'moved_vertices_percent':100*(displacement>.005).mean()}

def main():
    patterns={
        'intact':[0]*8,
        'front':[1,0,0,0,0,0,0,0],
        'corner':[1,0,0,0,.72,0,0,0],
        'right':[0,1,0,0,0,.1,0,0],
        'left':[0,0,0,1,0,0,0,-.1],
        'fender':[0,1,0,0,0,1.35,0,0],
        'rear':[0,0,1,0,0,0,-.26,0],
        'multiple':[1,1,1,1,.68,1.36,-.69,-1.37],
    }
    rows=[]
    for name in (*MODELS,'CedarRoad'):
        p,t=geometry(name)
        profile=-1 if name in COMPACT else 1 if name=='Barbar' else 0
        for case,d in patterns.items():
            row={'model':name,'case':case,**check(p,t,d+[profile])}
            assert row['new_tread_intrusions']==0 and row['inverted_percent']<.05,row
            assert row['max_shift_m']<.49 and row['sag_m']>-.129,row
            if case=='intact':assert row['max_shift_m']==0.,row
            else:assert row['max_shift_m']>.13,row
            if case=='front':assert row['nose_fold_m']>.133 and row['max_shift_m']>.30,row
            rows.append(row)
    output=BENCH/'PanelProbe.tsv'
    with output.open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t')
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows),'vehicle deformation cases passed',output)

if __name__=='__main__':main()
