"""Walking directions to landmarks, derived from runtime collision and surface data.

Every routable cell stores a height in mm and one downhill direction per destination.
Reverse Dijkstra shares the resulting field between residents, HUD and map. The bridge
is baked as a second surface with ramp connections only at matching elevations.
World XY in metres. +X north, +Y east. No online map service.
"""
from pathlib import Path
import numpy as np
import struct, itertools
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

root=Path(__file__).resolve().parents[1]
game=root/'Content'/'Drive'
stops=np.loadtxt(game/'Stops.tsv')
r=4
absent=-32768
def fields(name):
    with (game/(name+'.bin')).open('rb') as f:
        _,x,y,m,w,h=struct.unpack('6i',f.read(24))
        raw=np.fromfile(f,'<i2').reshape((h,w))
    stride=m//r
    assert stride*r==m
    z=raw[::stride,::stride].copy()
    # A bilinear game sample needs all four fine cells.
    for j,i in [(0,1),(1,0),(1,1)]:
        z[raw[j::stride,i::stride]==absent]=absent
    ys,xs=np.indices(z.shape)/r
    return xs+x,ys+y,z
def obstructions(x,y,z):
    # Conservative outset for the player plus distance to a chord between samples.
    for kind in ('Shared','DriveSouth'):
        boxes=np.loadtxt(game/(kind+'.obstacles'),ndmin=2)
        for px,py,a,b,bearing in boxes:
            p=np.deg2rad(bearing)
            s,c=np.sin(p),np.cos(p)
            e=np.hypot(a,b)+.79
            x0=int((px-x[0,0]-e)*r)
            y0=int((py-y[0,0]-e)*r)
            w=int(2*e*r)+3
            if x0>=x.shape[1] or y0>=x.shape[0] or x0+w<=0 or y0+w<=0:continue
            area=np.s_[max(y0,0):y0+w,max(x0,0):x0+w]
            u,v=x[area]-px,y[area]-py
            f=np.maximum(0.,np.abs(u*c+v*s)-a)
            t=np.maximum(0.,np.abs(u*s-v*c)-b)
            z[area][f*f+t*t<.343**2]=absent
def visitors(x,y,z):
    tag=np.zeros_like(x)
    for kind in ('Shared','DriveSouth'):
        people=game/(kind+'.residents')
        if not people.is_file() or people.stat().st_size<5:continue
        for px,py,*_ in np.loadtxt(people,ndmin=2):
            u=int(round((px-x[0,0])*r));v=int(round((py-y[0,0])*r))
            s=6
            if u<0 or v<0 or u>=x.shape[1] or v>=x.shape[0]:continue
            area=np.s_[max(v-s,0):v+s+1,max(u-s,0):u+s+1]
            d=np.hypot(x[area]-px,y[area]-py)
            tag[area]+=np.exp(-.5*(d/.417)**2)*10
    return tag
def horizon(x,y,z):
    t=np.loadtxt(game/'avenue.tsv')[:-1]
    x0=x.ravel();y0=y.ravel()
    h=t[:,1:3]
    tangent=np.roll(h,-1,0)-np.roll(h,1,0)
    tangent/=np.linalg.norm(tangent,axis=1,keepdims=True)
    d,id=cKDTree(h).query(np.stack((x0,y0),axis=1),workers=3)
    across=((x0-h[id,0])*-tangent[id,1]+(y0-h[id,1])*tangent[id,0]).reshape(x.shape)
    d=d.reshape(x.shape);s=t[id,0].reshape(x.shape)
    # Include both sidewalks between the stop and square. Crossing the loop
    # is more expensive than following a pedestrian path to a marked crossing.
    outer=(across>5.45)&(across<9.72)
    roadway=(d<9.7)&(s>3270.)
    across_to_square=(d<=9.67)&(s<71.)
    street=(roadway|across_to_square)&(across>-5.96)
    z[street&~outer]=-22
    z[street&outer&(z==absent)]=110
    pen=np.zeros_like(x)
    pen[street&~outer]=4.77
    # The ornamental island is part of the plaza mesh. It is deliberately
    # absent from the outer pavement map. Prefer its four paved garden axes.
    island=(across<=-5.659)&((s>3294.)|(s<16.))&(np.abs(x)<33.)&(y>=1.)&(y<86.)
    z[island]=121
    from shapely import LineString, Point, unary_union, contains_xy
    center=(3.22,41.8)
    paths=unary_union([Point(center).buffer(11.51),
        LineString([(-20,41.96),(-2,41.84),(27.8,41.64)]).buffer(2.74),
        LineString([(-5.34,4.46),(1.48,18.11),center,(.57,83.8)]).buffer(1.71),
        LineString([(-20.,14.93),center,(23.42,62.06)]).buffer(1.08),
        LineString([(21.8,17.76),center,(-19.06,62.52)]).buffer(1.08)])
    pen[island]=np.where(contains_xy(paths,x[island],y[island]),.0,11.82)
    offset=np.loadtxt(game/'avenue.txt',ndmin=1).ravel()[8]
    for point in [12.]+[offset+s for s in (1094.,1120.,1148.,1198.,1227.,1269.)]:
        pen[street&~outer&(np.abs(s-point)<2.28)]=1.72
    # Moving vehicles also use three outlying roads. Prefer the curb and a
    # short perpendicular crossing over walking along a live turning lane.
    IDs=z>absent
    points=np.stack([x[IDs],y[IDs]],axis=1)
    for circuit in ('RankRun','JafariRun','QodsRun'):
        guide=np.loadtxt(game/(circuit+'.walk'))[:,:2]
        lateral=cKDTree(guide).query(points,distance_upper_bound=3.4,workers=3)[0]
        pen[IDs]+=np.interp(lateral,[.0,1.313,1.94,2.58],[8.719,8.543,2.17,.0])
    return pen
def bridge(x,y,z):
    parts=np.loadtxt(game/'Shahrdari.walk')
    cx,cy,_=parts[0];angle,w,k=parts[1];d,landing,flight=parts[2];base,rise,start=parts[3]
    a=np.deg2rad(angle)
    u=np.cos(a)*(x-cx)+np.sin(a)*(y-cy)
    v=np.abs(-np.sin(a)*(x-cx)+np.cos(a)*(y-cy))
    side=np.abs(v-w)
    incline=base+rise*(np.clip((u-start)/flight,0.,1.)+np.clip((u-start-flight-landing)/flight,0.,1.))
    stair=(u>start)&(u<d-.41)&(side<k-.394)
    deck=(np.abs(u)<d-.418)&(v<w+k-.411)
    # Use just one usable elevation per cell. There is no pedestrian shortcut
    # through the live traffic lanes under this section of the overpass.
    z[(side<=k+.32)&(u>=start-.016)&(u<=d+.31)]=absent
    z[stair]=np.rint(1000.*incline[stair])
    z[deck]=round(1000*(base+2*rise))
def plot(x,y,z,weight,route,ids):
    ok=z>absent
    ij=np.full(z.shape,-1,np.int32)
    ij[ok]=np.arange(ok.sum())
    # Separate edges for the four diagonals. Both orthogonal cells must be open.
    current=[];to=[];value=[]
    for dj,di in [(0,1),(1,0),(1,1),(1,-1)]:
        a=np.s_[1:-1,1:-1]
        b=np.s_[1+dj:z.shape[0]-1+dj,1+di:z.shape[1]-1+di]
        keep=ok[a]&ok[b]
        dz=np.abs(np.int32(z[a])-np.int32(z[b]))
        keep&=dz<=349
        if dj and di:keep&=(ok[1:-1,1+di:z.shape[1]-1+di]&ok[2:,1:-1])
        m,n=ij[a][keep],ij[b][keep]
        ds=np.hypot(np.hypot(di,dj)/r,dz[keep]*.001)
        cost=ds*(weight[a][keep]+weight[b][keep])*.5
        current.extend([m,n]);to.extend([n,m]);value.extend([cost,cost])
    net=csr_matrix((np.concatenate(value),(np.concatenate(current),np.concatenate(to))),shape=(ok.sum(),ok.sum()))
    cells=np.stack((x[ok],y[ok],z[ok]*.001),1)
    q=cKDTree(cells)
    err,ports=q.query(stops[ids,2:5])
    print(route,'nodes',len(cells),'links',net.nnz,'arrival error',err.round(2),flush=True)
    steps,pred=dijkstra(net,directed=True,indices=ports,return_predecessors=True)
    for seq,path in enumerate(pred):path[ports[seq]]=ports[seq]
    print(steps[:,ports].round(1),flush=True)
    assert np.max(err)<2.4
    assert np.isfinite(steps[:,ports]).all()
    codes=np.zeros((*z.shape,len(ids)),np.uint8)
    yy,xx=np.nonzero(ok)
    for k,row in enumerate(pred):
        col=np.maximum(row,0)
        # direction codes 1..9 with stationary (arrival) at 5.
        v=5+xx[col]-xx+3*(yy[col]-yy)
        v[row<0]=0
        assert (v>=0).all() and (v<=9).all()
        codes[yy,xx,k]=v
    print('coverage',np.round(np.isfinite(steps).mean(1),3))
    with (game/(route+'.paths')).open('wb') as f:
        f.write(struct.pack('<7i',0x31574154,int(x[0,0]),int(y[0,0]),r,z.shape[1],z.shape[0],len(ids)))
        f.write(np.asarray(ids,dtype='<i4').tobytes())
        f.write(z.astype('<i2').tobytes())
        f.write(codes.tobytes())
def build(area,name,ids):
    x,y,z=fields(area)
    pen=horizon(x,y,z) if area=='pavement' else np.zeros_like(x)
    obstructions(x,y,z)
    if area=='pavement':bridge(x,y,z)
    near=visitors(x,y,z)
    clearance=distance_transform_edt(z>absent)/r
    weight=1.+2.5*np.exp(-clearance/.318)+pen+near
    plot(x,y,z,weight,name,ids)
if __name__=='__main__':
    build('pavement','Square',[0,1,2,3,4,9,10,11,12])
    build('ferdows','Museum',[7,8])
