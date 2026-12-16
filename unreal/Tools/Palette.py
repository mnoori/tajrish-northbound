"""Material palette and font sources. All files are unmodified originals."""
from Surfaces import fetch, get_file, root
import json,hashlib
from concurrent.futures import ThreadPoolExecutor
art=root.parent
fonts=art/'Fonts'
fonts.mkdir(exist_ok=True)
def font(url, name):
    dest=fonts/name
    if not dest.exists():dest.write_bytes(fetch(url))
    if dest.suffix=='.ttf':assert dest.read_bytes()[:4]==b'\x00\x01\x00\x00'
    print(name,dest.stat().st_size,flush=True)
    return dict(source=url,file=name,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
def sky(slug,name):
    link=json.loads(fetch('https://api.polyhaven.com/files/'+slug))['hdri']['4k']['hdr']
    info=json.loads(fetch('https://api.polyhaven.com/info/'+slug))
    get_file(link,root/(name+'.hdr'))
    print(slug,info['authors'],flush=True)
    return dict(source='https://polyhaven.com/a/'+slug,authors=list(info['authors']),license='CC0-1.0',file=name+'.hdr',url=link['url'],md5=link['md5'])
if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(sky,k,v) for k,v in [('qwantani_late_afternoon_puresky','Afternoon'),('qwantani_sunset_puresky','Apricot')]]
        fs=[]
        for family,fn in [('vazirmatn','Vazirmatn[wght].ttf'),('manrope','Manrope[wght].ttf'),('barlowcondensed','BarlowCondensed-Bold.ttf'),('barlowcondensed','BarlowCondensed-Black.ttf'),('barlowcondensed','BarlowCondensed-SemiBold.ttf')]:
            base='https://raw.githubusercontent.com/google/fonts/main/ofl/'+family+'/'
            fs.append(font(base+fn.replace('[','%5B').replace(']','%5D'),fn))
            if not (fonts/(family+'-OFL.txt')).exists():font(base+'OFL.txt',family+'-OFL.txt')
        (fonts/'source.json').write_text(json.dumps(fs,indent=2))
        (root/'sky.json').write_text(json.dumps([j.result() for j in jobs],indent=2))
