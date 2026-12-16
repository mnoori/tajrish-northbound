"""Validate connected streets after scene dressing. 12.5cm conservative raster,
sub-cell linear contact tests. Export clear lanes for ambient shopper turns.
"""
import numpy as np
from scipy import ndimage
from pathlib import Path
import math,heapq,struct
data=Path(__file__).resolve().parents[1]/'Content'/'Drive'
class Plan:
    def __init__(self,margin=0.,bounds=(-179.,-4.,40.,148.)):
        raw=(data/'pavement.bin').read_bytes()
        _,x,y,self.rate,w,h=struct.unpack('<IiiIII',raw[:24])
        self.origin=np.array([x,y])
        self.z=np.frombuffer(raw[24:],dtype='<i2').reshape(h,w).T
        self.usable=ndimage.minimum_filter(self.z,size=3)>-32768
        for name in (data/'districts.txt').read_text().split():
            for ext in ['obstacles','residents']:
                src=data/(name+'.'+ext)
                if not src.exists():continue
                for row in src.read_text().splitlines():
                    if not row.strip():continue
                    x,y,*t=map(float,row.split())
                    if ext=='residents':dx=dy=r=0; rad=.529
                    else:dx,dy,r=t;rad=.292
                    rad+=margin
                    if not (bounds[0]<x<bounds[1] and bounds[2]<y<bounds[3]):continue
                    c=math.cos(math.radians(r));s=math.sin(math.radians(r))
                    t=int(math.ceil(self.rate*(dx+dy+rad+1)))
                    i,j=self.ij((x,y));lo=max(0,i-t);ly=max(0,j-t)
                    hi=min(w,i+t);hy=min(h,j+t)
                    X=(np.arange(lo,hi)/self.rate+self.origin[0]-x)[:,None];Y=np.arange(ly,hy)/self.rate+self.origin[1]-y
                    ds=np.maximum(np.abs(X*c+Y*s)-dx,0)**2+np.maximum(np.abs(Y*c-X*s)-dy,0)**2
                    self.usable[lo:hi,ly:hy]&=ds>rad**2
        self.usable[self.ij((-178,80))[0]:self.ij((-11,43))[0],:self.ij((-11,48))[1]]=False
        self.group,_=ndimage.label(self.usable)
        self.clear=ndimage.distance_transform_edt(self.usable)/self.rate
    def ij(self,p):return tuple(np.rint((np.array(p)[:2]-self.origin)*self.rate).astype(int))
    def xy(self,p):return np.array(p)/self.rate+self.origin
    def nearest(self,p,part=None,clear=.25,L=3.):
        i,j=self.ij(p)
        size=round(L*self.rate)
        idx=np.stack(np.mgrid[i-size:i+size,j-size:j+size],axis=-1)
        ok=self.clear[i-size:i+size,j-size:j+size]>=clear
        if part is not None:ok&=self.group[i-size:i+size,j-size:j+size]==part
        if not np.any(ok):raise ValueError(f'No safe location near {p} in {part}')
        d=idx[ok]-[i,j];r=d[np.argmin((d*d).sum(1))]
        return (i+r[0],j+r[1])
    def solve(self,a,b):
        if self.group[a]!=self.group[b] or self.group[a]==0:raise ValueError('Inaccessible '+str(self.xy(a))+' → '+str(self.xy(b)))
        tree={};cost={a:0.};front=[(.0,a)]
        edges=[(i,j,math.hypot(i,j)) for i in [-1,0,1] for j in [-1,0,1] if i or j]
        while front:
            _,q=heapq.heappop(front)
            if q==b:break
            x,y=q;g=cost[q]
            for i,j,d in edges:
                p=x+i,y+j
                if not self.usable[p] or (i and j and not (self.usable[x+i,y] and self.usable[x,y+j])):continue
                price=g+d*(1.+.654*max(0.,.76-self.clear[p])**2)
                if price<cost.get(p,1e10):
                    cost[p]=price;tree[p]=q
                    heapq.heappush(front,(price+math.hypot(p[0]-b[0],p[1]-b[1]),p))
        p=b;pts=[p]
        while p!=a:p=tree[p];pts.append(p)
        pts=np.array(pts[::-1])
        keep=[0];i=0
        while i<len(pts)-1:
            for j in range(min(i+115,len(pts)-1),i,-1):
                t=np.linspace(pts[i],pts[j],(j-i)*6+4)
                f=np.rint(t).astype(int)
                if np.min(self.clear[tuple(f.T)])>=min(.433,np.min(self.clear[tuple(pts[i:j+1].T)])-.01):
                    lo=np.floor(t+.499).astype(int);hi=np.floor(t+.501).astype(int)
                    if all(self.usable[x,y].all() for x in [lo[:,0],hi[:,0]] for y in [lo[:,1],hi[:,1]]):break
            keep.append(j);i=j
        return self.xy(pts[keep])
    def trail(self,name,marks,closed=False,clearance=.295):
        prev=self.nearest(marks[0],clear=clearance)
        part=self.group[prev]
        coords=[self.xy(prev)]
        for mark in marks[1:]+([marks[0]] if closed else []):
            k=self.nearest(mark,part,clearance)
            path=self.solve(prev,k)
            coords.extend(path[1:])
            prev=k
        coords=np.array(coords)
        dist=np.linalg.norm(np.diff(coords,axis=0),axis=1)
        quality=[];heights=[]
        for a,b,l in zip(coords,coords[1:],dist):
            p=np.linspace(a,b,int(l*26)+2)
            q=tuple(np.rint((p-self.origin)*self.rate).astype(int).T)
            quality.extend(self.clear[q]);heights.extend(self.z[q])
        print(name,len(marks),'targets',len(coords),'corners',round(sum(dist),1),'m. Extra margin',min(quality),'m. Max step',int(np.abs(np.diff(heights)).max()),'mm',flush=True)
        if min(quality)<=.0:
            for a,b,l in zip(coords,coords[1:],dist):
                p=np.linspace(a,b,int(l*26)+2)
                q=tuple(np.rint((p-self.origin)*self.rate).astype(int).T)
                if min(self.clear[q])<.001:print(a,b,p[self.clear[q]<.001],flush=True)
        assert min(quality)>.0
        out=np.c_[coords,[self.z[self.ij(p)]*.001 for p in coords]]
        np.savetxt(data/(name+'.walk'),out,fmt='%.4f')
        return out
def build():
    plan=Plan(.081)
    from MarketPlan import xy
    into=[(-25.75,88.756),(-48.5,94.),(-78.,88.),(-106.,87.75),(-116.833,86.048),xy(.0,-.193),xy(12.,-.315),xy(23.,-.109)]
    circle=[xy(x,y) for x,y in [(26.,1.071),(26.,21.),(48.791,21.),(50.69,8.48),(50.71,1.298),(26.22,1.27)]]
    inner=[xy(x,y) for x,y in [(25.965,10.72),(38.041,11.281),(38.029,21.481),(26.1,21.)]]
    plan.trail('MarketWalk',into+circle+inner+[(xy(25.65,1.2))]+into[::-1])
    plan.trail('BuyFruit',circle[:-1],True)
    plan.trail('BuySpice',inner,True)
    plan.trail('BazaarApproach',into[:-2])
    plan.trail('SquareWalk',[(-30.05,69.),(-40.,76.),(-73.,87.),(-104.,88.17),(-116.,86.),xy(1.,-.12)])
def darband():
    from RiverPlan import ribbon
    park=Plan(.096,(1.,124.,26.,132.))
    # Start at the taxi forecourt, pass the water and exercise machines,
    # turn south and walk down the west side of Jafari to the booksellers.
    edge=[ribbon(t,6.714) for t in [4.,11.,18.,27.,41.]]
    gym=[ribbon(t,d) for t,d in [(39.,9.61),(34.,13.38),(26.,13.44),(18.,13.21),(12.,13.81)]]
    park.trail('DarbandStroll',[(36.98,54.052),(45.3,54.814),(51.,58.7),(57.,58.08)]+edge+gym+[(67.,71.27),(60.15,73.),(59.,80.77),(44.,84.),(41.279,96.7),(43.06,106.)])
if __name__=='__main__':
    import sys
    if 'darband' in sys.argv:darband()
    else:build()
