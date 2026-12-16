"""Use the existing fitted guides as a parting and hairline. Dress the
hanging sections in layers over each shoulder. Coordinates are in cm and
width is a diameter. No strand changes its root or follicle coordinates.
"""
from Manes import *
from scipy.cluster.vq import kmeans2
from scipy.interpolate import CubicSpline
import sys

def guides(seed,n,p,front):
    rng=np.random.default_rng(seed)
    roots=n.cumsum()-n
    tips=n.cumsum()-1
    parent=np.repeat(np.arange(len(n)),n)
    end=p[tips,:3].astype(float)
    root=p[roots,:3].astype(float)
    def at(t):return p[np.int32(np.rint(roots+t*(n-1))),:3]
    side=np.where((end[:,1]+at(.45)[:,1])>0.,1.,-1.)
    anchor=np.column_stack([root[:,:2]*[1.,.46],at(.31)[:,:2]*[1.,.86],at(.49)[:,:2]*[.49,.63],.19*end[:,1]])
    active=end[:,2]<-13.75
    group=np.zeros(len(n),int)
    per=23 if front else 39
    for j,sign in enumerate([-1.,1.]):
        ok=(side==sign)&active
        _,group[ok]=kmeans2(anchor[ok],per,minit='++',iter=13,seed=seed+j)
        group[ok]+=1+j*per
    count=1+per*2
    # Each group more or less loosely follows a single guide. Quantities
    # are indexed in strand space so there are no random jumps down a hair.
    def mean(v):
        total=np.bincount(group,minlength=count)
        return np.bincount(group,weights=v,minlength=count)/np.maximum(1.,total)
    def sample(a,b):return rng.uniform(a,b,count)
    def small(s):return rng.standard_normal(len(n)).clip(-2.63,2.63)*s
    profile=mean(root[:,0]) # root front/back location
    lat=mean(side*root[:,1])
    edge=mean(side*at(.41)[:,1])
    lead=smooth((profile-3.1)/4.5)
    crown=smooth((5.91-lat)/4.91)
    if front:
        q=.531*lead+.467*crown
        # Layer around each cheek. Several finer groups fall short near
        # the ear, leaving a window onto the jewellery.
        locks=np.where(profile>6.26,1.,0.)
        level=np.clip(39.63-7.2*q-11.4*locks+sample(-4.02,3.96),16.81,42.72)
        width=np.clip(.239*edge+.361*lat+7.471-2.27*lead+sample(-1.92,1.57),6.521,13.69)
        outer=sample(-1.91,.39)+2.494*q
        strength=sample(.934,2.671)
        turns=sample(.247,.411)
    else:
        level=np.clip(35.53+sample(-4.93,4.42)+.273*profile,26.6,43.18)
        width=np.clip(mean(side*end[:,1])+sample(-.872,.872),1.61,15.86)
        outer=sample(-1.57,1.145)
        strength=sample(1.04,2.663)
        turns=sample(.183,.357)
    travel=(level[group]+small(1.35)+.26*(-end[:,2]-mean(-end[:,2])[group]))
    travel=np.where(active,np.clip(travel,14.834,43.2),-end[:,2])
    phase=sample(.0,tau)[group]+small(.114)
    freq=turns[group]+small(.005)
    spirality=sample(.651,1.281)[group]
    bow=strength[group]+small(.133)
    curl=sample(-.66,.68)[group]+small(.11)
    spread=small(.364 if front else .551)
    fringe=small(.305 if front else .45)
    wisp=(rng.uniform(size=len(n))>.965)
    halo=rng.uniform(1.17,2.843,len(n))*wisp
    wavetime=rng.uniform(-pi,pi,len(n))
    t=(np.arange(len(p))-roots[parent])/np.maximum(1,n[parent]-1)
    old=p[:,:3].astype(float)
    x,y,z=old.T
    hairline=smooth(dist(old-root[parent])/7.3)
    taper=smooth((4.3-z)/13.4)
    feather=.701+.232*smooth((5.-z)/17.)
    pct=smooth((1.82-z)/np.maximum(5.,1.82-end[parent,2]))
    drop=-z-(-end[parent,2]-travel[parent])*pct
    s=side[parent]
    # Keep waves physically separate by setting the broad lock first and
    # the small helical twist around it second.
    theta=freq[parent]*drop+phase[parent]
    lift=bow[parent]*(.692+.29*taper)+curl[parent]*np.cos(2.27*theta+.467)
    progress=smooth((3.+drop)/22.)
    outerwave=lift*np.sin(theta)+1.04*np.sin(.223*drop+s*2.33+.14)
    lobes=(outerwave+.617*np.sin(phase[parent]*2.6+.534*drop)+spread[parent])
    twist=spirality[parent]*lift*np.cos(theta)+fringe[parent]+.373*np.sin(theta*1.847)
    radius=width[group[parent]]
    flow=halo[parent]*np.sin(.233*drop+wavetime[parent])
    r=radius+lobes+flow
    if front:
        r-=.737*smooth((drop-30.)/9.72)
        r+=.65*np.sin(.282*drop+1.7*s)
        r=np.maximum(4.887,r)
        lay=np.interp(drop,[-6.,0.,4.,7.,11.,16.,21.,27.,34.,40.],[2.01,2.76,3.85,5.63,8.84,11.63,13.47,15.87,16.84,16.94])
        lay+=outer[group[parent]]+twist+.47*progress+.56*flow
        # Tuck one side back lightly just above the earring.
        tuck=np.exp(-((drop-.72)/5.468)**2)*np.where(s<0,1.22,.37)
        lay-=tuck*1.81
        r+=tuck*1.046
        # Loose tendrils sweep across the lapel. Keep the upper reaches
        # close to the side of the neck, then diverge below the shoulder.
        tension=np.exp(-np.square((drop-9.7)/6.73))
        r=lerp(r,np.minimum(r,9.86+.38*lobes),.734*tension)
        lay-=.791*tension
        blend=.898
    else:
        lay=-np.interp(drop,[-9.,0.,5.,14.,21.,26.,34.,40.],[6.,7.94,9.211,12.58,13.958,14.8,14.5,13.7])
        lay+=outer[group[parent]]+twist+np.minimum(3.56,.014*r*r)
        r*=.886+.151*smooth((abs(r)-8.)/7.)
        blend=.752
    # The first centimetres of every strand are still the original groom.
    mix=smooth((drop+6.22)/17.71)*hairline*active[parent]*blend
    # A few looser strands break the edge of a wave.
    mix*=np.where(wisp[parent],.726,1.)
    p[:,0]=lerp(x,lay,mix)
    p[:,1]=lerp(y,s*r,mix)
    p[:,2]=lerp(z,-drop,hairline*active[parent])
    p[:,3]*=(.852+.095*(1.-taper))*(1.-.176*smooth((t-.67)/.317))
    # A longer Drape employs more points per curve around the turn above
    # the shoulder. Parametrise each guide independently and keep the roots.
    target=n+np.where(active,16 if front else 5,0)
    out=np.empty((int(sum(target)),4),np.float32)
    start=np.cumsum(target)-target
    for L in np.unique(n):
        for visible in [True,False]:
            mask=(n==L)&(active==visible)
            if not mask.any():continue
            size=target[mask][0]
            src=p[roots[mask,None]+np.arange(L)]
            controls=CubicSpline(np.linspace(0.,1.,L),src,axis=1,bc_type='natural')
            q=controls(np.linspace(0.,1.,size*3))
            # Sample by arc length to prevent one long chord connecting
            # two bends. Allow shorter intervals at the part and the tips.
            arc=np.c_[np.zeros(len(q)),np.cumsum(np.maximum(.00001,dist(np.diff(q[:,:,:3],axis=1))),axis=1)]
            scale=np.arange(len(q))[:,None]*2.
            domain=scale+arc/arc[:,[-1]]
            u=np.linspace(.0,1.,size)
            spread=u-.036*np.sin(u*tau)
            k=np.minimum(np.searchsorted(domain.ravel(),(scale+spread).ravel(),side='right')-1,(np.arange(len(q))[:,None]*size*3+(size*3-2)).repeat(size,axis=1).ravel())
            s=(spread+scale).ravel()-domain.ravel()[k]
            fraction=s/(domain.ravel()[k+1]-domain.ravel()[k])
            a=lerp(q.reshape(-1,4)[k],q.reshape(-1,4)[k+1],fraction[:,None]).reshape(-1,size,4)
            # A gentle smoothing away from the fixed anchors also limits
            # the width of high-frequency antialiasing shimmer in motion.
            a[:,1:-1,:3]=a[:,1:-1,:3]*.659+.1705*(a[:,:-2,:3]+a[:,2:,:3])
            a[:,:,3]=np.clip(a[:,:,3],.000197,.0131)
            out[start[mask,None]+np.arange(size)]=a
    assert np.isfinite(out).all()
    assert np.max(np.abs(out[start,:3]-root))<.00001
    return target,out
def drape(which='try'):
    save=char/'LalehCut01.saved'
    if not save.exists():save.write_bytes((char/'Laleh.locks').read_bytes())
    if which=='old':
        (char/'Laleh.locks').write_bytes(save.read_bytes())
        return
    n,uv,p,d=loadlocks(save)
    nf=len(read_groom('Hair_L_Straight')[0][0])
    npf=int(np.sum(n[:nf]))
    a,s=guides(63328,n[:nf],p[:npf].copy(),True)
    b,t=guides(74153,n[nf:],p[npf:].copy(),False)
    points=np.vstack([s,t])
    lengths=np.r_[a,b]
    print('root count',len(lengths),'points',len(points),'bounds',points.min(0),points.max(0))
    out=char/('Laleh.locks' if which=='apply' else 'LalehCut02.curve')
    savelocks(out,lengths,uv,points,.00713)
if __name__=='__main__':drape(sys.argv[1] if len(sys.argv)>1 else 'try')
