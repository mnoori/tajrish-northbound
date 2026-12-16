"""Small reference rectangle for the streets directly around the Tajrish loop.
Keep the OpenStreetMap subset available on its own under the ODbL in Art/Map.
"""
from pathlib import Path
import urllib.request, json, time, datetime
base=Path(__file__).resolve().parents[1]
path=base/'Art'/'Map'/'StreetPlan.json'
url='https://api.openstreetmap.org/api/0.6/map.json?bbox=51.4211,35.80485,51.43245,35.80933'
if not path.exists():
    q=urllib.request.Request(url,headers={'User-Agent':'Tajrish-Realtime/0.7 local architecture reference for city simulation'})
    with urllib.request.urlopen(q,timeout=55) as r:elements=json.load(r)['elements']
    exclude={'military','police','prison','bunker','embassy','school','hospital','clinic','government'}
    keys={'building','building:levels','height','roof:shape','building:material','building:colour','amenity','landuse','highway','natural','place','waterway','shop','public_transport','barrier','bridge','tunnel','leisure','railway','name','name:en','tourism','religion','historic','man_made','junction','foot','oneway','lanes','lit','layer'}
    ways=[];points=[]
    for e in elements:
        t=e.get('tags',{})
        tags={k:v for k,v in t.items() if k in keys}
        if not tags or any(v in exclude for v in tags.values()):continue
        if e['type']=='way':
            if any(k in tags for k in ('highway','building','building:levels','waterway','leisure','natural','landuse','amenity','shop','barrier','tourism','junction','place')):
                ways.append([e['id'],e['nodes'],tags])
        if e['type']=='node' and any(k in tags for k in ('highway','public_transport','shop','leisure','historic','tourism','natural','religion')):
            points.append([e['id'],tags])
    wanted={j for i,n,t in ways for j in n}|{i for i,t in points}
    nodes={str(e['id']):[e['lat'],e['lon']] for e in elements if e['type']=='node' and e['id'] in wanted}
    data=dict(attribution='© OpenStreetMap contributors',license='ODbL 1.0',terms='https://www.openstreetmap.org/copyright',source=url,accessedUTC=str(datetime.datetime.now(datetime.timezone.utc)),nodes=nodes,ways=ways,points=points)
    path.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
else:data=json.loads(path.read_text(encoding='utf8'))
print(len(data['nodes']),len(data['ways']),len(data['points']))
