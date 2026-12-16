"""Measure contact at the actual four tire treads against a triangulated surface.
The contact target allows 1.7 mm into the ground to close the base of each tire.
Only the longitudinal angle, cross angle and elevation vary. No drifting or scale.
"""
from Form import *
from Levels import read
from functools import lru_cache
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh
@lru_cache
def treads(car):
    p=next(v['p'] for key,v,r,f in read(car)[0] if key=='Sidewalls')
    low=p[p[:,2]<.007].astype(float)
    sets=[low[(low[:,0]*a>0)&(low[:,1]*b>0)] for a in [-1,1] for b in [-1,1]]
    assert min(map(len,sets))>=2
    return np.vstack(sets),np.r_[0,np.cumsum(list(map(len,sets)))[:-1]]
def land(mesh,surface):
    k,v,r,idx=next(q for q in read(mesh)[0] if q[0]==surface)
    scene=rtc.EmbreeScene()
    body=TriangleMesh(scene,np.array(v['p'],dtype='f4',order='C'),np.array(idx,dtype='i4',order='C').reshape(-1,3))
    def sample(p):
        origins=p.copy();origins[:,2]+=.57
        ray=scene.run(np.float32(origins),np.float32(np.tile(-Z,(len(p),1))),output=1)
        assert np.all(ray['geomID']>=0),p[ray['geomID']<0][:2]
        return np.float64(ray['tfar'])-.57
    return sample
def setdown(lines):
    grade=land('VanStand','Tar')
    initial=[];final=[]
    for i,line in enumerate(lines):
        data=line.split()
        car=data[0]
        if car not in ['Pearl','Slate','Dena','SkyBlue','Oxblood','Zard']:continue
        x,y,z,yaw,pitch,roll=map(float,data[1:7])
        cloud,idx=treads(car)
        def hits(v):
            a,b,c=v
            pts=cloud@rot(yaw,b,c).T+[x,y,a]
            return np.minimum.reduceat(grade(pts),idx)
        v=np.array([z,pitch,roll])
        initial.extend(hits(v))
        for _ in range(5):
            rm=hits(v)+.0017
            step=np.array([.0005,.008,.008])
            grad=np.stack([(hits(v+d)-hits(v-d))*.5 for d in np.diag(step)],axis=-1)
            v-=np.linalg.lstsq(grad,rm,rcond=1.e-7)[0]*step
        # Uneven surface across a diagonal. Seat the lightest wheel on the surface.
        v[0]-=max(.0,max(hits(v))+.0005)
        data[3],data[5],data[6]=['%.7f'%u for u in v]
        final.extend(hits(v))
        lines[i]='\t'.join(data)
    for kind,gaps in [('before',initial),('after',final)]:print(kind,len(gaps),'tread contacts in mm',np.round(1000*np.percentile(gaps,[0,5,50,95,100]),2))
    return np.array(final)
if __name__=='__main__':
    setdown((data/'Joub.plan').read_text().splitlines())
