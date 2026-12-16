"""Fetch and verify the two optional real sky light probes. No online traffic in the build."""
from Surfaces import root,fetch,get_file
import json
def fetch_sky(key,slug):
    info=json.loads(fetch('https://api.polyhaven.com/info/'+slug))
    item=json.loads(fetch('https://api.polyhaven.com/files/'+slug))['hdri']['4k']['hdr']
    get_file(item,root/(key+'.hdr'))
    print(key,slug,flush=True)
    return dict(source='https://polyhaven.com/a/'+slug,authors=list(info['authors']),license='CC0-1.0',file=key+'.hdr',url=item['url'],md5=item['md5'])
if __name__=='__main__':
    records=[fetch_sky('Clouds','kloofendal_48d_partly_cloudy_puresky'),fetch_sky('Twilight','belfast_sunset_puresky')]
    p=root/'sky.json'
    old=[a for a in json.loads(p.read_text(encoding='utf8')) if not any(a['file']==r['file'] for r in records)]
    p.write_text(json.dumps(old+records,indent=2,ensure_ascii=False),encoding='utf8')
