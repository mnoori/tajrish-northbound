"""Local speech tools. Never send lines, recordings, or user information to a remote service."""
from Surfaces import fetch
from pathlib import Path
import os,hashlib,json,concurrent.futures
here=Path(__file__).resolve().parents[1]
local=Path(os.environ.get('LOCALAPPDATA',here/'_work'))/'Tajrish'/'Work'/'speech'
name='alifthi/persian-TTS'
url='https://huggingface.co/'
def setup():
    local.mkdir(parents=True,exist_ok=True)
    meta=json.loads(fetch(url+'api/models/'+name+'?blobs=true'))
    sha=meta['sha']
    assert meta['cardData']['license']=='cc-by-4.0',meta['cardData']
    def store(s):
        n=s['rfilename']
        if n not in ('onnx/model.onnx','onnx/model.onnx.json','speakers.json','README.md','symbols.json'):return
        out=local/Path(n).name
        raw=out.read_bytes() if out.exists() else fetch(url+name+'/resolve/'+sha+'/'+n)
        if 'lfs' in s:
            assert hashlib.sha256(raw).hexdigest()==s['lfs']['sha256']
        else:
            assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==s['blobId']
        out.write_bytes(raw)
        print(n,len(raw),flush=True)
    with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(store,meta['siblings']))
    (local/'origin.json').write_text(json.dumps(dict(source=url+name,sha=sha,license='CC-BY-4.0',author='Ali Fathi')))
    print((local/'speakers.json').read_text())
if __name__=='__main__':setup()
