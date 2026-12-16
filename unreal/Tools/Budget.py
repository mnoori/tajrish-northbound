"""Inventory of triangles and sections BEFORE runtime frustum, shadow and distance culling."""
from Levels import *
from collections import Counter
def read_counts(name):
    path=target/(name+'.tj')
    if not path.exists():path=cache/path.name
    with path.open('rb') as f:
        def get(n):return struct.unpack('<'+'I'*n,f.read(4*n))
        magic,n=get(2)
        stack=magic in (0x34334a54,0x34344a54)
        if magic==0x34344a54:f.seek(n*4,1)
        levels=[]
        for _ in range(n if stack else 1):
            if stack:magic,n=get(2)
            assert magic in (0x34314a54,0x34324a54),name
            lev=Counter()
            for _ in range(n):
                n,nv,nf=get(3);label=f.read(n).decode('ascii')
                f.seek(nv*(92 if magic==0x34324a54 else 36)+4*nf,1)
                lev[label]+=nf//3
            levels.append(lev)
        assert not f.read(1)
    return levels
def inventory():
    kits=defaultdict(Counter)
    for key in (data/'districts.txt').read_text().split():
        for row in (data/(key+'.plan')).read_text().splitlines():
            if not row:continue
            v=row.split('\t')
            kits[v[0]][(key,v[10],v[12])]+=1
    detail={}
    buckets=defaultdict(Counter)
    for name,k in kits.items():
        stack=read_counts(name)
        n=sum(k.values())
        batches=sum(count if int(bits)&2 else 1 for (group,mx,bits),count in k.items())
        tr=sum(stack[0].values())
        sections=len(stack[0])
        t1=sum(stack[-1].values())
        ms=sum(len(a) for a in stack)
        d=Counter(hidden=tr*n,close=tr,wide=t1*n,count=n,batches=batches,calls=sections*batches,draws=ms*batches)
        detail[name]=(d,stack)
        buckets[next(iter(k))[0]]+=d
    print('District, components, instances, potential calls, LOD0 triangles (k), last LOD (k)')
    print(' '.join('%s %d/%d/%d/%d/%d'%(key,b['batches'],b['count'],b['draws'],b['hidden']/1000,b['wide']/1000) for key,b in buckets.items()))
    for k in ['draws','wide','hidden']:
        print(k,' '.join('%s:%d%s'%(key,t[k]/(1 if k=='draws' else 1000),'' if t['count']==1 else 'x%d'%t['count']) for key,(t,s) in sorted(detail.items(),key=lambda kv:-kv[1][0][k])[:24]))
    return detail
if __name__=='__main__':inventory()
