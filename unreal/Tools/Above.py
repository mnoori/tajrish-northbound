"""Mapped perimeter for the Tehran basin. All shapes outside the neighbourhood
plan are distant scenery only. Heights without a tag are seeded design choices.
No raw DEM samples, street features or way identifiers are needed at runtime.
"""
from Horizon import *
from District import shapely,Point,box2,wallRim,roof,orient,floorface
from shapely.affinity import rotate
import re
rim=box2(-497.,-925.,681.,588.)
def surveyed():
    records={}
    for name in ['Surrounds','Valiasr','Heights']:
        r=json.loads((art/'Map'/(name+'.json')).read_text(encoding='utf8'))
        for i,p,t in r['ways']:
            records[i]=(arr([basis@(ecef(*v)-origin) for v in p]),t)
    return records
def ground(x,y):
    return sample_terrain(np.atleast_1d(x),np.atleast_1d(y))-ref-(x*x+y*y)/(2*6371000)-10.6
def getnumber(t,k):
    a=re.match(r'^\s*(\d+(?:\.\d+)?)\s*m?\s*$',t.get(k,''))
    return float(a.group(1)) if a else None
def envelopes():
    blocks=[];wild=[];water=[];roads=[]
    widths={'trunk':10.,'primary':7.46,'secondary':5.12,'tertiary':4.34,'residential':3.18,'unclassified':3.44,'service':2.2,'footway':1.2,'pedestrian':2.5}
    for i,(p,t) in surveyed().items():
        if 'building' in t and len(p)>3:
            poly=Polygon(p).buffer(0.)
            for piece in shapely.get_parts(poly):
                if piece.area<11.:continue
                q=piece.simplify(.42,preserve_topology=True)
                if rim.contains(q.centroid):continue
                blocks.append((q,i,t))
        elif t.get('highway') or t.get('waterway'):
            band=LineString(p);key=t.get('highway','')
            if rim.contains(band) or band.length<3:continue
            if 'waterway' in t:water.append(band.buffer(8.))
            elif key not in ('steps','path','track','cycleway'):roads.append((band,widths.get(key,3.6)))
        elif len(p)>3:
            poly=Polygon(p).buffer(0.)
            if poly.area<50:continue
            if t.get('natural')=='water' or t.get('leisure') in ('pitch','playground'):water.append(poly)
            elif t.get('leisure') or t.get('natural') or t.get('landuse'):wild.append(poly)
    return blocks,roads,wild,water
def parcels(blocks,roads,wild,water):
    rng=seed('Hill infill');un=rng.uniform
    # Infer missing blocks in the surveyed road network. Offset from the
    # tangent at each station. Leave open space at the bends and on steep land.
    shared=[q for q,i,t in blocks]+[rim]+[p.buffer(w+.85,quad_segs=1) for p,w in roads]+water
    fixed=shapely.STRtree(shared+wild)
    extra=[];checked=0;prev=None
    for road,w in roads:
        if w<2 or road.length<17:continue
        for dist0 in np.arange(un(8,23),road.length-5.,un(21.5,35.2)):
            mid=arr(road.interpolate(dist0).coords[0])
            if dist(mid)>2880 or rim.contains(Point(mid)):continue
            x,y=mid
            elev=ground(x,y)[0]
            if elev>281 or (elev>188 and rng.random()<.67):continue
            tangent=unit(arr(road.interpolate(dist0+4.6).coords[0])-arr(road.interpolate(dist0-4.6).coords[0]))
            lateral=vec(-tangent[1],tangent[0])
            for side in (-1,1):
                if rng.random()<.285:continue
                a=un(5.1,10.86);b=un(5.3,12.33)
                off=mid+lateral*side*(b+w+un(2.,7.2))
                q=off+arr([a*tangent+b*lateral,-a*tangent+b*lateral,-a*tangent-b*lateral,a*tangent-b*lateral])
                lot=Polygon(q)
                if fixed.query(lot,predicate='intersects').size:continue
                if prev is not None and prev.query(lot,predicate='intersects').size:continue
                if any(lot.intersects(t[0]) for t in extra[checked:]):continue
                if np.ptp(ground(*q.T))>6.3:continue
                extra.append((lot,None,{}))
                if len(extra)-checked==64:
                    prev=shapely.STRtree([q for q,i,t in extra]);checked=len(extra)
    tree=shapely.STRtree(shared+[q for q,i,t in extra])
    return extra,tree
def facade(m,p,top,base,rng,c,floors,h,kind):
    pts=arr(orient(p,sign=1).exterior.coords)
    q=np.c_[pts,np.full(len(pts),base)]
    upper=np.c_[pts,np.full(len(pts),top)]
    sides=np.diff(q,axis=0)
    n=np.cross(unit(sides),Z)
    v=np.stack([q[:-1],q[1:],upper[1:],upper[:-1]],axis=1)
    width=dist(sides)
    nbay=np.maximum(1.,np.round(width/rng.uniform(2.67,4.28)))
    uv=quv[None,:,:]*np.stack([nbay,np.full_like(width,(top-base)*floors/h)],axis=1)[:,None,:]
    f=qq[None,:,:]+np.arange(len(width))[:,None,None]*4
    co=tone(c,arr([.45,.45,1.,1.])[None,:]*np.ones_like(width)[:,None],kind)
    # A handful of blind party walls face the camera at all times.
    co[width<3.861,:,3]=255
    co[(np.abs(n[:,1])>.86)&(width>9.)&(kind%4==1),:,3]=255
    m.raw('Uplands',v,f,co,np.repeat(n,4,axis=0),uv)
def address(m,p,t,rng):
    point=p.centroid
    x,y=point.x,point.y
    elev=ground(x,y)[0]
    ring=arr(p.exterior.coords)
    low=min(ground(*ring.T).min(),elev)-8.
    rise=getnumber(t,'height')
    floors=getnumber(t,'building:levels')
    # Some tags are internally inconsistent. For a 140 m six-storey building
    # retain the count and leave the disputed height in the source ledger.
    conflict=rise and floors and not (2.16<=rise/floors<=7.28)
    if conflict:rise=None
    far=dist([x,y])
    datum='conflict' if conflict else 'metres' if rise else 'storeys' if floors else 'inferred'
    if not floors:
        if rise:floors=max(1,round(rise/3.26))
        elif p.area<50:floors=rng.choice([1,1,2,2,3])
        elif elev>270:floors=rng.choice([1,1,2,2,3,4])
        else:
            floors=rng.choices([1,2,3,4,5,6,7,8,9,10,12,15],[4,12,17,20,18,13,5,4,2,2,1,.7])[0]
            if p.area<140:floors=min(floors,4)
            if p.area>369 and elev<172 and rng.random()<.131:floors=rng.randint(8,15)
    if not rise:rise=rng.uniform(3.03,3.51)*floors+.63
    col=rng.choice(['c8af95','c7bdac','e8dac2','baab9b','cbb9a2','d5cbbd','bfbab0','d5c2b4','c2c4be','cfb18e','b9aea2','dbccba','b6856b','c69380'])
    kind=rng.randrange(252)
    top=elev+rise
    facade(m,p,top,low,rng,col,floors,rise,kind)
    # Single material for roof, penthouse and coping.
    floorface(m,p,'Uplands',top,tone(col,.716,255),1.,lambda v:np.c_[v,np.full(len(v),top)])
    if p.area>86. and (far<1540. or rng.random()<.52):
        w=ring[1:]-ring[:-1];v=unit(w[np.argmax(dist(w))]);angle=degrees(atan2(v[1],v[0]))
        center=p.representative_point()
        l=min(4.97,max(1.4,p.boundary.distance(center)*1.4))
        h=2.43 if p.area>166 else 1.1
        m.box('Uplands',(center.x,center.y,top+h*.49),(l,l*.72,h),tone(col,.891,255),angle,omit=(5,))
        if far<1100. and l>3:
            m.box('Uplands',(center.x+v[0]*1.11,center.y+v[1]*1.11,top+h+.56),(1.336,.928,1.16),rng.choice(['72929d','829fa0','918778']),angle,omit=(5,))
    if p.area>199. and far<1350 and len(ring)<20:
        wallRim(m,p.buffer(.136,join_style='mitre'),top+.348,top-.127,'Uplands',tone(col,.966,255))
    return datum,round(float(rise),2),round(float(elev),2)
def grove(m,sites,rng):
    if not sites:return
    # Beyond the fitted blocks the player sees each stand within a narrow
    # angular sector. Orient the crowns towards the centre of that sector,
    # with a second crossing plane where the parallax can still be perceived.
    rnd=np.random.default_rng(rng.randrange(2**32))
    q=arr(sites);x,y,scale=q.T
    z=ground(x,y)
    n=len(q);mids=np.c_[x,y,z-.916]
    ray=unit(vec(0.,-167.,0.)-np.c_[x,y,np.zeros_like(z)])
    direction=np.arctan2(ray[:,1],ray[:,0])
    phase=rnd.uniform(-.386,.386,n)
    shade=arr([tint(s) for s in ['b0bdb3','a69a76','ceb793','bfbd9a','b7b6a3','958b72','c5cbbc','c1b898','e2d4a4']])
    pigments=shade[rnd.integers(0,len(shade),n)]
    variation=rnd.uniform(.872,1.103,n)
    H=scale*rnd.uniform(1.72,2.88,n)
    W=H*rnd.uniform(.72,1.05,n)
    quadrant=rnd.integers(0,4,n)
    palette=arr([[.003,.003],[.503,.003],[.003,.503],[.503,.503]])[quadrant]
    uv=palette[:,None,:]+.494*quv[None,:,:]
    switch=rnd.choice([True,False],n)
    uv[switch]=uv[switch][:,[1,0,3,2],:]
    for k,angle in enumerate((direction+phase,direction+phase+pi*.466)):
        keep=(dist(mids)<1185.) if k else np.ones(n,dtype=bool)
        if not keep.any():continue
        count=keep.sum()
        wide=np.c_[-np.sin(angle),np.cos(angle),np.zeros_like(z)]*W[:,None]*.5
        up=Z*H[:,None]
        p=mids
        vertices=np.stack([p-wide,p+wide,p+wide+up,p-wide+up],axis=1)
        indices=qq[None,:,:]+4*np.arange(count)[:,None,None]
        normal=unit(np.stack([ray-Z*.21,ray-Z*.21,ray+Z*.715,ray+Z*.715],axis=1))
        color=tone(pigments[:,None,:],variation[:,None]*arr([.365,.365,1.,1.])[None,:])
        m.raw('Thicket',vertices[keep],indices,color[keep],normal[keep],uv[keep])
def build_above(scene):
    blocks,roads,wild,water=envelopes()
    inferred,spatial=parcels(blocks,roads,wild,water)
    print('Mapped',len(blocks),'inferred',len(inferred),'roads',len(roads),'gardens',len(wild),flush=True)
    rng=seed('Shemiran real blocks')
    def zone(x,y):
        if x>1190:
            return 'Foothill%d'%int(np.clip(np.floor((y+2600.)/980.),0,5))
        return 'Shemiran%02d'%int((atan2(y+145.,x)%tau)*8/tau)
    chunks={};trees=defaultdict(list);ledger=defaultdict(list)
    def group(k):
        if k not in chunks:chunks[k]=Mesh(k,scene)
        return chunks[k]
    from FerdowsRegion import clearance
    skipped=0
    for p,i,t in blocks+inferred:
        if clearance.intersects(p):
            skipped+=1
            continue
        point=p.centroid
        g=group(zone(point.x,point.y))
        datum,h,z=address(g,p,t,rng)
        ledger[datum].append([i,h,z])
    # Align canopy runs to alleys and green parcels. Avoid paving and buildings.
    def plant(q,rad):
        if rim.contains(Point(q)) or spatial.query(Point(q),predicate='intersects').size:return
        if shapely.contains_xy(clearance,*q):return
        x,y=q
        trees[zone(x,y)].append((x,y,rad))
    for road,w in roads:
        if w<1.61:continue
        for s in np.arange(rng.uniform(.1,15.),road.length-2.,rng.uniform(13.5,23.2)):
            a=arr(road.interpolate(s).coords[0])
            if dist(a)>2810:continue
            b=unit(arr(road.interpolate(s+2.).coords[0])-a)
            if rng.random()<.33:continue
            plant(a+vec(-b[1],b[0])*rng.choice([-1.,1.])*(w+2.77),rng.uniform(3.23,7.39))
    for parcel in wild:
        x0,y0,x1,y1=parcel.bounds
        for i in range(min(4600,round((x1-x0)*(y1-y0)/67.1))):
            x=rng.uniform(x0,x1);y=rng.uniform(y0,y1)
            if shapely.contains_xy(parcel,x,y):plant(vec(x,y),rng.uniform(3.58,8.79))
    # Infill only in the tree belt below the open, arid mountains.
    scatter=np.random.default_rng(114).uniform([-1400.,-2390.],[2680.,2200.],size=(14500,2))
    for q,z in zip(scatter,ground(*scatter.T)):
        x,y=q
        moist=.46+.19*sin(.018*x+.014*y)+.33*cos(.0078*y-.0106*x)
        if z>229 or rng.random()>moist*sat((245.-z)/89.):continue
        plant(q,rng.uniform(3.51,8.11))
    for k,sites in trees.items():grove(group(k),sites,rng)
    for k,m in sorted(chunks.items()):m.bake(flags=3)
    print('Replaced in the detailed avenue',skipped,flush=True)
    print('Models',len(chunks),'Crowns',sum(map(len,trees.values())),'Heights',{k:len(v) for k,v in ledger.items()},flush=True)
    summary=dict(source='© OpenStreetMap contributors. Derived input data licensed under ODbL 1.0. See Art/Map/README.md.',schema=['OSM way id or null for infill','rise in m','footing above scene origin in m'],classes=ledger)
    (art/'Map'/'Rise.json').write_text(json.dumps(summary,ensure_ascii=False,separators=(',',':')),encoding='utf8')
