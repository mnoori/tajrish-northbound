"""Replay the production steering grip against lock, return and fast reversals.

Optional -TraceFolder reads the three frame-by-frame in-engine turn runs.
"""

from pathlib import Path
import ctypes as ct
import csv
import argparse
import numpy as np

work=Path(__file__).resolve().parents[2]/'_work'/'Cedar'
feed=ct.CDLL(str(work/'PanelProbe.dll')).FeedWheel
feed.argtypes=(ct.c_size_t,ct.c_void_p,ct.c_double,ct.c_void_p)
feed.restype=None

def sample(angles,h):
    wheel=np.ascontiguousarray(angles,dtype=np.float64)
    data=np.empty((len(wheel),4),dtype=np.float64)
    feed(len(wheel),wheel.ctypes.data,h,data.ctypes.data)
    return data

def measure(name,angles,fps):
    data=sample(angles,1./fps)
    assert np.isfinite(data).all()
    hold=data[:,:2]
    release=data[:,2:]
    assert release.min()>=0. and release.max()<=1.
    side=np.array([[-1.,1.]])
    roll=np.deg2rad(hold-side*34.)
    # FInterior::Grasp wrist anchor in centimetres, transformed by the
    # tilted steering column and hand roll about its spindle.
    x=-9.6-1.4*release
    y=side*(21.+3.1*release)
    z=-.55
    pitch=np.deg2rad(-21.)
    rz=np.cos(roll)*z-np.sin(roll)*y
    rx=np.cos(pitch)*x-np.sin(pitch)*rz
    ry=np.cos(roll)*y+np.sin(roll)*z
    height=np.sin(pitch)*x+np.cos(pitch)*rz
    span=np.sqrt((rx+28.5+20.2)**2+(ry-18.95*side)**2+(height+72.6-97.2)**2)
    transfers=np.sum((release[1:]>.55)&(release[:-1]<=.55),axis=0)
    row=dict(test=name,fps=fps,frames=len(data),
             max_rate_deg_s=np.abs(np.diff(hold,axis=0)).max()*fps,
             min_separation_cm=np.diff(ry,axis=1).min(),max_span_cm=span.max(),
             max_support_release=release.min(axis=1).max(),
             left_transfers=transfers[0],right_transfers=transfers[1],
             final_error_deg=np.abs(hold[-1]).max())
    assert row['max_rate_deg_s']<650. and row['min_separation_cm']>15.,row
    assert row['max_span_cm']<59.31 and row['max_support_release']<.20,row
    assert row['final_error_deg']<2.1,row
    if name=='fine':
        assert np.abs(hold-angles[:,None]).max()<.0001,row
    else:
        assert min(transfers)>=2,row
    return row

def check(traces=None):
    rows=[]
    for fps in (30,60,120):
        t=np.arange(0.,6.,1./fps)
        fine=11.*np.sin(2.*np.pi*np.minimum(4.,t))
        rows.append(measure('fine',fine,fps))
        # Use measured peak wheel rate and full steering travel.
        for sign in (-1.,1.):
            angle=sign*np.interp(t,[0.,.5,.8,1.3,1.91,2.4,2.7,6.],[0.,0.,345.,345.,-345.,-345.,0.,0.])
            rows.append(measure('left_first' if sign<0 else 'right_first',angle,fps))
        if traces:
            path=Path(traces)/('ProofTurn'+('' if fps==30 else str(fps))+'.street.tsv')
            values=np.genfromtxt(path,delimiter='\t',names=True)
            rows.append(measure('in_engine_trace',values['steer']*10.3,fps))
    path=work/'CedarGrip.tsv'
    with path.open('w',encoding='utf8',newline='') as f:
        write=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t')
        write.writeheader()
        write.writerows(rows)
    print(len(rows),'steering transfer checks passed',path)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('-TraceFolder')
    check(parser.parse_args().TraceFolder)
