"""Measure wheel contact through full rim turns on every authored LOD."""

import ctypes as ct
import csv
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PanelMeshes import WORK,read_mesh
from CedarCabin import read_single
from CheckDeformation import BENCH,move

pose=ct.CDLL(str(BENCH/'PanelProbe.dll')).HubPose
pose.argtypes=(ct.c_int,ct.c_double,ct.c_double,ct.c_double,ct.c_double,ct.c_int,
               ct.c_size_t,ct.c_void_p,ct.c_void_p)
pose.restype=None

def check_hood():
    model=read_single(WORK/'CedarCoach'/'CrushCedarCabin.tj')
    p=model['CrushCedarCoat'][0]['p']
    cases=[[1,0,0,0,0,0,0,0,0],[1,0,0,0,.72,0,0,0,0],
           [1,0,0,0,-.72,0,0,0,0],[1,1,1,1,.68,1.36,-.69,-1.37,0]]
    for case in cases:
        d=move(p,case)
        q=p+d
        assert d[:,2].max()>.13 and q[:,2].max()<1.01,(case,q.max(axis=0))
        assert q[:,0].min()>.90 and q[:,0].max()<2.09,(case,q.min(axis=0))
    assert np.max(np.abs(move(p,[0]*9)))==0.
    return len(cases)+1

def check():
    # Axle load change in N, instantaneous spring displacement in m, steering
    # damage, signed pull in radians and whether the seat is occupied.
    patterns={
        'rest':(0.,0.,0.,0.,1),
        'compression':(2375.,.065,0.,0.,1),
        'dive':(1920.,.011,0.,0.,1),
        'rebound':(-690.,.065,0.,0.,1),
        'unloaded':(-2340.,-.08,0.,0.,1),
        'impact':(2690.,.065,1.,.025,1),
        'impact_other':(2690.,.065,1.,-.025,1),
        'unwind':(0.,-.08,1.,-.025,1),
        'settle':(0.,.065,1.,.025,1),
        'parked':(0.,0.,1.,-.025,0)
    }
    angles=np.deg2rad(np.arange(360,dtype=np.float64))
    outputs=[]
    for lod,level in enumerate(read_mesh(WORK/'Levels'/'Alloy0.tj')[1]):
        # Wheel yaw leaves height unchanged on the fitted contact plane.
        # Mirrored wheels see opposite spin, spanning the same full turn.
        points=np.vstack([v['p'] for v,t in level.values()])
        tread=np.unique(points[np.hypot(points[:,0],points[:,2])>.279],axis=0)
        x,y,z=tread.astype(np.float64).T
        for side in (0,1):
            spin=angles*(1 if side else -1)
            rim=np.sin(spin[:,None])*x+np.cos(spin[:,None])*z
            # Cull every vertex too high to touch even at extreme camber.
            idx,candidate=np.nonzero(rim<-.277)
            for wheel in (side,side+2):
                for case,inputs in patterns.items():
                    data=np.empty((len(angles),3),dtype=np.float64)
                    pose(wheel,*inputs,len(angles),angles.ctypes.data,data.ctypes.data)
                    up,across,degrees=data.T
                    roll=np.deg2rad(degrees[idx])
                    patch=(.302-.0031+up[idx]+np.cos(roll)*rim[idx,candidate]-np.sin(roll)*y[candidate])
                    gap=np.ones(len(angles))
                    np.minimum.at(gap,idx,patch*1000.)
                    row={'lod':lod,'wheel':wheel,'case':case,
                         'max_compression_mm':-gap.min(),'min_compression_mm':-gap.max(),
                         'min_camber_deg':degrees.min(),'max_camber_deg':degrees.max(),
                         'max_shift_mm':np.max(np.abs(across))*1000.}
                    assert gap.max()<-.25 and gap.min()>(-13 if lod==2 else -10),row
                    assert row['max_shift_mm']<2.401,row
                    if case=='rest' and lod==0:assert 4.7<-gap.max()<-gap.min()<5.5,row
                    if wheel>=2 and case=='impact':assert np.abs(degrees).max()<1.,row
                    outputs.append(row)
    out=BENCH/'CedarContact.tsv'
    with out.open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(outputs[0]),delimiter='\t')
        writer.writeheader()
        writer.writerows(outputs)
    print(len(outputs)*len(angles),'tyre positions and',check_hood(),'cockpit checks passed',out)

if __name__=='__main__':check()
