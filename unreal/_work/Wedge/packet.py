"""Preserve the integrated packet exactly except for appended transforms and counts."""
from wedge import *
import gzip
def pack(w):
    guard()
    bodies={};poses={};headers=[];delta=Counter()
    for h,b,p in unpack(BASE_PACKET):
        n=h[0];headers.append(h);bodies[n]=b;poses[n]=p.tolist()
    for line in w.scene.lines:
        f=line.split();n=f[0];k=alias(n)
        if k not in poses:k='Shrub'+k
        assert k in poses,k
        row=arr(f[1:11])
        row[-1]=min(row[-1],195. if n.startswith(('Imarat','AtlasOffice')) else 141. if n.startswith(('Dokan','Chenar')) else 169.)
        poses[k].append(row.tolist());delta[k]+=1
    chunks=[]
    for h in headers:
        n=h[0];p=np.asarray(poses[n],dtype='<f4').reshape(-1,10)
        assert np.isfinite(p).all()
        assert h[3]+delta[n]==len(p)
        h[3]=len(p)
        chunks.extend([bodies[n],p.tobytes()])
    encoded_headers=json.dumps(headers,separators=(',',':')).encode('utf8')
    raw=struct.pack('<I',len(encoded_headers))+encoded_headers+b''.join(chunks)
    blob=gzip.compress(raw,compresslevel=9,mtime=0)
    write(PHONE,blob)
    seen=0
    for old,new in zip(unpack(BASE_PACKET),unpack(PHONE),strict=True):
        h,b,p=old;hh,bb,pp=new
        assert b==bb and h[:3]+h[4:]==hh[:3]+hh[4:] and p.tobytes()==pp[:len(p)].tobytes()
        seen+=1
    assert seen==len(headers) and len(blob)<16_700_000
    result=dict(bytes=len(blob),sha256=filehash(PHONE),priorSha256=filehash(BASE_PACKET),headroom16MiB=2**24-len(blob),
            payloadsPreserved=seen,transforms=sum(h[3] for h in headers),added=sum(delta.values()),extraBytes=len(blob)-BASE_PACKET.stat().st_size)
    print(result,flush=True)
    write(HERE/'packet.json',encoded(result,True))
