"""Download a deliberately small set of Poly Haven CC0 materials with dimensions and credits."""
from pathlib import Path
import json,urllib.request,hashlib,time
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parents[1]/"Art"/"Scans"
root.mkdir(exist_ok=True,parents=True)
def fetch(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'TajrishStudio/1.0 (OfflineArtDevelopment)'}),timeout=35) as r:
                return r.read()
        except Exception:
            if i==3: raise
            time.sleep(1+i)
def get_file(item,dest):
    if dest.exists() and hashlib.md5(dest.read_bytes()).hexdigest()==item['md5']:return
    assert item['url'].startswith(('https://dl.polyhaven.org/','https://dl.polyhaven.com/'))
    data=fetch(item['url'])
    assert hashlib.md5(data).hexdigest()==item['md5']
    dest.write_bytes(data)
selection={'Road':'asphalt_02','Tar':'road_damaged_clean','Bark':'bark_platanus','Walk':'pavement_03','Pavers':'concrete_pavement_02','Cement':'brushed_concrete','Dust':'concrete_floor_worn_02','Brick':'red_bricks_04','Ochre':'brick_wall_13','Stone':'marble_tiles','Stucco':'white_plaster_02','Facade':'concrete_tile_facade','Soil':'brown_mud_leaves_01','Leather':'leather_white','Wood':'wood_table','Shutter':'rusty_metal_shutter','Plaster':'concrete_layers_02','Hills':'rocky_terrain_02','Bed':'leafy_grass','Verge':'grass_ground'}
# Cloth scans carry real-world pitch so a trouser weave and a sweater
# knit at the same distance do not collapse to the same grain.
textiles={'Twill':'denim_fabric_03','Summer':'rough_linen','Marl':'poly_wool_herringbone',
    'Nap':'scuba_suede','Loop':'knitted_fleece','Pique':'waffle_pique_cotton','Jersey':'cotton_jersey'}
selection.update(textiles)
def pull(k):
    res='2k' if k in {'Road','Walk','Bark','Brick','Bed','Verge'} else '1k'
    slug=selection[k]
    links=json.loads(fetch('https://api.polyhaven.com/files/'+slug))
    info=tex[slug]
    maps={}
    for src,m in [('Diffuse','D'),('nor_dx','N'),('arm','A')]:
        record=links[src][res]
        fmt='jpg' if 'jpg' in record else 'png'
        item=record[fmt]
        name=k+'_'+m+'.'+fmt
        get_file(item,root/name)
        maps[m]=dict(file=name,url=item['url'],md5=item['md5'])
    print(k,slug,res,flush=True)
    return dict(name=k,source='https://polyhaven.com/a/'+slug,authors=list(info['authors']),license='CC0-1.0',meters=[round(i/1000.,3) for i in info['dimensions']],maps=maps)
if __name__=='__main__':
    tex=json.loads(fetch('https://api.polyhaven.com/assets?t=textures'))
    import sys
    focus=textiles if 'cloth' in sys.argv else selection
    with ThreadPoolExecutor(3) as t: records=list(t.map(pull,focus))
    previous=json.loads((root/'source.json').read_text(encoding='utf8')) if (root/'source.json').exists() else {}
    previous.update({i['name']:i for i in records})
    (root/'source.json').write_text(json.dumps(previous,indent=2,ensure_ascii=False),encoding='utf8')
