"""Runtime data for Barg. The face and the prop use the same sampled time
as the two arms. Quantized dual quaternions keep limb motion separate from the
outfits and from the camera. Stage everything before promoting it to the cook.
"""
from Adab import *
import struct,sys
def times(p,q):
    a,b=p[...,:3],p[...,3:]
    c,d=q[...,:3],q[...,3:]
    return np.concatenate([b*c+d*a+np.cross(a,c),b*d-np.sum(a*c,axis=-1,keepdims=True)],axis=-1)
def qrotate(q,p):
    a=q[...,:3]
    return p+2.*np.cross(a,np.cross(a,p)+q[...,3:]*p)
def dual(r):
    q=Rot.from_matrix(r[...,:3].reshape(-1,3,3)).as_quat().reshape(*r.shape[:-2],4)
    # Keep the quaternion hemisphere constant for the whole loop, while
    # taking the shorter path along each joint chain.
    q[q[...,3]<.0]*=-1
    for s in range(2):
        for j in (1,2):
            i=3*s+j
            dot=np.sum(q[:,i-1]*q[:,i],axis=-1)
            q[dot<0.,i]*=-1
    # Eliminate sign flips while sampling a clip. Resolve the spatial
    # hemisphere again at the vertex, prior to blending.
    for i in range(1,len(q)):
        q[i,np.sum(q[i]*q[i-1],axis=1)<0]*=-1
    shift=np.concatenate([r[...,3],.0*q[...,3:]],axis=-1)
    d=.5*times(shift,q)
    return np.concatenate([q,d],axis=-1)
def encode(p):
    tag=dual(p.samples)
    gain=np.array([1.,1.,1.,1.,96.,96.,96.,96.])
    nx=tag/gain
    assert np.max(abs(nx))<1.00001
    compact=np.uint16((nx*32767.+32768.).round())
    back=(compact.astype(float)-32768.)*gain/32767.
    c=back[:,:,:4];d=back[:,:,4:]
    s=np.maximum(.0001,dist(c))[...,None]
    pos=times(2.*d/s,c*[-1.,-1.,-1.,1.]/s)[...,:3]
    turn=Rot.from_quat(c.reshape(-1,4)).as_matrix().reshape(*c.shape[:-1],3,3)
    # bound the displacement for a point <= 100 cm from the hip
    mm=10.*(dist(p.samples[...,3]-pos)+100.*np.linalg.norm(p.samples[...,:3]-turn,axis=(-1,-2)))
    assert mm.max()<.341,(mm.max())
    print('dual bound on a 1 m radius %.3f mm'%mm.max())
    pack=compact.reshape(len(compact),-1,4)
    pixels=np.stack([pack//256,pack%256],axis=2).reshape(len(compact),-1,4)
    return np.uint8(pixels.transpose(1,0,2))
def deform(w,q):
    s=(w[:,3]>.0).astype(int)*3
    # Bind in constant character space. Blend Q then apply to the position.
    mul=w[:,:3]
    A=q[s];B=q[s+1];C=q[s+2]
    A[A[:,3]<0.]*=-1
    B[np.sum(A[:,:4]*B[:,:4],1)<0.]*=-1
    C[np.sum(B[:,:4]*C[:,:4],1)<0.]*=-1
    mix=A*mul[:,0:1]+B*mul[:,1:2]+C*mul[:,2:3]
    mix[:,3]+=1.-mul.sum(1)
    mix/=np.maximum(.0001,dist(mix[:,:4]))[:,None]
    return mix
def skin(v,w,q):
    mix=deform(w,q)
    out=qrotate(mix[:,:4],v)+2.*times(mix[:,4:],mix[:,:4]*[-1.,-1.,-1.,1.])[:,:3]
    return out
def atlas(pixels):
    h,w=pixels.shape[:2]
    with (work/'Samovar.tga').open('wb') as f:
        f.write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,w,h,32,8))
        f.write(pixels[::-1,:,[2,1,0,3]].tobytes(order='C'))
def generate():
    table=[];curves=[]
    for i in seats:
        p=Seat(i).play()
        table.append(encode(p))
        assert len(p.rows)==N
        from Fill import surface
        plane=Rot.from_quat(p.rows[:,15:19]).as_matrix()
        slopes=plane[:,2,0]/plane[:,2,2]
        curves.append(np.c_[p.rows,slopes,surface(slopes)])
        print('lines',i,p.rows.shape,flush=True)
    np.savetxt(work/'Samovar.tsv',np.vstack(curves),fmt='%.6f',delimiter='\t')
    atlas(np.vstack(table))
def bodies():
    from Dressmaker import output,access
    from Tailor import unpack
    from CardMaking import combine,simplify
    for i in seats:
        p=Seat(i)
        raw,levels=unpack(output/('Seated%02d.tj'%i))
        fresh=[]
        for name,v,r,f in p.boss:
            idx=f.ravel()
            if not np.any(r[:,:3]>.001):
                fresh.append((name,v,r*.0,idx))
                continue
            v['p']+=r[:,4:7]*.01
            v['n']=r[:,10:13]
            if name.startswith('Young'):
                # Bake fine inter-finger occlusion on the posed hand, retaining
                # much of the bounce from the transparent glass.
                reach=access((name,v,r,f.ravel()),[],rays=72)
                inhand=(v['p']*100.-p.glass)@p.frame
                rr=dist(inhand[:,:2])
                pocket=.21*smooth((4.63-rr)/2.43)*smooth((6.-abs(inhand[:,2]))/1.46)
                ao=np.clip((reach**.872)*(1.-pocket),.42,1.)
                # The palette has the same warm shoulder bounce as the face.
                balance=vec(.893,.936,.982) if i!=1 else vec(.902,.924,.979)
                v['c'][:,:3]=np.uint8(np.clip(v['c'][:,:3]*balance*ao[:,None],0.,255.))
            # Only the first four UV values are required for the arms. The
            # other channels may be used later for gestures or items.
            r[:,3]=r[:,3]*3*.5+1.5+6.*p.k
            r[:,4:]=0.
            fresh.append(('Cups_'+name,v,r,idx))
        built=combine(fresh)
        budget=[]
        for lod,level in enumerate(levels):
            keep=[a for a in level if not a[0].startswith(('Thread_','Young','Adult','male_'))]
            for piece in built:
                new=piece if lod==0 else simplify(piece,.511 if lod==1 else .171)
                # Simplification must never blend left and right poses.
                if new[0].startswith('Cups_'):
                    w=new[2]
                    w[:,3]=6.*p.k+3.*(new[1]['p'][:,1]>0.)
                keep.append(new)
            levels[lod]=keep
            budget.append(sum(len(a[3])//3 for a in keep))
        out=work/('Patio%02d.tj'%i)
        buffer=bytearray(struct.pack('<II',0x34334a54,len(levels)))
        for level in levels:
            buffer+=struct.pack('<II',0x34324a54,len(level))
            for k,v,r,f in level:
                f=np.ascontiguousarray(f,dtype='<u4')
                assert r.shape==(len(v),14) and np.isfinite(r).all() and np.isfinite(v['p']).all()
                assert f.max()<len(v)
                buffer+=struct.pack('<III',len(k),len(v),f.size)+k.encode('ascii')
                buffer+=v.tobytes()+np.ascontiguousarray(r,dtype='<f4').tobytes()+f.tobytes()
        out.write_bytes(buffer)
        print(out.name,budget,[n for n,*_ in built],flush=True)
if __name__=='__main__':
    if 'actors' in sys.argv or len(sys.argv)==1:bodies()
    if 'motion' in sys.argv or len(sys.argv)==1:generate()
