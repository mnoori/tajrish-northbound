"""Fetch only verified tensors for the studio's local Persian performance experiments.
All voices are fictional. No external reference speakers. No recorded source audio is downloaded.
"""
from pathlib import Path
import json,hashlib,urllib.request,time,os,concurrent.futures
cache=Path(os.environ['LOCALAPPDATA'])/'Tajrish'/'Work'/'localdub'
cache.mkdir(parents=True,exist_ok=True)
BASE='https://huggingface.co/'
remote=[
('ResembleAI/chatterbox','5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18',('ve.safetensors','s3gen.safetensors','grapheme_mtl_merged_expanded_v1.json','Cangjie5_TC.json')),
('ramin-mahmoodi/Chatterbox-Persian-Expressive','db2ce3243b6e93af0b3e44bda1287cb530731a24',('t3_fa_expressive.safetensors','LICENSE','README.md'))]
def get(d):
    repo,sha,meta=d
    path=meta['rfilename'];dst=cache/path;tmp=cache/(path+'.part')
    url=BASE+repo+'/resolve/'+sha+'/'+path
    def check(p):
        if not p.exists() or p.stat().st_size!=meta['size']:return False
        if 'lfs' not in meta:
            return hashlib.sha1(b'blob '+str(meta['size']).encode()+b'\0'+p.read_bytes()).hexdigest()==meta['blobId']
        with p.open('rb') as f:
            h=hashlib.file_digest(f,'sha256').hexdigest()
        return h==meta['lfs']['sha256']
    if check(dst):return
    for i in range(5):
        try:
            n=tmp.stat().st_size if tmp.is_file() else 0
            headers={'User-Agent':'TajrishStudio/1.1'}
            if n>0:headers['Range']=f'bytes={n}-'
            with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=95) as r:
                if r.status!=206:n=0
                print('Receiving',path,r.status,n,flush=True)
                last=n
                with tmp.open('ab' if n else 'wb') as out:
                    while data:=r.read(2**20):
                        out.write(data);n+=len(data)
                        if n>last+2**28:
                            print(path,round(n/1e6),'MB',flush=True)
                            last=n
            if not check(tmp):
                if tmp.stat().st_size>=meta['size']:tmp.unlink()
                raise ValueError('tensor or document failed sha check')
            tmp.replace(dst)
            print('Verified',path,flush=True);return
        except Exception as exc:
            print('Will retry',path,str(exc)[:90],flush=True)
            if i==4:raise
            time.sleep(i+1)
def main():
    requests=[]
    for repo,sha,files in remote:
        with urllib.request.urlopen(BASE+'api/models/'+repo+'/revision/'+sha+'?blobs=true',timeout=24) as r:info=json.load(r)
        assert info['sha']==sha and info['cardData'].get('license')=='mit'
        for file in files:
            meta=next(i for i in info['siblings'] if i['rfilename']==file)
            requests.append([repo,sha,meta])
    with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(get,requests))
    (cache/'origin.json').write_text(json.dumps(requests,indent=2))
if __name__=='__main__':main()
