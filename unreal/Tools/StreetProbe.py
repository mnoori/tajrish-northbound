"""Read nearest intersections with the authored surface on a segment, in metres."""
from Form import *
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh

def sections(file):
    with open(file,'rb') as f:
        magic,nm=struct.unpack('<II',f.read(8))
        if magic!=0x34314a54:return
        for i in range(nm):
            n,k,t=struct.unpack('<III',f.read(12))
            key=f.read(n).decode()
            v=np.fromfile(f,dt,k)
            f0=np.fromfile(f,'<i4',t).reshape(-1,3)
            yield key,v,f0
def nearby(origin,reach,scenes=('Shared','SquareTurn'),ignore=()):
    env=rtc.EmbreeScene()
    shapes=[];keys=[]
    d=arr(origin)
    for scene in scenes:
        for row in (data/(scene+'.plan')).read_text().splitlines():
            words=row.split()
            name=words[0]
            trans=np.asarray(words[1:10],dtype=float)
            P=trans[:3];angles=trans[3:6];scale=trans[6:]
            if name in ignore or (dist(P)>0.01 and dist(P-d)>reach+19.):continue
            file=cache/(name+'.tj')
            if not file.is_file():continue
            for label,v,ix in sections(file):
                if label in ('Pool','Glare'):continue
                p=v['p']
                if np.any(P) or np.any(angles) or np.any(scale!=1.):
                    p=(p*scale)@rot(*angles).T+P
                close=np.max(abs(p-d),axis=1)<reach+2.5
                if not close.any():continue
                vi,inv=np.unique(ix[close[ix].any(1)],return_inverse=True)
                if not len(vi):continue
                verts=np.float32(p[vi])
                faces=np.int32(inv.reshape(-1,3))
                shapes.append(TriangleMesh(env,verts,faces))
                keys.append((name,label,v['c'][vi][faces[:,0]]))
    def cast(src,step):
        step=unit(np.atleast_2d(step))
        src=np.broadcast_to(src,step.shape)
        h=env.run(np.ascontiguousarray(src,'f4'),np.ascontiguousarray(step,'f4'),output=1)
        return [(float(t),x+t*di,keys[i][0],keys[i][1],arr(keys[i][2][j])) if i>=0 and t<reach else None
            for x,di,t,i,j in zip(src,step,h['tfar'],h['geomID'],h['primID'])]
    return cast
if __name__=='__main__':
    from Route import *
    p=walk(10.92,7.93,1.59)
    cast=nearby(p,16.)
    print('Lead at',p.round(3))
    yaws=np.arange(-130,5,5)
    for a,item in zip(yaws,cast(p,arr([rot(v)[:,0] for v in yaws]))):
        if item:
            t,q,k,label,c=item
            print(a,round(t,2),q[:2].round(3),k,label,c[:3].astype('i4'))
