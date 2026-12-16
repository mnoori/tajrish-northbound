"""Append only the additive scenery and two signal alternatives to the phone pack."""
from basis import *
import gzip,subprocess
from mobile import alias,encode,unpack,SLIM,TOOLS,MATERIALS,group,SKIP_MATERIAL
from skins import mobile_windows

JOB=STAGE/'Temp'
def signal(name):
    # Use the native short-range shader for an active LED, without billboard halos.
    return [('Light' if k=='Fire' else k,v,f.reshape(-1,3))
            for k,v,_,f in Levels.read(name)[0] if k not in SKIP_MATERIAL]

def additions(w,manifest):
    for name,attrs in manifest['meshes'].items():
        kind=attrs['kind']
        parts=read_mesh(name)
        if kind=='far':
            parts=mobile_windows(w,parts)
        if parts:yield name,kind,parts
    for n in ['ParkwayStop','ParkwaySlow']:yield n,'signal',signal(n)

def reduce(kind,key,name):
    if kind in ('far','mural') or key in ('White','Light','InteriorGlass','Stripe','Water'):
        return 1.,0.,0
    if kind=='ground':return .527,.007,1
    if kind=='tiny':return .27,.11,2
    if kind=='stall':return .32,.07,2
    if kind=='signal':return .49,.034,2
    if kind=='terrace':return .42,.05,1
    return .34,.083,2

def optimize(w,manifest):
    JOB.mkdir(parents=True,exist_ok=True)
    jobs=[]
    with (JOB/'simplify.in').open('wb') as stream:
        for name,kind,parts in additions(w,manifest):
            surfaces=[]
            for key,v,f in parts:
                assert key in MATERIALS,(name,key)
                ratio,err,flags=reduce(kind,key,name)
                target=max(6,round(len(f)*ratio))
                simplified=len(f)>24 and len(f)>target
                if simplified:
                    stream.write(struct.pack('<IIIIf',len(v),f.size,target*3,flags,err))
                    stream.write(v['p'].astype('<f4').tobytes())
                    stream.write(f.astype('<u4').tobytes())
                surfaces.append((key,v,f,simplified))
            jobs.append((name,kind,surfaces))
    subprocess.run(['node',str(SLIM),str(TOOLS),str(JOB)],cwd=JOB,check=True)
    with (JOB/'slim.out').open('rb') as stream:
        for name,kind,surfaces in jobs:
            parts=[]
            for key,v,faces,small in surfaces:
                if small:
                    n=struct.unpack('<I',stream.read(4))[0]
                    faces=np.fromfile(stream,dtype='<u4',count=n).reshape(-1,3)
                    if not len(faces):continue
                ids,idx=np.unique(faces.ravel(),return_inverse=True)
                parts.append((key,v[ids],idx.reshape(-1,3)))
            if not parts:continue
            label=('Backlot' if kind in ['ground','far','terrace'] else 'Shrub' if kind=='tiny' else '')+name
            yield name,label,encode(label,parts)
        assert not stream.read(1)

def maxdist(name,kind,limit):
    cap={'far':172.,'ground':188.,'detail':127.,'terrace':169.,'stall':87.,
         'tiny':53.,'mural':153.}.get(kind,156.)
    if name.startswith(('Chenar','CourtyardTree','Cypress')):cap=111.
    if name.startswith('Shrub'):cap=58.
    if name.startswith('Dokan'):cap=114.
    return max(40.,min(cap,limit))

def build():
    w=Layer()
    manifest=json.loads((STAGE/'manifest.json').read_text('utf8'))
    assert manifest['plan']==filehash(STAGE/'Corners.plan')
    original=ORIGINAL/'city.tjz'
    parts={};locations={};originalCounts={}
    for header,blob,poses in unpack(original):
        label=header[0]
        parts[label]=(header,blob)
        locations[label]=poses.tolist()
        originalCounts[label]=len(poses)
    names={};tridata={}
    for name,label,(h,b) in optimize(w,manifest):
        assert h[0]==label and label not in parts
        names[name]=label
        parts[label]=(h,b);locations[label]=[]
        tridata[label]=h[2]//3
    matches=[]
    for line in (STAGE/'Corners.plan').read_text('utf8').splitlines():
        if not line.strip():continue
        f=line.split()
        name=f[0];values=list(map(float,f[1:11]))
        if name.startswith('Corner') and name not in names:
            assert name.startswith('CornerFaces'),name
            continue
        label=names.get(name,alias(name))
        assert label in parts,label
        kind=manifest['meshes'].get(name,{}).get('kind')
        values[-1]=maxdist(name,kind,values[-1])
        locations[label].append(values)
    for target in SIGNALS:
        match=[p for p in locations['AvenueSignal'] if dist(arr(p[:2])-target)<.4]
        assert len(match)==1
        matches.append(match[0])
    for name in ['ParkwayStop','ParkwaySlow']:locations[name].extend(matches)
    headers=[];bodies=[]
    for label,(h,b) in parts.items():
        instances=np.asarray(locations[label],dtype='<f4').reshape(-1,10)
        assert (len(instances) or label in originalCounts) and np.isfinite(instances).all(),label
        h[3]=len(instances);headers.append(h)
        bodies.extend([b,instances.tobytes()])
    head=json.dumps(headers,separators=(',',':')).encode('utf8')
    raw=struct.pack('<I',len(head))+head+b''.join(bodies)
    blob=gzip.compress(raw,compresslevel=8,mtime=0)
    assert len(blob)<21*(1<<20),len(blob)
    output=MOBILE/'city.tjz'
    write(output,blob)
    # Each byte of each base model and every original placement survives.
    seen=0
    for old,new in zip(unpack(original),unpack(output)):
        h,b,p=old;g,c,q=new
        assert h[:3]+h[4:]==g[:3]+g[4:] and b==c and p.tobytes()==q[:len(p)].tobytes()
        seen+=1
    assert seen==len(originalCounts)
    report={'original':filehash(original),'sha256':filehash(output),
            'compressed':len(blob),'unpacked':len(raw),'originalModels':seen,'models':len(headers),
            'placements':sum(h[3] for h in headers),'extraPlacements':sum(h[3] for h in headers)-sum(originalCounts.values()),
            'signals':matches,'triangles':tridata,'addedTriangles':sum(tridata.values())}
    write(STAGE/'phone.json',encoded(report,True))
    print('Phone',len(headers),'models,',report['extraPlacements'],'additional placements,',
          report['addedTriangles'],'new triangles,',round(len(blob)/1048576,3),'MiB compressed',flush=True)
    print('SHA-256',report['sha256'],flush=True)
if __name__=='__main__':build()
