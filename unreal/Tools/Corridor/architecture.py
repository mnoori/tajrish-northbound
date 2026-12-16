"""Original Iranian streetscape dressing and attributed OSM building outlines."""
from __future__ import annotations
from collections import Counter,defaultdict
import math
import re
import numpy as np
import shapely
from shapely.geometry import Point,LineString,Polygon
from scipy.spatial import cKDTree
from world import *
from Form import W, opacity, samples
from Signsmith import script

BAY=5.96
PLOT=2.*BAY
PARK=(8872.,9520.)
FACADE_COLORS=['afa197','c8b397','e1cbac','cad2cf','bcbeb8','d8ccbc','c6baa8',
               'e1ddcc','b0aaa2','a8b0b2','c4bcae','cfbfac']


def text(m,words,p,width,height,c='fff7dc',right=-X,material='White',weight=708):
    script(m,words,p,width,height,c,right,Z,material,.0,style='Vazirmatn',
           weight=weight,detail=4)


def plan(w):
    # Reserve the actually mapped park frontage and the plaza clearances before
    # inferring frontage parcels in the sections with sparse OSM coverage.
    p=xy(w.ways[206602673]['ll'])
    w.mellat=Polygon(p).buffer(0.)
    w.report['park']={'sourceWay':206602673,'streetSpanM':list(PARK)}
    buildings=[]
    parks=[]
    for key,rec in w.ways.items():
        t=rec['tags']
        if len(rec['ll'])<4 or rec['nodes'][0]!=rec['nodes'][-1]:
            continue
        if 'building' in t and t['building'] not in ('no','roof','carport'):
            buildings.append((key,rec))
        elif t.get('leisure') in ['park','garden','pitch','playground'] or \
                t.get('natural') in ('water','wood') or t.get('landuse') in ('forest','orchard'):
            parks.append((key,rec))
    w.parks=[]
    for key,rec in parks:
        q=xy(rec['ll'])
        if w.clip.query(q)[0].min()>174.:
            continue
        shape=Polygon(q).buffer(0.)
        if shape.is_valid and shape.area>28.:
            w.parks.append(shape)
    w.green=shapely.STRtree(w.parks)
    w.building_input=buildings
    w.frontage=[]
    w.stationary=[]
    w.mask=[]
    w.variants=Counter()
    # Preserve the mapped intersections as street mouths, even when they
    # appear between existing OSM outlines in the background tiles.
    for s,side,width,slope,way,names in w.openings:
        rim=w.r.outside(s) if side>0 else other_edge(s)
        a=w.r.xy(s,rim+side*.31)
        t=unit(side*w.r.right(s)+slope*w.r.tangent(s))
        line=LineString([a,a+t*(42. if width<7.9 else 63.)])
        w.mask.append(line.buffer(.5*width+.48,cap_style='flat'))
    for line,half in w.buffers:
        w.mask.append(line.buffer(half+.81))
    w.mask.extend([Point(w.ring[0]).buffer(w.ring[1]+10.),w.mellat])
    w.reserved_areas=shapely.STRtree(w.mask)


def obstruction(w,geom,parks=False):
    index=w.green if parks else w.reserved_areas
    return len(index.query(geom,predicate='intersects'))>0


def rooftop(m,z,seed_,stone,frame):
    with m.at((0.,6.8,z)):
        m.box('Stone',O,(11.74,13.78,.266),stone)
        m.box('Stucco',(1.11,1.214,1.43),(4.87,4.38,2.94),stone)
        for sign in [-1.,1.]:
            m.box('Metal',(0,sign*6.81,.48),(11.81,.078,.82),frame)
            m.box('Stone',(sign*5.81,0,.42),(.155,13.72,.78),stone)
        for j in range(3):
            base=vec(j*1.44-2.93,-3.23,.754)
            m.box('Metal',base,(1.12,1.06,1.12),'b4b6ab')
            m.tube('Metal',base+Z*.56,base+Z*.623,.44,'73766e',n=11)
            for h in range(5):
                m.box('Metal',base-Y*.55+Z*(.12*h-.25),(.84,.068,.037),'6b6c67')
        m.tube('Metal',(-4.7,4.36,-.06),(-4.7,4.36,3.92),.043,'a8aba8',n=7)
        m.tube('Metal',(-4.7,4.36,3.89),(-4.7,4.36,4.23),.059,'85423a',n=6)
        m.box('Light',(-4.7,4.36,4.24),(.13,.13,.097),'f4855f')


def offices(w):
    """Distinct near-field office fronts for Jordan and the Vanak skyline."""
    for i,(levels,stone,glass,frame) in enumerate([
        (9,'ded4ba','4c767a','534c41'),(12,'b3b5b2','416372','535d65'),
        (7,'c8b59d','537177','73614a'),(15,'c9c7b8','3a5b66','64706e'),
        (5,'a99885','615c52','887969'),(8,'dad6c8','496569','506464')]):
        rng=seed('Mandela facade '+str(i))
        m=Mesh('AtlasOffice%02d'%i)
        altitude=4.235+3.16*levels
        m.box('Far',(0,7.77,(altitude-1.1)*.5),(11.93,11.81,altitude+1.1),stone,omit=(5,))
        m.box('Stucco',(0,.912,(altitude+4.13)/2),(11.92,2.,altitude-4.13),stone)
        m.box('Stone',(0,-.176,4.21),(12.15,.826,.432),stone)
        for a in [-1.,1.]:
            m.box('Stone',(a*5.86,.684,2.),(.232,1.71,5.02),stone)
            m.box('Metal',(a*5.712,-.184,(altitude+4.19)*.5),(.207,.57,altitude-4.),frame)
            m.box('DarkGlass',(a*5.984,7.4,(altitude+5.)/2),(.091,9.4,altitude-5.),glass)
        for j in range(levels):
            z=4.34+3.16*j
            m.box('Stone',(0,-.259,z+.03),(11.94,.43,.283),stone)
            m.box('Metal',(0,-.465,z+.128),(11.814,.079,.073),frame)
            for side in [-1.,1.]:
                m.box('Metal',(side*5.994,7.12,z+.03),(.122,10.87,.221),frame)
            for col in range(5):
                x=(col-2.)*2.229
                pos=vec(x,-.212,z+1.494)
                m.box('DarkGlass',pos,(2.166,.084,2.61),tone(glass,rng.uniform(.83,1.14)))
                # Measured interior atlas UVs rather than flat blue rectangles.
                idx=rng.randrange(16)
                uv=((idx%4)*.25+.006,(idx//4)*.25+.008,.238,.234)
                power=.57 if rng.random()<.142 else .054
                m.rect('InteriorGlass',pos-Y*.054,1.936,2.357,opacity(glass,power),uv,right=-X)
                m.box('Metal',pos+vec(.0,-.098,.568),(2.23,.078,.049),frame)
                if col%2==0:
                    m.box('Metal',pos+vec(.0,-.098,0.),(.057,.082,2.614),frame)
                if i in (0,2,4) and col in (0,4):
                    m.box('Stone',pos+vec(0.,-.25,-1.17),(2.367,.538,.358),stone)
                    m.box('Metal',pos+vec(0.,-.48,-.78),(2.288,.082,.09),frame)
            if i in (1,3,5):
                m.box('Metal',(0,-.39,z+2.914),(11.95,.494,.21),frame)
            if j%3==2 and i in (2,4):
                for u in (-1.,1.):
                    m.box('Granite',(u*5.68,-.41,z+1.58),(.47,.68,3.19),stone)
        for x in np.linspace(-5.583,5.583,6):
            m.box('Metal',(x,-.317,(altitude+4.23)*.5),(.071,.236,altitude-4.12),frame)
            if i%3==0:
                m.box('Stone',(x,-.531,(altitude+4.235)*.5),(.19,.348,altitude-3.99),stone)
        rooftop(m,altitude,i,stone,frame)
        w.bake(m)
    return 6


def projecting_roundel(m,fa,style):
    color=['214547','643932','295864'][style]
    brass='d0ad70'
    a=vec(1.85,-1.094,2.758)
    m.tube('Metal',a+Z*.471,a+Z*.471+Y*.97,.035,brass,n=8)
    m.tube('Metal',a+Z*.47,a+Z*.253,.029,brass,n=7)
    m.tube('Metal',a-X*.058,a+X*.058,.411,brass,n=28)
    for sign in [-1.,1.]:
        m.disc('Solid',a+X*sign*.065,.368,color,normal=X*sign,n=28)
        m.hoop('Metal',a+X*sign*.07,.324,.011,'d5af6d',axis=X,n=26,sides=5)
        text(m,fa,a+vec(sign*.081,0,.031),.538,.281,'ffe7ad',-Y*sign,'White',809)
        m.box('Light',a+vec(sign*.079,0,-.169),(.009,.265,.016),'fff2bf')


def shop(w,which,fa,en,accent):
    rng=seed('Upper Valiasr tenant '+fa)
    m=Mesh('AtlasShop%02d'%which)
    brass='c5a16a'
    # Original street tenant, recessed entry and shaded glazing.
    m.box('Stucco',(0,.538,1.822),(5.95,.86,4.667),'b49f81')
    m.box('Granite',(0,-.062,.049),(5.96,.875,.174),'948776')
    m.box('DarkGlass',(0,-.131,1.58),(5.83,.116,2.995),'486267')
    for j in range(4):
        pos=vec((j-1.5)*1.418,-.197,1.601)
        n=(which*5+j)%16
        uv=((n%4)*.25+.006,(n//4)*.25+.008,.238,.232)
        m.rect('InteriorGlass',pos,1.338,2.764,opacity('ddd4c0',.5),uv,right=-X)
        m.box('Metal',pos-Y*.063+Z*1.024,(1.441,.073,.034),brass)
    for j in range(5):
        m.box('Metal',((j-2.)*1.418,-.233,1.541),(.067,.11,2.913),brass)
    for sign in [-1.,1.]:
        m.box('Metal',(sign*2.908,-.235,1.886),(.133,.32,4.53),accent)
        m.box('Light',(sign*2.776,-.398,1.689),(.029,.016,2.678),'ffdd9a')
        m.box('Metal',(.092*sign+.71,-.335,1.269),(.032,.072,.669),brass)
    m.bevel('Solid',(0,-.221,3.602),(5.914,.477,1.094),.043,accent)
    for z in (3.09,4.084):
        m.box('Metal',(0,-.466,z),(5.876,.042,.047),brass)
    text(m,fa,(.0,-.475,3.768),4.917,.467,'f8daa2',-X,'White',801)
    text(m,en,(.0,-.475,3.282),4.736,.219,'f2dcbd',-X,'White',639)
    m.box('Light',(0,-.315,3.031),(5.442,.133,.032),'ffe1b5')
    projecting_roundel(m,['کافه','کتاب','نان'][which],which)
    # LED price display. The contents are fictional scene dressing.
    m.box('Metal',(-1.688,-.415,1.579),(1.773,.176,1.879),'2a3232')
    m.box('Solid',(-1.688,-.512,1.579),(1.674,.037,1.788),'101c1b')
    labels=[['اسپرسو','لاته','موکا'],['رمان','شعر','هنر'],['سنگک','بربری','تافتون']][which]
    for j,words in enumerate(labels):
        z=2.222-.426*j
        text(m,words,(-2.098,-.539,z),.689,.164,'ffefcc',-X,'White')
        text(m,['۸۵','۱۲۰','۱۴۵'][j],(-1.333,-.54,z),.547,.239,'ff6046',-X,'Light',802)
    text(m,'هزار تومان',(-1.678,-.54,.902),1.356,.157,'ddd5bf',-X,'White',619)
    for i in range(3):
        p=vec(2.23-.221*i,-.648,.314)
        m.tube('Stone',p-Z*.237,p+Z*.193,.098,'a5775a',n=9,r2=.14)
        for j in range(4):
            m.ball('Solid',p+vec(.031*j-.061,.04*rng.random(),.225+.047*j),
                   (.074,.106,.156),'527850',n=6,v=3)
    w.bake(m)


def templates(w):
    offices(w)
    for i,params in enumerate([('قهوهٔ نیمروز','NOON COFFEE','204444'),
                               ('کتاب ورق','VARAQ BOOKS','6e3c31'),
                               ('نان سرو','SARV BAKERY','255262')]):
        shop(w,i,*params)


def source_city(w):
    """Fill the middle distance from measured footprints, vertex for vertex."""
    scene=w.scene
    rng=seed('Massing around Jordan and Vanak')
    layers={}
    r=w.r
    observed=0;count=0
    # Batch the coordinate transformation over all building vertices.
    inputs=w.building_input
    ll=[rec['ll'] for _,rec in inputs]
    lengths=list(map(len,ll));bound=np.r_[0,np.cumsum(lengths)]
    points=xy(np.vstack(ll))
    proximity,where=w.clip.query(points)
    first=bound[:-1]
    low=np.minimum.reduceat(proximity,first)
    for i in np.flatnonzero((low>31.)&(low<184.)):
        key,rec=inputs[i]
        p=points[bound[i]:bound[i+1]-1]
        tags=rec['tags']
        center=p.mean(0)
        if center[0]>-1005.:
            continue
        geom=Polygon(p).buffer(0.)
        if not isinstance(geom,Polygon) or geom.area<17. or geom.area>8200.:
            continue
        geom=geom.simplify(.095)
        if obstruction(w,geom) or geom.exterior.distance(Point(w.ring[0]))<55.:
            continue
        p=np.asarray(geom.exterior.coords)[:-1]
        if dist(np.ptp(p,axis=0))>128. or w.active(p,27.).any():
            continue
        j=bound[i]+np.argmin(proximity[bound[i]:bound[i+1]])
        s=w.clip_s[where[j]]
        h=None
        if 'height' in tags:
            match=re.fullmatch(r'(\d+(?:\.\d+)?)\s*m?',tags['height'])
            if match:
                h=float(match.group(1))
        if h is None and re.fullmatch(r'\d+',tags.get('building:levels','')):
            h=int(tags['building:levels'])*3.16+1.37
        if h is not None and 2.4<=h<=164.:
            observed+=1
        else:
            h=rng.choice([2,3,3,4,5,6,7,8] if 3560.<s<8500. else [2,3,4,5,6])*3.1+rng.uniform(.7,2.5)
            if geom.area<89.:
                h*=.54
        idx=int((s-w.a)/502.)
        name='AtlasDistant%02d'%idx
        m=layers.setdefault(name,Mesh(name))
        top=float(r.grade(center))+h
        bottom=min(r.grade(p).min()-2.5,top-3.)
        tint1=tone(rng.choice(FACADE_COLORS),rng.uniform(.83,1.11))
        # Orient the external normal toward the street on both GIS windings.
        orient=shapely.orient_polygons(geom,exterior_cw=False)
        p=np.asarray(orient.exterior.coords)
        columns=np.stack([p[:-1],p[1:]],axis=1).reshape(-1,2)
        pts=np.tile(np.c_[columns,np.zeros(len(columns))],(2,1,1))
        pts[0,:,2]=bottom;pts[1,:,2]=top
        uv=np.stack([np.tile(np.c_[np.zeros(len(p)-1),dist(np.diff(p,axis=0))].ravel(),(2,1)),
                     np.broadcast_to(np.array([top-bottom,0.])[:,None],pts.shape[:2])],axis=-1)/5.34
        m.grid('Far',pts,color_field([tone(tint1,.68),tint1],pts.shape[:2]),uv)
        triangles=shapely.get_parts(shapely.constrained_delaunay_triangles(orient))
        roof=shapely.get_coordinates(triangles).reshape(-1,4,2)[:,:3,:].reshape(-1,2)
        roof3=np.c_[roof,np.full(len(roof),top)]
        f=np.arange(len(roof)).reshape(-1,3)
        a,b,c=roof3[f].transpose(1,0,2)
        mask=np.cross(b-a,c-a)[:,2]<0.
        f[mask]=f[mask][:,::-1]
        m.raw('Cement',roof3,f,tone(tint1,1.02),Z,roof/3.)
        if rng.random()<.37 and geom.contains(Point(center)) and geom.area>125.:
            m.box('Far',np.r_[center,top+1.24],(3.7,3.47,2.61),tint1,omit=(5,))
            m.box('Metal',np.r_[center,top+2.638],(3.84,3.61,.151),'989899')
        count+=1
        w.stationary.append(center)
    for m in layers.values():
        w.bake(m,scene,flags=3,maxD=781.)
    w.report['sourceBuildings']=count
    w.report['sourceBuildingsWithHeightOrLevelTag']=observed
    print('Buildings',count,'outlines,',observed,'tagged heights/levels',flush=True)


def frontages(w):
    r=w.r;scene=w.scene
    rng=seed('Setbacks and street windows in Districts One and Three')
    un=rng.uniform
    # The same sign should never recur on a single city block.
    tenants=[];premises=[];offices_last=[]
    counters=Counter();backs={}
    data=cKDTree(w.stationary) if len(w.stationary) else None
    ranges=[(w.a+2.,2278.),(3453.,6564.),(6636.,6865.),(7012.,10628.),(10754.,w.b-28.)]
    exclude=shapely.STRtree(w.parks)
    for side in (1.,-1.):
        for x0,x1 in ranges:
            s=x0
            while s+9.<x1:
                hi=min(x1,s+un(10.76,14.21))
                mid=(s+hi)*.5;lo=s;s=hi+.19
                if side<0 and (not separated(mid) or highway(mid)):
                    continue
                if side<0 and PARK[0]<mid<PARK[1]:
                    continue
                if abs(r.kappa(mid))>.026:
                    continue
                if any(q==side and abs(mid-v)<width/2+5.03
                       for v,q,width,*_ in w.openings):
                    continue
                rim=r.outside(mid) if side>0 else other_edge(mid)
                setback=un(6.21,7.29)
                offset=rim+side*setback
                a,b=r.xy(lo,offset),r.xy(hi,offset)
                if dist(b-a)<8.3 or dist(b-a)>16.5:
                    continue
                scale=dist(b-a)/PLOT
                f=side*unit(b-a);right=rotate(f)
                yaw=average_tangent((0,0),f)
                anchor=(a+b)*.5
                p=np.r_[anchor,r.grade(anchor)+.143]
                facade=Polygon([a,b,b+right*12.84,a+right*12.84])
                if obstruction(w,facade) or w.active(anchor,6.9):
                    continue
                green=obstruction(w,facade,True)
                gardens=((mid<2266. or mid>10741.) and rng.random()<.37) or \
                    rng.random()<(.077 if 3500.<mid<8240. else .203) or green or \
                    (9395.<mid<9495. and side<0)
                jordan=3440.<mid<6560.
                central=6710.<mid<8239.
                highrise=rng.random()<(.24 if jordan else .29 if central else .097)
                if gardens:
                    idx=rng.randrange(5)
                    scene.place('Hayat%d'%idx,p,yaw,(scale*1.031,1.,un(.98,1.11)),maxD=213.)
                    for j in (-1.,1.):
                        tree=anchor+f*un(2.21,3.79)*j+right*un(2.11,4.91)
                        q=np.r_[tree,r.grade(tree)+.027]
                        name='Cypress%d'%rng.randrange(3) if rng.random()<.35 else \
                             'CourtyardTree%d'%rng.randrange(5)
                        scene.place(name,q,un(-180.,180.),un(.97,1.53),maxD=229.)
                        bush=anchor+f*un(1.65,3.71)*j-right*.62
                        scene.place('Shrub%d'%rng.randrange(3),np.r_[bush,r.grade(bush)+.12],
                                    un(0.,360.),un(.63,1.02),maxD=72.)
                    counters['walledGardens']+=1
                else:
                    if highrise:
                        idx=rng.choice([j for j in range(6) if j not in offices_last[-3:]])
                        offices_last.append(idx)
                        name='AtlasOffice%02d'%idx
                        counters['officeFrontages']+=1
                    else:
                        idx=rng.choice([j for j in range(20) if j not in premises[-7:]])
                        premises.append(idx)
                        name='Imarat%02d'%idx
                        counters['residentialFrontages']+=1
                    scene.place(name,p,yaw,(scale,un(.846,1.049),un(.991,1.021)),
                                maxD=392. if highrise else 272.)
                    for q in [-1.,1.]:
                        seat=anchor+f*(q*BAY*scale*.5)
                        place=np.r_[seat,r.grade(seat)+.111]
                        valid=[j for j in range(38) if j not in tenants[-23:]]
                        if (counters['shopFronts']%17==5 and 35 in valid) or \
                                 side==1. and 8986.<mid<9001. and q<0:
                            idx=35
                        else:
                            idx=rng.choice(valid)
                        tenants.append(idx)
                        name='Dokan%02d'%idx if idx<35 else 'AtlasShop%02d'%(idx-35)
                        scene.place(name,place,yaw,(scale,1.,(4.18+p[2]-place[2])/4.18),maxD=145.)
                        counters['shopFronts']+=1
                        if side>0 and idx%3==0:
                            scene.light(place+rot(yaw)@vec(0,-.79,2.761),'ffd7a6',70.,4.21)
                scene.block(p+rot(yaw)@vec(0,4.62,0),(scale*5.96,4.93),yaw)
                counters['totalParcels']+=1
                w.frontage.append([float(mid),side,anchor.tolist(),yaw])
                # Supplement gaps beyond the frontage with original urban
                # silhouettes only where the source dataset has no roof mass.
                q=anchor+right*un(20.,24.41)
                if green or data and data.query(q)[0]<14.9 or w.active(q,18.):
                    continue
                target=Point(q).buffer(8.)
                if obstruction(w,target,True) or obstruction(w,target):
                    continue
                if rng.random()>.817:
                    scene.place('CourtyardTree%d'%rng.randrange(5),np.r_[q,r.grade(q)],
                                un(-180.,180.),un(1.1,1.73),maxD=248.)
                    continue
                name='AtlasBlock%02d'%int((mid-w.a)/544.)
                m=backs.setdefault(name,Mesh(name))
                h=un(11.8,25.) if not highrise else un(23.,47.)
                if 5300.<mid<7629. and rng.random()<.36:
                    h+=un(9.,21.)
                mass(m,np.r_[q,r.grade(q)],yaw+un(-3.,3.),un(11.33,14.22),un(11.8,15.91),h,rng)
                counters['supplementalBacklots']+=1
    for name,m in backs.items():
        w.bake(m,scene,flags=3,maxD=520.)
    w.report.update(counters)
    print('Frontages',dict(counters),flush=True)


def mass(m,p,yaw,width,depth,h,rng):
    c=rng.choice(FACADE_COLORS)
    with m.at(p,yaw):
        m.box('Far',(0,0,h*.5-2.1),(width,depth,h+4.2),c,omit=(5,))
        m.box('Stucco',(-width*.14,-1.28,h+.94),(3.51,3.95,1.95),tone(c,.94))
        m.box('Stone',(0,-.5*depth,h-.12),(width+.2,.43,.43),'dfd9c4')
        for j in (1.,-1.):
            m.box('DarkGlass',(j*width*.278,-.5*depth-.064,h*.6),
                  (width*.135,.12,h*.711),'626965')
        if rng.random()<.59:
            m.tube('Metal',(-width*.33,depth*.31,h-.04),(-width*.33,depth*.31,h+3.45),
                   .07,'8e958f',n=6)
            m.box('Metal',(width*.23,depth*.17,h+.62),(1.82,1.45,1.37),'99988f')


def park(w):
    """Mellat's observed park polygon behind a designed urban edge."""
    r=w.r;scene=w.scene
    rng=seed('A garden edge at Mellat Park');un=rng.uniform
    gate=9142.
    m=Mesh('AtlasMellat')
    a,b=PARK
    s=stations(a,b,1.52)
    # Green buffer, stone terraces, and flights of shallow risers between
    # the BRT footway and the park lawn.
    sections=[('Walk',[-18.47,-19.94,-21.11,-22.33],[.122,.133,.128,.13],
               ['dac9b3','eddcc5','d0b89a','c0a98e']),
              ('Cement',[-22.32,-22.33,-22.76,-22.77,-23.2,-23.22,-23.63,-23.65,-24.01],
               [.123,.282,.283,.443,.445,.604,.603,.764,.764],
               ['938f88','e3d7c5','ede3ce','c7b49a','e9dbca','c4b099','e8dac9','b9a58c','e6dbcd']),
              ('Pavers',[-24.,-25.51,-27.18,-28.26],[.764,.783,.79,.762],
               ['b59c88','ede2ca','dcbd9c','ccb89d']),
              ('Soil',[-28.21,-31.,-36.,-42.,-51.,-65.,-84.,-106.,-141.],
               [.754,1.2,1.72,2.46,2.72,2.9,2.72,1.86,-.78],
               ['898d5e','95a468','819453','8e9b62','73905b','74935a','788e58','928866','777653'])]
    for key,d,z,c in sections:
        band(r,m,key,s,d,z,c,flat=True,flip=True)
    for lo,hi in [(a+1.,gate-17.),(gate+17.,b-1.)]:
        # Beds and decorative iron railing follow the curved pavement.
        t=stations(lo,hi,1.67)
        band(r,m,'Granite',t,[-27.82,-27.83,-28.29,-28.31],[.72,1.12,1.132,.72],
             ['99978a','cdc1a6','d9caac','9a9b90'],flip=True)
        for z in [1.26,1.86]:
            band(r,m,'Metal',t,[-27.986,-27.986,-28.049],[z,z+.063,z+.063],
                 ['263f3d','466560','496558'],flip=True)
        for j,v in enumerate(stations(lo,hi,.526)):
            p=r.pos(v,-28.01,1.452,True)
            m.box('Metal',p,(.041,.058,.901),'324b45',r.az(v))
            if j%7==0:
                m.box('Stone',p,(.34,.386,1.227),'c0ae8d',r.az(v))
                m.box('Granite',p+Z*.684,(.404,.478,.12),'e1ccb0',r.az(v))
    count=0
    for s0 in np.arange(a+3.,b-1.,5.47):
        if abs(s0-gate)<18.:
            continue
        q=r.pos(s0,-29.23,.976,True)
        scene.place('Shrub%d'%rng.randrange(3),q,un(0.,360.),un(.92,1.68),maxD=123.)
        if count%2==0:
            scene.place('Cypress%d'%rng.randrange(3),r.pos(s0,-31.97,1.32,True),
                        un(0.,360.),un(.90,1.46),maxD=204.)
        if count%4==2:
            q=r.pos(s0,-25.11,.778,True)
            scene.place('RingLamp',q,r.az(s0)+180.,.774,maxD=198.)
            scene.light(q+Z*5.84,'ffe3bd',142.,6.7)
        count+=1
    for d in [-39.,-48.,-57.,-67.,-79.,-96.]:
        for s0 in np.arange(a+5.,b,un(9.8,14.4)):
            if abs(s0-gate)<15. and d>-63.:
                continue
            station=s0+un(-3.7,3.7)
            offset=d+un(-3.7,3.7)
            height=np.interp(-offset,[34.,42.,51.,65.,84.,106.],[1.57,2.46,2.72,2.9,2.72,1.86])
            pos=r.pos(station,offset,height-.22,True)
            if not w.mellat.buffer(37.).contains(Point(pos[:2])):
                continue
            name='Chenar%02d'%rng.randrange(8) if d>-43. else 'CourtyardTree%d'%rng.randrange(5)
            scene.place(name,pos,un(0.,360.),un(.84,1.71),maxD=241.)
    # Facing the street, brass lettering on a pair of honey-coloured walls.
    for sign in [-1.,1.]:
        center=gate+sign*12.44
        pose=r.pos(center,-28.12,.74,True)
        with m.at(pose,r.az(center)):
            m.box('Stone',Z*.897,(9.98,.949,2.47),'ae9c80')
            m.box('Granite',Z*2.141,(10.19,1.036,.216),'e3d1ad')
            m.box('Solid',Y*.498+Z*1.13,(9.31,.063,1.59),'294e43')
            text(m,'بوستان ملت',Y*.54+Z*1.379,7.46,.753,'ffd891',X,'Metal',810)
            text(m,'MELLAT PARK',Y*.54+Z*.686,7.52,.377,'fff4d7',X,'White',641)
            for k in range(7):
                m.box('Light',((k-3)*1.368,.617,2.049),(.442,.16,.056),'ffe8bb')
            for k in [-1.,1.]:
                m.box('Granite',(k*4.84,0,1.434),(.818,1.194,3.684),'ccb992')
                m.box('Metal',(k*4.84,0,3.265),(.966,1.348,.23),'ae8659')
                m.ball('Light',(k*4.84,0,3.69),(.274,.274,.366),'fff3c2',n=12,v=6)
    # Central terraces, broad shallow water and fountains in the gate axis.
    p0=r.pos(gate,-31.7,.782,True)
    with m.at(p0,r.az(gate)):
        for i in range(12):
            z=.158*(i+1)
            y=3.59-i*.593
            m.box('Stone',(0,y,z-1.32),(15.24,.617,2.64),'e5cfac')
            m.box('Granite',(0,y+.287,z-.048),(15.07,.045,.085),'b9a183')
        m.box('Granite',(0,-9.71,1.193),(16.78,13.61,1.32),'aca690')
        m.box('Water',(0,-9.72,1.876),(15.98,12.74,.068),'285651')
        for j in range(-3,4):
            for k in range(3):
                height=un(1.01,2.72)
                m.tube('Rain',(2.2*j,-6.-k*3.17,1.9),(2.2*j,-6.-k*3.17,1.9+height),
                       .061,'acded6',n=6,r2=.022)
    w.bake(m,scene,flags=2,maxD=456.)


def expressway(w):
    r=w.r;scene=w.scene
    rng=seed('Mehr watercourse against the Modarres terraces')
    for n,(a,b) in enumerate([(2434.,2705.),(2705.,2990.),(2990.,3214.),(3214.,3410.)]):
        m=Mesh('AtlasExpress%02d'%n)
        for side in [-1.,1.]:
            s=stations(a,b,1.41)
            rim=other_edge(s) if side<0 else r.outside(s)
            # Cast retaining walls step with the grade, with coping, a dark
            # reveal and a fern-coloured tile band under the eave.
            def strip(key,d,z,c):
                band(r,m,key,s,[rim+side*u for u in d],z,c,flat=True,flip=side<0)
            height=1.84+.61*np.sin(s*.017+side)+.37*np.sin(s*.034)
            strip('Cement',[7.78,7.79,7.88,8.,8.04,8.61,8.63,8.68],
                  [-1.,height-.42,height-.34,height-.19,height,height+.02,height-.21,-.774],
                  ['7a7970','aeae9f','ddd9c5','b6aea0','e8dec8','d8c9ad','887e6b','725f48'])
            strip('Solid',[7.766,7.767],[height-.684,height-.466],['1d5248','3c7c72'])
            strip('Soil',[8.4,12.4,19.,32.],
                  [height-.144,height+1.514,height+2.77,-.728],['857d56','888e5a','869056','83865c'])
            strip('Metal',[1.38,1.36,1.35,1.32,1.35,1.32,1.37],
                  [.421,.474,.526,.583,.62,.687,.728],
                  ['777975','b3b7b3','898d87','c4c6bb','78827f','bec4bb','c7cbbf'])
            for j,station in enumerate(np.arange(a+1.2,b,3.61)):
                d=other_edge(station) if side<0 else r.outside(station)
                p=r.pos(station,d+side*1.45,.43,True)
                m.box('Metal',p,(.094,.083,.761),'69726e',r.az(station))
                if j%3==0:
                    wedge=p-r.tangent(station).dot(np.eye(2,3))*.066
                    m.box('White',wedge+Z*.23,(.046,.109,.142),
                          'f4b247' if side<0 else 'eceadb',r.az(station))
                if j%4==1 and station>2542.:
                    q=r.pos(station,d+side*14.,
                            3.34+.61*math.sin(station*.017+side)+.37*math.sin(station*.034),True)
                    if w.active(q,12.) or obstruction(w,Point(q[:2]).buffer(2.1)):
                        continue
                    tree='CourtyardTree%d'%rng.randrange(5) if j%8==1 else 'Cypress%d'%rng.randrange(3)
                    scene.place(tree,q,rng.uniform(0.,360.),rng.uniform(.88,1.58),maxD=225.)
        w.bake(m,scene,flags=2,maxD=402.)


def square(w):
    """Keep the three other sightlines through Vanak open at the ring."""
    r=w.r;scene=w.scene
    rng=seed('Commercial cornices around Vanak')
    center,radius,_=w.ring
    m=Mesh('AtlasVanakArcade')
    # The plazas and approaching footways are contextual scenery.
    angles=np.linspace(-math.pi,math.pi,256)
    u=np.stack([np.cos(angles),np.sin(angles)],axis=-1)
    radial=[radius+6.38,radius+6.52,radius+7.13,radius+12.85,radius+18.45,radius+24.]
    q=center+np.asarray(radial)[:,None,None]*u[None]
    h=r.grade(q)+np.array([-.25,.11,.116,.125,.097,-.32])[:,None]
    pts=np.concatenate([q,h[...,None]],axis=-1)
    f=faces(*h.shape);valid=~w.active(q,7.12)
    f=f[valid.ravel()[f].all(1)]
    m.raw('Walk',pts,f,color_field(['87857c','e7e3cc','ccc4b5','d9bd9e','baaa96','97876f'],h.shape),flip=True)
    for i,a in enumerate(np.linspace(-math.pi,math.pi,31,endpoint=False)):
        d=np.array([math.cos(a),math.sin(a)])
        p=center+d*(radius+16.1)
        if w.active(p,19.) or min(abs(a-v) for v in (1.42,3.04,-1.62,-.53,.02))<.124:
            continue
        yaw=math.degrees(a)-90.
        pos=np.r_[p,r.grade(p)+.141]
        scale=1.036
        scene.place('AtlasOffice%02d'%(i%6) if i%3 else 'Imarat%02d'%rng.randrange(20),
                    pos,yaw,(scale,1.,rng.uniform(.92,1.14)),maxD=409.)
        for side in [-1.,1.]:
            point=p+rotate(d)*side*BAY*scale*.5
            t=np.r_[point,r.grade(point)+.114]
            scene.place('Dokan%02d'%rng.randrange(35),t,yaw,(scale,1.,(4.18+pos[2]-t[2])/4.18),maxD=189.)
        tree=p-d*5.19
        scene.place('Chenar%02d'%(i%8),np.r_[tree,r.grade(tree)+.155],
                    rng.uniform(0.,360.),rng.uniform(.82,1.22),maxD=259.)
        if i%3==1:
            q=p+d*23.74
            mass(m,np.r_[q,r.grade(q)],yaw,14.83,13.41,rng.uniform(28.,59.),rng)
    w.bake(m,scene,flags=2,maxD=472.)


def construct(w):
    templates(w)
    source_city(w)
    frontages(w)
    square(w)
    expressway(w)
    park(w)
