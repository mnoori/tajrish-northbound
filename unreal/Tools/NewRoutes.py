"""Footfall on the new south bank. Clear the projected body radius, railings,
walls and guests. Export metre coordinates shared with the player walk grid.
"""
from WhereTo import *
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
x,y,z=fields('pavement')
obstructions(x,y,z)
cost=visitors(x,y,z)
ok=(z>absent)&(x<-31)&(y<91)&(y>-25)&(x>-180)
distance=distance_transform_edt(ok)/r
ok&=(cost<4.11)
weight=1.+2.57*np.exp(-distance/.444)+cost
lookup=np.full(z.shape,-1,np.int32);lookup[ok]=np.arange(ok.sum())
fr=[];to=[];value=[]
zi=z.astype('i')
for dj,di in [(0,1),(1,0),(1,1),(1,-1)]:
    a=np.s_[1:-1,1:-1]
    b=np.s_[1+dj:z.shape[0]-1+dj,1+di:z.shape[1]-1+di]
    keep=ok[a]&ok[b]&(np.abs(zi[a]-zi[b])<252)
    if dj and di:keep&=ok[1:-1,1+di:z.shape[1]-1+di]&ok[2:,1:-1]
    m,n=lookup[a][keep],lookup[b][keep]
    cc=np.hypot(di,dj)*(weight[a][keep]+weight[b][keep])
    fr.extend([m,n]);to.extend([n,m]);value.extend([cc,cc])
net=csr_matrix((np.concatenate(value),(np.concatenate(fr),np.concatenate(to))),shape=(ok.sum(),ok.sum()))
cells=np.stack([x[ok],y[ok]],-1)
from scipy.sparse.csgraph import connected_components
n,areas=connected_components(net,directed=False)
main=np.argmax(np.bincount(areas))
valid=np.nonzero(areas==main)[0]
tree=cKDTree(cells[valid])
def bays(center,name,radius=.472):
    # A smooth centre through the staircase with an offset on each side,
    # connected by a tangent half-circle at each end. Prefer the same width
    # all the way through a flight. Only reduce it where the shoulder needs it.
    from scipy.ndimage import map_coordinates
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(center,axis=0),axis=1))]
    sample=np.linspace(.0,s[-1],int(np.ceil(s[-1]/.232))+1)
    center=np.column_stack([np.interp(sample,s,p) for p in center.T])
    def clearance(q):
        cells=((q-[x[0,0],y[0,0]])*r).T[::-1,:]
        return map_coordinates(distance,cells,order=1)
    gradients=np.gradient(distance,1./r)
    for _ in range(25):
        p=gaussian_filter1d(center,1.096,axis=0,mode='nearest')
        p[[0,-1]]=center[[0,-1]]
        q=((p-[x[0,0],y[0,0]])*r).T[::-1,:]
        grad=np.stack([map_coordinates(u,q,order=1) for u in gradients[::-1]],-1)
        shift=np.clip(1.02-clearance(p),0.,.161)
        center=p+grad*shift[:,None]
    def tangent(q):
        t=np.gradient(q,axis=0)
        return t/np.maximum(.00001,np.linalg.norm(t,axis=1))[:,None]
    t=tangent(center)
    n=np.column_stack([-t[:,1],t[:,0]])
    Rad=np.minimum(radius,np.maximum(.349,clearance(center)-.191))
    Rad=gaussian_filter1d(Rad,1.41)
    def turn(i):
        angle=np.linspace(.0,np.pi,13)[1:-1,None]
        return center[i]+Rad[i]*(-1 if i==0 else 1)*(np.cos(angle)*n[i]+np.sin(angle)*t[i])
    left=center+n*Rad[:,None]
    right=center-n*Rad[:,None]
    both=np.vstack([left,turn(-1),right[::-1],turn(0)])
    both=gaussian_filter1d(both,.64,axis=0,mode='wrap')
    both=np.vstack([both,both[0]])
    return both

def walk(name,points,wrap=True,dual=False):
    e,inds=tree.query(points);inds=valid[inds]
    nodes=[]
    if wrap:inds=np.r_[inds,inds[0]]
    for a,b in zip(inds,inds[1:]):
        d,prev=dijkstra(net,directed=True,indices=a,return_predecessors=True)
        assert np.isfinite(d[b]),(name,cells[a],cells[b])
        section=[b]
        while section[-1]!=a:section.append(prev[section[-1]])
        nodes+=section[:0:-1]
    nodes.append(inds[-1])
    p=cells[nodes]
    for s in [2.15,1.284,.833,.48]:
        sm=gaussian_filter1d(p,s,axis=0,mode='wrap' if wrap else 'nearest')
        test,_=tree.query(sm)
        p[test<.135]=sm[test<.135]
    if wrap:p[-1]=p[0]
    if dual:p=bays(p,name)
    idx=np.round((p-[x[0,0],y[0,0]])*r).astype('i')
    q=np.c_[p,z[idx[:,1],idx[:,0]]*.001]
    clear=distance[idx[:,1],idx[:,0]]
    print(name,'min clearance at',p[clear.argmin()].round(2),'=',clear.min(),'excluded',np.count_nonzero(clear<.01))
    assert (q[:,2]>-31.).all()
    np.savetxt(game/(name+'.walk'),q,fmt='%.6f',delimiter='\t')
    print(name,len(q),round(np.linalg.norm(np.diff(p,axis=0),axis=1).sum(),2),'m, anchor snap',e.max())
walk('ReadAndWalk',[(-45.,73.),(-52.,75.),(-57.24,75.17),(-58.44,72.4),(-60.91,66.),(-58.33,55.8),(-53.4,59.5),(-57.1,68.5),(-50.6,80.2),(-46.,79.8)])
walk('SlowWater',[(-102.,-10.),(-100.,3.),(-94.,15.),(-87.,28.),(-81.45,39.61),(-75.74,48.94),(-74.26,54.41),(-76.52,60.85),(-81.24,58.06),(-91.3,51.29),(-102.46,43.92),(-109.17,39.97),(-114.24,36.69),(-115.86,30.32)],False,True)
walk('SouthGarden',[(-116.6,39.),(-129.,34.),(-144.,31.),(-169.,25.1),(-172.,37.),(-158.,49.),(-134.1,68.6),(-132.1,62.),(-121.86,47.09)])
