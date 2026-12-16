"""Adapting wardrobe pieces to the current cast. Source model XYZ in cm."""
from Milliner import *
from scipy.spatial import cKDTree
from pathlib import Path
import fast_simplification as QEM
from trimesh.triangles import closest_point,points_to_barycentric
from collections import defaultdict
FIBRES='Hair_S_RecedeMessy Hair_M_Layered Hair_S_SweptUp Hair_S_PulledBack Hair_S_CurlyFade Hair_M_BobCurly Hair_S_HairLoss Hair_S_LowPonytail Hair_S_Casual Hair_S_Updo Hair_S_Messy Hair_L_StraightBangs Beard_S_Full Beard_M_Curly Mustache_S_Full'.split()
def combine(sections):
    # Exactly one render section per slot is important when rendering a crowd.
    materials=defaultdict(list)
    for name,v,rig,f in sections:
        if len(f) and len(v):materials[name].append((v,rig,f))
    result=[]
    for name,parts in materials.items():
        if len(parts)==1:
            v,m,f=parts[0]
            result.append((name,v,m,f.ravel()));continue
        offsets=np.cumsum([0]+[len(p[0]) for p in parts])[:-1]
        vs,masks,fs=zip(*parts)
        index=np.hstack([f.ravel().astype('i4')+offset for offset,f in zip(offsets,fs)])
        result.append((name,np.concatenate(vs),np.vstack(masks),index))
    return result
def simplify(section,amount):
    name,v,r,tri=section
    tri=tri.reshape(-1,3)
    if amount>=1 or len(tri)<124:return section
    p=np.asarray(v['p'],dtype=np.float64)
    pts,faces=QEM.simplify(p,np.ascontiguousarray(tri,dtype='i4'),target_count=max(54,int(len(tri)*amount)),agg=7.7)
    if len(pts)<3:return section
    # Closest triangle, not closest vertex. Sample all seven motion UVs and original
    # texture chart using the same coordinates. Do not streak across a discontinuity.
    poly=p[tri]
    q=cKDTree(poly.mean(axis=1))
    out=np.empty(len(pts),dtype=dt);R=np.empty((len(pts),14),dtype='f4')
    for a in range(0,len(pts),2500):
        t=pts[a:a+2500]
        index=q.query(t,9)[1]
        candidates=poly[index].reshape(-1,3,3)
        ix=closest_point(candidates,np.repeat(t,9,axis=0)).reshape(-1,9,3)
        best=np.argmin(dist(ix-t[:,None,:]),axis=1)
        ok=np.arange(len(t)); near=ix[ok,best]; k=tri[index[ok,best]]
        with np.errstate(invalid='ignore',divide='ignore'):
            w=points_to_barycentric(p[k],near,method='cramer')
        w=np.clip(np.nan_to_num(w),0.,1.)
        w[w.sum(axis=1)<.1,0]=1.
        w/=w.sum(axis=1,keepdims=True)
        def mean(A):return np.sum(A[k]*w[:,:,None],axis=1)
        rng=slice(a,a+len(t))
        out['p'][rng]=t
        out['n'][rng]=unit(mean(v['n']))
        out['uv'][rng]=mean(v['uv'])
        out['c'][rng]=np.clip(np.rint(mean(v['c'])),0,255)
        R[rng]=mean(r)
        if r[0,9]<-.001 and name.startswith(('Portraiture','Silhouette','Waterline','Dentine')):
            from Expressions import remap_packets
            cols,decoded=remap_packets(r,k,w)
            R[rng,cols]=decoded
    return name,out,R,faces.ravel()
def cards(name,res):
    folder=char/'Cards'
    for part in sorted(folder.glob(name+'_'+res+'_*.fbx')):
        text=part.read_text(encoding='utf8')
        p=xyz(values(text,'Vertices',3))
        f=values(text,'PolygonVertexIndex',3,np.int32)
        f[:,2]=-f[:,2]-1
        uv=values(text,'UV',2);uv[:,1]=1.-uv[:,1]
        mapping=values(text,'UVIndex',3,np.int32)
        ns=xyz(values(text,'Normals',3))
        pairs,ix=np.unique(np.c_[f.ravel(),mapping.ravel()],axis=0,return_inverse=True)
        ix=ix.ravel()
        normals=np.zeros((len(pairs),3))
        np.add.at(normals,ix,ns)
        yield p[pairs[:,0]],unit(normals),uv[pairs[:,1]],ix
def sample_warp(scalp,name):
    cloud=[];shift=[]
    source='Beard_S_Full' if name.startswith('Mustache') and not (char/(name+'.curves')).exists() else name
    for n,uv,p,r,root,delta,normal,iv,w in scalp.conform(source):
        q=9 if name.startswith('Hair') else 4
        sel=np.arange(0,len(root),max(1,len(root)//9400))
        key=root[sel,None]+np.rint((n[sel,None]-1)*np.linspace(0.,1.,q)[None,:]).astype(int)
        cloud.append(p[key].reshape(-1,3))
        shift.append(np.repeat(delta[sel],q,axis=0))
    data=np.vstack(cloud)
    d=np.vstack(shift)
    index=cKDTree(data)
    def solve(p):
        dst=[]
        for t in range(0,len(p),3500):
            loc=p[t:t+3500]
            length,ids=index.query(loc,24)
            influence=1./np.maximum(length,.176)**2
            influence/=influence.sum(axis=1,keepdims=True)
            dst.append((d[ids]*influence[:,:,None]).sum(axis=1))
        return np.vstack(dst)
    return solve
def fit_cards(s,b,head,name,hue,warp,res,actor):
    pieces=[]
    rng=np.random.default_rng(120+actor)
    white=actor in (0,6)
    beard=not name.startswith('Hair')
    for raw,n,uv,tri in cards(name,res):
        # Distance-weighted displacement transported along nearby groom curves.
        q=raw+warp(raw)
        x,y,z=(q-s.pivot).T
        lift=smooth((z-4.)/6.)
        out=unit(q-s.pivot-Z*3.0)
        if not beard:
            q+=out*(.123+.154*lift)[:,None]
            if actor in (3,7,9):
                # Hold the long hair in a tucked wrap with a free forelock.
                compress=smooth((3.-x)/4.)*.87+.13
                q-=out*np.clip(compress*.713,.0,1.6)[:,None]
                from SilkStreet import tucked
                pressed=tucked(q-s.pivot)
                # Match the crown silhouette used for the full strand groom.
                zmax={3:15.11,7:13.63,9:15.28}[actor]
                zp=zmax-.089*(pressed[:,0]-2.25)**2-.072*pressed[:,1]**2
                t0=smooth((pressed[:,2]-4.15)/6.5)*smooth((8.56-pressed[:,0])/3.5)
                pressed[:,2]-=t0*np.maximum(.0,pressed[:,2]-zp)
                q=s.pivot+pressed
        if not beard:
            # A card's geometric normal can turn rapidly where the tuft is folded.
            # Blend with the crown normal near the roots to soften the specular lobe.
            n=unit(n*.43+out*.69)
        v=np.empty(len(raw),dtype=dt)
        v['p']=head(q)
        v['n']=n
        v['uv']=uv
        tips=smooth((2.3-z)/13.)
        tint0=tint(hue).astype(float)
        t=np.clip(.905+.266*tips+.047*np.sin(x*5.3+y*6.7),.58,1.45)
        if white:t*=1.+.48*smooth((abs(y)-6.)/1.8)*(1.-lift)
        color=np.clip(t[:,None]*tint0[None,:],0.,255.)
        color[:,3]=np.clip(103.+(1.-lift)*79.+29.*tips,0.,255.)
        v['c']=color
        rig=np.zeros((len(raw),14),dtype='f4')
        rig[:,9]=1. if beard else .383+.617*smooth((z+24.)/15.)
        rig[:,12:14]=b.hp[[0,2]]*100.
        if beard:
            jaw=smooth((-z+.57)/5.3)
            rig[:,0]=-.42*jaw
            rig[:,1]=-.911*jaw
            rig[:,7]=.064
        pieces.append(('Fibre_'+name,v,rig,tri))
    return pieces
def savelevels(name,levels):
    chunks=bytearray(struct.pack('<II',0x34334a54,len(levels)))
    budget=[]
    for lev in levels:
        materials=combine(lev)
        chunks+=struct.pack('<II',0x34324a54,len(materials))
        count=0
        for label,v,rig,f in materials:
            assert len(f)>0 and len(v)>0 and np.isfinite(v['p']).all() and np.isfinite(rig).all()
            assert np.max(f)<len(v) and np.min(f)>=0 and np.isfinite(v['uv']).all()
            f=np.ascontiguousarray(f,dtype='<u4').ravel()
            chunks+=struct.pack('<III',len(label),len(v),len(f))+label.encode('ascii')+v.tobytes()+np.ascontiguousarray(rig,dtype='<f4').tobytes()+f.tobytes()
            count+=len(f)//3
        budget.append((count,len(materials)))
    f=cache/(name+'.tj')
    tmp=f.with_suffix('.partial');tmp.write_bytes(chunks);tmp.replace(f)
    print(name,'LOD',budget,round(len(chunks)/1048576.,2),'MB',flush=True)
