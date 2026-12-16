"""Local traffic links. Mapped streets, cubic changes of direction and checks for swept width."""
from District import *
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicSpline
from shapely.affinity import rotate
from shapely.ops import unary_union

def lane_on(name,s0,s1,d):
    p,w=trace(name)
    c=cumulative(p)
    f=CubicSpline(c,p,axis=0)
    t=np.linspace(s0,s1,ceil(abs(s1-s0)/2.7)+1)
    x=f(t)
    k=unit(f(t,1))
    y=np.stack([-k[:,1],k[:,0]],1)
    return x+y*d

def path(*segments,smooth=1.72):
    raw=np.vstack(segments)
    s=cumulative(raw)
    start=CubicSpline(s,raw,axis=0,bc_type='natural')
    t=np.linspace(0.,s[-1],ceil(s[-1]*5))
    p=gaussian_filter1d(start(t),smooth*5.,axis=0,mode='nearest')
    s=cumulative(p)
    f=CubicSpline(s,p,axis=0)
    t=np.linspace(0.,s[-1],round(s[-1]*2.))
    return f(t)
def links():
    # A left at the short Jafari slip then up towards Fanakhosro.
    # The district asphalt closes at world x=257.252. Start 8 m sooner so
    # the rear axle is on the mesh throughout the hidden entry turn.
    aj=lane_on('Jafari',237.,55.,1.449)
    aj2=lane_on('JafariLink',7.64,30.13,.13)
    out=lane_on('Fanakhosro',58.,248.,-1.683)
    east=path(aj,aj2,[(41.01,97.432),(40.43,101.07),(40.944,105.55),(42.316,109.02),(44.461,111.158)],out,smooth=1.99)
    # The curbside running lane, turning right from Qods.
    src=lane_on('FromQods',232.,16.,-2.711)
    dest=lane_on('Fanakhosro',19.,243.,1.793)
    right=path(src,[(-6.1,96.12),(-3.665,95.496),(-1.11,95.305),(2.78,95.916),(6.143,96.692)],dest,smooth=1.74)
    # A one-way cab feeder. Keep the park and the plaza rail clear.
    a=lane_on('CabReturn',143.,16.,-.014)
    b=lane_on('Maleki',15.,128.,1.164)
    feeder=path(a,[(38.412,20.372),(36.447,18.399),(35.34,15.74),(34.74,12.88),(33.225,9.321),
                   (31.07,5.92),(29.189,1.611),(28.47,-2.809)],b,smooth=2.12)
    return {'Jafari':east,'Qods':right,'Rank':feeder}
def footprint(v):
    p=arr(v)
    x,y,w,h,angle=p
    return rotate(box2(x-w,y-h,x+w,y+h),angle)
def neighbors(p,tag):
    # Report the precise intersections, within the sampled playable area only.
    area=LineString(p).buffer(1.21)
    conflicts=[]
    for district in (data/'districts.txt').read_text().splitlines():
        if district=='District':continue
        obstacles=arr((data/(district+'.obstacles')).read_text().split()).reshape(-1,5)
        if not len(obstacles):continue
        a,b,c,d=area.bounds
        for v in obstacles:
            x,y,w,h,angle=v
            if a-w-h<=x<=c+w+h and b-w-h<=y<=d+w+h and area.intersects(footprint(v)):conflicts.append((district,*v[:2].round(2).tolist()))
    return conflicts
def report(fleet=None):
    if fleet is None:fleet=links()
    area=masks()
    for name,p in fleet.items():
        k=unit(np.gradient(p,axis=0));t=cumulative(p)
        a=np.unwrap(np.arctan2(k[:,1],k[:,0]))
        r=1./np.maximum(.00001,np.abs(np.gradient(a,t)))
        road=area.buffer(-1.18)
        missing=~shapely.contains_xy(road,*p.T)
        close=near.query(p)[0]
        print(name,'len',round(t[-1]),'Rmin',round(r.min(),2),p[r.argmin()].round(2),'near',round(close.min(),2),'offroad',round(missing.sum()*.5,2),flush=True)
        if missing.any():print('  samples',p[missing][::max(1,int(missing.sum()/5))].round(2).tolist()[:6])
        print('  neighbors',neighbors(p,name)[:13])
def reserve():
    return unary_union([LineString(p).buffer(1.24) for p in links().values()])
def save():
    roads=links()
    report(roads)
    asphalt=masks().buffer(-1.226)
    for name,p in roads.items():
        if not shapely.contains_xy(asphalt,*p.T).all():raise RuntimeError(name+' outside asphalt')
        if near.query(p)[0].min()<6.75:raise RuntimeError('main road clearance')
        if neighbors(p,name):raise RuntimeError(name+' obstructions')
        xyz=sideSurface(p)+Z*.009
        (data/(name+'Run.walk')).write_text('\n'.join(map(fmt,xyz))+'\n')
        for other,x in roads.items():
            if other!=name:assert LineString(p).distance(LineString(x))>2.962
if __name__=='__main__':save()
