"""Standalone survey download. The existing mobile game is a read-only input."""
from __future__ import annotations
import argparse
from io import BytesIO
from pathlib import Path
import json
import zipfile
import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import LineString
from common import ART, ROOT, RUNTIME, SOURCE, OSM, DEM_META, encoded, filehash, write, load_source, xy, dist, rotate
from survey import Survey, Median

STAGE=ROOT/'_work'/'MobileSurvey'
OUT=STAGE/'data'/'survey'
PROJECT=ROOT.parent
WEB=PROJECT/'web'/'data'
MAP_ARCHIVE=PROJECT/'docs'/'corridor'/'Map-data.zip'
ASSETS=('route.bin','edges.bin','walk.bin','cross.bin','curbs.bin','plan.json')


def encode_kerbs():
    rows=np.loadtxt(RUNTIME/'Curbs.tsv')
    a=rows[:,:2];b=rows[:,2:4];side=rows[:,4]
    delta=b-a;length=dist(delta)
    assert np.all(length>.003)
    normal=rotate(delta)/length[:,None]
    center=(a+b)*.5+normal*(.132*side)[:,None]
    theta=np.arctan2(delta[:,1],delta[:,0])
    # Exactly the dimensions used by the existing mobile OBB solver.
    walls=np.c_[center,theta,length+.022,np.full(len(a),.264)].astype('<f4')
    assert np.isfinite(walls).all()
    return walls


def map_layers(source,ways,road):
    layers=[[] for _ in range(6)]
    scan=cKDTree(road.center(road.s[::24]))
    candidates=[];lengths=[];groups=[]
    for rec in ways.values():
        tags=rec['tags']
        if 'highway' in tags:
            key=tags['highway']
            group=4 if key in ('primary','tertiary','secondary','trunk','motorway','primary_link',
                              'trunk_link') else 3 if key in ('unclassified','residential',
                              'service','living_street','busway') else 2
        elif 'building' in tags:
            group=0
        elif tags.get('waterway') or tags.get('natural')=='water':
            group=1
        elif tags.get('leisure') in ('park','garden') or tags.get('landuse') in (
                'grass','orchard','forest','greenfield','recreation_ground') or tags.get('natural')=='wood':
            group=5
        else:
            continue
        if len(rec['ll'])<2:
            continue
        candidates.append(rec['ll'])
        lengths.append(len(rec['ll']))
        groups.append(group)
    all_xy=xy(np.vstack(candidates))
    starts=np.r_[0,np.cumsum(lengths)]
    nearest=scan.query(all_xy,distance_upper_bound=790.)[0]
    for i,g in enumerate(groups):
        a,b=starts[i],starts[i+1]
        if np.min(nearest[a:b])>[232.,610.,330.,510.,720.,653.][g]:
            continue
        p=all_xy[a:b]
        if len(p)>3:
            p=np.asarray(LineString(p).simplify(.78 if g==0 else 1.61).coords)
        if len(p)<2 or dist(np.ptp(p,axis=0))<4.:
            continue
        layers[g].append(np.rint(p).astype(int).ravel().tolist())
    return layers


def info(road,layers,kerbs,route,cross):
    r=road;h=r.delta
    bounds=np.vstack([route[:,:2].min(0),route[:,:2].max(0)]).astype(float)
    center=bounds.mean(0);span=np.ptp(bounds,axis=0)
    return {'format':'tajrish.mobile.survey.v1','length':float(r.L),'samples':len(route),
        'periodicSegments':len(route)-1,'stepM':float(r.step),'returnShift':float(h),
        'south':float(Median.SB),'north':float(r.u_n),'openingHalfLength':9.,
        'crossingEast':float(r.east),'crossingNorth':float(r.north),
        'vanakEntry':float(r.vanak),'centerNE':center.round(5).tolist(),
        'spanNE':span.round(5).tolist(),'mapLayers':[len(layer) for layer in layers],
        'aiLanes':[-2.94,.13],
        'positions':[[17.,'Tajrish Square','میدان تجریش'],[159.,'Valiasr Street','خیابان ولیعصر'],
                     [581.,'The plane trees','چنارهای ولیعصر'],[729.08,'U-turn','دوربرگردان'],
                     [1030.,'Ferdows Garden','باغ فردوس'],[1996.,'Mahmoudiyeh','محمودیه'],
                     [2330.,'Parkway Bridge','پل پارک‌وی'],[3031.,'Modarres','مدرس'],
                     [3472.,'Jordan','جردن'],[5884.,'Mirdamad Bridge','پل میرداماد'],
                     [6708.,'Haghani','حقانی'],[float(r.vanak),'Vanak Square','میدان ونک'],
                     [7571.,'Mirdamad','میرداماد'],[8149.,'Zafar','ظفر'],
                     [8457.,'Niayesh','نیایش'],[9142.,'Mellat Park','بوستان ملت'],
                     [10110.,'Amaniyeh','امانیه'],[float(r.north),'Parkway','پارک‌وی'],
                     [2410.+h,'Ferdows Garden','باغ فردوس'],[2520.+h,'Cinema Museum','موزهٔ سینما'],
                     [3250.+h,'Shahrdari','شهرداری'],[3338.+h,'Tajrish Bazaar','بازار تجریش'],
                     [3400.+h,'Emamzadeh Saleh','امامزاده صالح'],[3456.+h,'The fountain','حوض میدان']],
        'contactWalls':len(kerbs),'apertureCapSegments':24,
        'tables':{'route.bin':'Float32 x 6. north, east, raised center Z, signed curvature, tangent north, tangent east',
                  'edges.bin':'Uint16 x 2. outside, inside in millimetres',
                  'walk.bin':'Float32 x 1. right footway height relative to center Z',
                  'cross.bin':'Int16 x 2. rightward lateral slope x 100000, camber scale x 10000',
                  'curbs.bin':'Float32 x 5. center X, center Y, yaw radians, full length, full width'},
        'archive':'geography.zip','attribution':OSM,'terrain':DEM_META['credit'],
        'assumptions':'Gameplay survey. Grade, widths, platform positions and street details are approximate. No real-world navigation.'}


def geography(web,archive,meta):
    base=web/'geography.zip'
    notice="""SECOND SUN · VALIASR SURVEY

Map data © OpenStreetMap contributors. Map database and derived geographic tables
available under the Open Database Licence 1.0.
https://www.openstreetmap.org/copyright
https://opendatacommons.org/licenses/odbl/1-0/
Source extract https://download.geofabrik.de/asia/iran.html

The original game map inputs are under Tajrish. The corridor database, geographic
tags, directions, restriction records, level crossings, coordinate definitions
and desktop reference alignment are under Corridor. Mobile contains the exact
optional browser route tables. Horizontal coordinates are metres north and east
of the common Tajrish tangent-plane origin. The height field is smoothed.
The 729 m opening is an invented turn in the game. Route movements, lane widths,
bridge elevations, two-lane traffic, station positions and artwork are gameplay
decisions. The optional desktop and phone study take the first exit at Vanak.
This data is unsuitable for real-world navigation.

"""+DEM_META['credit']+'\n'+DEM_META['source']+'\n'
    entries=[('README.txt',notice.encode('utf8'))]
    with zipfile.ZipFile(base) as source:
        for member in source.namelist():
            if member.endswith(('.json','.walk','.tsv','.txt','.csv','.geojson')):
                entries.append(('Tajrish/'+member,source.read(member)))
    with zipfile.ZipFile(archive) as source:
        for member in source.namelist():
            if not member.startswith('fonts/'):
                entries.append(('Corridor/'+member,source.read(member)))
    for name in ASSETS:
        entries.append(('Mobile/'+name,(OUT/name).read_bytes()))
    entries.append(('Mobile/meta.json',encoded(meta,True).encode('utf8')))
    buf=BytesIO()
    with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as dest:
        for key,blob in entries:
            header=zipfile.ZipInfo(key,date_time=(2026,12,13,21,20,58))
            header.compress_type=zipfile.ZIP_DEFLATED
            dest.writestr(header,blob)
    write(OUT/'geography.zip',buf.getvalue())
    write(OUT/'NOTICE.txt',notice)


def build(web=WEB,archive=MAP_ARCHIVE):
    r=Survey();s=r.s
    p=r.pos(s)
    route=np.c_[p,r.kappa(s),r.tangent(s)].astype('<f4')
    route[-1]=route[0]
    edges=np.rint(1000.*np.stack((r.outside(s),r.inside(s)),axis=1)).astype('<u2')
    walk=(r.pos(s,7.57,.116,True)[:,2]-p[:,2]).astype('<f4')
    g=(r.grade(r.xy(s,4.48))-r.grade(r.xy(s,-4.48)))/8.96
    q=np.rint(np.c_[g*1.e5,r.flatness(s)*1.e4])
    assert np.abs(q).max()<=32767.
    cross=q.astype('<i2')
    kerbs=encode_kerbs()
    for name,arr in [('route',route),('edges',edges),('walk',walk),('cross',cross),('curbs',kerbs)]:
        assert np.isfinite(arr).all()
        write(OUT/(name+'.bin'),arr.tobytes())
    source,ways=load_source()
    layers=map_layers(source,ways,r)
    write(OUT/'plan.json',encoded(layers))
    meta=info(r,layers,kerbs,route,cross)
    meta['sha256']={n:filehash(OUT/n) for n in ASSETS}
    write(OUT/'meta.json',encoded(meta,True))
    geography(web,archive,meta)
    print('Survey phone',len(route),'stations,',len(kerbs),'wall bodies, layers',meta['mapLayers'],flush=True)
    print('Route assets',sum((OUT/k).stat().st_size for k in ASSETS),'bytes, offline geography',
          (OUT/'geography.zip').stat().st_size,'bytes',flush=True)
    return meta


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--web',type=Path,default=WEB)
    parser.add_argument('--archive',type=Path,default=MAP_ARCHIVE)
    build(**vars(parser.parse_args()))
