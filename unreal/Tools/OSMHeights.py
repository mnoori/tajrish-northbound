"""Extract reusable public street, water, green and roof outlines.
The source is the public Geofabrik OSM extract without contributor metadata.
Never feed this data to a live service. The game uses the local derived files.
"""
import datetime,hashlib,json,os,sys
from pathlib import Path
import osmium
root=Path(__file__).resolve().parents[1]
pbf=Path(sys.argv[1]) if len(sys.argv)>1 else Path(os.getenv('LOCALAPPDATA'))/'Tajrish/Work/iran.osm.pbf'
host='https://download.geofabrik.de/asia/iran-latest.osm.pbf'
folders=root/'Art/Map'
bounds={'Heights':(35.8103,51.3975,35.83675,51.4615),'Valiasr':(35.7826,51.3971,35.8109,51.4361)}
keys=['building','highway','landuse','natural','leisure','waterway','bridge','tunnel']
public=['height','building:levels','roof:shape','roof:height','roof:levels','building:colour','roof:colour','building:material','lanes','oneway','junction','surface','sidewalk','lit','maxspeed','layer']
def include(lat,lon,key):
    s,w,n,e=bounds[key]
    return s<=lat<=n and w<=lon<=e
def extract():
    stamp=pbf.with_name(pbf.name+'.md5').read_text().strip().lower()
    with pbf.open('rb') as file:
        assert hashlib.file_digest(file,'md5').hexdigest()==stamp
    q=osmium.FileProcessor(str(pbf)).with_locations('flex_mem').with_filter(osmium.filter.EntityFilter(osmium.osm.WAY)).with_filter(osmium.filter.KeyFilter(*keys))
    ways={k:[] for k in bounds}
    for a in q:
        if len(a.nodes)<2 or not a.nodes[0].location.valid():continue
        first=a.nodes[0]
        if not 35.779<=first.lat<=35.84 or not 51.39<=first.lon<=51.466:continue
        b=a.tags
        if 'building' in b or 'highway' in b or 'waterway' in b or b.get('leisure') in ('park','garden','playground','pitch') or b.get('landuse') in ('forest','grass','garden','orchard','recreation_ground') or b.get('natural') in ('wood','tree_row','grassland','shrubbery','water'):pass
        else:continue
        region=[k for k in bounds if any(include(n.lat,n.lon,k) for n in a.nodes if n.location.valid())]
        if not region:continue
        pts=[[round(n.lat,7),round(n.lon,7)] for n in a.nodes if n.location.valid()]
        if len(pts)<2:continue
        tags={k:b[k] for k in keys+public if k in b}
        if 'building' in tags:tags['building']='yes'
        if 'highway' in tags:
            for k in ('name','name:fa','name:en'):
                if k in b:tags[k]=b[k]
        for k in region:ways[k].append((a.id,pts,tags))
    for name,records in ways.items():
        assert len(records)>400
        source=dict(attribution='© OpenStreetMap contributors',license='ODbL 1.0',terms='https://www.openstreetmap.org/copyright',source=host,md5=stamp,area=bounds[name],processedUTC=str(datetime.datetime.now(datetime.timezone.utc)),ways=records)
        (folders/(name+'.json')).write_text(json.dumps(source,ensure_ascii=False,separators=(',',':')),encoding='utf8')
        n=sum('building'in t for _,p,t in records)
        h=sum('height'in t or 'building:levels'in t for _,p,t in records if 'building'in t)
        print(name,len(records),'ways',n,'buildings',h,'known heights or levels')
if __name__=='__main__':extract()
