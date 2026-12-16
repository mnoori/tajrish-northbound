"""Compile rain occlusion from the meshes used on the extended Valiasr loop.

Only loaded for the optional free drive shower. Vertical samples are at pixel
centres of a sparse metric grid. Format PNH1, pitch (samples per metre), tile
side (metres), count, signed tile XY followed by uint16 steps of 2 mm.
0 = sky below the sample. Stored Z = 32 metres + world-space altitude.
"""
from Form import *
import Levels, re, time
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh
from shapely.geometry import LineString,box
from shapely.ops import unary_union

pitch=6
meters=32
size=pitch*meters
def bounds():
    # Enough padding for a walk around the outer edges of the gardens.
    keep=[LineString(np.loadtxt(data/'avenue.tsv')[:,1:3]).buffer(43.)]
    for grid in ['pavement','ferdows']:
        with (data/(grid+'.bin')).open('rb') as f:
            _,x,y,step,w,h=struct.unpack('<IiiIII',f.read(24))
        keep.append(box(x-26,y-26,x+w/step+26,y+h/step+26))
    return unary_union(keep)
def objects():
    # Water penetrates crowns and cables. Skip moving traffic and distant hills.
    small=set(('Lawn Chenar CourtyardTree Shrub TreeBase SycamoreLitter MistGrass Agave Dapple Cypress Cedar Beech '
       'Cedrus Afra GardenPageLight Chatr BoxRow Photinia Ligustrum Boxwood Reeds Abshar Tendrils AtashTree OrchardGrass Rain Lamp Light DarbandMarker CoverPost AvenuePole '
       'AvenueSignal RingLamp Guide BusTotem Tin FlowerBanks GardenRosettes Cord GreenRailing MeydanRail '
       'SundayCables Bahari Foothill Alborz Hardback Fair Saffron Giahi Bushel VineA VineB Hava Pigeon').split())
    result=defaultdict(list)
    for path in ['Shared','DriveSouth']:
        for row in (data/(path+'.plan')).read_text().splitlines():
            if not row.strip():continue
            name,*values=row.split()
            if re.sub('[0-9]+$','',name) in small:continue
            result[name].append(arr(values[:9]))
    return result
def build(sink):
    now=time.perf_counter()
    region=bounds()
    scene=rtc.EmbreeScene()
    meshes=[]
    count=0
    for name,frames in objects().items():
        cloud=[]
        for label,v,r,f in Levels.read(name)[0]:
            if label in ('Pool','Leaves','Shadow','WindowRay','Mist','Flora','Golge'):continue
            q=v['p'][f.reshape(-1,3)]
            u=q[:,1]-q[:,0];w=q[:,2]-q[:,0]
            # Plan area in m². Skip bolts, trim and the separate knots of tiny baskets.
            threshold=.00020 if len(frames)<9 else .0015
            ok=abs(u[:,0]*w[:,1]-u[:,1]*w[:,0])>2.*threshold
            if np.any(ok):cloud.append(q[ok])
        if not cloud:continue
        a=np.concatenate(cloud).reshape(-1,3).astype(np.float32)
        lo=a.min(axis=0);hi=a.max(axis=0)
        v=np.arange(len(a),dtype=np.int32).reshape(-1,3)
        for frame in frames:
            p=frame[:3]
            matrix=np.float32(rot(*frame[3:6])*frame[6:9])
            c=(lo+hi)*.5@matrix.T+p
            b=abs(matrix)@((hi-lo)*.5)
            if not region.intersects(box(*(c-b)[:2],*(c+b)[:2])):continue
            world=a@matrix.T+np.float32(p)
            meshes.append(TriangleMesh(scene,np.ascontiguousarray(world),v))
            count+=len(v)
    print('Rain shelter:',count,'triangles,',len(meshes),'meshes.',flush=True)
    lo=np.floor(arr(region.bounds[:2])/meters).astype(int)
    hi=np.ceil(arr(region.bounds[2:])/meters).astype(int)
    keys=[(x,y) for y in range(lo[1],hi[1]) for x in range(lo[0],hi[0])
          if region.intersects(box(x*meters,y*meters,(x+1)*meters,(y+1)*meters))]
    print('Surface',len(keys),'tiles',len(keys)*size*size,flush=True)
    cx=(np.arange(size,dtype=np.float32)+.5)/pitch
    p=np.empty((size*size,3),dtype=np.float32)
    xy=texgrid(cx,cx).reshape(-1,2)
    p[:,2]=125.
    ray=np.zeros_like(p);ray[:,2]=-1.
    targets=[(-63.39,77.32),(-60.48,78.45),(-57.51,79.41),(-42.48,-37.09),(-51.749,-29.663),(0.,0.),(-1.75,-48.78),(-81.,-37.23)]
    with sink.open('wb') as f:
        f.write(struct.pack('<IIII',0x31484e50,pitch,meters,len(keys)))
        for x,y in keys:
            p[:,:2]=xy+np.float32([x*meters,y*meters])
            hit=scene.run(p,ray,query='DISTANCE')
            height=125.-np.minimum(hit,157.)
            for ax,ay in targets:
                if (floor(ax/meters),floor(ay/meters))==(x,y):
                    i=floor((ay-y*meters)*pitch)*size+floor((ax-x*meters)*pitch)
                    print('Surface',ax,ay,round(float(height[i]),3))
            q=np.rint(np.clip((height+32.)*500.,.0,65535.)).astype('<u2')
            f.write(struct.pack('<ii',x,y));f.write(q.tobytes())
    print('Panaah',round(sink.stat().st_size/2**20,1),'MiB',round(time.perf_counter()-now,2),'s')
if __name__=='__main__':
    import shutil
    out=cache.parent/'Panaah.roof'
    build(out)
    shutil.copyfile(out,data/out.name)
