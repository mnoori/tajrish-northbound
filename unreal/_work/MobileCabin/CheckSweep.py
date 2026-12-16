"""Measure the uploaded, already-quantized blades and the wetting map in metres."""
from pathlib import Path
import json
import numpy as np

OUT=Path(__file__).resolve().parent/'preview'
def replay(label):
    dtype={'names':('p','material','color'),'formats':[('<f4',3),'u1',('u1',3)],'offsets':[0,15,16],'itemsize':24}
    return np.fromfile(OUT/(label+'.vbo'),dtype=dtype)
vertices=replay('CedarCabin')
glass=replay('CedarGlass')
n=np.array([.521,0.,.606])/np.hypot(.521,.606)
slope=np.array([-.606,0.,.521])/np.hypot(.521,.606)
origin=np.array([.946,0.,.872])
hinges=(-.061,.657)
theta=np.deg2rad(np.linspace(4.,76.5,481))[:,None]
info={}
blades=[]
for side,mat in enumerate([21,22]):
    p=vertices['p'][vertices['material']==mat].astype(float)
    assert len(p)>500
    u,v,w=p[:,1],p@slope,p@n
    lateral=hinges[side]+np.cos(theta)*u+np.sin(theta)*v
    height=-np.sin(theta)*u+np.cos(theta)*v
    margin=.787-.143*height/.799-abs(lateral)
    contact=(u<-.093)&(w<.0012)
    assert contact.sum()>=4
    assert margin.min()>.023 and height.max()<.748
    assert height[:,contact].min()>.004 and w[contact].min()>-.00005
    info['blade_'+str(side)]=dict(points=len(p),min_pillar_mm=round(1000*margin.min(),3),
        lip_heel_clearance_mm=round(1000*height[:,contact].min(),3),
        highest_reach_mm=round(1000*height.max(),3))
    blades.append(lateral)
gap=np.min(blades[1].min(axis=1)-blades[0].max(axis=1))
assert gap>.04
info['minimum_gap_mm']=round(1000*gap,3)
drops=glass[glass['material']==23]
centers=drops['p'].reshape(-1,4,3).mean(axis=1)-origin
stamps=drops['color'][::4,0]
assert np.max(abs(centers@n-.001))<3e-5
covered=np.zeros(len(stamps),dtype=bool)
timing=[]
for h in hinges:
    dx=h-centers[:,1];v=centers@slope
    radius=np.hypot(dx,v)
    a=np.degrees(np.arctan2(v,dx))
    ok=(radius>.103)&(radius<.656)&(a>=4.)&(a<=76.5)
    when=np.arccos(1.-2.*(a[ok]-4.)/72.5)*.56/np.pi
    timing.extend(np.abs(stamps[ok]*.56/251.-when))
    assert not np.any(covered&ok)
    covered|=ok
assert np.array_equal(covered,stamps<255) and max(timing)<.00145
info.update(glints=len(stamps),inside_sweep=int(covered.sum()),max_clear_time_error_ms=round(1000*max(timing),3))
print(json.dumps(info,indent=2))
(OUT/'clearance.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf8')
