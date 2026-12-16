"""Surrounding slopes, street grid and mixed use blocks from a compact OSM extract.
The playable surface uses analytic grades. Away from it the slope blends into the DEM.
"""
from District import *
from Horizon import sample_terrain,ref
from shapely.ops import unary_union
from shapely.affinity import rotate as spin
from functools import lru_cache
boundary=box2(-497.,-925.,681.,588.)
core=box2(-271.,-287.,285.,326.)
home=box2(-83.,-64.,87.,116.)
small=box2(-107.,-88.,109.,152.)
warm=['cda693','d4c7b6','c6bbb2','b8b4ab','d5c9c1','e7d6b7','d1c1b3','e6decd','c8cec6','c2afa4','c8af99','e4bf9a','ceab80']
def extra():
    raw=json.loads((art/'Map'/'Surrounds.json').read_text(encoding='utf8'))
    return {i:(arr([basis@(ecef(*v)-origin) for v in pts]),t) for i,pts,t in raw['ways']}
def grid(p):
    x,y=np.moveaxis(p[...,:2],-1,0)
    # Do not pick up the DEM surface of a neighboring house by the playable street.
    t=smooth((np.sqrt((x*1.24)**2+(y*.85)**2)-255.)/421.)
    from FerdowsRegion import buried
    return buried(p,lerp(altitude(x,y),sample_terrain(x,y)-ref-10.6,t),2.49)
def xyh(p,h):
    p=arr(p).reshape(-1,2)
    return np.c_[p,grid(p)+h]
def organic(scene,rng,count=5):
    # Cheap irregular silhouette for the tree line behind the detailed planes.
    from Garden import spray
    for k in range(count):
        m=Mesh('CourtyardTree%d'%k)
        r=rng.uniform(2.2,4.711)
        p=vec(0.,0.,r*1.778)
        cam=rng.choice(['acc88c','caeaa1','afcc9e','a1bc74','bbda98'])
        m.tube('Bark',-Z*.5,p,.261,'bdaf8e',6,r2=.13)
        for z in range(10):
            v=polar(z*2.39,rng.uniform(r*.293,r),rng.uniform(-.32,.724)*r)
            a=p+v
            m.tube('Bark',p-Z*r*rng.uniform(.37,1.2),a,.115,'85765d',5,r2=.083)
            # Backlit foliage lives on intersecting graduated sprays. No solid proxy is visible.
            for j in range(9):
                rad=.21+.163*np.sin(16.*j)
                p0=a+polar(j*1.62,r*rad,rng.uniform(-.39,.13)*r)
                size=rng.uniform(.81,1.175)*r
                axis=unit(p0-a+r*.109*Z)
                spray(m,p0,axis,size,.967-j*.82,tone(cam,rng.uniform(.57,1.14)),rng,.142)
                if j%2==0:spray(m,a-Z*.164*r,unit(vec(-axis[1],axis[0],.184)),r*.923,.5*j,tone(cam,.693),rng,.21)
        scene.tris+=m.save()
def layer(scene,rng,net):
    dists={};lots={};groves=[]
    widths={'trunk':7.4,'primary':5.86,'primary_link':4.19,'secondary':4.8,'tertiary':4.03,'tertiary_link':2.82,'residential':2.93,'unclassified':2.94,'service':2.11}
    for id,(p,t) in net.items():
        if 'building' in t and len(p)>3:
            a=Polygon(p).buffer(0.)
            if a.area>12 and boundary.intersects(a):lots[id]=a
        elif ('leisure' in t or 'landuse' in t or 'natural' in t) and len(p)>3:
            a=Polygon(p).buffer(0.)
            if a.area>18:groves.append(a)
        elif t.get('highway') in widths and len(p)>1:
            path=LineString(p)
            if path.intersects(boundary):dists[id]=(path,widths[t['highway']])
    street=unary_union([q.buffer(w+1.15,quad_segs=2) for q,w in dists.values()])
    inside=Polygon(xy_at(at[:-1],19.56)).buffer(0.)
    grid0=box2(-815,-1162,948,893).difference(box2(-255,-279,272,294))
    m=Mesh('OuterPlan',scene)
    def paint(p):
        d=near.query(p)[0]
        return xyh(p,-.32-.31*smooth((d-64.)/87.))
    floorface(m,grid0,'Dust',0.,'b3a18f',9.21,paint,chop=25.5)
    # Winding roads tie into the main junction apron once outside the survey strip.
    gap=boundary.difference(home).difference(inside)
    for id,(line,width) in dists.items():
        path=line.intersection(gap)
        for road in shapely.get_parts(path):
            if road.length<16.:continue
            p=shapely.get_coordinates(road.segmentize(5.13))
            if len(p)<2:continue
            t=unit(np.gradient(p,axis=0))
            n=np.stack([-t[:,1],t[:,0]],axis=1)
            stations=cumulative(p)
            q=arr([xyh(p+n*d,h) for d,h in [(-width-.97,.077),(-width,.077),(-width,.006),(width,.006),(width,.077),(width+1.08,.077)]])
            m.grid('Tar',q[2:4],'918f8d',texgrid(stations*.14,arr([0.,width*.28])),n=Z)
            for a in [q[:3],q[3:]]:m.grid('Cement',a,'baafa1',n=Z)
            if width>4.1:
                stripe=arr([xyh(p+n*d,.018) for d in [-.08,.08]])
                m.grid('Stripe',stripe,'e3decf',n=Z)
    m.bake(flags=3)
    return dists,lots,groves,street,inside
def districts(scene,rng,net,dists,lots,groves,street,inside):
    from JafariPlan import reserve
    from FerdowsRegion import clearance
    parts={}
    def groupMesh(p):
        tile=(int((p.x-57)//267),int((p.y-28)//267))
        if tile not in parts:parts[tile]=Mesh('Mahalle%02d'%len(parts),scene)
        return parts[tile]
    spatial=unary_union(list(lots.values())+groves+[street,home,masks().buffer(1.55),inside]).buffer(.861)
    shapes=unary_union(list(lots.values())+[inside,home])
    shapely.prepare(spatial)
    shapely.prepare(shapes)
    def raiseBlock(poly,n=None,key=None,local=False):
        if not isinstance(poly,Polygon) or poly.area<21.:return
        p=poly.centroid
        if not boundary.contains(p):return
        mid=vec(p.x,p.y)
        d=near.query(mid)[0]
        if d<24:return
        ht=grid(mid[None,:])[0]
        m=groupMesh(p)
        if (key is None and reserve.intersects(poly)) or clearance.intersects(poly):m=Mesh()
        meters=n if n else (rng.randint(1,5) if d<160 else rng.randint(2,7))
        if not n and p.x<14. and p.y>20:meters=min(meters,3)
        h=rng.uniform(3.,3.62)*meters+.512
        h=min(h,61.)
        col=rng.choice(warm)
        pz=ht+h
        idx=rng.choices([0,1,2,3,4,5,6,7,8,9],[17,16,17,14,8,2,3,5,8,10])[0]
        wallRim(m,poly,pz,ht-25.,'Far',opacity(col,(idx+.5)/10.),rng.uniform(.91,1.013))
        roof(m,poly,pz,tone(col,rng.uniform(.763,.919)))
        if d<306 and poly.area>47.:
            o=poly.buffer(.138,join_style='mitre')
            wallRim(m,o,pz+.29,pz-.158,'Cement',tone(col,1.065))
            if poly.area>136:
                c=poly.representative_point()
                m.box('Stucco',(c.x,c.y,pz+.84),(4.09,6.11,1.77),col)
                for r in range(2):
                    m.box('Metal',(c.x-.74,c.y+1.572*r,pz+2.233),(1.134,.94,1.283),rng.choice(['798e98','807262','738483','95a8ac']))
    for id,y in lots.items():
        if core.contains(y) and id in ways:continue
        tags=net[id][1];n=tags.get('building:levels','')
        n=int(n) if str(n).isdigit() else None
        for v in shapely.get_parts(y.difference(inside).difference(core) if id in ways else y.difference(inside)):
            raiseBlock(v,n,id)
    # A secondary kit for open parcels that have no mapped building shape. Never overlap a mapped footprint, street or park.
    extra=[]
    for x in np.arange(-478.,683.,30.5):
        for y in np.arange(-912.,584.,26.881):
            if abs(x)<101. and -88.<y<153.:continue
            if -262.<x<-73. and 45.<y<265.:continue
            if rng.random()<.219:continue
            a=x+rng.uniform(-3.,3.);b=y+rng.uniform(-1.823,1.823)
            if shapely.contains_xy(spatial,a,b):continue
            w=rng.uniform(6.47,10.336);d=rng.uniform(6.481,9.903)
            style=rng.choice([10.,12.,8.,-4.,6.,22.,26.,-6.,-19.])
            parcel=spin(box2(a-w,b-d,a+w,b+d),style)
            if spatial.intersects(parcel):continue
            raiseBlock(parcel)
            extra.append(parcel)
    for i,m in parts.items():
        if m.sections:m.bake(flags=3,maxD=1310.)
    print('Surrounding blocks',len(lots),'additional plots',len(extra))
    blocked=unary_union([shapes,street,reserve,box2(-122.,-89.,117.,161.),masks().buffer(.7)]+extra).buffer(.381)
    shapely.prepare(blocked)
    def plant(p,k,closest=45):
        if not boundary.contains(Point(p)) or blocked.contains(Point(p)):return
        d=near.query(p)[0]
        if d<closest or d>435:return
        P=xyh(p,.027)[0]
        if 32.<d<109. and k>.65:
            scene.place('Chenar%02d'%rng.randrange(8),P,rng.uniform(-180.,180.),rng.uniform(.61,1.086),maxD=196)
        else:
            scene.place('CourtyardTree%d'%rng.randrange(5),P,rng.randrange(360),rng.uniform(.713,1.71),maxD=585,flags=1)
    for i in range(3776):
        p=vec(rng.uniform(-382,541),rng.uniform(-846,526))
        plant(p,rng.random())
    for id,(l,w) in dists.items():
        sub=l.intersection(boundary)
        for seg in shapely.get_parts(sub):
            if seg.length<35:continue
            for s in np.arange(2.576,seg.length-1.6,rng.uniform(8.62,18.32)):
                b=arr(seg.interpolate(s).coords[0])
                t=unit(arr(seg.interpolate(s+1.5).coords[0])-b)
                v=vec(-t[1],t[0])
                p=b+v*rng.choice([-1.,1.])*(w+2.3)
                plant(p,rng.random())
def build():
    scene=Layout('Surrounds')
    rng=seed('Darband and Saadabad')
    net=extra()
    organic(scene,seed('courtyards trees'))
    districts(scene,rng,net,*layer(scene,rng,net))
    scene.save()
if __name__=='__main__':build()
