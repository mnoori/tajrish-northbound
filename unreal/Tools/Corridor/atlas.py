"""Build one offline HTML atlas with a compact, attributed data download."""
from __future__ import annotations
import argparse
import base64
import json
from pathlib import Path
import zipfile

import contourpy
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
import shapely
from shapely.geometry import LineString
from common import (ROOT,HERE,ART,RUNTIME,DEM,DEM_META,SOURCE,
                    load_source,xy,latlon,filehash,encoded,write)

DEFAULT = ROOT.parent/'docs'/'corridor'
COLORS = ('major','secondary','local','bus','park','water','foot')


def context(ways):
    out={k:[] for k in COLORS}
    for rec in ways.values():
        t=rec['tags']
        road=t.get('highway')
        kind=None
        if road in ('motorway','trunk','primary','trunk_link','motorway_link'):
            kind='major'
        elif road in ('secondary','tertiary','primary_link','secondary_link'):
            kind='secondary'
        elif road=='busway':
            kind='bus'
        elif road in ('residential','unclassified','living_street','service'):
            kind='local'
        elif road in ('footway','steps','pedestrian','path'):
            kind='foot'
        elif t.get('natural')=='water' or t.get('waterway') in ('river','stream'):
            kind='water'
        elif t.get('leisure') in ('park','garden') or t.get('landuse') in ('orchard','forest','recreation_ground') or t.get('natural')=='wood':
            kind='park'
        if not kind:
            continue
        q=xy(rec['ll'])
        if len(q)<2 or (kind=='park' and len(q)<4):
            continue
        path=LineString(q)
        if path.length<10:
            continue
        out[kind].append(np.rint(np.asarray(path.simplify(1.2).coords)).astype(int).ravel().tolist())
    # Geographic contours extend past the detailed OSM rectangle so a zoomed
    # out view retains the actual landform. Neither layer uses remote tiles.
    n=np.arange(-9600.,4350.,48.)
    e=np.arange(-10800.,9000.,48.)
    mesh=np.stack(np.meshgrid(n,e,indexing='ij'),axis=-1)
    ll=latlon(mesh)
    rc=np.stack([(36.-ll[...,0])*3600,(ll[...,1]-51.)*3600])
    with Image.open(DEM) as raster:
        z=map_coordinates(np.asarray(raster),rc,order=1,mode='nearest')
    z=gaussian_filter(z,sigma=2.1)
    cg=contourpy.contour_generator(x=e,y=n,z=z)
    out['contour']=[]
    for elevation in np.arange(1150.,2321.,15.):
        for q in cg.lines(elevation):
            if len(q)<7:
                continue
            points=np.asarray(LineString(q[:,::-1]).simplify(14.).coords)
            out['contour'].append(np.rint(points).astype(int).ravel().tolist())
    return out


def scene_layers(ways):
    checks=json.loads((ART/'drive-checks.json').read_text(encoding='utf8'))
    scene=json.loads((ART/'scene.json').read_text(encoding='utf8'))
    baked=json.loads((ART/'scene-checks.json').read_text(encoding='utf8'))
    assert checks['roadSHA256']==filehash(RUNTIME/'Survey.road')==scene['contactSHA256']
    assert baked['surveySHA256']==filehash(RUNTIME/'Survey.plan')
    assert baked['manifestSHA256']==filehash(RUNTIME/'Bake.txt')
    assert not checks['missingCenter'] and all(not lane['misses'] for lane in checks['lanes'])
    assert not baked['possibleObstacleIntrusions'] and not baked['possibleVehicleIntrusions']
    # At street zooms, display actual curb lines and opening end caps. Retain
    # separate polylines across a break, including all signal approaches.
    q=np.loadtxt(RUNTIME/'Curbs.tsv')
    breaks=np.flatnonzero(np.max(np.abs(q[:-1,2:4]-q[1:,:2]),axis=1)>.0001)+1
    outlines=[]
    for subset in np.split(q,breaks):
        p=np.vstack([subset[:,:2],subset[-1,2:4]])
        path=LineString(p).simplify(.033)
        outlines.append(np.asarray(path.coords).round(3).ravel().tolist())
    bridges=[]
    for key in (153259299,499592133,153259300,816546285,57832176,57832187,
                153259442,58765442,379524709):
        p=xy(ways[key]['ll'])
        width=2.57 if ways[key]['tags']['highway']=='footway' else 7.66 if key in (57832176,57832187) else 10.86
        bridges.append([p.round(2).ravel().tolist(),width])
    return {'curbs':outlines,'decks':bridges,'wheels':sum(lane['wheels'] for lane in checks['lanes']),
            'clearance':min(lane['bodyToCurbM'] for lane in checks['lanes']),
            'radius':min(lane['rearRadiusM'] for lane in checks['lanes']),
            'sites':len(scene['platforms']),'buildings':scene['sourceBuildings'],
            'observedHeights':scene['sourceBuildingsWithHeightOrLevelTag'],
            'stationCount':checks['stationCount'],'contact':scene['contactTriangles']}


def atlas_data():
    source,ways=load_source()
    graph=json.loads((RUNTIME/'graph.json').read_text(encoding='utf8'))
    checks=json.loads((ART/'checks.json').read_text(encoding='utf8'))
    meta=json.loads((ART/'streets.json').read_text(encoding='utf8'))
    assert graph['profilesSHA256']==filehash(RUNTIME/'profiles.bin')
    matrix=np.fromfile(RUNTIME/'profiles.bin','<f4').reshape(-1,len(graph['columns']))
    node_pos={n['id']:xy(n['ll']) for n in source['nodes']}
    edges={}
    for name,edge in graph['edges'].items():
        i=edge['startRow']
        p=matrix[i:i+edge['rows'],:4].astype(float)
        step=max(1,int(4./(p[1,0]-p[0,0])))
        if edge['lengthM']<50.:
            step=1
        ids=np.unique(np.r_[np.arange(0,len(p),step),len(p)-1])
        edges[name]={'p':p[ids].round(2).tolist(),'status':edge['status'],'names':edge['names'],
                     'len':round(edge['lengthM'],3),
                     'ascent':float(np.maximum(np.diff(p[:,3]),0.).sum()),
                     'peak':float(np.abs(matrix[i:i+edge['rows'],7]).max())}
    points=[]
    def mark(key,seg,s,en,fa,rank=5,side=1):
        if isinstance(s,tuple):
            q=node_pos[s[0]]
            s=LineString(np.asarray(edges[seg]['p'])[:,1:3]).project(shapely.Point(q))
        points.append([key,seg,round(s,1),en,fa,rank,side])
    mark('taj','start',0.,'Tajrish Square','میدان تجریش',0,1)
    mark('cross','thru-s',5.55,'U-turn','دوربرگردان',3,-1)
    mark('turn','early-return',8.38,'U-turn','دوربرگردان',1,-1)
    mark('turn-n','turn-south',8.38,'U-turn','دوربرگردان',1,-1)
    mark('garden','gardens',291.,'Ferdows Garden','باغ فردوس',2,1)
    mark('pesyan','gardens',454.,'Pesyan','پسیان',7,-1)
    mark('cresc','crescent',133.5,'Crescent','هلال',1,-1)
    mark('mahmoud','down',(3876061400,),'Mahmoudiyeh','محمودیه',6,-1)
    mark('pw','down',818.,'Parkway','پارک‌وی',0,-1)
    mark('idea','return',9.76,'Proposed return','بازگشت پیشنهادی',1,1)
    mark('jordan','east',1092.,'Jordan','جردن',2,1)
    mark('mod','east',651.,'Modarres','مدرس',4,1)
    mark('haq','east',4327.,'Haghani','حقانی',4,1)
    mark('vanak','entry',7.7,'Vanak Square','میدان ونک',0,-1)
    mark('mir','north',(14017483795,),'Mirdamad','میرداماد',3,-1)
    mark('zaf','north',(14017483793,),'Zafar','ظفر',6,-1)
    mark('niayesh','north',(14017483792,),'Niayesh','نیایش',4,-1)
    mark('park','north',(14017483789,),'Mellat Park','پارک ملت',1,-1)
    mark('aman','north',(3876061407,),'Amaniyeh','امانیه',4,-1)
    mark('museum','museum',720.,'Cinema Museum','موزه سینما',6,1)
    mark('home','home',432.,'Valiasr','ولیعصر',5,1)
    mark('square','square',110.,'Tajrish','تجریش',7,-1)
    return {'map':context(ways),'roads':edges,'routes':graph['routes'],'stops':points,
            'checks':checks,'date':graph['survey'][:10],
            'bridges':[[q['atXY'],q['kind']] for q in meta['gradeSeparation']],
            'model':scene_layers(ways),'datum':DEM_META['datum'],
            'hash':graph['sourceSHA256'],'dem':DEM_META['credit']}


def geojson(data):
    """WGS84 coordinate order for interchange. No navigation or timing claims."""
    features=[]
    for key,road in data['roads'].items():
        p=np.asarray(road['p'])
        line=latlon(p[:,1:3])[:,::-1]
        features.append({'type':'Feature','id':key,
            'properties':{'edge':key,'status':road['status'],'name':road['names'][0],
                          'name_fa':road['names'][1],'length_m':road['len'],
                          'survey_loop':key in data['routes']['vanak']['path']},
            'geometry':{'type':'LineString','coordinates':line.round(8).tolist()}})
    for key,edge,s,en,fa,rank,side in data['stops']:
        p=np.asarray(data['roads'][edge]['p'])
        mid=np.array([np.interp(s,p[:,0],p[:,j]) for j in (1,2)])
        lonlat=latlon(mid)[::-1].round(8).tolist()
        features.append({'type':'Feature','id':'stop-'+key,
            'properties':{'edge':edge,'name':en,'name_fa':fa,'station_m':s},
            'geometry':{'type':'Point','coordinates':lonlat}})
    return encoded({'type':'FeatureCollection','name':'Second Sun | Valiasr game study',
                    'attribution':'© OpenStreetMap contributors, ODbL 1.0','features':features})


def archive(dest,payload):
    files=[SOURCE,ART/'streets.json',ART/'survey.json',ART/'checks.json',ART/'registration.json',
           RUNTIME/'graph.json',RUNTIME/'profiles.bin',RUNTIME/'Survey.tsv',RUNTIME/'Survey.txt',
           RUNTIME/'Curbs.tsv',RUNTIME/'Bays.tsv',ART/'drive-checks.json',
           ART/'scene.json',ART/'scene-checks.json',ROOT/'Art'/'Map'/'Dem.json']
    notice="""Second Sun | Geographic study of northern Tehran

Map data © OpenStreetMap contributors, licensed under the Open Database Licence 1.0.
https://www.openstreetmap.org/copyright
https://opendatacommons.org/licenses/odbl/1-0/
The accompanying geographic database and fitted geographic tables are offered under ODbL 1.0.
Source https://download.geofabrik.de/asia/iran.html
The original OSM node and way coordinates in tehran.osm.json.gz are latitude, longitude.
The derived profiles use local metres north, east, up. The graph gives each edge's row
offset, shape and orientation. Missing lane counts have null values. The scene metadata
separates fitted source geometry from game design. Survey.tsv represents the optional
desktop loop. The game reads the fitted loop and its contact surface independently of
the source graph. Drive checks use the exported mesh before packaging.
Valiasr.geojson contains longitude and latitude in the standard WGS84 order, with
sampled game paths and label anchors for use in a GIS. It is simplified for display.
For the exact graph sample values read profiles.bin using graph.json.
The turn at 729 m and the Crescent return are designed game features. Sign placement,
widths, road grades, bridge clearances and movement choices are design assumptions.
This game study is unsuitable for real-world navigation.

"""+DEM_META['credit']+'\n'+DEM_META['source']+'\n'
    fonts=ROOT/'Art'/'Fonts'
    members=[('README.txt',notice.encode('utf8')),('Valiasr.geojson',geojson(payload).encode('utf8'))]
    for f in files:
        members.append((f.name,f.read_bytes()))
    for f in ('manrope-OFL.txt','barlowcondensed-OFL.txt','vazirmatn-OFL.txt'):
        members.append(('fonts/'+f,(fonts/f).read_bytes()))
    from io import BytesIO
    buf=BytesIO()
    with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as archive:
        for name,blob in members:
            header=zipfile.ZipInfo(name,date_time=(2026,12,13,21,20,58))
            header.compress_type=zipfile.ZIP_DEFLATED
            archive.writestr(header,blob)
    write(dest/'Map-data.zip',buf.getvalue())


def main(dest):
    dest=Path(dest)
    dest.mkdir(parents=True,exist_ok=True)
    payload=atlas_data()
    template=(HERE/'atlas.html').read_text(encoding='utf8')
    for tag,font in [('MANROPE','Manrope[wght].ttf'),('BARLOW','BarlowCondensed-Black.ttf'),('VAZIR','Vazirmatn[wght].ttf')]:
        text=base64.b64encode((ROOT/'Art'/'Fonts'/font).read_bytes()).decode('ascii')
        template=template.replace('__'+tag+'__',text)
    html=template.replace('__ATLAS__',encoded(payload).replace('</','<\\/'))
    write(dest/'index.html',html)
    archive(dest,payload)
    print('Atlas',dest,len(html),'characters. Map layers',
          {k:len(v) for k,v in payload['map'].items()})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=DEFAULT)
    main(parser.parse_args().out)
