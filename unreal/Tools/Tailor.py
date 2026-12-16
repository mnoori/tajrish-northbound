"""Finish the standing cast in local space, with a sole support plane per last.
The high resolution authored characters and their intermediate LODs stay intact.
Run after Citizens, Acting or any change to an actor's wardrobe. Bake checks
the source hash and ignores a stale fit. The driver and seated passengers keep
their own bind poses.
"""
from Form import *
import struct, hashlib
from pathlib import Path
import numpy as np
target=cache.parent/'Fitted'
target.mkdir(parents=True,exist_ok=True)
cast=['Laleh','Roham','Masoud']+['Local%02d'%i for i in range(12)]
def source(name):
    a=cache/(name+'.tj')
    b=cache.parent/'Levels'/a.name
    if b.is_file() and b.with_suffix('.sha').is_file() and b.with_suffix('.sha').read_text().strip()==hashlib.sha256(a.read_bytes()).hexdigest():return b
    return a
def unpack(f):
    # Views into a copy of a geometry block. No simplification or reordering here.
    raw=bytearray(f.read_bytes()); p=0
    def get(n):
        nonlocal p
        numbers=struct.unpack_from('<'+'I'*n,raw,p); p+=n*4
        return numbers
    magic,n=get(2)
    bands=magic in (0x34334a54,0x34344a54)
    if magic==0x34344a54:p+=4*n
    levels=[]
    for _ in range(n if bands else 1):
        if bands:magic,n=get(2)
        assert magic==0x34324a54
        lev=[]
        for _ in range(n):
            nb,nv,nf=get(3)
            label=raw[p:p+nb].decode('ascii');p+=nb
            v=np.frombuffer(raw,dt,nv,p);p+=v.nbytes
            r=np.frombuffer(raw,'<f4',nv*14,p).reshape(nv,14);p+=r.nbytes
            ix=np.frombuffer(raw,'<i4',nf,p);p+=ix.nbytes
            lev.append((label,v,r,ix))
        levels.append(lev)
    assert len(raw)==p
    return raw,levels
def rotate(q,c,s):
    return np.stack([c*q[:,0]-s*q[:,2],q[:,1],s*q[:,0]+c*q[:,2]],axis=-1)
def shoe(lev):
    return next(rec for rec in lev if rec[0].startswith('shoes'))
def last(lev):
    key,v,r,ix=shoe(lev)
    p=v['p'].astype(float)*100.
    x,_,z=p.T
    # Tangent touching a point in both the heel bed and the metatarsal bed.
    # The curved toe remains above that plane when the full foot is down.
    a,b=-.31,.31
    rear=x<3.
    front=x>7.
    for _ in range(36):
        u=.5*(a+b)
        w=z+x*u
        if w[rear].min()>w[front].min():a=u
        else:b=u
    angle=np.arctan(.5*(a+b))
    c,s=np.cos(angle),np.sin(angle)
    origin=vec(0.,0.,np.median(r[:,11]))
    low=(rotate(p-origin,c,s)+origin)[:,2].min()
    return c,s,origin,low
def place(lev,pose):
    c,s,o,dz=pose
    for key,v,r,f in lev:
        if not (r[:,2]>.05).any():continue
        shoes=key.startswith('shoes')
        p=v['p'].astype(float)*100.
        if not shoes and np.min(p[:,2])>25:continue
        # Rigid rubber sole. Only soften at the upper boot around the ankle.
        # Blending the bottom between calf and shoe stretches it in mid-stride.
        if shoes:
            top=np.clip((p[:,2]-(o[2]+2.2))/7.,0.,1.)
            w=top*top*(3.-2.*top)
            r[:,4]=1.+w*(r[:,4]-1.)
            r[:,2]=np.maximum(r[:,2],r[:,4]);r[:,3]=np.maximum(r[:,3],r[:,4])
        w=r[:,4]*np.clip(r[:,3]*5.,0.,1.)*np.clip((25.-p[:,2])/9.,0.,1.)
        fitted=rotate(p-o,c,s)+o
        fitted[:,2]-=dz
        v['p']=(p+w[:,None]*(fitted-p))*.01
        n=v['n'].astype(float)
        n+=(rotate(n,c,s)-n)*w[:,None]
        v['n']=n/np.maximum(1e-8,np.linalg.norm(n,axis=-1,keepdims=True))
        if shoes:
            # Correction for toe vertices omitted or collapsed in lower detail.
            v['p'][:,2]-=v['p'][:,2].min()
            assert abs(v['p'][:,2].min())<.00001
def fit(name):
    f=source(name)
    raw,levels=unpack(f)
    sha=hashlib.sha256(raw).hexdigest()
    pose=last(levels[0])
    for lev in levels:place(lev,pose)
    path=target/f.name
    tmp=path.with_suffix('.inprogress')
    tmp.write_bytes(raw);tmp.replace(path)
    path.with_suffix('.sha').write_text(sha)
    return levels,pose
def patch():
    # One draw per visible passenger. Transform and pitch follow the local tangent plane.
    m=Mesh('SoleContact')
    m.rect('SoleContact',(0.,0.,.0),1.57,1.06,'ffffff',right=X,up=Y)
    m.save()
def measurements():
    with (cache.parent/'Last.tsv').open('w') as log:
        print('person','pitch_deg','offset_cm','extent_cm','heel_error_mm','toe_error_mm',file=log,sep='\t')
        for name in cast:
            levels,(c,s,o,dz)=fit(name)
            _,v,r,_=shoe(levels[0])
            x,y,z=v['p'].T*100
            vals=(round(float(np.rad2deg(np.arctan2(s,c))),3),round(float(dz),2),round(float(np.ptp(x)),2),round(float(z[x<3.].min()*10.),3),round(float(z[x>7.].min()*10.),3))
            print(name,*vals,file=log,sep='\t')
            assert abs(vals[3])<.15 and abs(vals[4])<.15
    patch()
if __name__=='__main__':measurements()
