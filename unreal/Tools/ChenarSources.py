"""Archive the selected public CC recordings and their attribution data.

Authoring only. The game ships mixed PCM masters. It never contacts these sites.
Use only links identified by each author on the recording page, no credentials.
"""
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
import hashlib,html,json,re,subprocess,sys
from urllib.parse import urlparse,urljoin
import requests

archive=Path(__file__).resolve().parents[1]/'Art'/'Chenar'/'Sources'
zero='https://creativecommons.org/publicdomain/zero/1.0/'
by3='https://creativecommons.org/licenses/by/3.0/'
by4='https://creativecommons.org/licenses/by/4.0/'
catalog={
    'setar':('sonsbcnintercultural','256120',by3),
    'kamancheh':('mrsjones','365184',zero),
    'daf5':('ajneye','17884',zero),
    'daf':('ajneye','17888',zero),
    'tehran':('Vahid_mb','348001',zero),
    'rain':('morsine','607070',zero),
    'tombak':('sonsbcnintercultural','256123',by3),
    'bowed':('soundscatter','556574',zero),
    'mahur':('bisa-persian-tar-loops','4',by4),
    'segah':('bisa-persian-tar-loops','1',by4),
    'tork':('bisa-persian-tar-loops','3',by4),
    'shur_notes':('bisa-persian-tar-oneshots-scale','5',by4),
    'mahur_notes':('bisa-persian-tar-oneshots-scale','2',by4),
    'segah_notes':('bisa-persian-tar-oneshots-scale','4',by4),
}
def get(key):
    artist,num,lic=catalog[key]
    record=archive/(key+'.json')
    if record.exists():
        info=json.loads(record.read_text(encoding='utf8'))
        if (archive/info['file']).is_file() and hashlib.sha256((archive/info['file']).read_bytes()).hexdigest()==info['sha256']:
            print('Intact',key,flush=True);return
        raise ValueError('Check modified take '+key)
    b=artist.startswith('bisa-')
    page=f'https://remix.berklee.edu/{artist}/{num}/' if b else f'https://freesound.org/people/{artist}/sounds/{num}/'
    r=requests.get(page,timeout=22);r.raise_for_status()
    text=r.content.decode('utf8')
    if b:
        if 'under a CC BY license' not in text:raise ValueError(key+' change in rights')
        title=html.unescape(re.search(r'<h1><a.*?>([^<]+)</a>',text)[1])
        artist='Berklee Intersectional Soundbox Archive. Erfan Hessampour, tar. Yangyang Hua, engineer. Shuyi Xiong, editor.'
        # CC BY audio published in the public player. Store the original AAC
        # bitstream to avoid an extra generation of lossy encoding.
        link=re.search(r"init_jwplayer\('([^']+\.m3u8)'",text)[1]
    else:
        if lic[6:] not in text:raise ValueError(key+' change in rights')
        title=html.unescape(re.search(r'property="og:audio:title" content="(.*?)"',text)[1])
        link=html.unescape(re.search(r'data-static-file-url="([^"]+)"',text)[1])
    if b:
        if not link.startswith('https://s3.amazonaws.com/bepress-streaming-outbox-production/article_files/'):raise ValueError(link)
        def read(url):
            r=requests.get(url,timeout=45)
            r.raise_for_status()
            return r.content
        def files(url,ext):
            manifest=read(url).decode('utf8')
            if '#EXT-X-KEY' in manifest or not manifest.startswith('#EXTM3U'):raise ValueError('Unexpected media format')
            items=[name.strip() for name in manifest.splitlines() if name.strip() and not name.startswith('#')]
            if not items or not all(re.fullmatch(r'[0-9a-zA-Z_]+[.]'+ext,name) for name in items):raise ValueError('Inspect license page')
            return [urljoin(url,name) for name in items]
        content=b''.join(read(segment) for segment in files(files(link,'m3u8')[0],'aac'))
        ext='aac'
    else:
        if urlparse(link).hostname!='cdn.freesound.org':raise ValueError('Review file URL')
        download=requests.get(link,timeout=60)
        download.raise_for_status()
        content=download.content
        ext='mp3'
    if len(content)<4000 or content[:1]==b'<':raise ValueError(key+' unavailable')
    path=archive/(key+'.'+ext)
    path.write_bytes(content)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,duration,sample_rate,channels','-of','json',str(path)]))
    if len(probe['streams'])!=1:raise ValueError(key+' check stream count')
    info=dict(title=title,credit=artist,source=page,license=lic,audio=link,access=datetime.now(timezone.utc).isoformat(),
              file=path.name,sha256=hashlib.sha256(content).hexdigest(),format=probe['streams'][0])
    if b:info['licenseVersionSource']='https://remix.berklee.edu/bisa/'
    record.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('Received',key,title,info['format'],flush=True)

if __name__=='__main__':
    archive.mkdir(parents=True,exist_ok=True)
    errors=[]
    def check(key):
        try:get(key)
        except Exception as error:
            print('Check',key,error,flush=True)
            errors.append(key)
    with ThreadPoolExecutor(max_workers=2) as workers:
        list(workers.map(check,sys.argv[1:] or catalog))
    if errors:sys.exit('Unresolved: '+', '.join(errors))
