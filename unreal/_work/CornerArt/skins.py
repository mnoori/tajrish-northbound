"""Add meter-scaled apartment facades over the measured shells.

The simulated Far material uses alpha as an atlas index. Per-pixel RGB
variation should tint one selected finish. It must not alter that index.
"""
from basis import *

def skins(w):
    r=w.r
    blocks=0
    for path in sorted(cache.glob('AtlasDistant*.tj')):
        name=path.stem
        if not any(row.startswith(name+'\t') for row in w.previous):continue
        m=Mesh('CornerFaces'+name[-2:])
        rng=seed(name+' select a plaster colour per parcel')
        for k,v,_,f in Levels.read(name)[0]:
            if k!='Far':continue
            pairs=f.reshape(-1,6)
            assert np.all(pairs[:,0]==pairs[:,3]) and np.all(pairs[:,2]==pairs[:,4])
            idx=pairs[:,[0,1,2,5]]
            q=v['p'][idx].astype(float)
            # Ignore rooftop boxes with a flat theme already.
            keep=(q[:,3,2]-q[:,0,2]>2.8)&(q[:,1,2]==q[:,0,2])
            idx=idx[keep];q=q[keep]
            widths=dist(q[:,1]-q[:,0])
            heights=q[:,3,2]-q[:,0,2]
            u=unit(q[:,1]-q[:,0]);normal=np.cross(u,Z)
            # Seal edges at the corners. Small outward relief prevents coplanar flicker.
            q+=normal[:,None,:]*.037+u[:,None,:]*np.array([-.052,.052,.052,-.052])[None,:,None]
            _,first,order=np.unique(q[:,3,2],return_index=True,return_inverse=True)
            theme=np.array([rng.randrange(10) for _ in first])[order]
            # Horizontal repeats align to mullions. Vertical repeats align to floors.
            cycles=np.maximum(1.,np.round(widths/13.6))
            width=np.where(widths<9.,widths,13.6*cycles)
            h=np.maximum(2.,np.round(heights/3.15))*3.1525
            uv=quv[None,:,:]*np.stack([width,h],axis=-1)[:,None,:]+.017
            co=v['c'][idx].astype(float)
            co[:,:,3]=np.rint(255.*(theme[:,None]+.47)/10.)
            co[:,:,:3]=np.clip(co[:,:,:3]*1.05+8,0,255)
            fs=qq[None,:,:]+np.arange(len(q))[:,None,None]*4
            m.raw('Far',q,fs,co,np.repeat(normal,4,axis=0),uv)
            blocks+=len(first)
        w.bake(m,815.,False,'far')
    w.report['stabilizedFacades']=blocks
    print('Facade themes',blocks,flush=True)

def mobile_windows(w,arrays):
    """Small phone silhouettes and ribbons at prominent angles, no atlas fetch."""
    m=Mesh('Windows')
    for key,v,f in arrays:
        if key!='Far':continue
        q=v['p'].reshape(-1,4,3).astype(float)
        normals=v['n'].reshape(-1,4,3)[:,0,:].astype(float)
        colors=v['c'].reshape(-1,4,4)
        p=q.mean(1)[:,:2]
        proximity,j=w.near.query(p)
        ss=w.road_samples[j]
        for i in range(len(q)):
            width=dist(q[i,1]-q[i,0]);height=q[i,3,2]-q[i,0,2]
            if width<3.1 or height<4.:continue
            near=min(dist(p[i]-w.O),dist(p[i]-CENTER))
            if proximity[i]>(133. if near<155. else 69.):continue
            t=w.r.center(ss[i]+np.array([-45.,0.,45.]))-p[i]
            if max(t@normals[i,:2])<.2:continue
            a=q[i,3];u=unit(q[i,1]-q[i,0]);N=normals[i];theme=int(colors[i,0,3]*10./255)
            rows=max(1,round(height/3.18)-1);dy=3.16
            if near>115. and proximity[i]>45.:
                cols=1 if width<16. else 2
            else:
                cols=max(1,min(8,round(width/(4.1 if theme%2 else 6.2))))
            d=width/cols
            ledge=np.minimum(.66,dy*.11)
            offsets=np.arange(rows)*dy
            levels=np.broadcast_to(offsets[:,None],(rows,cols))
            x=np.broadcast_to((np.arange(cols)+.5)*d,(rows,cols))
            ctr=a+N*.062+x[...,None]*u-(levels[...,None]+1.68)*Z
            dx=np.minimum(6.45,d*(.41 if theme%3 else .33))
            dz=.96 if theme%2 else .782
            corners=ctr[:,:,None,:]+(quv[:,0]-.5)[None,None,:,None]*2*dx*u-(quv[:,1]-.5)[None,None,:,None]*2*dz*Z
            indices=qq[None,:,:]+np.arange(rows*cols)[:,None,None]*4
            uvslot=(i+np.arange(rows*cols)*7+theme)%16
            uv=quv[None,:,:]*[.232,.23]+np.stack([uvslot%4,uvslot//4],axis=1)[:,None,:]*.25+.009
            glass=['b6c2c9','c0c9cc','d5c9bc','c7cdce','9cb3bf'][theme%5]
            m.raw('InteriorGlass',corners,indices,glass,N,uv)
            if near<112. and width>7.:
                base=a+N*.055-(offsets[:,None]+2.81)*Z
                pts=np.stack([base,base+u*width,base+u*width+Z*ledge,base+Z*ledge],axis=1)
                m.raw('Stone',pts,qq[None]+np.arange(rows)[:,None,None]*4,
                      'd0bb9f' if theme%2 else '867966',N)
    return list(m.flat())
