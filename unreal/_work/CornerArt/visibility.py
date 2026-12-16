"""Numeric camera-ray test of exposed substrate and additional visible objects.

No raster output. Use the Atlas camera transforms, phone model ranges and a
sampled field. Transparent foliage is omitted in both passes for a conservative
measure of bare plots behind the tree line. This is not a mobile screenshot.
"""
from basis import *
from device_check import unpacked
from mobile import unpack
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector

CAMERAS=[3,4,5,6,7,8,9,10,18,19,20,25,26,28,29,35,36]
CAMERAS_DATA=np.loadtxt(DRIVE/'Atlas.cameras')
CARS=['ParkwayStop','ParkwaySlow']
def scene(path):
    data=[]
    for h,b,p in unpack(path):
        n=h[0]
        if not len(p) or n.startswith(('Alborz','Walker')) or n in CARS:continue
        q,k,rgb,f=unpacked(h,b)
        keep=~np.isin(k[f[:,0]],[4,5,29,40])
        if not keep.any():continue
        center=(q.max(0)+q.min(0))*.5
        rad=dist(q.max(0)-q.min(0))*.5
        tiny=n.startswith(('Shrub','Bahari','BoxRow','Lawn','Drain','Cover','GreenRailing','TreeBase','MeydanRail','Boxwood'))
        far=np.clip(p[:,9],34 if tiny else 64,63 if tiny else 110 if n.endswith('Traffic') else 129 if n.startswith('Chenar') else 205)
        data.append((n,q,f[keep],p,center,rad,far))
    return data

def check(r,data,i):
    s,d,h,yaw,pitch,fov,_=CAMERAS_DATA[i]
    c=r.pos(s,d,h,d>4.8)
    A=rot(r.az(s)+yaw,pitch)
    x=np.linspace(-.994,.994,112)
    y=np.linspace(-.554,.554,63)
    xx,yy=np.meshgrid(x,y)
    tangent=math.tan(math.radians(fov)*.5)
    rays=np.c_[np.ones(xx.size),xx.ravel()*tangent,yy.ravel()*tangent]@A.T
    names=[];vertices=[];faces=[];keys=[];ids=0
    for n,q,f,p,mid,rad,far in data:
        proximity=dist(p[:,:2]-c[:2])
        scalers=p[:,6:9].max(1)
        mask=proximity<far*.869+scalers*(rad+dist(mid[:2]))
        for j in np.flatnonzero(mask):
            row=p[j];a=axisrot(row[3:6])*row[6:9]
            u=row[:3]+a@mid-c;radius=rad*scalers[j]
            if dist(u[:2])>far[j]*.869+radius:continue
            x,y,z=A.T@u
            if x< -radius or abs(y)>tangent*x+1.36*radius or abs(z)>tangent*.5625*x+1.18*radius:continue
            vertices.append(q@a.T+(row[:3]-c));faces.append(f.astype('i4')+ids)
            keys.append(np.full(len(f),len(names),dtype=np.int32));names.append(n)
            ids+=len(q)
    mesh=trimesh.Trimesh(vertices=np.concatenate(vertices),faces=np.concatenate(faces),process=False)
    bvh=RayMeshIntersector(mesh)
    first=bvh.intersects_first(np.zeros_like(rays),rays)
    hits=np.concatenate([np.concatenate(keys),[len(names)]])[first]
    labels=np.array(names+['Sky'])[hits]
    low=rays[:,2]<-.121
    substrate=np.char.startswith(labels,'BacklotGround')
    custom=np.char.find(labels,'Corner')>=0
    return dict(barePercent=round(100*float(substrate.mean()),2),
                lowSkyPercent=round(100*float((low&(labels=='Sky')).mean()),2),
                artPercent=round(100*float(custom.mean()),2),
                nearSignalPixels=int(sum(labels=='AvenueSignal')),
                major=Counter(labels.tolist()).most_common(6))

def main():
    r=Survey()
    out={}
    for label,path in [('base',ORIGINAL/'city.tjz'),('added',MOBILE/'city.tjz')]:
        data=scene(path)
        for i in CAMERAS:
            sample=check(r,data,i)
            out.setdefault(i,{})[label]=sample
            if label=='added':
                print('Camera',i,'substrate',out[i]['base']['barePercent'],'to',sample['barePercent'],
                      'overlay',sample['artPercent'],'below horizon gaps',sample['lowSkyPercent'],flush=True)
        del data
    write(STAGE/'views.json',encoded(out,True))
if __name__=='__main__':main()
