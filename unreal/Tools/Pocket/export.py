"""Build the self-contained, reduced draw set from the authored Tajrish street.
Run with the studio Python environment from Studio. No UE binaries or character rigs.
"""
import os,sys,re,subprocess,math,json,gzip,time,shutil
from pathlib import Path
folder=Path(__file__).resolve().parent
os.chdir(folder.parent.parent)
sys.path.insert(0,str(folder.parent))
import FerdowsRoute as road
from pathlib import Path
import numpy as np,struct,collections
meshes=Path('_work/Objects')
data=Path('Content/Drive')
dt=np.dtype([('p','<f4',3),('n','<f4',3),('uv','<f4',2),('c','u1',4)])
def readmesh(path,level=None):
 if type(path)==str:path=(meshes if level is None else Path('_work/Levels'))/(path+'.tj')
 b=path.read_bytes();magic,n=struct.unpack_from('<II',b,0);i=8
 count=1
 if magic in (0x34334a54,0x34344a54):
  count=n
  if magic==0x34344a54:i+=n*4
 else:i=0
 if level is None:level=0
 for j in range(count):
  magic,n=struct.unpack_from('<II',b,i);i+=8
  assert magic in (0x34314a54,0x34324a54)
  for a in range(n):
   nm,nv,nf=struct.unpack_from('<III',b,i);i+=12;label=b[i:i+nm].decode();i+=nm
   v=np.frombuffer(b,dtype=dt,count=nv,offset=i);i+=nv*(92 if magic==0x34324a54 else 36)
   f=np.frombuffer(b,dtype='<u4',count=nf,offset=i).reshape(-1,3);i+=nf*4
   if level%count==j:yield label,v,f
import re
north=os.environ.get('TAJRISH_POCKET')=='Northbound'
layers=['Shared','DriveSouth']+(['Northbound'] if north else [])
rows=[l.split('\t') for name in layers for l in (data/(name+'.plan')).read_text().splitlines() if len(l)>2 and not l.startswith('#')]

work=Path('_work/Pocket').resolve()
work.mkdir(exist_ok=True)
out=Path(os.environ['TAJRISH_PLAN'])/'Mobile'/('Northbound' if north else 'SecondSun')/'dist'/'data'
tools=Path(os.environ['LOCALAPPDATA'])/'Tajrish'/'Work'/'PocketTools'
# Encode metres along the same graded centre line used for wheel placement on PC.
t=np.loadtxt(data/'avenue.tsv')
assert len(t)==7626 and np.linalg.norm(t[-1,1:3]-t[0,1:3])<.02
s=t[:,0]
p=road.pos(s)
route=np.c_[p,road.kappa(s),road.tangent(s)]
(out/'route.bin').write_bytes(route.astype('<f4').tobytes())
if north:
 (out/'edges.bin').write_bytes(np.rint(t[:,4:6]*1000).astype('<u2').tobytes())
print("Avenue",round(road.L,4),route.shape,'seam',np.linalg.norm(route[0]-route[-1]))
mats=['Stone','Road','Stripe','Walk','Tree','Lace','Bark','Sign','Windows','Shop0','Shop1','Shop2','Shop3','Seal','Print','DarkGlass','Metal','Car','Windscreen','TaxiDoor','Chrome','StopStrip','Light','Mountain','Water','Lawn','Facade','Shadow','Rubber','Leaf','Paint','Light2','GlassBlock','Surface','Wall','Thin','Other']
style={
'Pavers':3, 'Sidewalk':3,'PaleStone':34,'Stucco':34,'Brick':34,'Plaster':34,'Cement':34,
'Sycamore':4,'Tracery':5,'Golge':29,'Leaves':29,'PlaneBark':6,'RangeLight':7,'InteriorGlass':8,'Vitrine0':9,'Room':9,'Vitrine1':10,'Vitrine2':11,'Vitrine3':12,
'Ink':13,'Signs':14,'Spandrel':15,'Silk':15,'Cabinet':16,'Ledger':16,'Varnish':17,'Fire':22,'Glow':22,'TurnStrip':31,'Sidewalls':28,'Tar':1,'Soil':25,'Hoz':24,'PoolWater':24,'Wet':24,'Uplands':32,'Thicket':32,'Far':34,
'Blossoms':40,'Propeller':38,'Spray':39,'Lustre':30,'Plume':38,'Gilded':38,'ShopFront':9,'EnamelPaint':30,'Mosaic':30,'Glaze':30,'Timber':34,'AutoGlass':18}
if north:style.update({'Handbill':41,'ShemiranPrint':42,'SimorghPaint':43})
def mid(k):
 return style.get(k,mats.index(k) if k in mats else 0)
vehicles='Pearl Dena Cedar Zard Aftab SkyBlue Slate Citrus Oxblood'.split()
hero='Aftab Cedar Oxblood'.split()
base='''Pavement Valiasr Chenar Imarat Dokan GreenRailing AvenuePole AvenueSignal SideStreet Mahalle Backlot CourtyardTree Shrub BoxRow Cypress TreeBase Drain Cover Lawn Bahari MeydanRail Besat Hojre RingLamp EastLight Rill Cedrus BusTotem BlueCanopy Guide ValiasrGuide Boxwood Saayeh Arcade JafariCommercial
KhorshidGarden Howz Cascade GardenRosettes Dapple Underplanting KioskLamp QueueBench HaftShelter HaftLabel AtashTree Junctions SundayCables Orchard EramGate EramPaving EramTerrace Confectionery AksKhaneh OuterPlan ArgCrescent Giahi WardGiah WardMaleki WardCommercial WardTandis WardFascia WardMalekiPark Saleh WardGhaem WardHemmat BazaarApron TekiyehGateway BazaarGalleries TekiyehRoof BazaarTowers WardSaye BazaarParvis Pharmacy HafezCrossing TajrishName ArcadeRow Esplanade ShahrdariStreet RiverCut Abshar DarbandMarker DarbandPark JafariBooks JafariSteps PishtazHouse Rezvan RezvanGarden SouthernPost Hava Barg BargPaving LowBanks JoubStairs JoubLandings VanStand JoubCross JoubLawns LongDivider Crescent RetailGround GalleryApron FlowerBanks Allees Celluloid Portillon Mehrgan FrontDoors GardenStairs FerdowsHouse FerdowsEave Darya SouthStop Alborz Foothill Shemiran
'''.split()
base=set(base+vehicles)
if north:base.add('ChenarRow')
few={'Chenar':4,'CourtyardTree':2,'Shrub':2,'Cypress':2,'BoxRow':2,'Bahari':2,'Boxwood':2}
def group(n):return re.sub(r'\d+$','',n)
def same(n):
 k=group(n)
 if k in vehicles:
  return {'Zard':'Aftab','Dena':'Pearl','Citrus':'Aftab','Slate':'SkyBlue'}.get(k,k)+'Traffic'
 if k in few:
  n=k+str(int(n[len(k):])%few[k]).zfill(len(n)-len(k))
 return n
instances=collections.defaultdict(list)
for r in rows:
 key=group(r[0])
 if key not in base:continue
 n=same(r[0])
 if not (meshes/(n+'.tj')).exists() and not n.endswith('Traffic'):n=r[0]
 a=list(map(float,r[1:11]))
 if key in ['BoxRow','Shrub','CourtyardTree','Cypress','Lawn','Bahari','Boxwood','Chenar','Cedrus']:
  if min(np.sum((p[::8,:2]-a[:2])**2,1)) > (106 if key in ['Chenar','Cypress','CourtyardTree'] else 48)**2:continue
 if key in vehicles:
  dist=np.linalg.norm(p[:,:2]-a[:2],axis=1)
  idx=int(dist.argmin())
  # Parked sedans that protrude into the playable lane are omitted.
  if dist[idx]<4.31: continue
 a[-1]=max(46.,min(a[-1],245.)) if a[-1] else 200.
 instances[n].append(a)
for n in hero:instances[n+'Body']=[]
for key in ['Alloy0','Alloy1','RoozBot','RoozEye']:instances[key]=[]
people=[a.stem for a in sorted(work.glob('Walker*.tj'))]
for n in people:instances[n]=[]
for n in meshes.glob('Simorgh*.tj'):instances[n.stem]=[]
walk=road.pos(s,np.full_like(s,7.57),.116,True)
(out/'walk.bin').write_bytes((walk[:,2]-p[:,2]).astype('<f4').tobytes())
units=np.vstack([np.loadtxt(data/(n+'.residents')) for n in ['Shared','DriveSouth']])
from scipy.spatial import cKDTree
tree=cKDTree(p[:,:2]);distance,_=tree.query(units[:,:2])
for i,(x,y,z,a) in enumerate(units):
 if 5.8<distance[i]<62 and i%3!=1:
  instances[people[(i*7)%len(people)]].append([x,y,z,a,0,0,1,1,1,39.])
shutil.copyfile('Art/Cast/credits.json',out/'citizens.json')
print(len(instances),'models',sum(map(len,instances.values())),'placements')
def source(name):
 if name.startswith('Walker'):return readmesh(work/(name+'.tj'))
 if name.endswith('Traffic'):return readmesh(name[:-7])
 k=group(name)
 if k in ['Chenar','CourtyardTree','Cypress','Shrub'] and Path('_work/Levels',name+'.tj').exists():
  return readmesh(name,2 if k in ['Chenar','Shrub'] else -1)
 return readmesh(name)
skip={'Glass','ShopGlass','Shadow','Pool','Rain','DustScreen','Subsurface','Haze','Mask','Scrim','Silhouette','Glimmer','GlowVolume','Sunbeam','Fog','Halo','Pour','Drop','Cone','SoftGlass','WaterFall','Crystal','LampGlass'}
def reduce(name,k,n):
 key=group(name)
 if north and name=='ValiasrGuide0729':return 1,0,0
 if north and key=='ChenarRow':
  if k in ('ShemiranPrint','Handbill','SimorghPaint'):return 1,0,0
  return (.38,.019,2)
 if k in skip:return 0,0,0
 if k=='Blossoms':return 1,0,0
 if key=='Walker':
  if k.startswith('eyebrow'):return .12,.003,2
  if k.startswith('Iris'):return .38,.003,2
  return min(.27,720/max(n,1)),.014,2
 if key.startswith('Simorgh'):return .103,.061,2
 if key in ['Cascade','Underplanting','HaftShelter','HaftLabel','GardenRosettes','Dapple']:
  if k=='Pearls':return 0,0,0
  return min(.103,4300/max(1,n)),.094,2
 if name.endswith('Body') or key=='Alloy':
  if k in ('Signs','Ink','TaxiDoor','Car','StopStrip','Light','Windscreen'):return 1,0,0
  return .56,.006,0
 if name.endswith('Traffic'):
  if k in ('Ink','Signs','StopStrip','Light'):return .6,.012,0
  return (.132 if k in ['TaxiDoor','Car','Windscreen'] else .057),.073,2
 if key in ('Pavement','Valiasr'):
  if k=='Metal':return .19,.08,2
  return 1,0,0
 if key=='Alborz':return .008,20.,1
 if key=='Chenar':
  return (.39,.137,2) if k in ('PlaneBark','Bark') else (1,0,0)
 if key in ('Foothill','Shemiran','Mahalle','Backlot'):return .17,2.7,6
 if key in ('TreeBase','Drain','Cover'):return .14,.068,2
 if key in ('LongDivider','JoubLawns','OuterPlan','Junctions','LowBanks','BazaarApron','Esplanade','EramPaving','GalleryApron','ShahrdariStreet'):
  return .08,.083,2
 if key.startswith('Rooz'):return .22,.01,2
 if key=='Dokan':
  if k in ('RangeLight','Vitrine0','Vitrine1','Vitrine2','Vitrine3','Light','Stone','Pavers','Rubber','Cement'):return 1,0,0
  return min(.28,254/max(1,n)),.14,2
 if k in ('RangeLight','Signs','Ink','Room','InteriorGlass','Sycamore','Leaves','Tracery','Golge'):return 1,0,0
 if k in ('Sign','Light','Fire','Stripe') and n<1000:return 1,0,0
 if key in ('AvenuePole','AvenueSignal','MeydanRail','GreenRailing','Guide','ValiasrGuide','RingLamp','Bahari','Lawn','BoxRow','Boxwood','Shrub','Chenar','Cypress','CourtyardTree'):
  return .34,.023,2
 if key=='Imarat':return .23,.12,2
 if key in ('JafariCommercial','Besat','Saayeh','Rill','Hojre','Confectionery','BazaarGalleries','Reeds','Arcade','WardGhaem','Allees'):return min(.2,368/max(n,1)),.219,6
 if key=='Dokan' and k=='Cabinet':return .035,.2,2
 if key in ('TajrishName','AtashTree','Howz','TekiyehGateway','Saleh','Rill','WardFascia','Hojre'):return min(.36,1760/max(n,1)),.099,2
 return min(.28,998/max(n,1)),.177,2
from scipy.spatial import cKDTree
centre=cKDTree(p[::6,:2])
def grids(name):
 # Remove the tactile sub-centimetre ridges. Sample every road cross section at
 # the same stations so a gutter, kerb and painted edge never drift apart.
 cols=0
 for k,v,f in readmesh(name):
  if k=='Road':
   cols=len(v)//21
   uv=v['uv'][:cols,0]
   points=v['p'].reshape(21,cols,3)[9]
   m=np.linalg.norm(np.diff(points,axis=0),axis=1).mean()
   diff=np.gradient(np.gradient(points,axis=0),axis=0)
   spacing=np.clip(np.sqrt(.055/max(2e-4,np.linalg.norm(diff,axis=1).max())),1,3.1/m)
   ls=np.unique(np.rint(np.linspace(0,cols-1,int(np.ceil((cols-1)/spacing))+1)).astype('i4'))
   fs=np.tile(ls,(2,1));ln=len(ls)
   def grid(r,reverse=False):
    i=np.arange((r-1)*ln).reshape(-1,ln)[:,:-1].ravel()
    f=(i[:,None]+np.array([0,1,ln+1,0,ln+1,ln])).reshape(-1,3)
    return f[:,::-1] if reverse else f
   yield k,v.reshape(21,cols)[[0,1,2,4,5,9,12,14,16,18,19,20]][:,ls].ravel(),grid(12)
  elif k=='Cement':
   if north and name in ('Valiasr05','Valiasr36','Valiasr37'):
    # The raised granite kerb uses a cut index buffer through the gap.
    yield k,v,f
    continue
   start=len(v)-cols*35
   assert start>0 and start%40==0,(name,start,cols,len(v))
   curb=v[:start].reshape(-1,5,8)[:,[0,-1],:][:,:,[0,2,5]].copy()
   sourcev=v[:start].reshape(-1,5,8)
   curb['c'][:]=sourcev['c'][:,2:3,[0,2,5]]
   ix=np.array([0,3,4,0,4,1,1,4,5,1,5,2],dtype='i4').reshape(-1,3)
   ff=(ix+6*np.arange(len(curb))[:,None,None]).astype('i4')
   ff[:len(curb)//2]=ff[:len(curb)//2,:,::-1]
   yield k,curb.ravel(),ff.reshape(-1,3)
   end=v[start:].reshape(35,cols)[:,ls]
   yield k,end[[0,2]].ravel(),grid(2,True)
   yield k,end[[3,5,6,7,8,10]].ravel(),grid(6)
  elif k in ('Pavers','Walk','Water','Stone','Stripe'):
   parts={'Pavers':[3,2,2],'Walk':[10],'Water':[4],'Stone':[2],'Stripe':[2,2]}[k]
   start=0
   for r in parts:
    yield k,v[start:start+r*cols].reshape(r,cols)[:,ls].ravel(),grid(r)
    start+=r*cols
   if k=='Stripe':
    other=f[np.min(f,1)>=start]-start
    if len(other):yield k,v[start:],other
  elif k=='Metal':yield k,v,f
def sample(name):
 g=group(name)
 if g in ('Valiasr','Pavement'):
  yield from grids(name)
  return
 for k,v,f in source(name):
  if g in ['OuterPlan','Junctions','Shemiran','Foothill','LowBanks','JoubLawns','LongDivider','RiverCut','Rill','ShahrdariStreet','EramPaving','FlowerBanks','GardenStairs','BazaarApron','Confectionery','Saleh','WardGhaem','GalleryApron','Mahalle']:
   lim=260 if g=='Mahalle' else 93 if g in ('Junctions','OuterPlan','LowBanks','ShahrdariStreet') else 165
   if g in ['Shemiran','Foothill']:continue
   d=centre.query(v['p'][:,:2])[0]
   f=f[np.min(d[f],1)<lim]
   if not len(f):continue
   h,inv=np.unique(f.ravel(),return_inverse=True)
   v=v[h];f=inv.reshape(-1,3)
   if g in ('Junctions','OuterPlan','LowBanks','LongDivider') and k not in ('Stripe',):
    _,h,inv=np.unique(np.rint(v['p']*400),axis=0,return_index=True,return_inverse=True)
    f=inv.reshape(-1)[f];v=v[h]
    keep=np.all(np.diff(np.sort(f,axis=1),axis=1)>0,axis=1)
    f=f[keep]
  yield k,v,f
def surfaces():
 for name in sorted(instances.keys()):
  for k,v,f in sample(name):
   ratio,error,flags=reduce(name,k,len(f))
   if ratio<=0 or not len(f):continue
   count=max(6,round(len(f)*ratio))
   yield name,k,v,f,count if count<len(f) and len(f)>24 else 0,error,flags
with (work/'simplify.in').open('wb') as job:
 for name,k,v,f,count,err,flags in surfaces():
  if count:
   job.write(struct.pack('<IIIIf',len(v),f.size,count*3,flags,err))
   job.write(v['p'].astype('<f4').tobytes())
   job.write(f.astype('<u4').tobytes())
print('Mesh passes')
subprocess.run(['node',str(folder/'slim.mjs'),str(tools),str(work)],check=True)
# Repack after reducing. Each block uses a local 16-bit AABB.
# Separate streams improve gzip compression. No JS geometry parser dependency.
import itertools
parts={};bykey=collections.Counter()
runtimes=collections.Counter()
surfs=collections.Counter()
with (work/'slim.out').open('rb') as opt:
 for name,grouping in itertools.groupby(surfaces(),key=lambda u:u[0]):
  ns=0;vertices=[];faces=[];materials=[]
  for _,k,v,f,count,err,flags in grouping:
   if count:
    n=struct.unpack('<I',opt.read(4))[0]
    f=np.fromfile(opt,'<u4',n).reshape(-1,3)
    if not len(f):continue
    keep,inv=np.unique(f.ravel(),return_inverse=True)
    f=inv.reshape(-1,3)
    v=v[keep]
   assert np.all(np.isfinite(v['p']))
   if k=='Dust':continue
   material=37 if name.startswith('Walker') else mid(k)
   if name.startswith('Mahalle') and k=='Metal':material=34
   if material==0 and k!='Stone':surfs[k]+=len(f)
   vertices.append(v);faces.append(f+ns);materials.append(np.full(len(v),material,'u1'))
   ns+=len(v)
  if not ns:continue
  v=np.concatenate(vertices);f=np.vstack(faces);ids=np.concatenate(materials)
  x=v['p'].astype('f8');lo=x.min(0);size=np.maximum(1.e-5,x.max(0)-lo)
  q=np.rint((x-lo)/size*65535).astype('<u2')
  n=np.rint(np.clip(v['n'],-1.,1.)*127).astype('i1')
  uv=v['uv'].astype('f4').copy()
  # UVs whose only use is tiled road detail stay close to zero.
  for mi in set(ids.tolist()):
   m=ids==mi
   if mi in (1,3,6,34):uv[m]-=np.floor(np.mean(uv[m],axis=0))
   elif mi not in (4,5,7,8,9,10,11,12,13,14,19,20,22,23,26,29,37,40,41,42,43):uv[m]=0
  uv=np.clip(np.nan_to_num(uv),-2048,2048).astype('<f2')
  ia=np.array(instances[name],dtype='<f4').reshape(-1,10)
  meshdata=b''.join([q.T.tobytes(),np.c_[n].T.tobytes(),ids.tobytes(),(v['c'][:,:3] & (255 if name in [s+'Body' for s in hero] else 252)).T.tobytes(),uv.T.tobytes(),f.astype('<u2' if ns<65536 else '<u4').tobytes(),ia.tobytes()])
  assert len(meshdata)==17*ns+(2 if ns<65536 else 4)*f.size+len(ia)*40
  entry=[name,ns,f.size,len(ia)]+np.round(lo,6).tolist()+np.round(size,6).tolist()
  parts[name]=(entry,meshdata)
  bykey[group(name)]+=len(f)
  runtimes[group(name)]+=len(f)*len(ia)
 assert not opt.read(1)
def package(name,items):
 head=json.dumps([parts[s][0] for s in items],separators=(',',':')).encode()
 raw=struct.pack('<I',len(head))+head+b''.join(parts[s][1] for s in items)
 body=gzip.compress(raw,compresslevel=7,mtime=0)
 (out/(name+'.tjz')).write_bytes(body)
 print(name,len(items),len(raw)//1024,'KiB ->',len(body)//1024,'KiB')
garage=[n for n in parts if n.endswith('Body') or n.startswith(('Alloy','Rooz'))]
city=[n for n in parts if n not in garage]
package('garage',garage)
package('city',city)
print('tris',sum(bykey.values()),'placed',sum(runtimes.values()),'peakverts',max(v[0][1] for v in parts.values()))
print('baked',bykey.most_common(18))
print('placed',runtimes.most_common(12))
print('other',surfs.most_common(15))
(work/'ledger.json').write_text(json.dumps([r[0] for r in parts.values()]))
