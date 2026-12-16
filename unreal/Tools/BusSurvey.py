"""List public bus stops near the game route, with distances in the same WGS84 frame."""
from Route import ecef,origin,basis
from scipy.spatial import cKDTree
import numpy as np,osmium,pathlib,json,os,hashlib
root=pathlib.Path(__file__).resolve().parents[1]
pbf=pathlib.Path(os.environ['LOCALAPPDATA'])/'Tajrish/Work/iran.osm.pbf'
avenue=np.loadtxt(root/'Content/Drive/avenue.tsv')[:-1]
points=cKDTree(avenue[:,1:3])
stops=[]
source=hashlib.md5(pbf.read_bytes()).hexdigest()
assert source==pbf.with_name(pbf.name+'.md5').read_text().strip().lower().split(' ')[0]
for q in osmium.FileProcessor(str(pbf)).with_filter(osmium.filter.EntityFilter(osmium.osm.NODE)).with_filter(osmium.filter.KeyFilter('highway','public_transport','amenity')):
    if not (35.7932<=q.location.lat<=35.8104 and 51.414<=q.location.lon<=51.4315):continue
    t=q.tags
    if not(t.get('highway')=='bus_stop' or t.get('public_transport') in ('platform','stop_position','station') or t.get('amenity')=='bus_station'):continue
    lat,lon=q.location.lat,q.location.lon;xy=basis@(ecef(lat,lon)-origin)
    d,n=points.query(xy)
    if d>70.:continue
    diff=xy-avenue[n,1:3]
    uv=avenue[(n+1)%len(avenue),1:3]-avenue[n-1,1:3]
    uv/=np.linalg.norm(uv)
    s=avenue[n,0]+uv@diff
    edge=diff@np.array([-uv[1],uv[0]])
    name=t.get('name','')
    stops.append(dict(node=q.id,place=name,lat=lat,lon=lon,station=round(s,2),lateral=round(edge,2),kind=t.get('public_transport',t.get('highway',''))))
stops.sort(key=lambda x:x['station'])
for t in stops:print(t['station'],t['lateral'],t['place'],t['kind'])
o=dict(attribution='© OpenStreetMap contributors',license='ODbL 1.0',url='https://www.openstreetmap.org/copyright',source='https://download.geofabrik.de/asia/iran.html',extractMD5=source,stops=stops)
(root/'Art/Map/BusStops.json').write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
