"""Actor-specific styling measured in the facial bind pose.
Work in centimetres in this file, like the signed expression packets.
"""
import numpy as np
from Form import unit,dist,smooth
def eyelids(items,k,lod):
    if lod!=0:return items
    out=[]
    for name,v,r,f in items:
        if name!='Silhouette' or len(v)%18 or v['uv'][2,0]!=.125 or r[0,9]>=0:
            out.append((name,v,r,f))
            continue
        v=v.copy()
        r=r.copy()
        # Each pair is a ribbon around one cubic guide. Recover the lash
        # centre and width separately so the root points remain welded.
        pts=v['p'].astype(float).reshape(-1,9,2,3)*100.
        q=pts.mean(2)
        handle=pts[:,:,1]-q
        radius=dist(handle)
        rig=r.reshape(-1,9,2,14)
        w=np.rint(rig[:,:,0,1]*16777216.).astype('i4')
        blink=(np.stack([w>>16,(w>>8)&255,w&255],-1)-128)*(2.403/127.)
        upper=blink[:,-1,2]-blink[:,0,2]<-.031
        # Lift from a natural lash at the inner corner to a curl at the
        # outer edge. Allow a few straight sections to catch the light.
        u=np.linspace(0.,1.,9)[None,:]
        s=np.sign(q[:,0,1])
        length=dist(q[:,-1]-q[:,0])
        uv=v['uv'][::18,1]
        edge=smooth((abs(q[:,0,1])-1.986)/1.991)
        style={13:.825,1:.49,3:.33,5:.814,7:.194,9:.617,11:.581}.get(k,.107)
        density=(.765+style*.915)*(.811+.354*edge)*(.846+.391*uv)
        curl=(.235+.462*style)*(.859+.232*edge)*(.587+.418*uv)
        reach=.911+.305*style
        lift=length*curl*upper
        splay=(.014+.082*style)*s*edge*upper
        delta=q-q[:,:1]
        move=delta*(((reach-1.)*upper)[:,None,None])
        move[:,:,0]-=.232*lift[:,None]*u**2
        move[:,:,1]+=splay[:,None]*u**1.37
        move[:,:,2]+=lift[:,None]*u**1.521
        # Curled lashes follow the lid edge when closing. Recover motion
        # before re-packing every axis so no carries bleed between channels.
        blink-=move
        blink[:,:,0]-=(.056*style*upper)[:,None]*u**1.9
        blink[:,:,2]-=(.053*style*upper)[:,None]*u**1.8
        packed=np.clip(128+np.rint(blink*127./2.403),1,255).astype('i4')
        code=((packed[:,:,0]<<16)+(packed[:,:,1]<<8)+packed[:,:,2])/16777216.
        rig[:,:,:,1]=code[:,:,None]
        width=np.maximum(radius,.0054)
        width*=np.where(upper[:,None],density[:,None],.937)
        width*=(1.-.577*smooth((u-.734)/.26))
        # The darkest upper fibres are angled toward the subject's eyes,
        # allowing the wet curve of the lower lid to stay in view.
        path=unit(np.gradient(q+move,axis=1))
        h=unit(handle)
        inplane=unit(np.cross(path,np.broadcast_to(np.array([1.,0.,-.745]),path.shape)))
        flip=np.sign((h*inplane).sum(-1))
        h=unit(h*.321+inplane*(flip*.679)[:,:,None])
        b=(q+move)[:,:,None,:]+np.array([-1.,1.])[None,None,:,None]*width[:,:,None,None]*h[:,:,None,:]
        v['p']=b.reshape(-1,3)*.01
        v['c'][:,:3]=np.clip(v['c'][:,:3]*(1.-.498*style),0.,255.).astype('u1')
        out.append((name,v,r,f))
    return out
