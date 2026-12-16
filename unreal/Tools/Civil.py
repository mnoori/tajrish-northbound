"""Road, median, streetside water course, drainage, markings and pedestrian paving."""
from Route import *
import shapely
from Crossroads import clear,curb_drop
side_base=float(camber(4.82)+.158)
def stations(a,b,spacing=.72):return np.linspace(a,b,max(2,1+ceil((b-a)/spacing)))
crossings=[12,78.,191.,310.,481.,621.,785.,890.,1010.,1094.,1179.,1269.]
bays=[22.,56.,96.,127.,167.,219.,248.,290.,332.,362.,402.,445.,468.,512.,574.,599.,640.,677.,719.,747.,794.,825.,864.,921.,953.,996.,1043.,1071.,1122.,1168.,1221.,1251.,1289.]
crossings=[s if s!=1179. else 1148. for s in crossings]
crossings.extend([1120.,1198.,1227.])
bays.extend([1079.1,1083.2,1089.04,1102.49,1106.64,1112.43])
bridges=[(x,2.25) for x in bays if clear(x,1.2)]+[(x,3.15) for x in crossings if clear(x,1.6)]
def gap(s):return min(abs((s-x+L*.5)%L-L*.5)-w*.5 for x,w in bridges)
def paint(m,s,d,w,a,b,c='f9f7e8',z=.007):
    t=stations(s+a,s+b,.65)
    if np.isscalar(d):d=np.full_like(t,d)
    strip(m,'Stripe',t,[d-w/2,d+w/2],[z,z],c,flat=False)
def strip(m,key,s,ds,zs,co=W,tex=1.,base=0,flat=True,v0=0.,flip=False):
    d=np.stack([np.broadcast_to(t,np.shape(s)) for t in ds])
    zz=np.stack([np.broadcast_to(t,np.shape(s)) for t in zs])
    st=np.broadcast_to(s,d.shape)
    q=pos(st,d,zz,flat=flat)
    if (s.max()>1038 or s.min()<18.) and np.min(d)>4.12:
        q[:,:,2]-=.263*curb_drop(q)
    vv=np.vstack([np.zeros(d.shape[1]),np.cumsum(dist(np.diff(q,axis=0)),axis=0)])+v0
    uv=np.stack([st-base,-vv],axis=-1)*tex/tiles.get(key,1.)
    if isinstance(co,list):
        co=np.repeat(np.stack([tint(c) for c in co])[:,None,:],len(s),axis=1)
    norm=unit(np.cross(np.gradient(q,axis=1),np.gradient(q,axis=0)))
    m.grid(key,q,co,uv,-norm if flip else norm,flip)
def curb(m,s0,s1,inneredge,rng):
    count=round((s1-s0)/.855)
    k=np.linspace(s0,s1,count+1)
    st=np.column_stack([k[:-1]+.001,k[:-1]+.009,(k[1:]+k[:-1])/2,k[1:]-.009,k[1:]-.001])
    sign=-1 if inneredge else 1
    edge=-inner(st) if inneredge else width(st)
    H=.207 if inneredge else .158
    # The dark line between adjacent stones is a recessed, worn joint.
    profile=arr([(0,-.022),(.001,H-.037),(.010,H-.015),(.030,H-.002),(.047,H),(.224,H),(.239,H-.013),(.243,H-.09)])
    joint=arr([-.009,0,0,0,-.009])
    axis=st[:,:,None]+np.zeros(len(profile))
    d=edge[:,:,None]+sign*profile[:,0]
    z=profile[:,1]+joint[None,:,None]+camber(edge)[:,:,None]
    q=pos(axis,d,z,True)
    if not inneredge and (s1>1038 or s0<18.):q[:,:,:,2]-=.287*curb_drop(q)
    n=unit(np.cross(np.gradient(q,axis=1),np.gradient(q,axis=2)))*sign
    uv=np.stack([axis*.62,(d-z)*.94],axis=-1)
    shade=np.array([.42,.88,.98,1.02,1.,.98,.87,.55])[None,None,:]*np.array([.58,1.,1.,1.,.58])[None,:,None]
    colors=[]
    for i in range(count):
        base=('259477' if floor(k[i]/1.73)%2 else 'fffcf0') if inneredge else ('eeeeea' if floor(k[i]/2.45)%2 else 'afb5b3')
        if rng.random()<.12:base=rng.choice(['bdc2bc','d5d0c0','c7bfae'])
        colors.append(tone(base,shade[0]*rng.uniform(.90,1.02)))
    f=(faces(5,len(profile))[None,:,:]+np.arange(count)[:,None,None]*len(profile)*5).reshape(-1,3)
    m.raw('Cement',q,f,np.stack(colors),n,uv,flip=not inneredge)
def road(m,a,b,rng):
    s=stations(a,b,.236 if b>1038 or a<18 else .54)
    i=inner(s)
    # Keep all lanes in one continuous UV chart through the join.
    rows=[-i-.024,-i+.15,-i+.48,-2.55,-2.15,-1.75,-1.2,-.8,-.34,0.,.34,.8,1.25,1.95,2.32,2.7,3.25,3.77,4.18,4.62,4.85]
    colors=['777974','a6a5a2','d3d0ca','dbd9d7','b9bbbc','d8d5d3','dddad8','bfc0bf','d6d3d1','dfdedd','d5d6d5','bcbdbe','d8d8d6','d3d1cd','bdc0bf','cfd1d1','d0cfce','c0beba','c3c3bf','a7a29b','636462']
    d=np.stack([np.broadcast_to(x,s.shape) for x in rows]);st=np.broadcast_to(s,d.shape)
    points=pos(st,d)
    n=unit(np.cross(np.gradient(points,axis=1),np.gradient(points,axis=0)))
    uv=np.stack([st*round(L/4.75)/L,-d/4.48],axis=-1)
    # Slight dirt, repaving and tire traces. Allow patches at a different orientation.
    c=np.repeat(arr([tint(t) for t in colors])[:,None,:],len(s),axis=1)
    m.grid('Road',points,c,uv,n)
    # Median kerb and curb channel, storm water and paving.
    curb(m,a,b,True,rng);curb(m,a,b,False,rng)
    strip(m,'Cement',s,[-i,-i-.21,-i-.33],[.085,.101,.084],['9f9f94','f4ebda','f4ebda'],flip=True)
    strip(m,'Dust',s,[4.57,4.64,4.833],[camber(4.57)+.004,camber(4.64)+.003,camber(4.82)+.005],['bcb8a9','95948c','5f6766'],v0=1)
    strip(m,'Pavers',s,[5.01,5.65,5.85],[side_base-.009,side_base-.004,side_base-.012],['b2aba6','ddd8cd','918b7d'])
    strip(m,'Cement',s,[5.80,5.91,5.934,5.94,6.62,6.627,6.642,6.78],
        [side_base-.007,side_base-.006,side_base-.028,-.45,-.45,side_base-.029,side_base-.005,side_base-.005],
        ['a6a897','d8d5c8','aaa393','394137','394031','a99780','ded7c5','aaada1'])
    strip(m,'Water',s,[5.925,6.04,6.42,6.64],[-.146,-.149,-.15,-.146],['0c1719','1b3332','18363b','0b1218'],tex=1.25)
    strip(m,'Walk',s,[6.76,7.2,7.6,8.1,8.8,9.35,10.,11.,12.5,14.25],
        [side_base]*10,['a59e99','d9c6b3','efd6ce','f4eacb','e7d8cb','ecdbce','bfb0a6','938c85','817e73','7c7469'],tex=.88)
    strip(m,'Pavers',s,[7.02,7.29],[side_base+.008]*2,'dab7a8')
    strip(m,'Pavers',s,[7.745,8.12],[side_base+.012]*2,'efbf45')
    for k in range(6):
        centerline=7.79+k*.056
        strip(m,'Cement',s,[centerline-.012,centerline-.009,centerline+.009,centerline+.012],[side_base+.011,side_base+.019,side_base+.019,side_base+.011],['78623d','ffdf82','f4c955','b28637'])
    strip(m,'Stone',s,[8.56,8.74],[side_base+.005]*2,'cbad9c')
    # Thin, continuous edges near the median and shoulder.
    strip(m,'Stripe',s,[-i+.245,-i+.328],[.007,.007],'e8ba51',flat=False)
    strip(m,'Stripe',s,[4.24,4.327],[.006,.006],'e0e1d8',flat=False)
    for k in range(ceil(a/6.4),ceil(b/6.4)):
        x=k*6.4
        for d,lw in [(-1.52,.113),(1.52,.092)]:
            if min(abs(x-cross) for cross in crossings)<4.5:continue
            if Ustart-32<x<Uend+32 and d<0:continue
            paint(m,x,d,lw,0,rng.uniform(2.35,2.65),tone('e4e6dd',rng.uniform(.82,1.0)))
    for x in crossings:
        if a<=x<b:
            for k in range(-5,6):paint(m,x,k*.818,.42,-1.51,1.51,'f2eee6',z=.009)
            for k in np.arange(-4.08,4.13,.32):paint(m,x,k,.326,-3.1,-2.77,'f0efdc',z=.009)
    for k in range(ceil(a/28),ceil(b/28)):
        x=k*28+11
        if x>L or on_curve(x) or min(abs(x-cross) for cross in crossings)<5:continue
        off=rng.choice([-.03,0.,-2.87])
        paint(m,x,off,.125,-1.65,.21,'eae8df')
        for i in (-1,1):
            p=[(-.28,off+.48*i),(-.44,off+.36*i),(.28,off),(.78,off)]
            points=[pos(x+l,h,.008) for l,h in p]
            m.quad('Stripe',points,'efe9e0',n=Z,flip=i<0)
    for _ in range(rng.randint(2,4)):
        # Water accumulates in shallow elongated pockets beside the kerb, away from the crown.
        x=rng.uniform(a,b);off=rng.uniform(4.49,4.69);rx=rng.uniform(.95,4.1);ry=rng.uniform(.11,.33)
        if on_curve(x):rx*=.55
        t=samples(24);rad=np.array([rng.uniform(.84,1.08) for _ in t]);rad[-1]=rad[0]
        ss=np.r_[x,x+np.cos(t)*rx*rad];d=np.r_[off,off+np.sin(t)*ry*rad]
        q=pos(ss,d,.0045)
        q[:,2]+=np.linspace(.0001,.0002,len(q))
        f=[(0,j,j+1) for j in range(1,len(q)-1)]
        m.raw('Rain',q,f,'292e34',Z)
def deck(m,x,w,metal=True):
    with m.at(walk(x,6.27)+.012*Z,angle(x)):
        if metal:
            m.box('Metal',(0,0,-.07),(w,.99,.09),'394040')
            for a in [-.434,.434]:
                m.box('Metal',(0,a,-.012),(w,.094,.024),'525552')
            for j in np.arange(-w/2+.05,w/2,.079):
                m.box('Metal',(j,0,-.013),(.041,.82,.027),'686c68',omit=(5,))
        else:
            m.box('Pavers',(0,0,-.068),(w,1.08,.13),'d4ccc0')
            for d in [-.4,.4]:m.box('Metal',(0,d,0),(w,.025,.012),'a5a092')
def median(scene):
    m=Mesh('Divider',scene)
    # Triangulate the entire inner island and retain local heights. No overlapping flat sheet.
    poly=Polygon(xy_at(at[:-1],-inner(at[:-1])-.192))
    assert poly.is_valid
    tris=shapely.get_parts(shapely.constrained_delaunay_triangles(poly))
    v=shapely.get_coordinates(tris).reshape(-1,4,2)[:,:3,:].reshape(-1,2)
    f=np.arange(len(v)).reshape(-1,3)
    v3=np.column_stack([v,height(v[:,1])+.090])
    dirs=np.cross(v3[f[:,1]]-v3[f[:,0]],v3[f[:,2]]-v3[f[:,0]])[:,2]
    f[dirs<0]=f[dirs<0][:,::-1]
    m.raw('Soil',v3,f,'c1c2a5',Z,v/2.4)
    m.bake(flags=2)
def drain():
    m=Mesh('Drain')
    m.box('Solid',O,(.81,.48,.012),'141816')
    for y in [-.22,.22]:m.box('Metal',(0,y,.009),(.81,.045,.014),'545250')
    for x in np.linspace(-.39,.39,14):m.box('Metal',(x,0,.011),(.035,.43,.015),'63625e')
    m.save()
    m=Mesh('Cover')
    m.disc('Solid',O,.344,'1c2426',n=30)
    m.disc('Metal',.003*Z,.31,'4b4a47',n=30)
    for r in (.07,.245,.293):m.hoop('Metal',Z*.005,r,.006,'71736e',sides=4)
    for a in np.arange(12)*pi/6.:
        m.box('Metal',polar(a,.16,.008),(.142,.012,.009),'67635d',degrees(a))
    m.save()
def build():
    scene=Layout('Civil');rng=seed('street')
    drain()
    for j,(lo,hi) in enumerate(zip(np.linspace(0,L,30)[:-1],np.linspace(0,L,30)[1:])):
        m=Mesh('Pavement%02d'%j,scene)
        road(m,lo,hi,rng)
        for x,w in bridges:
            if lo<=x<hi:deck(m,x,w,x not in crossings and rng.random()>.3)
        for i in range(2):
            x=lo+(hi-lo)*(.15+.5*i)
            scene.place('Drain',*align(x,4.47,.007,True),maxD=58.,flags=1)
        ss=lo+rng.uniform(4,25);d=rng.choice([.32,2.08,-1.9])
        scene.place('Cover',*align(ss,d,.006,True),maxD=46.,flags=1)
        m.bake(flags=2,maxD=290.)
    median(scene)
    scene.save()
    bake()
if __name__=='__main__':build()
