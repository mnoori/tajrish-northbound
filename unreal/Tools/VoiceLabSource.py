"""Source new, independent Persian voices for offline auditions. Data-only with pinned commits."""
import DialogueSource as downloads
from DialogueSource import cache,BASE,json,urllib,concurrent,Path
candidates=[
('snac','hubertsiuzdak/snac_24khz','d73ad176a12188fcf4f360ba3bf2c2fbbe8f58ec','mit',['pytorch_model.bin','config.json','README.md']),
('aava','KEYHAN-A/aava-tts-persian-3b','f4ae95e52507c76ab6eee1fc27e923271cc2cdf5','apache-2.0',['config.json','generation_config.json','model-00001-of-00002.safetensors','model-00002-of-00002.safetensors','model.safetensors.index.json','special_tokens_map.json','tokenizer.json','tokenizer_config.json','README.md'])]
def fetch(folder,repo,sha,lic,files):
    src=cache/folder;src.mkdir(exist_ok=True)
    downloads.cache=src
    print('Checking',repo,flush=True)
    with urllib.request.urlopen(BASE+'api/models/'+repo+'/revision/'+sha+'?blobs=true',timeout=33) as r:info=json.load(r)
    if info['sha']!=sha or info['cardData'].get('license')!=lic:raise ValueError('Review provenance before use')
    requests=[]
    for file in files:
        meta=next(i for i in info['siblings'] if i['rfilename']==file)
        requests.append([repo,sha,meta])
    with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(downloads.get,requests))
    (src/'origin.json').write_text(json.dumps(requests,indent=2))
if __name__=='__main__':
    for candidate in candidates:fetch(*candidate)
