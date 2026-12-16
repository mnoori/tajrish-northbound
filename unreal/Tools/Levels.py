"""Mesh detail for the square. Preserve full authored surfaces as LOD 0.
The compiler refuses stale detail stacks if any byte of the master changes.
Band thresholds use projected bounds at 1 screen width, never a fixed metric range.
"""
from Form import *
import fast_simplification as qem
from scipy.spatial import cKDTree
import sys
target=cache.parent/'Levels'
target.mkdir(exist_ok=True)
uprights=['Aftab','Cedar','Barbar','Citrus','Dena','SkyBlue','Slate','Oxblood','Pearl','Lime','Zard']
cars=uprights+[n+'Body' for n in uprights if (cache/(n+'Body.tj')).exists()]
wheels='Alloy0 Alloy1 Radial0 Radial1 HaulerTyre'.split()
coaches=['ShemiBus','ShahrBus']
trees=['Chenar%02d'%i for i in range(8)]
shrubs=['Cypress%d'%i for i in range(3)]+['Shrub%d'%i for i in range(3)]
shelter=['CourtyardTree%d'%i for i in range(5)]
locals_=['Local%02d'%i for i in range(12)]
drivers=['Driver%02d'%i for i in (0,2,3,4,6,7,9,11)]
def united(pieces):
    batch=defaultdict(list)
    for key,v,r,f in pieces:
        if len(f):batch[key].append((v,r,np.asarray(f,dtype='i4').ravel()))
    out=[]
    for key,items in batch.items():
        first=np.cumsum([0]+[len(v) for v,r,f in items])[:-1]
        v,r,f=zip(*items)
        out.append((key,np.concatenate(v),None if r[0] is None else np.concatenate(r),np.concatenate([p+o for p,o in zip(f,first)])))
    return out
def read(name):
    levels=[]
    with (cache/(name+'.tj')).open('rb') as f:
        def get(n):return struct.unpack('<'+'I'*n,f.read(4*n))
        magic,n=get(2)
        stack=magic==0x34334a54
        for _ in range(n if stack else 1):
            if stack:magic,n=get(2)
            assert magic in (0x34314a54,0x34324a54),name
            lev=[]
            for _ in range(n):
                n,nv,nf=get(3);label=f.read(n).decode('ascii')
                v=np.fromfile(f,dt,nv)
                r=np.fromfile(f,'<f4',nv*14).reshape(nv,14) if magic==0x34324a54 else None
                ids=np.fromfile(f,'<i4',nf)
                lev.append((label,v,r,ids))
            levels.append(lev)
        assert f.read(1)==b''
    return levels
def publish(name,levels,thresholds):
    N=len(levels)
    assert 2<=N<=4 and N==len(thresholds)
    assert thresholds[0]==1 and np.all(np.diff(thresholds)<0)
    blob=bytearray(struct.pack('<II',0x34344a54,N)+np.asarray(thresholds,dtype='<f4').tobytes())
    rigged=levels[0][0][2] is not None
    stats=[]
    for lev in levels:
        content=united(lev)
        blob+=struct.pack('<II',0x34324a54 if rigged else 0x34314a54,len(content))
        stats.append('%d/%d'%(sum(len(f)//3 for _,v,r,f in content),len(content)))
        assert len(content)>0
        for key,v,r,f in content:
            assert len(f)>0 and len(f)%3==0 and f.min()>=0 and f.max()<len(v)
            assert v.dtype==dt and np.isfinite(v['p']).all() and np.isfinite(v['n']).all()
            blob+=struct.pack('<III',len(key),len(v),len(f))+key.encode('ascii')+v.tobytes()
            if rigged:
                assert np.isfinite(r).all() and r.shape==(len(v),14)
                blob+=np.asarray(r,dtype='<f4').tobytes()
            blob+=np.asarray(f,dtype='<u4').tobytes()
    stamp=hashlib.sha256((cache/(name+'.tj')).read_bytes()).hexdigest()
    path=target/(name+'.tj');prev=path.with_suffix('.partial')
    prev.write_bytes(blob);prev.replace(path)
    path.with_suffix('.sha').write_text(stamp)
    print(name,' '.join(stats),flush=True)
def restrict(section,keep):
    k,v,r,faces=section
    ix,ff=np.unique(faces.reshape(-1,3)[keep],return_inverse=True)
    return k,v[ix],r[ix] if r is not None else None,ff.ravel()
def prune(section,amplitude,tiny):
    k,v,r,f=section
    tri=f.reshape(-1,3)
    proxy=v['p'][tri]
    a=dist(np.cross(proxy[:,1]-proxy[:,0],proxy[:,2]-proxy[:,0]))
    edge=np.max(np.ptp(proxy,axis=1),axis=1)
    return restrict(section,(a>tiny*tiny*.32)|(edge>amplitude))
def cut(section,fraction,minimum=44):
    # Preserve the original surface's normals and motion attributes on the simplified mesh.
    k,v,r,f=section
    if len(f)<minimum*4 or fraction>=1.:return section
    t=f.reshape(-1,3)
    p=np.asarray(v['p'],dtype='f8',order='C')
    dst=max(minimum,round(len(t)*fraction))
    coords,faces=qem.simplify(p,np.ascontiguousarray(t,dtype='i4'),target_count=dst,agg=7.1)
    if len(faces)<6 or not np.isfinite(coords).all():return section
    ix=cKDTree(p).query(coords)[1]
    verts=v[ix].copy()
    verts['p']=coords
    return k,verts,None if r is None else r[ix],faces.ravel()
def glass(section,fraction):
    if fraction>=1. or len(section[3])<400:return section
    from CardMaking import simplify
    name,v,r,f=section
    tmp=simplify((name,v,np.zeros((len(v),14),dtype='f4'),f),fraction)
    return tmp[0],tmp[1],None,tmp[3]
def remap(section,coat,emission=0.,albedo=None):
    key,v,r,f=section
    v=v.copy();v['uv'][:]=coat
    if albedo is not None:v['c'][:,:3]=tint(albedo)[:3]
    v['c'][:,3]=int(round(255*emission)) if np.isscalar(emission) else np.rint(255*emission)
    return 'Varnish',v,r,f
def coach(lev,stage,isWheel=False):
    middle=stage==1
    out=[]
    for group in lev:
        key,v,r,f=group
        if key in ['Shadow','Signs','Ink','ShowWindow','TaxiDoor','Melon'] and middle:
            out.append(glass(group,.475 if key=='TaxiDoor' else 1.));continue
        if key in ['Shadow','TurnStrip','Light','Ink','Signs'] and not middle and key!='TurnStrip':continue
        if key=='Shadow':out.append(group);continue
        if key=='Windscreen':
            out.append(glass(group,.328 if middle else .172));continue
        if key in ['Car','HaulerEnamel','TaxiDoor']:
            # Do not merge across the clear coat feature transition on a nearby vehicle.
            row=cut(group,.392 if middle else .156)
            out.append(row if middle else remap(row,(.224,.33)))
            continue
        if key in ['StopStrip','TurnStrip']:
            q=cut(group,.56 if middle else .281)
            flag=.472 if key=='StopStrip' else np.where(q[1]['c'][:,3]>127,.867,.671)
            out.append(remap(q,(.258,.17),flag));continue
        if key in ['Rubber','Chrome','Solid','Metal','Sidewalls'] and len(f)>450:
            thresh=.013 if middle else .034
            if isWheel:thresh*=.52
            section=prune(group,thresh*1.63,thresh)
            if not len(section[3]):continue
            group=cut(section,.32 if middle else .105,24)
        if key=='Rubber':out.append(remap(group,(.772,.055)))
        elif key=='Metal':out.append(remap(group,(.408,.661)))
        elif key=='Sidewalls':out.append(remap(group,(.871,.025)))
        elif key=='Chrome':out.append(remap(group,(.226,.82)))
        elif key in ('Light','White','Sign'):out.append(remap(group,(.31,.092),.193))
        elif key in ('Glass','ShowWindow','DarkGlass'):out.append(remap(group,(.168,.48),0.,'394651'))
        else:out.append(remap(group,(.657,.017)))
    return out
def leaves(group,skip,n):
    k,v,r,f=group
    if len(v)%16!=0 or len(f)%54!=0:return group
    # Reduce each folded spray into a four-sided tent or a single two-triangle quad.
    # Angular stratification keeps all sides of the crown inhabited.
    cards=v.reshape(-1,16)
    i=(np.arange(len(cards))*.61803398875)%1<1./skip
    cards=cards[i].copy()
    c=cards['p'].mean(axis=1)
    scale=1.+(sqrt(skip)-1.)*.571
    cards['p']=lerp(c[:,None,:],cards['p'],scale)
    idx=[0,3,15,12]
    m=len(cards)
    if n==4:
        v0=cards[:,[0,3,15,12,5]].copy()
        for field in ['p','n','uv','c']:v0[field][:,-1]=cards[field].mean(axis=1)
        v0['n'][:,-1]=unit(v0['n'][:,-1])
        local=np.array([0,1,4,1,2,4,2,3,4,3,0,4])
    else:
        v0=cards[:,idx]
        local=np.array([0,1,3,1,2,3])
    ff=np.arange(m)[:,None]*v0.shape[1]+local
    return k,v0.ravel(),None,ff.ravel()
def flowers(row,stage):
    k,v,r,f=row
    petals=v.reshape(-1,4*24)
    # Each 12 cm flower reads as six overlapping pixels at 15 m.
    # Preserve the original centre, dye and radius while reducing corolla detail.
    count=len(petals)
    center=petals['p'].mean(1)
    count_edges=[8,5,4][stage]
    angle=np.arange(count_edges)*tau/count_edges
    rad=np.where(np.arange(count_edges)%2==0,.069,.057) if stage==0 else np.full(count_edges,.066)
    rim=np.c_[rad*np.cos(angle),rad*np.sin(angle),np.sin(angle*2.)*.007]
    slope=np.sin(np.arange(count)*.431)
    p=center[:,None,:]+rim[None,:,:]
    p[:,:,2]+=slope[:,None]*rim[None,:,0]*.616
    Np=count_edges+(stage<2)
    a=np.zeros((count,Np),dtype=dt)
    a['p'][:,:count_edges]=p
    a['c']=petals['c'][:,:1,:]
    a['n']=unit(np.c_[-slope*.615,np.zeros_like(slope),np.ones_like(slope)])[:,None,:]
    if stage<2:
        a['p'][:,-1]=center+Z*.011
        if stage==0:a['c'][:,-1]=tint('ffcc84')
        i=np.arange(count_edges)
        indices=np.c_[i,(i+1)%count_edges,np.full(count_edges,count_edges)]
    else:indices=qq
    idx=np.arange(count)[:,None,None]*Np+indices[None,:,:]
    return 'Silk',a.ravel(),None,idx.ravel()

def garden(lev,stage,back=False):
    out=[]
    for piece in lev:
        k,v,r,f=piece
        if k in ('Sycamore','Tracery','Leaves'):
            step=([1.38,2.62,4.95] if back else [1.,1.39,2.84])[stage]
            piece=leaves(piece,step,4 if stage==0 else 2)
        elif k=='Silk':piece=flowers(piece,stage)
        elif k=='Solid':continue
        elif k in ('PlaneBark','Bark'):
            if not back and stage>0 and k=='Bark':
                piece=prune(piece,.631+stage*.106,.036+stage*.069)
                if not len(piece[3]):continue
            nk,nv,nr,nf=cut(piece,[.595,.203,.061][stage],19)
            piece=('PlaneBark' if nk=='Bark' and not back and stage>0 and any(a[0]=='PlaneBark' for a in lev) else nk,nv,nr,nf)
        out.append(piece)
    return out
def crowd(lev,stage,operator=False):
    from CardMaking import simplify
    out=[]
    for row in lev:
        k,v,r,f=row
        far=stage==2
        if k.startswith('Portraiture'):
            out.append(simplify(row,.21 if far else .526))
        elif k.startswith('Fibre_Hair'):
            # UVs and the cutout are essential to a recognisable profile at 25 m.
            out.append(simplify(row,.176 if far else .528))
        elif k.startswith('Fibre'):
            if not far:out.append(simplify(row,.452))
        elif k in ('IrisGlass','Silhouette','Earring','Waterline','Pearl','Enamel','Dentine','Handset','Tailor'):
            continue
        elif k.startswith(('Termeh','Pashmina','Shawl')):
            out.append(simplify(row,.072 if far else .158))
        elif k.startswith(('male_','female_')):
            out.append(simplify(row,.239 if far else .587))
        else:
            k,v,r,f=cut(row,.19 if far else .427)
            v=v.copy()
            if k.startswith(('Young','Adult')):v['c']=tint('b98064')
            if k.startswith('shoes'):v['c']=tint('41383a')
            v['c'][:,3]=255
            out.append(('DistanceWardrobe',v,r,f))
    return out
def build(tasks=None):
    tasks=tasks or ['motor','plants','people']
    names=[]
    if 'motor' in tasks:
        for key in cars+wheels+coaches:
            if not (cache/(key+'.tj')).is_file():continue
            full=read(key)[0]
            wheel=key in wheels
            t=[1.,.221,.089] if not wheel else [1.,.041,.017]
            if key in ('AftabBody','Aftab'):t=[1.,.124,.063]
            if key in coaches:t=[1.,.247,.107]
            publish(key,[full,coach(full,1,wheel),coach(full,2,wheel)],t)
            names.append(key)
    if 'plants' in tasks:
        for key in trees+shrubs+shelter:
            full=read(key)[0]
            if key in shelter:
                # Never planted closer than the second row of buildings.
                publish(key,[full,garden(full,0,True),garden(full,1,True),garden(full,2,True)],[1.,.472,.236,.116])
            else:
                publish(key,[full,garden(full,0),garden(full,1),garden(full,2)],[1.,.386,.197,.092])
            names.append(key)
    if 'people' in tasks:
        for key in locals_+drivers:
            stack=read(key)
            if key in locals_:
                publish(key,stack[:2]+[crowd(stack[-1],1),crowd(stack[-1],2)],[1.,.216,.086,.041])
            else:
                publish(key,stack+[crowd(stack[-1],2,True)],[1.,.116,.069])
            names.append(key)
    (target/'Updated.txt').write_text(','.join('obj_'+k for k in names))
if __name__=='__main__':build(sys.argv[1:])
