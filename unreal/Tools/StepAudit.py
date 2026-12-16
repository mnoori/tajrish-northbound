"""Numerical contact audit in centimetres. Repeats the vertex stage using actual
rig weights at 240 phases per step and tangent planes at several inclinations."""
from Tailor import *
from scipy.spatial import ConvexHull
def smooth(t):
    v=np.clip(t,0.,1.)
    return v*v*(3.-2.*v)
def turn(q,a):
    c=np.cos(a);s=np.sin(a)
    return np.stack([q[...,0]*c-q[...,1]*s,q[...,0]*s+q[...,1]*c],axis=-1)
def cycle(t):
    u=np.clip((t-.55)/.45,0,1)
    # Move the foot continuously at heel contact. Ease into swing speed.
    reach=34.100-t*124.+124.*smooth(u)
    roll=.139*(1.-smooth(t/.118)+smooth((u-.596)/.404))-.213*smooth((t-.395)/.158)*(1.-smooth((u-.17)/.593))
    lift=(np.maximum(0.,np.sin(np.pi*u))**1.088)*(7.63+3.251*np.cos(np.pi*u))
    lift+=np.square(np.sin(2.*np.pi*u))*1.875*u
    return reach,roll,lift
def support(roll):
    return np.sin(roll)*np.where(roll<0,-10.438+roll*16.313,np.minimum(4.58,21.3*roll))
def check(name,current=True,N=240):
    model=target/(name+'.tj') if current else source(name)
    raw,levels=unpack(model)
    k,v,r,ix=shoe(levels[0])
    p=100.*v['p'].astype(float)
    use=(p[:,1]<0)
    p=p[use]
    r=r[use]
    # Sample the convex surface support in all tested directions
    select=np.unique(ConvexHull(p).vertices)
    p=p[select]; r=r[select]
    foot=p[:,[0,2]]
    h,k,a=r[0,6:12].reshape(3,2)
    u=k-h;v=a-k;A,B=map(np.linalg.norm,(u,v))
    base_a=np.arctan2(u[0],-u[1]);base_b=np.arctan2(v[0],-v[1])
    t=np.arange(N)[:,None]/float(N)
    w=t*6.2831853
    hip=np.stack([.65*np.sin(2*w),-5.5-2.22*np.cos(2*w-.25)],axis=-1)
    if current:hip[...,1]=-(6.28+2.655*np.cos(2*w+0.123))
    sf=np.clip((t-.55)/.45,0,1)
    if current:reach,roll,lift=cycle(t)
    else:
        reach=36.3-132.*np.minimum(t,.55)+72.6*smooth(sf)
        lift=np.sin(sf*np.pi)*(8.6+6.*np.cos(sf*np.pi))
        roll=-.42*np.sin(sf*np.pi)**2+.145*np.cos(w)
    err=[];errorx=[];dis=[]
    for slope,side in [(0,0),(.038,0),(-.038,0),(.0,.03),(.025,.027),(-.025,-.027)]:
        theta=roll+np.arctan(slope) if current else roll
        if current:
            rise=support(roll)*np.sqrt(1.+slope*slope)
            goal=turn(a,theta)+np.stack([reach,rise+lift+slope*reach+side*(-13.52+7.3)],axis=-1)
        else:goal=a+np.stack([reach,lift],axis=-1)
        delta=goal-h-hip
        desired=np.linalg.norm(delta,axis=2)
        q=np.clip(desired,1,A+B-.0001)
        polar=np.arctan2(delta[...,0],-delta[...,1])
        aa=polar+np.arccos(np.clip((q*q+A*A-B*B)/(2.*q*A),-1,1))-base_a
        ab=polar-np.arccos(np.clip((q*q+B*B-A*A)/(2.*q*B),-1,1))-base_b
        knee=h+hip+turn(u,aa)
        ankle=knee+turn(v,ab)
        shin=knee+turn(foot-k,ab)
        sole=ankle+turn(foot-a,theta)
        final=shin+(sole-shin)*r[None,:,4:5]
        if current:final[...,1]+=side*(p[None,:,1]+13.52)*r[:,4]
        clearance=(final[...,1]-slope*final[...,0]-side*(p[None,:,1]+(7.3 if current else 0))).min(1)
        contact=(t<=.55).ravel()
        err.extend(clearance[contact])
        dis.append(float(np.max(desired-q)))
        # During single support the world translation of the sole should be zero.
        flat=(t>.122).ravel()&(t<.391).ravel()
        x=final[...,0]+(124. if current else 132.)*t
        errorx.append(np.max(np.ptp(x[flat],axis=0)[p[:,2]<1.65]))
    return np.array([min(err),max(err),np.median(np.abs(err)),max(dis),max(errorx)])*10.
if __name__=='__main__':
    for select in [False,True]:
        path=cache.parent/('NewStep.tsv' if select else 'OldStep.tsv')
        with path.open('w') as log:
            print('name','minimum_mm','maximum_mm','typical_mm','extension_mm','slide_mm',sep='\t',file=log)
            tab=[]
            for name in cast:
                piece=check(name,select)
                tab.append(piece)
                print(name,*map(lambda x:format(x,'.3f'),piece),sep='\t',file=log)
        print(path.name,np.min(tab,axis=0).round(2),np.max(tab,axis=0).round(2))
