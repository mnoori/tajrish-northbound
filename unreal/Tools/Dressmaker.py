"""Fitted garments in the same coordinate system as the head and hand rigs.

The construction sequence is reversible. The output keys against an exact
foot-fitted mesh. The original cut patterns, face and guide grooms stay intact.
All cloth measurements are in metres. Only the seven movement UVs use cm.
"""
from Tailor import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import sys
import Levels
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh
output=cache.parent/'Wardrobe'
output.mkdir(parents=True,exist_ok=True)

# top fabric, trouser fabric, coat, lower, under layer, edging, pattern,
# extra width at cuff and hem, ease over shoulders, crease character
looks=[
    ('Summer','Marl','aa9573','473e37','f4ebd7','7d6747',1,.005,.003,.96),  # Kamran
    ('Jersey','Summer','8d3247','b7a893','ecdabb','732536',0,.021,.006,.91),
    ('Pique','Twill','495c79','354758','e9e0c7','293853',0,.009,.002,1.09),
    ('Summer','Twill','315b53','35404c','f5deb2','274c43',0,.008,.005,1.21),
    ('Nap','Twill','9c5936','515865','e9dec5','8b4528',0,.012,.006,1.17),
    ('Summer','Marl','e8d5b9','3b4049','e3dfbc','d2bc9e',3,.021,.009,1.22),
    ('Marl','Marl','272e3a','232833','fbf4e2','222529',0,.004,.002,.67),
    ('Marl','Marl','53364b','2d303e','d7d0bf','392839',0,.016,.003,.94),
    ('Loop','Twill','355351','6d6250','b7a782','203838',2,.011,.011,1.18),
    ('Summer','Twill','ae8261','2a3842','e1d0b7','a57850',0,.012,.002,1.13),
    ('Twill','Twill','405a67','55554f','9a8358','283738',0,.012,.013,1.09),
    ('Summer','Marl','e5cfb5','31363c','fff1d7','c6a57f',0,.018,.009,1.08),
    ('Pique','Twill','2b6875','424953','e6dac2','1e525c',0,.004,.006,1.),   # Roham
    ('Summer','Twill','e9a247','3a4547','f5ecdb','c3792b',0,.006,.003,.83),  # Laleh
    ('Summer','Marl','b19767','473b36','e1cfc4','734638',3,.006,.004,.94)] # Masoud
models=['Local%02d'%k for k in range(12)]+['Roham','Laleh','Masoud']
patterns=np.array([18,52,91,128])
def gauss(a):
    return np.exp(-np.square(a))
def islands(tri,n):
    a,b,c=tri.T
    graph=coo_matrix((np.ones(len(a)*3),(np.r_[a,b,c],np.r_[b,c,a])),shape=(n,n))
    return connected_components(graph,directed=False)[1]
def blocks(key,v,tri):
    # Only the original, high-detail pattern. Each UV island belongs to
    # a single fabric even where the physical shoulder seam is stitched.
    ids=islands(tri,len(v))
    label=np.zeros(len(v),int)
    metric=np.zeros((len(v),2))
    for island in np.unique(ids):
        ix=np.nonzero(ids==island)[0]
        if not len(ix):continue
        xyz=v['p'][ix]
        block=0 # upper body
        if xyz[:,2].min()<.35:block=1
        elif key=='male_casualsuit05':
            col=v['c'][ix[0]]
            maincolor=v['c'][np.argmax(abs(v['p'][:,1]))]
            if not np.all(col==maincolor):
                block=3 if np.all(col==v['c'][0]) else 2
        elif key=='male_elegantsuit01':
            if len(ix)<500 or xyz[:,2].min()>1.21:block=4
        elif key=='male_casualsuit01' and xyz[:,2].min()>1.2:block=3
        label[ix]=block
        side=tri[ids[tri[:,0]]==island]
        def area(p):
            a,b,c=p[side].transpose(1,0,2)
            if p.shape[1]==2:return .5*np.sum(abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])))
            return .5*dist(np.cross(b-a,c-a)).sum()
        factor=np.clip(np.sqrt(area(v['p'])/max(1.e-8,area(v['uv']))),.57,4.87)
        tex=v['uv'][ix].copy()
        if block==0 and key=='male_casualsuit03' and np.ptp(tex[:,0])>.19 and np.ptp(tex[:,1])<.19:
            tex=tex[:,[1,0]]
        metric[ix]=tex*factor
    return label,metric
def ease_corners(v,t):
    # Smooth low-resolution body outlines before adding the fabric relief.
    # Weld coincident UV seams only in this temporary stencil, then copy the
    # positions back onto each garment island. Retain the original open hems.
    q,ids=np.unique(v['p'],axis=0,return_inverse=True)
    ids=ids.ravel()
    faces=ids[t]
    edge=np.sort(faces[:,[[0,1],[1,2],[2,0]]],axis=-1).reshape(-1,2)
    edge,num=np.unique(edge,axis=0,return_counts=True)
    a,b=edge.T; n=len(q)
    i=np.r_[a,b];j=np.r_[b,a]
    p=arr(q)
    boundary=np.zeros(n,dtype=bool)
    boundary[edge[num!=2].ravel()]=True
    # Short edges receive a larger weight to prevent tension pulling a tight
    # shoulder out toward the centre of the much wider sleeve panel.
    d=dist(p[a]-p[b])
    s=1./np.maximum(.0015,d)
    total=np.bincount(i,weights=np.r_[s,s],minlength=n)
    L=coo_matrix((np.r_[s,s]/np.maximum(.001,total[i]),(i,j)),shape=(n,n)).tocsr()
    # Preserve sharp folds at the lapel and under the pockets.
    va=p[faces[:,1]]-p[faces[:,0]]
    vb=p[faces[:,2]]-p[faces[:,0]]
    fn=unit(np.cross(va,vb))
    guard=np.column_stack([np.bincount(faces.ravel(),weights=np.repeat(c,3),minlength=n) for c in fn.T])
    guard/=np.maximum(1.,np.bincount(faces.ravel(),minlength=n))[:,None]
    weight=.15+.85*smooth((dist(guard)-.641)/.326)
    weight[boundary]*=.08
    start=p.copy()
    for k in range(4):
        delta=L@p-p
        p+=(.682*weight)[:,None]*delta
    move=p-start
    v['p']+=(move*np.minimum(1.,.0048/np.maximum(.00001,dist(move)))[:,None])[ids]

def refine(v,r,t,labels,metric,it):
    # Interpolate hinge weights and UVs. A pivot is a reference point for
    # an entire limb, not a vector that can be averaged with a knee joint.
    for _ in range(it):
        e=np.sort(t[:,[[0,1],[1,2],[2,0]]],axis=-1).reshape(-1,2)
        edge,ids=np.unique(e,axis=0,return_inverse=True)
        i,j=edge.T
        sub=np.empty(len(edge),dtype=dt)
        for field in ('p','n','uv'):
            sub[field]=.5*(v[field][i]+v[field][j])
        sub['n']=unit(sub['n'])
        sub['c']=v['c'][i]
        mix0=.5*(r[i]+r[j])
        a=r[i,:6].sum(1)>r[j,:6].sum(1)
        mix0[:,6:]=np.where(a[:,None],r[i,6:],r[j,6:])
        ab,bc,ca=(ids.reshape(-1,3)+len(v)).T
        a,b,c=t.T
        v=np.r_[v,sub]
        r=np.r_[r,mix0]
        metric=np.r_[metric,.5*(metric[i]+metric[j])]
        labels=np.r_[labels,labels[i]]
        t=np.vstack([np.column_stack(p) for p in ((a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca))]).astype(np.int32)
    return v,r,t,labels,metric
def folds(k,v,r,t,labels):
    outer,inner,c0,c1,c2,c3,pattern,width,ease,cr=looks[k]
    p=np.float64(v['p'])
    x,y,z=p.T.copy()
    h=np.median(r[:,13])*.01
    shoulder=h-.194
    height=h/1.585
    outward=np.sign(y+.00001)
    ax=np.abs(y)
    arm=smooth((r[:,0]-.063)*1.31)
    lo=smooth((r[:,2]-.019)*1.31)*(1.-arm)
    torso=1.-np.clip(arm+lo,0.,1.)
    # Across an island boundary evaluate the same displacement field
    # from the shared normal. Tangent-space creases vary continuously.
    n=np.float64(v['n'])
    s=.61*k+outward*.743
    # Elbow tension on a slightly bent arm. A cluster of tapered ridges
    # compresses the inside of the bend and spreads toward the forearm.
    joint=np.where(r[:,9]>.1,r[:,9]*.01,shoulder-.26)
    elbow=z-joint
    cuff=z-r[:,11]*.01
    hand=smooth((cuff+.015)/.047)
    wrist=gauss((cuff-.064)/.055)
    around=np.arctan2(n[:,1]*outward,n[:,0])
    crease=elbow+.013*np.cos(around+.41)+.013*np.sin(around*2.-s)+.028*x
    compression=gauss((elbow+.011)/.104)*(.86+.27*n[:,0])
    sleeves=.00308*np.sin(117.*crease+s)*compression
    sleeves+=.00178*np.sin(217.*crease-s+np.sin(around))*compression
    sleeves+=.00204*np.sin(201.*cuff+.9*np.cos(around))*wrist
    sleeves+=.00221*np.sin(7.*around+elbow*3.4+s)*(.53+.39*gauss(elbow/.249))
    sleeves+=.00297*np.cos(3.*around+elbow*2.07-s)*(.5+.229*gauss(elbow/.22))
    sleeves*=cr
    sleeves+=ease*(.67+.5*smooth((.18-elbow)/.27))
    # Corners of the elbow and wrist, hem of the jacket, shirt tucked
    # into the waistband. Restrict change near stiff buttons and placket.
    waist=h-.566*height
    front=smooth((x-.051)/.079)
    placket=(1.-smooth((ax-.017)/.032))*front
    flank=smooth((ax-.061)/.094)
    zz=z-waist
    tension=.77*gauss((zz-.039)/.104)+.481*gauss((zz-.139)/.212)*flank
    band=zz+sin(.348*k)*.019+.034*np.sin(y*21.+s*.27)+.052*x
    blouse=.0034*np.cos(86.*band+s*.17)+.00195*np.sin(137.*band-3.7*x)
    blouse*=tension
    blouse+=.0018*np.sin(8.*around+17.*x+1.91*zz)*flank*gauss((zz-.076)/.206)
    blouse+=.00216*np.sin(7.1*around+2.53*zz+s*.16)*gauss((zz-.157)/.291)
    blouse+=.00379*np.sin(83.*(zz+.108*ax+.019*np.cos(x*37.+s)))*gauss((zz-.347)/.078)*flank
    blouse=(cr*blouse+.67*ease)*smooth((shoulder+.076-z)/.145)*(1.-.977*placket)
    # Cotton and denim pull across the knee. Below it the shin is in
    # tension toward the front. Extra material breaks over the instep.
    knee=z-joint
    ankle=z-r[:,11]*.01
    sidefold=np.sin(4.01*around+.77*s+.57*gauss(knee/.126))
    pleats=.0052*sidefold+.00261*np.sin(8.*around-1.43*zz+.73*s)
    kneeplane=knee+.017*np.sin(around+1.12*s)+.016*np.cos(around*1.72-s)
    kneecrease=.0048*np.sin(102.*kneeplane+s)+.00207*np.cos(153.*kneeplane-.83*s)
    hemfold=ankle-.092+.018*np.sin(around*2.+1.2*s)+.036*x
    hem=.00546*np.sin(135.*hemfold-2.*s)+.0033*np.cos(79.*hemfold+1.31*s)
    trouser=cr*(pleats+kneecrease*gauss((knee+.007)/.112)*(.81-.21*n[:,0])+hem*gauss((ankle-.076)/.082))
    trouser+=.00326*np.sin(77.*(z+.241*ax+.014*np.cos(52.*x)))*gauss((z-waist+.246)/.118)
    full=width*(.78+.31*gauss((ankle-.123)/.286))
    trouser+=full
    hemhold=smooth((ankle+.047)/.072)
    garment=smooth((waist+.036-z)/.188)
    # Leave room on the inner thigh and seat, particularly during a walk.
    space=.38+.62*smooth((ax-.022)/.061)
    leg=trouser*space*garment*(.664+.336*hemhold)
    profile=leg*lo+blouse*torso+sleeves*arm*hand
    profile*=np.where(labels==3,.117,np.where(labels==2,.083,1.))
    # Retain a clean bottom edge. Fold amounts are in metres.
    n0=n.copy()
    n0[:,2]*=1.-.594*(lo+arm)
    n0=unit(n0)
    p+=n0*profile[:,None]
    p[:,1]+=outward*ease*.112*arm*hand
    v['p']=p
    # Keep fine crease normals without turning UV islands into hard seams.
    raw=normals3(p,t)
    dots=np.sum(raw*n,axis=1)
    good=smooth((dots-.026)/.52)
    updated=unit(lerp(n,raw,(good*.867)[:,None]))
    v['n']=updated
def access(garment,full,rays=28):
    k,v,r,idx=garment
    tris=[];verts=[];n=0
    for name,u,s,f in [garment]+full:
        if name.startswith(('Fibre','Dentine','Silhouette','Waterline','Sclera','Eyelash','Iris','White')):continue
        if name in ('Parcel','Handset'):continue
        # Portraiture uses a local reference rather than the clothing rig.
        if name.startswith('Portrait'):continue
        tris.append(f.reshape(-1,3)+n);verts.append(u['p']);n+=len(u)
    scene=rtc.EmbreeScene()
    model=TriangleMesh(scene,np.array(np.vstack(verts),dtype='f4',order='C'),np.array(np.vstack(tris),dtype='i4',order='C'))
    p=np.float32(v['p'])
    N=unit(v['n'])
    U=unit(np.cross(N,np.where(np.abs(N[:,2:3])<.763,Z,X)));V=np.cross(N,U)
    # Small hemisphere with a soft distance weighting. Large cast shadows
    # are left to Unreal. Thin seams retain a hint of the thread beneath.
    phase=np.remainder(p[:,0]*17.91+p[:,1]*27.1+p[:,2]*31.074,tau)[:,None]
    touched=np.zeros(len(p))
    origin=np.array(p+N*.00081,dtype='f4',order='C')
    for i in range(rays):
        f=(i+.5)/rays
        a=phase+i*2.3999632297
        direction=N*sqrt(1.-f)+(U*np.cos(a)+V*np.sin(a))*sqrt(f)
        hits=scene.run(origin,np.float32(direction),output=1)
        d=np.abs(hits['tfar'])
        touched+=np.where(hits['geomID']>=0,np.exp(-d*17.377),0.)
    w=np.clip(1.-touched/rays,.17,1.)
    a,b,c=idx.reshape(-1,3).T
    # Filter over the one-ring. No bleed to the other side of the collar.
    for _ in range(2):
        e=np.r_[a,b,c]
        accum=np.bincount(e,weights=w[np.r_[b,c,a]]+w[np.r_[c,a,b]],minlength=len(p))
        w=.615*w+.385*accum/np.maximum(1.,2.*np.bincount(e,minlength=len(p)))
    return np.clip(w,.153,1.)**.491

def panels(k,source,unchanged,table=None):
    key,v0,r0,f0=source
    t0=f0.reshape(-1,3).astype('i4')
    labels,metric=blocks(key,v0 if table is None else table[1],t0)
    if k==13:labels[:]=1
    # Midpoint subdivision gives millimetre folds at camera distance without
    # changing the original UV seam or skinning break at cuff and knee.
    depth=2 if len(t0)<8000 else 1
    v,r,t,labels,metric=refine(v0,r0,t0,labels,metric,depth)
    _,index=np.unique(v['p'],axis=0,return_inverse=True)
    ease_corners(v,t)
    orig=v['p'].copy()
    if table is None:folds(k,v,r,t,labels)
    else:
        # Clothing pieces keep the original bolt orientation in a second pose.
        # Measure material displacement on the same point of the hanging pattern,
        # then transfer onto the deformed surface instead of copying limb pivots.
        assert table[0]==key and np.array_equal(table[3],f0)
        b,m=blocks(key,table[1],t0)
        rest,r0,t2,b,m=refine(table[1],table[2],t0,b,m,depth)
        assert np.array_equal(t2,t) and np.array_equal(b,labels)
        ease_corners(rest,t2)
        plain=rest['p'].copy()
        normal=rest['n'].copy()
        folds(k,rest,r0,t2,b)
        d=np.sum((rest['p']-plain)*normal,axis=1)
        x,y,z=orig.T
        # Radiating folds at the seated hip, compressive folds behind the knee
        # and a gathered elbow. Keep the sitting and cuff surfaces in place.
        knee=.417 if k==1 else .441
        front=smooth((x-.176)/.187)
        a=gauss((x-.192)/.106)*gauss((z-.048)/.079)
        g=gauss((x-knee)/.112)*gauss(z/.109)
        tight=smooth((z+.133)/.092)
        crease=np.sin(86.*(x-.2)+29.*np.abs(y)+.56*np.sin(z*85.))*a
        dist0=np.hypot(np.maximum(knee-x,.0),np.maximum(.01-z,.0))
        sides=np.sin(121.*dist0+41.*y+4.*x)*g
        back=np.sin((z+.084)*78.+16.*x+37.*y)*gauss((z+.036)/.081)
        d=np.where(labels==1,d*.502+.0039*crease+.0021*sides+.002*back*front,d*.75)
        d*=np.where((labels==1)&(x<.106),tight,1.)
        n=v['n'].copy()
        v['p']+=n*d[:,None]
        raw=normals3(v['p'],t)
        good=smooth((np.sum(raw*n,axis=1)-.093)/.57)
        v['n']=unit(lerp(n,raw,(good*.814)[:,None]))
    # A crease can cross a cut seam. Both copies of the seam must move to
    # exactly the same position, even if the packed texture charts differ.
    idx=index.ravel()
    if len(idx):
        reps=np.maximum(np.bincount(idx),1.)
        for j in range(3):v['p'][:,j]=(np.bincount(idx,weights=v['p'][:,j])/reps)[idx]
    garment=(key,v,r,t.ravel())
    top,pants,c0,c1,c2,c3,pat,*_=looks[k]
    from Finery import removeold,addons,shawl
    if table is None:unchanged=shawl([garment],unchanged,k,True)
    if table is None and k in (0,1,2,3,4,5,7,8,10,11):
        unchanged=removeold(unchanged,k)+addons([garment],k,True)
    ao=access(garment,unchanged)
    # UV seams are pulled tightly enough to catch the light along the edge.
    sleeve=(r[:,0]>.69)
    z=v['p'][:,2]
    dx=v['p'][:,0]
    y=v['p'][:,1]
    cuff=(z-.01*r[:,11])
    band=(1.-.291*gauss((cuff-.048)/.0047))*sleeve+(~sleeve)*1.
    out=[]
    for bid,mat,col,style in [(0,top,c0,patterns[pat]),(1,pants,c1,163),(2,'Jersey',c2,202),(3,top,c3,235),(4,'Original','ffffff',255)]:
        keep=labels[t[:,0]]==bid
        if not keep.any():continue
        name='Thread_'+mat
        pick,tri=np.unique(t[keep],return_inverse=True)
        vv=v[pick].copy()
        if bid==4:
            name=key
        else:
            vv['uv']=metric[pick]
            strength=ao[pick]*band[pick]
            if bid==1:
                fade=gauss((z[pick]-.005-.01*r[pick,9])/.118)*smooth((dx[pick]-.046)/.068)
                strength*=1.+fade*(.128 if mat=='Twill' else .048)
            vv['c']=tone(col,strength,style)
        section=(name,vv,r[pick],tri.astype('i4').ravel())
        out.append(section)
    print(models[k],sum(len(f)//3 for _,v,r,f in out),'triangles','range %.3f to %.3f'%(ao.min(),ao.max()),flush=True)
    return out
def finish(name,raw,levels,sha):
    magic,n=struct.unpack_from('<II',raw,0)
    extra=8+4*n if magic==0x34344a54 else 8
    single=magic==0x34324a54
    data=bytearray() if single else bytearray(raw[:extra])
    for level in levels:
        data+=struct.pack('<II',0x34324a54,len(level))
        for key,v,r,f in level:
            assert r.shape==(len(v),14) and np.isfinite(r).all() and np.isfinite(v['p']).all() and np.isfinite(v['n']).all()
            assert len(f)%3==0 and int(f.min())>=0 and int(f.max())<len(v)
            data+=struct.pack('<III',len(key),len(v),len(f))+key.encode('ascii')
            data+=v.tobytes()+np.asarray(r,dtype='<f4').tobytes()+np.asarray(f,dtype='<u4').tobytes()
    file=output/(name+'.tj')
    tmp=file.with_suffix('.working')
    tmp.write_bytes(data);tmp.replace(file)
    file.with_suffix('.sha').write_text(sha)
def build(k):
    name=models[k]
    file=target/(name+'.tj')
    if not file.is_file():raise RuntimeError('Run Tailor.py first')
    assert file.with_suffix('.sha').read_text().strip()==hashlib.sha256(source(name).read_bytes()).hexdigest()
    raw,levels=unpack(file)
    sha=hashlib.sha256(raw).hexdigest()
    cloth=next(section for section in levels[0] if section[0].startswith('male_'))
    body=[section for section in levels[0] if section[0]!=cloth[0]]
    created=panels(k,cloth,body)
    from CardMaking import simplify
    from Finery import finishing
    for lod,stack in enumerate(levels):
        before=sum(len(f)//3 for key,v,r,f in stack if key==cloth[0])
        count=sum(len(f)//3 for key,v,r,f in created)
        factor=1. if lod==0 else max(.029,min(.61,before*1.353/count))
        current=[s for s in stack if s[0]!=cloth[0]]
        current=finishing(k,name,lod,current,created)
        current.extend([simplify(s,factor) for s in created])
        levels[lod]=Levels.united(current)
    finish(name,raw,levels,sha)
def survey():
    study=[];street=[];close=[];sleeve=[]
    for k,name in enumerate(models[:12]):
        raw,ll=unpack(target/(name+'.tj'))
        neck=float(np.median(ll[0][0][2][:,13]))*.01
        turn=-1. if k%2==0 else 1.
        def add(lst,D,Z,yaw,z,perspective,velocity=0.,work=0.,phase=.30):
            lst.append(' '.join(str(f) for f in [k,D,Z,yaw,z,perspective,0.,velocity,work,1.647,0.,0.,phase]))
        add(study,1.941,1.31,17.*turn,neck-.263,44.)
        add(street,3.128,1.317,-18.*turn,neck*.571,64.,1.,0.,(.02+.108*k)%1.)
        add(close,1.065,neck-.21,-31.*turn,neck-.298,42.)
        add(sleeve,1.237,1.082,38.*turn,neck-.694,51.,.7,.5,.14+.146*(k%3))
    for tag,lines in [('Dressing',study),('CrossTheRoad',street),('Seams',close),('Wrists',sleeve)]:
        (data/(tag+'.cameras')).write_text('\n'.join(lines)+'\n')
if __name__=='__main__':
    if 'survey' in sys.argv:
        survey();sys.argv.remove('survey')
        if len(sys.argv)==1:sys.exit()
    for k in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(15)):build(k)
