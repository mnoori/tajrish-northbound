"""Relative-height checks over the actual assembled UE mesh inputs."""
from plaza import *
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector

def streets(w,added=False):
    vertices=[];faces=[];ids=0;tags=[];index=[]
    names=set(line.split()[0] for line in w.previous)
    names=sorted(n for n in names if n.startswith(('AtlasValley','AtlasRoad','AtlasVanak','CornerVanakPaving')))
    if added:names+=['CornerVanakWalk','CornerVanakWest','CornerVanakRim']
    for name in names:
        if name.startswith('AtlasRoad') and not 20<int(name[-2:])<42:continue
        if name=='CornerVanakPaving':arrays=read_mesh(name)
        elif name.startswith('Corner'):arrays=packed(name)
        else:arrays=[(k,v,f.reshape(-1,3)) for k,v,_,f in Levels.read(name)[0]]
        for k,v,f in arrays:
            if k not in ('Road','Tar','Cement','Pavers','Stone','Walk','Dust','Granite','Stripe','Brick'): continue
            p=v['p'].astype(float);p[:,:2]-=CENTER
            if min(dist(p[:,:2]))>149.:continue
            low=np.min(p[f,:2],axis=1);hi=np.max(p[f,:2],axis=1)
            good=np.all((low<121.)&(hi>-133.),axis=1)
            if not np.any(good):continue
            f=f[good]
            labels=name+' '+k
            vertices.append(p)
            faces.append(f.astype('i4')+ids);ids+=len(p)
            index.append(np.full(len(f),len(tags),dtype=np.int32))
            tags.append(labels)
    mesh=trimesh.Trimesh(vertices=np.concatenate(vertices),faces=np.concatenate(faces),process=False)
    bvh=RayMeshIntersector(mesh)
    def sample(x,y):
        xy=xy0(x,y);shape=xy.shape[:-1];q=xy.reshape(-1,2)
        grade=w.r.grade(q)
        rays=np.c_[q-CENTER,grade+.625]
        z=np.full(len(q),np.nan)
        labels=np.full(len(q),'open',dtype=object)
        hit,j,point=bvh.intersects_id(rays,np.tile(-Z,(len(q),1)),return_locations=True,multiple_hits=False)
        z[j]=point[:,2]-grade[j]
        labels[j]=np.asarray(tags)[np.concatenate(index)[hit]]
        return z.reshape(shape),labels.reshape(shape)
    return sample

def describe(w,added=False):
    sample=streets(w,added)
    for label,x,y in [('north',np.arange(45.,90.,3.),np.arange(-6.,-58.,-4.)),
                      ('west',np.arange(-18.,17.,3.),np.arange(-53.,-92.,-4.))]:
        print(label,'(cm)');print('  y\\x ',*['%4d'%j for j in x])
        xx,yy=np.meshgrid(x,y);z,n=sample(xx,yy)
        for k,a in enumerate(y):print('%4d'%a,' ',*['%4s'%(round(t*100) if np.isfinite(t) else '?') for t in z[k]])
        print(Counter(n.ravel().tolist()))
if __name__=='__main__':describe(Vanak())
