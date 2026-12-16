"""Check mobile geometry, media, code and data. Keep the evidence outside the Site."""
import argparse,gzip,hashlib,json,math,struct,subprocess,re,zipfile,io
from pathlib import Path
import numpy as np
from PIL import Image
def run(*args):
    return subprocess.check_output(args,text=True,encoding='utf8').strip()
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def geometry(f):
    b=gzip.decompress(f.read_bytes())
    def word(at):return struct.unpack_from('<I',b,at)[0]
    if f.stem=='cedar-fascia':
        ptr=0
        for i in range(3):
            size=word(ptr)
            ptr+=4
            with Image.open(io.BytesIO(b[ptr:ptr+size])) as im:im.verify()
            ptr+=size
        assert ptr==len(b)
        return {'textures':3}
    pos=4+word(0)
    entries=json.loads(b[4:pos])
    vertices=triangles=total=0
    for name,nv,ni,instances,*box in entries:
        assert len(box)==6 and all(map(math.isfinite,box)) and nv>0 and ni%3==0,name
        pos+=nv*17
        ix=np.frombuffer(b,'<u2' if nv<65536 else '<u4',ni,offset=pos)
        assert ix.size and ix.max()<nv,name
        pos+=ix.nbytes
        buf=np.frombuffer(b,'<f4',instances*10,offset=pos)
        assert np.isfinite(buf).all(),name
        pos+=buf.nbytes
        vertices+=nv
        triangles+=ni//3
        total+=instances
    assert pos==len(b)
    return dict(models=len(entries),instances=total,vertices=vertices,triangles=triangles)
def inspect(root):
    paths=sorted(p for p in root.rglob('*') if p.is_file())
    by={f.relative_to(root).as_posix():f for f in paths}
    assert all(0<p.stat().st_size<=16*1024**2 for p in paths)
    assert not [i for i in by if re.search(r'(^|/)\.|(~|\.bak|\.key|\.pem|\.env|\.log|\.ps1|\.map)$',i)]
    code='\n'.join(p.read_text(encoding='utf8') for p in paths if p.suffix in ('.js','.html','.css','.webmanifest'))
    assert not re.search(r'\b(?:fetch|import|WebSocket|EventSource|sendBeacon)\s*\(\s*[\x27"\x60]https?:|<script[^>]*src="http',code,re.I)
    for f in root.glob('game/*.js'):
        run('node','--check',str(f))
        for url in re.findall(r"""(?:from\s*|import\s*\()\s*['"]([.][^'"]+\.js)['"]""",f.read_text(encoding='utf8')):
            assert (f.parent/url).is_file(),url
    meta=json.loads(by['data/survey/meta.json'].read_bytes())
    for key,digest in meta['sha256'].items():assert sha(by['data/survey/'+key])==digest,key
    for path,n in [('data/',7626),('data/survey/',meta['samples'])]:
        for key,fmt,columns in [('route.bin','<f4',6),('walk.bin','<f4',1),('edges.bin','<u2',2)]:
            a=np.fromfile(by[path+key],fmt)
            assert a.size==columns*n and np.isfinite(a).all(),key
    geometry_stats={}
    time={}
    movies={}
    for name,f in by.items():
        if f.suffix=='.tjz':
            m=geometry(f)
            geometry_stats[name]=m
            print(name,m,flush=True)
        elif f.suffix=='.zip':
            with zipfile.ZipFile(f) as z:assert z.testzip() is None
        elif f.suffix in ('.png','.webp'):
            with Image.open(f) as im:im.load()
        elif f.suffix in ('.mp3','.mp4'):
            run('ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(f),'-f','null','-')
            info=json.loads(run('ffprobe','-v','error','-show_entries','stream=codec_name,width,height,nb_frames,sample_rate,channels,avg_frame_rate,duration:format=duration','-of','json',str(f)))
            seconds=float(info['format']['duration'])
            assert seconds>.025
            if f.suffix=='.mp4':
                assert {'aac','h264'}=={s['codec_name'] for s in info['streams']}
                movies[name]=info['streams']
            else:time[f.stem]=round(seconds,3)
    for i in range(1,11):
        assert time[f'FM{i:02}']>110 and time[f'DJ{i:02}']>1
    chenar=round(sum(v for k,v in time.items() if k.startswith('FM')),3)
    size=sum(p.stat().st_size for p in paths)
    print(len(paths),'files,',size,'bytes,',len(time),'decoded sound files and',chenar,'s of music. Completed.')
    return dict(totalBytes=size,geometry=geometry_stats,seconds=time,musicSeconds=chenar,video=movies,hashes={n:sha(f) for n,f in by.items()})
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('dist',type=Path)
    p.add_argument('evidence',type=Path)
    args=p.parse_args()
    if args.dist.resolve() in args.evidence.resolve().parents:raise ValueError('Choose a destination outside the Site.')
    result=inspect(args.dist)
    args.evidence.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
