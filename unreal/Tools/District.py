"""The secondary road network and surrounding property massing.
Storefront detail occupies the close range. OSM building outlines and interpolated
ground fill the middle distance between that and the DEM. All dimensions in metres.
"""
from Crossroads import *
from shapely.ops import orient
from scipy.interpolate import PchipInterpolator
YELLOW='e0ba64';WHITE='dfdfdb'
def altitude(x,y):
    x=arr(x);y=arr(y)
    north=np.maximum(x-45.,0.)
    south=np.maximum(-x-55.,0.)
    grade=(1.-np.exp(-np.maximum(north,south)/33.))
    return height(y)+grade*(.055*north-.041*south)-.023*np.maximum(y-115.,0.)*smooth((y-115.)/45.)
def atgrade(p,z=0):
    p=arr(p)[...,:2]
    elev=altitude(*np.moveaxis(p,-1,0))+z
    return np.concatenate([p,elev[...,None]],axis=-1)
def floorface(m,shape,mat,z,c,size=2.53,fn=None,chop=0):
    if chop:
        lo,dy,hi,dt=shape.bounds
        for x in np.arange(lo,hi,chop):
            for y in np.arange(dy,dt,chop):
                chunk=shapely.clip_by_rect(shape,x,y,x+chop,y+chop)
                if chunk.area>.0001:floorface(m,chunk,mat,z,c,size,fn)
        return
    triangles=shapely.get_parts(shapely.constrained_delaunay_triangles(shape))
    if not len(triangles):return
    p=shapely.get_coordinates(triangles).reshape(-1,4,2)[:,:3,:].reshape(-1,2)
    v=atgrade(p,z) if fn is None else fn(p)
    f=np.arange(len(v)).reshape(-1,3)
    orient=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])[:,2]<0.
    f[orient]=f[orient][:,::-1]
    m.raw(mat,v,f,c,Z,p/size)
def sideSurface(p):
    # Ease the side road's crown back to the lowered kerb. Level at the tactile crosswalk.
    r=near.query(arr(p))[0]
    drop=.128*smooth((r-4.74)/1.72)
    return atgrade(p,drop-.051)
def sidewalks(p):
    return atgrade(p,.174)
def corridor(scene):
    m=Mesh('Junctions',scene)
    ext,pad=slots(scene,m)
    foot=Polygon(xy_at(at[:-1],4.801)).buffer(0.)
    from RiverPlan import channel_area,apron
    import JoubPlan
    gap=channel_area().union(JoubPlan.channel_area(.0))
    city=box2(-320.,-322.,318.,325.).difference(foot).difference(gap)
    # Continuous floor and filtered sidewalk beyond the original 14 m street strip.
    floorface(m,city,'Dust',-.207,'a99983',5.14,chop=14)
    col=ext.buffer(.252).difference(foot)
    floorface(m,col.segmentize(.544),'Tar',0.,'d7d6d2',4.61,sideSurface,chop=4.81)
    outer=Polygon(xy_at(at[:-1],13.237)).buffer(0.)
    zone=box2(-94.,-80.,105.,159.).union(apron()).union(JoubPlan.outside())
    town=zone.difference(outer).difference(ext.buffer(.16))
    footmesh=shapely.unary_union([pad.difference(outer).difference(ext.buffer(.148)),town]).buffer(.0).difference(gap)
    footmesh=footmesh.difference(JoubPlan.stair)
    floorface(m,footmesh,'Walk',.119,'c2b6a9',3.91,chop=6.)
    floorface(m,pad.buffer(.37).difference(ext.buffer(.041)).difference(outer).difference(gap),'Cement',.091,'d9cfb8',1.59,chop=6.)
    edge=ext.buffer(.164).boundary.difference(outer)
    for obj in shapely.get_parts(edge):
        if obj.length<.28:continue
        p=shapely.get_coordinates(obj.segmentize(.572))
        pts=atgrade(p,.118)
        m.grid('Cement',[pts-Z*.117,pts],'dcceb5')
    # Paint axial white lane markings with visibly staggered local maintenance.
    rng=seed('streets')
    for name in junctions:
        a,width=trace(name)
        length=cumulative(a);cap=min(length[-1],199.)
        if cap<14 or name=='JafariLink':continue
        curve=PchipInterpolator(length,a,axis=0)
        for s in np.arange(14.,cap-2.5,5.75):
            if width<=3.4:continue
            t=np.linspace(s,s+2.65,7)
            p=curve(t)
            norm=unit(np.gradient(p,axis=0))@arr([[0.,1.],[-1.,0.]])
            for off in (0.,) if width<5.7 else (-2.04,2.04):
                q=arr([p+norm*(off-.062),p+norm*(off+.062)])
                m.grid('Stripe',sideSurface(q)+.012*Z,tone(WHITE,rng.uniform(.81,1.01)),n=Z)
        # Thick zebra stripes across the side lanes.
        s=17.46 if name in ('Maleki','FromMaleki') else 15.12
        n=round(width/.405)
        p=curve([s-1.56,s+1.56])
        normal=unit(p[1]-p[0])@arr([[0.,1.],[-1.,0.]])
        for r in range(n):
            j=width*(2.*(r+.5)/n-1.)
            q=arr([p+normal*(j-.196),p+normal*(j+.196)])
            if near.query(q)[0].min()<=6.6:continue
            m.grid('Stripe',sideSurface(q)+.014*Z,tone('f6efdf',rng.uniform(.82,.99)),n=Z)
    m.bake(flags=3)
def axis(name,s,off=0.,reverse=False):
    p,_=trace(name)
    c=cumulative(p)
    curve=PchipInterpolator(c,p,axis=0)
    uv=curve(s)
    t=unit(curve(s+.1)-curve(s-.1))
    q=uv+off*vec(-t[1],t[0])
    g=atgrade(q,.087)
    slope=(atgrade(q+.1*t)-atgrade(q-.1*t))[2]/.2
    sidegrade=(atgrade(q+vec(-t[1],t[0])*.1)-atgrade(q-vec(-t[1],t[0])*.1))[2]/.2
    return g,(degrees(atan2(t[1],t[0]))+(180 if reverse else 0),degrees(atan(slope))*(-1 if reverse else 1),degrees(atan(sidegrade))*(1 if reverse else -1))
def populate(scene):
    rng=seed('side street motion')
    from Boulevard import reserve
    corridor=reserve()
    shapely.prepare(corridor)
    reserved=[]
    from shapely.affinity import rotate as turnCar
    def slot(loc,rot):
        x,y,z=loc
        vol=turnCar(box2(x-2.53,y-1.092,x+2.53,y+1.092),rot[0])
        if corridor.intersects(vol) or any(v.intersects(vol) for v in reserved):return False
        reserved.append(vol)
        return True
    for name in ['CabStand','CabReturn']+[k for k in junctions if k not in ('CabStand','CabReturn')]:
        p,w=trace(name)
        length=cumulative(p)[-1]
        rev=junctions[name][-1]
        if name=='JafariLink':continue
        if name in ('CabStand','CabReturn'):
            for a in [19.,27.,34.,43.,49.]:
                loc,rot=axis(name,a,(-1 if rev else 1)*1.04,rev)
                if not slot(loc,rot):continue
                scene.place('Citrus' if a!=34 else 'Pearl',loc,rot,maxD=162.)
                scene.block(loc,(2.25,.98),rot[0])
            continue
        fleet=3 if w>6 else 1 if w<3.2 else 2
        for i in range(fleet):
            lane=(-1.+2*(i+.5)/fleet)*(w-.27)
            if w<4.85:lane*=.84
            pos=rng.uniform(20.,28.5)+(i%2)*1.58
            if name in ('TownHall','FromQods'):pos+=10
            if name=='GoogelSlip':continue
            if name=='FromMaleki':pos+=7.
            if name=='FromDarband':pos+=3
            if name=='ToDarband':pos+=21
            while pos<min(154.,length-2.4):
                offset=lane
                if name in ('Maleki','FromMaleki'):
                    oncoming='Maleki' if rev else 'FromMaleki'
                    axisXY=axis(name,pos)[0][:2]
                    gap=LineString(trace(oncoming)[0]).distance(Point(axisXY))
                    half=min(w-.331,gap*.5-.298)
                    # The inner wheel must stay on its own side of the taper.
                    offset=(-1 if rev else 1)*(.27+(2*i-1)*(half*.522))
                loc,rot=axis(name,pos,offset,rev)
                if near.query(loc[:2])[0]>11.84 and slot(loc,rot):
                    tag=rng.choice(['Pearl','Dena','Pearl','Citrus','Dena','SkyBlue','Slate','Cedar','Oxblood','Slate'])
                    # A crossing at the head of the park steps. Preserve the
                    # random draw for all later parking spots.
                    if name!='Googel' or dist(loc[:2]-vec(-72.42,64.028))>4.96:
                        scene.place(tag,loc,rot,maxD=178.)
                        scene.block(loc,(2.211,.958),rot[0])
                pos+=rng.uniform(6.7,13.8) if i==0 else rng.uniform(7.13,19.87)
def footprints(p,depth=0):
    poly=Polygon(p).buffer(depth)
    return shapely.get_parts(poly)
def wallRim(m,polygon,top,base,mat,c,repeat=1.):
    p=arr(orient(polygon,sign=1).exterior.coords)
    q=np.c_[p,np.full(len(p),base)]
    upper=np.c_[p,np.full(len(p),top)]
    edges=unit(np.diff(q,axis=0))
    n=np.cross(edges,Z)
    v=np.stack([q[:-1],q[1:],upper[1:],upper[:-1]],axis=1)
    w=dist(np.diff(q,axis=0))
    uv=quv[None,:,:]*np.stack([w,np.full_like(w,top-base)],axis=1)[:,None,:]*repeat
    f=qq[None,:,:]+np.arange(len(w))[:,None,None]*4
    m.raw(mat,v,f,c,np.repeat(n,4,axis=0),uv)
def roof(m,polygon,z,col):
    floorface(m,polygon,'Cement',z,col,4.,lambda p:np.c_[p,np.full(len(p),z)])
def block(m,poly,h,col,rng,detail=False):
    mid=poly.centroid
    ht=float(altitude(mid.x,mid.y))
    top=ht+h
    story=round(h/3.244)
    idx=int((tint(col)[0]*3+tint(col)[1]*2+round(mid.x)*1.49+round(mid.y)*.82)%10)
    wallRim(m,poly,top,ht-10.,'Far',opacity(col,(idx+.36)/10.),.982)
    if detail and poly.area>43.:
        wallRim(m,poly.buffer(.051,join_style='mitre'),ht+1.08,ht-5.,'Stucco',tone(col,.77),.66)
        if h>9.6:
            wallRim(m,poly.buffer(.112,join_style='mitre'),top-6.17,top-6.33,'Cement',tone(col,.92),.68)
    roof(m,poly,top,'a19b95')
    if not detail:return
    wallRim(m,poly.buffer(.211,join_style='mitre'),top+.281,top-.074,'PaleStone',tone(col,1.09),.63)
    wallRim(m,poly.buffer(.105,join_style='mitre'),top-.084,top-.217,'Solid','463e3a')
    # Roof furniture follows the building setback.
    poles=poly.buffer(-3.)
    if poles.area<3:return
    loc=poles.representative_point()
    m.box('Cement',(loc.x,loc.y,top+1.166),(4.62,4.21,2.4),tone(col,.827))
    m.box('PaleStone',(loc.x,loc.y,top+2.406),(4.77,4.38,.21),col)
    for x in range(3):
        p=vec(loc.x-1.55+1.4*x,loc.y,top+2.95)
        m.box('Metal',p,(.83,.91,.93),rng.choice(['7592a4','9ba6a4','697f92']))
        m.box('Solid',p+Z*.466,(.92,.97,.096),'a1a49a')
        for sign in (-1,1):
            m.box('Shutter',p+X*sign*.421,(.04,.68,.56),'798288')
    if rng.random()<.54:
        p=vec(loc.x,loc.y+1.76,top+2.391)
        m.tube('Metal',p,p+Z*4.13,.036,'545861',6)
        for z in np.arange(3.32,4.04,.191):
            m.tube('Metal',p-Y*.631+Z*z,p+Y*.631+Z*z,.016,'424850',5,caps=False)
def properties(scene):
    rng=seed('Tajrish addresses')
    colors=['e5d9be','edceb1','ebd2bc','dac4a8','c8b8a9','b4aca2','ddc7a1','bebbb9','c1c0c3','f4dfcc','c4a28d']
    exclude=Polygon(xy_at(at[:-1],19.)).buffer(0.)
    skip=shapely.unary_union([exclude,box2(-88.,-28.,-32.,105.),box2(28.,-24.,98.,86.),box2(-251.,47.,-140.,168.),box2(-175.,95.,-89.,181.)])
    area=box2(-271.,-287.,285.,326.).difference(skip)
    count=0
    parts={}
    for i,(v,tags) in ways.items():
        if 'building' not in tags or len(v)<4 or i in (438495302,438494660,438493679,1193958979,1193958977,1193958976,438492071,595218124,679451707,595218169,595218150) or 595218140<=i<=595218146 or 595218170<=i<=595218175:continue
        area0=Polygon(v).buffer(0.).intersection(area)
        for poly in shapely.get_parts(area0):
            if poly.area<18:continue
            if not isinstance(poly,Polygon):continue
            cp=poly.centroid
            d=near.query([cp.x,cp.y])[0]
            k=(int(floor(cp.x/92)),int(floor(cp.y/92)))
            if k not in parts:parts[k]=Mesh('Block%02d'%len(parts))
            m=parts[k]
            floors=int(tags.get('building:levels') or rng.choices([1,2,3,4,5,6,7,8],weights=[2,6,9,12,9,3,1,1])[0])
            if cp.x<0. and cp.y>61.:floors=min(floors,2 if cp.x<-75 else 3)
            if d<68:floors=min(5,floors)
            h=min(42,float(tags['height'])) if str(tags.get('height')).isnumeric() else 1.22+floors*rng.uniform(2.9,3.31)
            # Preserve the seeded variation outside the plots replaced by bespoke street facades.
            replacement=i in (640059041,602530527,596637310,596637311,1247128304,1247128303,595218166,595218167,595218165,595218117,596637317,596637316,596637305,596637307,595218163,595218155)
            block(Mesh() if replacement else m,poly,h,rng.choice(colors),rng,d<164.)
            count+=1
    print('Mapped building sections',count)
    for k,m in parts.items():
        if m.sections:m.bake(scene,flags=2,maxD=485.)
def build():
    scene=Layout('District')
    corridor(scene);properties(scene);populate(scene)
    scene.save()
if __name__=='__main__':build()
