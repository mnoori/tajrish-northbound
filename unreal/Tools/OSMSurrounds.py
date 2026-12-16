"""Fetch a small, public read-only geometry extract once. No credentials or game data."""
import urllib.parse, urllib.request,json,datetime,pathlib
target=pathlib.Path(__file__).resolve().parents[1]/'Art/Map/Surrounds.json'
query='[out:json][timeout:55][bbox:35.8014,51.4170,35.81345,51.43545];(way["building"];way["highway"];way["leisure"="park"];way["natural"="wood"];way["landuse"="forest"];way["waterway"="river"];);out geom;'
host='https://overpass-api.de/api/interpreter'
def fetch():
    req=urllib.request.Request(host+'?'+urllib.parse.urlencode(dict(data=query)),headers={'User-Agent':'Tajrish-Realtime/0.8 single public geometry extract'})
    with urllib.request.urlopen(req,timeout=88) as src:
        data=json.load(src)
    if data.get('remark'):raise RuntimeError(data['remark'])
    output=[]
    for w in data['elements']:
        if w['type']!='way':continue
        p=[[q['lat'],q['lon']] for q in w['geometry'] if q]
        t={k:v for k,v in w['tags'].items() if k in ('building','highway','lanes','height','building:levels','leisure','landuse','natural','waterway','oneway')}
        if 'building' in t:t['building']='yes'
        output.append([w['id'],p,t])
    assert len(output)>400
    obj=dict(attribution='© OpenStreetMap contributors',license='ODbL 1.0',terms='https://www.openstreetmap.org/copyright',source=host,query=query,accessedUTC=str(datetime.datetime.now(datetime.timezone.utc)),ways=output)
    target.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),encoding='utf8')
if __name__=='__main__':
    if not target.is_file():fetch()
    print(len(json.loads(target.read_text(encoding='utf8'))['ways']))
