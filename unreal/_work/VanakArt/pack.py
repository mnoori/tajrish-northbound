"""Extend the verified phone city once, including both additive stages."""
from plaza import *
from mobile import encode,unpack,SLIM,TOOLS,MATERIALS
import gzip,subprocess
TMP=HERE/'Temp'
CAP=16_700_000
def quality(kind,key):
    if key in ['White','Light','Stripe']:return (1.,0.,0)
    if kind=='ground':return (.53,.005,1)
    if kind=='edge':return (.38,.022,0)
    if kind=='hero':return (.59,.019,2)
    if kind=='person':return (.56,.017,2)
    if kind=='cycle':return (.623,.014,0)
    if kind in ('shade','furniture'):return (.596,.013,0)
    return (.331,.041,2)

def compact(manifest):
    TMP.mkdir(exist_ok=True)
    jobs=[]
    with (TMP/'simplify.in').open('wb') as stream:
        for name,attrs in manifest['meshes'].items():
            assert attrs['hash']==filehash(TARGET/(name+'.tj'))
            kind=attrs['kind'];surfaces=[]
            for key,v,f in packed(name):
                assert key in MATERIALS
                ratio,err,flags=quality(kind,key)
                count=max(8,round(len(f)*ratio))
                done=count<len(f) and len(f)>24
                if done:
                    stream.write(struct.pack('<IIIIf',len(v),f.size,count*3,flags,err))
                    stream.write(v['p'].astype('<f4').tobytes());stream.write(f.astype('<u4').tobytes())
                surfaces.append((key,v,f,done))
            jobs.append((name,kind,surfaces))
    subprocess.run(['node',str(SLIM),str(TOOLS),str(TMP)],cwd=TMP,check=True)
    with (TMP/'slim.out').open('rb') as stream:
        for name,kind,surfaces in jobs:
            pieces=[]
            for key,v,f,done in surfaces:
                if done:
                    n=struct.unpack('<I',stream.read(4))[0]
                    f=np.fromfile(stream,dtype='<u4',count=n).reshape(-1,3)
                if not len(f):continue
                ids,index=np.unique(f.ravel(),return_inverse=True)
                pieces.append((key,v[ids],index.reshape(-1,3)))
            label='Backlot'+name if kind in ['ground','edge'] else name
            yield name,label,encode(label,pieces)
        assert not stream.read(1)

def build():
    baseguard()
    manifest=json.loads((HERE/'manifest.json').read_text('utf8'))
    assert manifest['plan']==filehash(HERE/'Vanak.plan')
    models={};positions={};partnames={}
    for h,b,p in unpack(BASE_PACKET):
        name=h[0];models[name]=(h,b)
        positions[name]=p.tolist()
    old=len(models)
    for name,label,pair in compact(manifest):
        assert label not in models
        models[label]=pair;positions[label]=[];partnames[name]=label
    new=Counter()
    for line in (HERE/'Vanak.plan').read_text('utf8').splitlines():
        f=line.split();name=f[0]
        label=partnames.get(name,alias(name))
        if label not in models:
            label='Shrub'+label
        assert label in models,label
        row=list(map(float,f[1:11]))
        limit=195. if name.startswith(('Imarat','AtlasOffice','CornerVanakWalk','CornerVanakWest')) else \
              131. if name.startswith(('Dokan','Chenar','CourtyardTree')) else 165.
        row[-1]=min(limit,row[-1])
        positions[label].append(row);new[label]+=1
    headers=[];body=[]
    for name,(h,b) in models.items():
        p=np.asarray(positions[name],dtype='<f4').reshape(-1,10)
        assert np.isfinite(p).all()
        h[3]=len(p)
        headers.append(h);body.extend([b,p.tobytes()])
    encoded_headers=json.dumps(headers,separators=(',',':')).encode('utf8')
    raw=struct.pack('<I',len(encoded_headers))+encoded_headers+b''.join(body)
    blob=gzip.compress(raw,compresslevel=9,mtime=0)
    print('Mobile result',len(blob),'bytes,',CAP-len(blob),'bytes headroom',flush=True)
    assert len(blob)<CAP,len(blob)
    write(PHONE,blob)
    verified=0
    for before,after in zip(unpack(BASE_PACKET),unpack(PHONE)):
        h,b,p=before;h2,b2,p2=after
        assert h[:3]+h[4:]==h2[:3]+h2[4:] and b==b2 and p.tobytes()==p2[:len(p)].tobytes()
        verified+=1
    assert old==verified
    report={'headerCount':len(headers),'placements':sum(h[3] for h in headers),
            'previousModelsVerified':verified,'newTransforms':sum(new.values()),
            'previousPacket':filehash(BASE_PACKET),'sha256':filehash(PHONE),
            'compressedBytes':len(blob),'unpackedBytes':len(raw),'offsetToCap':CAP-len(blob),
            'newTriangles':{name:models[label][0][2]//3 for name,label in partnames.items()}}
    write(HERE/'packet.json',encoded(report,True))
    print('Packet',report['sha256'],flush=True)
if __name__=='__main__':build()
