"""Near-field strand grooms for the real-time cast, in centimetres around the neck."""
from Citizens import faceplate,prepare,FIBRES,Scalp,vec,data,sys,np,char,dist,smooth,unit
from Manes import savelocks,loadlocks
from pathlib import Path
def make(i):
    s=faceplate(i);b=prepare(i);tag='Local%02d'%i
    face=Scalp(s)
    face.fitted(FIBRES[i],1.33)
    n,uv,p,diameter=loadlocks(char/(s.tag+'.locks'))
    rng=np.random.default_rng(60113+i*7)
    front=s.front-s.pivot
    roots=np.r_[0,np.cumsum(n[:-1])]
    choose=np.where(n>1)[0]
    target=39300 if s.female else 34720
    if len(choose)>target:choose=np.sort(rng.choice(choose,target,replace=False))
    count=np.maximum(2,np.minimum(n[choose],18 if i in [1,5,11] else 14))
    parent=np.repeat(choose,count)
    k=np.arange(len(parent))-np.repeat(np.cumsum(count)-count,count)
    u=k/np.maximum(1,np.repeat(count,count)-1)
    indexes=roots[parent]+np.rint((n[parent]-1)*u).astype(int)
    q=p[indexes].copy()
    # Tiny cover over the crown, with flyaway variation driven by a stable strand seed.
    outward=unit(q[:,:3]-vec(-.015,.0,3.1))
    fullness=smooth((q[:,2]+3.6)/9.)*smooth(u/.27)*rng.uniform(.14,.51,len(n))[parent]
    if i not in (3,7,9):q[:,:3]+=outward*fullness[:,None]
    else:
        # Loosely pinned cloth compresses the hair while leaving forehead and temples visible.
        press=(1.-smooth((q[:,0]-4.9)/3.5))*smooth((u+.22)/.52)
        q[:,:3]-=outward*(press*.237)[:,None]
        excess=smooth((q[:,2]-11.7)/6.)*press
        q[:,2]-=np.maximum(.0,q[:,2]-13.5)*.924*excess
    if s.female:
        from Hairline import Wrap
        wrap=Wrap(face)
        q=wrap.adjust(q,u,rng,i in (3,7,9))
    q[:,3]=np.clip(q[:,3]*1.39,.000713,.0187)
    lengths=[count];tex=[uv[choose]];points=[q]
    if i in (1,3,7,9,11):
        line,coords,fibres=wrap.comb(i,rng)
        lengths.append(line);tex.append(coords);points.append(fibres)
    if i in [0,4,6,8,10]:
        style={0:'Mustache_S_Full',4:'Beard_S_Full',6:'Beard_M_Curly',8:'Beard_S_Uneven',10:'Beard_S_Uneven'}[i]
        for n,uv,p,r,roots,d,N,ix,w in face.conform(style):
            count=np.clip(n,2,9)
            parent=np.repeat(np.arange(len(n)),count)
            k=np.arange(len(parent))-np.repeat(np.cumsum(count)-count,count)
            u=k/np.maximum(1,count[parent]-1)
            indices=roots[parent]+np.rint((n[parent]-1)*u).astype(int)
            center=p[roots][parent]
            shift=p[indices]-center
            if i in [8,10]:shift*=.284 if i==8 else .147
            q=center+shift+d[parent]-s.pivot-N[parent]*(.06*(1.-smooth(u/.41)))[:,None]
            q=np.c_[q,np.clip(2.*r[indices],.00028,.0143)]
            lengths.append(count);tex.append(uv);points.append(q)
    n=np.concatenate(lengths);uv=np.concatenate(tex);p=np.vstack(points)
    if i in (3,7,9):
        from SilkStreet import tucked
        p[:,:3]=tucked(p[:,:3])
    assert np.isfinite(p).all() and n.sum()==len(p)
    density=.0195 if s.female else .01766
    savelocks(char/(tag+'.locks'),n,uv,p,density)
    (data/(tag+'.scalp')).write_text(' '.join(str(t) for t in [*(100*b.hp),(1.019 if s.female else .994)])+'\n')
    print('ready',tag,len(n),len(p),flush=True)
if __name__=='__main__':
    for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(12)):make(i)
