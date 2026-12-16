"""Conform a second sweep of follicles to each sculpt and keep the crown clear of the skin."""
import numpy as np
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh
from Citizens import vec,unit,dist,smooth
class Wrap:
    def __init__(self,scalp):
        self.scene=rtc.EmbreeScene()
        self.center=vec(-.71,0.,5.1)
        s=scalp.mesh
        self.mesh=TriangleMesh(self.scene,np.float32(s.pos-s.pivot),np.int32(scalp.tri))
    def range(self,rays):
        shape=rays.shape
        rays=np.ascontiguousarray(rays.reshape(-1,3),dtype='<f4')
        origins=np.tile(np.float32(self.center),(len(rays),1))
        result=self.scene.run(origins,rays,output=1)
        return np.where(result['geomID']<0,6.9,np.minimum(result['tfar'],13.08)).reshape(shape[:-1])
    def adjust(self,q,u,rng,covered):
        p=q[:,:3]
        delta=p-self.center
        d=dist(delta)
        rays=unit(delta)
        skin=self.range(rays)
        lift=smooth(u/.246)
        shift=skin-d-.032*(1.-lift)+lift*(.246 if covered else .306)
        w=smooth((p[:,2]-1.2)/3.46)
        p+=rays*(w*np.clip(shift,.0,1.832))[:,None]
        return q
    def comb(self,i,rng):
        # Two banks of hair combed from the hairline over the parietal ridge.
        # Spherical longitude about the vertical. Theta is measured from the top.
        covered=i in [3,7,9]
        count=18900 if covered else 12100
        step=14 if covered else 12
        side=rng.choice([-1.,1.],(count,1))
        def g():return rng.normal(0.,1.,(count,1))
        def r():return rng.random((count,1))
        x=r()**.9
        az=(.018+1.68*x)*side
        turn=az.copy()
        if i in [1,7,11]:turn+=(-.091 if i==1 else .111)*(1.-x)**2
        hairline=np.interp(x,[0.,.138,.409,.491,.526,.618,.668,.715,.748,.857,1.],
                    [1.021,1.004,.968,1.031,1.061,1.098,1.281,1.481,1.677,1.585,1.55])
        if i in (1,9,11):hairline+=.027
        hairline+=.0121*g()+.016*np.sin(az*8.+.32)
        t=np.linspace(0.,1.,step)
        spread=(r()**1.83)*.478
        seed=hairline-spread
        bend=.18*np.sin(az*6.431+1.32)+.082*g()
        length=.966+.481*r()+.13*bend
        if i==9:length*=.866
        s=t*length
        drop=np.clip((x-.23)*1.331,.0,1.)
        arc=seed-s*(1.-.921*drop)+s*s*(.071+.037*bend)
        angle=turn+side*s*(.127+.728*drop+.32*smooth(x/.321)+.143*np.sin(az*3.7+.45)+.077*g())
        if i in [1,11]:angle+=side*s*(.15+.443*(1.-x))
        angle+=.016*np.sin(17.*s+3.5*az)*smooth(s/.46)
        if i==9:
            # The two banks part by 1–2 mm, with shorter wisps crossing the root.
            part=smooth((.114-x)/.11)
            angle-=(.013+.144*s)*side*part
            angle+=part*(.016*g()+.011*np.cos(6.75*s+az*.17))
        rays=np.stack([np.cos(angle)*np.sin(arc),np.sin(angle)*np.sin(arc),np.cos(arc)],axis=-1)
        lift=r()**1.17
        radius=.164+.21*lift+.151*np.sin(az*3.+.56)**2
        if i in (3,9,1,11):radius+=.367*lift+.241
        if i==9:radius+=.493*lift
        if i==7:radius*=.686
        radius*=.84+.16*np.sin(az*18.+.546)
        radius=np.maximum(.038,radius)
        w=smooth(s/.199)*(.54+.58*np.cos(np.pi*(s-.43)))
        fluff=.031*np.sin(11.4*s+az*5.)+.008*g()
        offset=(radius+fluff)*w-.038*(1.-smooth(t/.139))
        depth=self.range(rays)
        points=self.center+rays*(depth+offset)[:,:,None]
        widths=(.0086+.0053*r())*(1.-.842*smooth((t-.65)/.36))
        q=np.concatenate([points,widths[:,:,None]],axis=2)
        uv=np.c_[x.ravel(),spread.ravel()]
        return np.full(count,step),uv,q.reshape(-1,4)
