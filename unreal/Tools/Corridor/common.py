"""Geographic frame, source IDs, licensing and deterministic I/O for Second Sun."""
from __future__ import annotations
import csv
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ART = ROOT/'Art'/'Corridor'
MAP = ROOT/'Art'/'Map'
DRIVE = ROOT/'Content'/'Drive'
RUNTIME = DRIVE/'Corridor'
PBF = Path(os.environ.get('LOCALAPPDATA', str(Path.home())))/'Tajrish'/'Work'/'iran.osm.pbf'
SOURCE = ART/'tehran.osm.json.gz'
DEM_META = json.loads((MAP/'Dem.json').read_text(encoding='utf8'))
DEM = MAP/DEM_META['source'].split('/')[-1]
OSM = {'attribution':'© OpenStreetMap contributors', 'license':'ODbL 1.0',
       'terms':'https://www.openstreetmap.org/copyright',
       'source':'https://download.geofabrik.de/asia/iran.html'}
# Target alignments are checked against directed OSM node IDs by network.py.
SOUTH = (1172084494,209018585,916707031,1017768955,824679358,4295360,153259307)
LINK = (1078964956,)
EAST = (884898981,1274838077,57018908,58532887,457692972,890835928,
        378353413,1319222921,875420302,903399198,1237992210,330434498)
RING = (1203878964,1203878963,1436386456,1436386464,1544285347,783749663,
        1436386463,1436386457,1544601365,1544601366,1203878962)
NORTH = (175818344,454880911,1243212526,618586784,618586779,618586781,1203878965,
         1294575367,1243212523,475246993,1078964955,1078964953,1078964951,879182328,
         1078964952,469770775,1243212517,824679356,1546574440,1017768956,1017768954,
         783749671,783749658)
DECK = (153259299,499592133,153259300,816546285)
SELECTED = set(SOUTH+LINK+EAST+RING+NORTH+DECK)
with (MAP/'Valiasr-200m.csv').open(encoding='utf8') as f:
    _first = next(csv.DictReader(f))
ORIGIN = (float(_first['lat_deg']),float(_first['lon_deg']))
ORIGIN_ID = int(_first['osm_node_id'])
assert ORIGIN_ID==26817301
lat0,lon0 = np.deg2rad(ORIGIN)
BASIS = np.array([[-np.sin(lat0)*np.cos(lon0),-np.sin(lat0)*np.sin(lon0),np.cos(lat0)],
                  [-np.sin(lon0),np.cos(lon0),0.]])
ELLIPSOID = 0.0066943799901413165


def ecef(latlon):
    ll = np.deg2rad(np.asarray(latlon,dtype=float))
    lat,lon = ll[...,0],ll[...,1]
    v = 6378137. / np.sqrt(1.-ELLIPSOID*np.sin(lat)**2)
    return np.stack([v*np.cos(lat)*np.cos(lon), v*np.cos(lat)*np.sin(lon),
                     v*(1.-ELLIPSOID)*np.sin(lat)],axis=-1)


ECEF0 = ecef(ORIGIN)


def xy(latlon):
    """WGS84 geographic coordinates (lat,lon) → (north,east), at ellipsoid h=0."""
    return (ecef(latlon)-ECEF0) @ BASIS.T


def latlon(xy0):
    """Invert the same tangent projection without an approximate map scale."""
    xy0 = np.asarray(xy0,dtype=float)
    step = np.array([1./110956,1./90380])
    ll = ORIGIN + xy0*step
    for _ in range(4):
        ll += (xy0-xy(ll))*step
    return ll


def dist(a):
    return np.linalg.norm(a,axis=-1)


def unit(a):
    a = np.asarray(a)
    return a / np.maximum(1e-12,dist(a)[...,None])


def cumulative(points):
    return np.r_[0.,np.cumsum(dist(np.diff(points,axis=0)))]


def rotate(v):
    return np.stack([-v[...,1],v[...,0]],axis=-1)


def filehash(p, method='sha256'):
    with p.open('rb') as stream:
        return hashlib.file_digest(stream,method).hexdigest()


def write(path, content):
    blob = content.encode('utf8') if isinstance(content,str) else content
    path.parent.mkdir(exist_ok=True,parents=True)
    if path.exists() and path.read_bytes()==blob:
        return
    partial = path.with_suffix(path.suffix+'.part')
    partial.write_bytes(blob)
    partial.replace(path)


def encoded(value, pretty=False):
    return json.dumps(value,ensure_ascii=False,allow_nan=False,indent=2 if pretty else None,
                      separators=None if pretty else (',',':'))+'\n'


def gz(value):
    return gzip.compress(encoded(value).encode('utf8'),compresslevel=7,mtime=0)


def load_source():
    source = json.loads(gzip.decompress(SOURCE.read_bytes()))
    return source,{p['id']:p for p in source['ways']}
