"""Groom fallback for graphics configurations without native strands.
Build from the styled guide curves in the joint frame. The vertex positions
are in metres, at the same neck pivot as the detailed, strand-rendered groom.
"""
from Manes import *
def swatch(tag):
    female=tag=='Laleh'
    lengths,uv,raw,gauge=loadlocks(char/(tag+'.locks'))
    root=lengths.cumsum()-lengths
    rng=np.random.default_rng(81297)
    m=Mesh(tag+'Cut')
    hair=raw[:,:3].astype(float)
    end=hair[root+lengths-1]
    drop=dist(end-hair[root])
    weights=(.31+np.sqrt(np.clip(drop/18.,.04,1.6)))*smooth((lengths-2.)/3.)
    # Broad underlayers for coverage, mixed-width locks above, and a sparse fringe.
    n=17 if female else 10
    t=np.linspace(0.,1.,n)
    for j,(count,half) in enumerate([(1498,.28),(1531,.105),(860,.039)]):
        ids=rng.choice(len(root),size=count,replace=False,p=weights/np.sum(weights))
        first=root[ids]
        L=lengths[ids]
        # Interpolate even access to the original fibre. Hair splines are not all the same length.
        u=first[:,None]+t*(L[:,None]-1.)
        k=np.floor(u).astype(int)
        q=lerp(hair[k],hair[np.minimum(k+1,len(hair)-1)],(u-k)[...,None])
        tan=unit(np.gradient(q,axis=1))
        radial=unit((q-Z*3.5)*[1.,1.,.88])
        front=smooth((-q[:,:,2]-1.)/9.)*smooth((q[:,:,0]-2.9)/6.4)
        # Keep the surface facing away from the skull as the front waves come down.
        radial=unit(lerp(radial,unit(np.stack([np.ones_like(front),np.sign(q[:,:,1])*.45,np.zeros_like(front)],2)),front[...,None]))
        a=unit(np.cross(tan,radial))
        nrm=unit(np.cross(a,tan))
        for i in range(1,n):
            swap=np.einsum('ij,ij->i',a[:,i],a[:,i-1])<0.
            a[swap,i]*=-1.
        twist=rng.uniform(-.54,.588,size=(count,1,1))*(1.-.49*j*.5)
        dirs=unit(a+twist*nrm)
        width=half*rng.uniform(.69,1.26,(count,1))*(.74+.26*smooth(t/.127))*(.049+.951*smooth((1.-t)/(.263+.085*j)))
        pts=q[:,:,None,:]+dirs[:,:,None,:]*width[:,:,None,None]*np.array([-1.,1.])[None,None,:,None]
        tuck=(-.064+j*.046)*smooth(t/.16)-.056*(1.-smooth(t/.08))
        pts+=nrm[:,:,None,:]*tuck[None,:,None,None]
        # Soften abrupt normal changes in a folded strip.
        norms=unit(np.broadcast_to(nrm[:,:,None,:]*.292+radial[:,:,None,:]*.708,pts.shape))
        tex=np.empty((count,n,2,2))
        tex[:,:,:,0]=np.array([0.,1.])[None,None,:]
        tex[:,:,:,1]=t[None,:,None]
        row=rng.uniform(.0,1.,(count,1))
        tone=np.array([63.,33.,23.,255.] if female else [41.,29.,21.,255.])
        colors=(.72+.45*row+.36*row**5)*(.79+.317*t)
        rgba=np.clip(colors[:,:,None,None]*tone,0,255).repeat(2,axis=2)
        rgba[:,:,:,3]=rng.uniform(.0,255.,size=(count,1,1))
        start=np.arange(n*2*count,dtype='i4').reshape(count,n,2)[:,:-1,:1]
        faces=(start+np.array([0,2,3,0,3,1])[None,None,:]).reshape(-1,3)
        m.raw('Brushed',pts*.01,faces,rgba,norms,tex)
    m.save()
    print('Made',tag,'hair cards',flush=True)
if __name__=='__main__':
    for tag in ['Laleh','Roham']:swatch(tag)
