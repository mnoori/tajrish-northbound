"""Roadside life and wayfinding for the optional geographic study."""
from __future__ import annotations
import math
from collections import Counter
import numpy as np
from shapely.geometry import LineString, Polygon
from world import *
from Signsmith import script
import structures
import architecture

# Landmarks indicate the driver's route at each decision point. Bracketed
# distances and regulatory claims are intentionally absent.
GUIDES=[
    (1621.,'پارک‌وی','Parkway',0),
    (1993.,'محمودیه','Mahmoudiyeh',0),
    (2212.,'مدرس • شرق','Modarres   E',-1),
    (2515.,'بزرگراه مدرس','Modarres Expwy',0),
    (2980.,'جردن','Jordan',0),
    (3277.,'بلوار نلسون ماندلا','Nelson Mandela Blvd',1),
    (3666.,'جردن','Jordan',0),
    (4770.,'اسفندیار','Esfandiar',0),
    (5150.,'ظفر','Zafar',0),
    (5729.,'میرداماد','Mirdamad',0),
    (6201.,'میدان ونک','Vanak Square',0),
    (6483.,'حقانی • غرب','Haghani   W',1),
    (6800.,'میدان ونک','Vanak Square',0),
    (6888.,'ولیعصر','Valiasr',1),
    (7149.,'پارک ملت','Mellat Park',0),
    (7476.,'میرداماد','Mirdamad',0),
    (8116.,'ظفر','Zafar',0),
    (8416.,'نیایش','Niayesh',0),
    (8888.,'بوستان ملت','Mellat Park',0),
    (9707.,'پارک‌وی','Parkway',0),
    (10186.,'امانیه','Amaniyeh',0),
    (10546.,'تجریش','Tajrish',0),
    (10863.,'ولیعصر','Valiasr',0),
    (11337.,'باغ فردوس','Ferdows Garden',0),
]
# The platform is fitted to the selected stop, away from bridge piers and
# crossings. Preserve the raw positions and direction names in streets.json.
STOPS=[
    ('down',468.,1,'محمودیه','Mahmoudiyeh'),
    ('up',441.,1,'محمودیه','Mahmoudiyeh'),
    ('east',1532.,1,'سوپر جردن','Super Jordan'),
    ('east',1799.,1,'ناهید','Nahid'),
    ('east',2081.,1,'ارمغان','Armaghan'),
    ('east',2489.,1,'صبا','Saba'),
    ('east',2970.,1,'ظفر','Zafar'),
    ('east',3370.,1,'میرداماد','Mirdamad'),
    ('north',93.,-1,'میدان ونک','Vanak Square'),
    ('north',655.,-1,'میرداماد','Mirdamad'),
    ('north',1082.,-1,'ظفر','Zafar'),
    ('north',1496.,-1,'نیایش','Niayesh'),
    ('north',2094.,-1,'پارک ملت','Mellat Park'),
    ('north',2757.,-1,'خبرنگاران','Khabarnegaran'),
    ('north',3149.,-1,'امانیه','Amaniyeh'),
    ('north',3630.,-1,'پارک‌وی','Parkway'),
]
PARK=(8872.,9520.)


def text(m,words,p,width,height,right=Y,c='fff8eb',weight=742,mat='White'):
    script(m,words,p,width,height,c,right,Z,mat,.0,style='Vazirmatn',
           weight=weight,detail=4)


def project_streets(w):
    r=w.r;choices=[]
    widths={'residential':5.63,'unclassified':5.77,'tertiary':7.71,
            'secondary':9.02,'secondary_link':6.51,'primary':11.46,'primary_link':7.39,
            'living_street':4.73}
    for item in w.meta['intersections']:
        key=item['way']
        if key in SELECTED or item['class'] not in widths or item['access'] in ('no','private'):
            continue
        if key not in w.ways:
            continue
        rec=w.ways[key]
        if rec['tags'].get('bridge') or rec['tags'].get('tunnel'):
            continue
        center=np.asarray(item['xy'])
        pts=xy(rec['ll'])
        i=np.argmin(dist(pts-center))
        if dist(pts[i]-center)>5.4:
            continue
        start,d0=w.project(center)
        if not (w.a+28.<start<w.b-38.) or abs(d0)>4.5:
            continue
        for q in (pts[i:],pts[i::-1]):
            if len(q)<2:
                continue
            line=LineString(q)
            if line.length<13.5:
                continue
            v=np.asarray(line.interpolate(min(25.,line.length)).coords[0])
            end,d=w.project(v)
            if abs(d)<10.4:
                continue
            side=int(np.sign(d))
            if side<0 and (not separated(start) or (PARK[0]-15.<start<PARK[1]+15.)):
                continue
            if abs(end-start)>27. or abs(r.kappa(start))>.016 or near_signal(r,start)<43.:
                continue
            if 2264.<start<3494. or 6559.<start<6653. or 6852.<start<7053.:
                continue
            # Project the observed side street onto the facade line.
            kerb=r.outside(start) if side>0 else other_edge(start)
            slope=float(np.clip((end-start)/max(8.,abs(d-d0)),-.49,.49))
            station=start+slope*abs(kerb+side*.75-d0)
            width=widths[item['class']]
            if side<0 and (not separated(station) or abs(kerb)>abs(d)+2.):
                continue
            choices.append((float(station),side,width,slope,key,item['names']))
    for entry in sorted(choices,key=lambda q:-q[2]):
        a,side,width,*_=entry
        if any(abs(a-s)<(width+size)*.5+10.43 and sign==side
               for s,sign,size,*_ in w.openings):
            continue
        w.openings.append(entry)
    w.openings.sort()
    w.report['sideStreetIDs']=[v[4] for v in w.openings]


def deck_clear(w,p,margin=0.):
    return all(line.distance(structures.Point(p[:2]))>radius+margin for line,radius in w.buffers)


def freed(w,s,side,margin=1.,crossing=True):
    if not w.clear(s,side,margin):
        return False
    if crossing and any(abs(s-v)<margin+2.12 for v,_ in w.crossings):
        return False
    if any(q==side and abs(a-s)<size*.5+margin for a,q,size in w.shelters):
        return False
    if any(q==side and abs(a-s)<radius+margin for a,q,radius in w.reserved):
        return False
    return True


def plan(w):
    w.reserved=[]
    w.labels=[]
    structures.plan(w)
    project_streets(w)
    r=w.r
    # A decal-style arm projects over the two through lanes, always above the
    # car envelope and outside the physical deck clearances.
    for st,fa,en,turn in GUIDES:
        for offset in [0.,-6.,6.,-11.,11.,-16.,16.,-23.,23.]:
            s=st+offset
            if not freed(w,s,1,2.36) or abs(r.kappa(s))>.022:
                continue
            p=walk(r,s,r.outside(s)+.56)
            if not deck_clear(w,p,5.) or any(abs(s-u)<9 for u,_ in w.crossings):
                continue
            w.guides.append((s,fa,en,turn));w.reserved.append((s,1,1.37))
            break
    for key,ref,side,fa,en in STOPS:
        points=[q for q in w.meta['busStops'] if q['edge']==key]
        obs=min(points,key=lambda f:abs(f['atM']-ref))
        station=w.offsets[key]+obs['atM']
        for jump in [0.,3.,-3.,7.,-7.,12.,-12.,17.,-17.,22.,-22.]:
            s=station+jump
            if not freed(w,s,side,4.) or near_signal(r,s)<49. or abs(r.kappa(s))>.0065:
                continue
            if side<0 and not NORTH_BRT[0]+11.<s<NORTH_BRT[1]-11.:
                continue
            rim=other_edge(s) if side<0 else r.outside(s)
            if not deck_clear(w,r.xy(s,rim+side*1.6),5.):
                continue
            w.shelters.append((s,side,7.47));w.labels.append((s,side,fa,en,obs['node'],jump))
            break
    w.report['platforms']=[{'s':s,'side':q,'fa':fa,'en':en,'sourceNode':node,
                            'stationAdjustmentM':jump} for s,q,fa,en,node,jump in w.labels]
    w.report['directions']=[{'s':s,'fa':fa,'en':en} for s,fa,en,_ in w.guides]
    architecture.plan(w)


def arrow(m,y,z,turn):
    a=vec(-.179,y,z)
    pos=np.array([[-.345,-.023],[-.028,-.023],[-.028,-.115],[.328,0.],
                  [-.028,.115],[-.028,.023],[-.345,.023]])
    # First coordinate points up, second right. A bend uses a diagonal arrow.
    theta=turn*math.pi/4
    q=a+np.outer(pos[:,0],math.cos(theta)*Z+math.sin(theta)*Y)+\
         np.outer(pos[:,1],math.cos(theta)*Y-math.sin(theta)*Z)
    m.raw('White',q,[(0,1,5),(0,5,6),(2,3,4)],'fffdf2',-X)


def direction(w,s,fa,en,turn):
    r=w.r;scene=w.scene
    p=walk(r,s,r.outside(s)+.64)
    high=6.12 if highway(s) else 5.98
    span=5.48 if len(en)<17 else 6.42
    center=-span*.5-.64
    m=Mesh('AtlasGuide%05d'%round(s))
    basis='086446' if highway(s) or 2100.<s<3480. or 6440.<s<6925. else '065f54'
    with m.at(p,r.az(s)):
        m.box('Granite',Z*.117,(.44,.49,.3),'d7d1bf')
        m.tube('Metal',O,Z*(high+.58),.126,'929896',n=12,r2=.08)
        for z,col in [(1.43,'cb4033'),(1.63,'fffbeb'),(1.83,'c54838')]:
            m.tube('Metal',Z*(z-.102),Z*(z+.102),.126,col,n=10,caps=False)
        for z in [high-.47,high+.46]:
            m.tube('Metal',(0,0,z),(0,-span-.57,z),.054,'a3a69e',n=9)
        for i in range(8):
            m.tube('Metal',(0,-(span+.56)*i/8.,high-.46+.92*(i%2)),
                   (0,-(span+.56)*(i+1)/8.,high+.46-.92*(i%2)),.036,'828887',n=6)
        plate=vec(-.08,center,high)
        m.bevel('Metal',plate,(.113,span,1.48),.045,'8e9696')
        m.bevel('Solid',plate-X*.065,(.035,span-.065,1.42),.014,'f4f1e9')
        m.box('Solid',plate-X*.084,(.014,span-.162,1.317),basis)
        for sg in [-1.,1.]:
            arrow(m,center+sg*(span/2-.47),high,turn)
        text(m,fa,plate+vec(-.099,0,.215),span-1.6,.553)
        text(m,en,plate+vec(-.099,0,-.369),span-1.61,.324,c='fffdf5',weight=650)
        for y in [center+.335*span,center,center-.335*span]:
            base=vec(0,y,high+.655)
            m.pipe('Metal',[base-Z*.21,base+Z*.071,base-X*.43+Z*.185],.025,'444949',n=6)
            m.box('Metal',base+vec(-.456,0,.159),(.167,.54,.093),'60696b')
            m.box('Light',base+vec(-.456,0,.102),(.121,.445,.026),'ffefd1')
    scene.block(p,(.19,.19),r.az(s))
    w.bake(m,scene,flags=3,maxD=267.)


def stations_and_buses(w):
    r=w.r;scene=w.scene
    badges={}
    for i,(s,side,fa,en,node,offset) in enumerate(w.labels):
        y=other_edge(s) if side<0 else r.outside(s)
        pose=walk(r,s,y+side*.084,.01)
        yaw=r.az(s)+(180. if side<0 else 0.)
        a=(yaw,side*r.pitch(s,y+side*.95),0.)
        scene.place('HaftShelter',pose,a,maxD=187.)
        scene.block(walk(r,s,y+side*.38),(.38,.17),yaw)
        scene.light(walk(r,s+.62,y+side*1.94,2.53),'fff1cd',72.,4.11)
        if fa not in badges:
            m=Mesh('AtlasStop%02d'%len(badges))
            for f in (-1.,1.):
                t=.23+f*.093
                text(m,fa,(.23*f,t,2.543),2.105,.268,X*f,'fff5e0',759)
                text(m,en.upper(),(.23*f,t,2.293),2.07,.115,X*f,'9ae8eb',625)
            badges[fa]=m.name;w.bake(m)
        scene.place(badges[fa],pose,a,maxD=109.)
        if side<0:
            for j in range(4):
                t=s+3.5-j*2.08
                p=walk(r,t,y-2.34)
                scene.resident(p,r.az(t)+90.)
            # In the BRT lane only, the east track progresses north and
            # the outer track progresses south. A parked coach faces its stop.
            if i%2==0:
                t=s-1.;d=-10.95
                scene.place('ShemiBus',r.pos(t,d,-.018,True),
                            (r.az(t)+180.,-r.pitch(t,d),0.),maxD=241.)
                w.reserved.append((t,-1,8.7))
    for s in (7412.,8067.,9185.,9786.,10431.):
        d=-7.44
        scene.place('ShahrBus',r.pos(s,d,-.019,True),(r.az(s),r.pitch(s,d),0.),
                    maxD=242.)


def reflector(w):
    m=Mesh('AtlasReflector')
    m.tube('Metal',O,Z*.54,.035,'999d98',n=8)
    m.bevel('Metal',(.01,0,.572),(.059,.113,.393),.022,'cfdbd7')
    for side in [-1.,1.]:
        for z,col in [(.466,'f8f3df'),(.545,'bc3428'),(.624,'fffbf2'),(.703,'c13229')]:
            m.box('White',(.01+side*.032,0,z),(.009,.084,.077),col)
    w.bake(m)
    r=w.r
    for s in np.arange(w.a+3.17,w.b-32.,15.7):
        if abs(r.kappa(s))>.021 or near_signal(r,s)<18. or 6876.<s<7028. or s>10698.:
            continue
        if any(abs(s-q)<3.1 for q,_ in w.crossings):
            continue
        p=r.pos(s,-4.86,.117,True)
        w.scene.place(m.name,p,r.az(s),maxD=116.,flags=1)


def lighting(w):
    r=w.r;scene=w.scene
    for s,active in w.crossings:
        if active:
            u=s+2.05
            p=walk(r,u,r.outside(u)+.45)
            if not deck_clear(w,p,.8):
                continue
            scene.place('AvenueSignal',p,r.az(u),maxD=183.)
            scene.block(p,(.225,.21),r.az(u))
            w.reserved.append((u,1,1.19))
    poles=0
    for s in np.arange(w.a+12.7,w.b,26.4):
        if s>10679. or abs(r.kappa(s))>.023 or near_signal(r,s)<20.:
            continue
        if 6882.<s<7023.:
            continue
        mode=separated(s)
        if mode or s<2320.:
            d=-5.017 if mode!='express' else -7.177
            p=r.pos(s,d,.093,True)
            if not deck_clear(w,p,3.02):
                continue
            scene.place('AvenuePole',p,r.az(s),maxD=251.)
            scene.block(p,(.216,.216),r.az(s))
            poles+=1
            for q in [-1.,1.]:
                scene.light(p+r.right(s).dot(np.eye(2,3))*2.92*q+Z*7.65,'ffdbac',345.,9.)
        if freed(w,s,1,1.2) and (mode in ('express','brt') or s>3440. and int(s/26.4)%2):
            p=walk(r,s,r.outside(s)+.57)
            if not deck_clear(w,p,3.):
                continue
            scene.place('RingLamp',p,r.az(s),maxD=226.)
            scene.block(p,(.209,.205),r.az(s))
            scene.light(p-r.right(s).dot(np.eye(2,3))*2.87+Z*7.62,'ffe7bf',337.,9.)
            w.reserved.append((s,1,.63));poles+=1
    w.report['lightPoles']=poles


def plant(w):
    rng=seed('Chenar, parkway and watercourses');un=rng.uniform
    r=w.r;scene=w.scene
    n=0
    for side in [-1.,1.]:
        s=w.a+4.5
        while s<w.b-27.:
            s+=un(6.68,10.22) if s<2425. or s>7030. else un(8.12,13.9)
            if not freed(w,s,side,1.5) or abs(r.kappa(s))>.018:
                continue
            if highway(s) or 2310.<s<2465. or 6865.<s<7018.:
                continue
            if 10623.<s<10755.:
                continue
            if side<0:
                if not separated(s):
                    continue
                d=other_edge(s)-.592
            else:
                d=r.outside(s)+.597
            p=walk(r,s,d)
            scale=un(.83,1.31) if s>=7000. or s<2290. else un(.74,1.12)
            if not deck_clear(w,p,3.72*scale):
                continue
            if w.active(p,radius=1.91):
                continue
            name='Chenar%02d'%rng.randrange(8)
            scene.place(name,p,un(-180.,180.),(scale,scale,scale*un(.95,1.16)),maxD=249.)
            scene.place('TreeBase',p,r.az(s),maxD=79.)
            scene.block(p,(.36*scale,.36*scale),r.az(s))
            n+=1
            if n%3:
                u=s+un(-1.74,1.76);dd=d+side*un(1.92,3.81)
                scene.place('SycamoreLitter',walk(r,u,dd,.021),r.az(s),un(.71,1.25),maxD=46.,flags=1)
            if rng.random()<.24:
                for off in [-.79,.79]:
                    scene.place('Shrub%d'%rng.randrange(3),walk(r,s+off,d),
                                un(-180.,180.),un(.58,.793),maxD=72.)
            w.reserved.append((s,side,.582*scale))
    for s in np.arange(w.a+2.,10623.,2.19):
        if math.cos(.033*s)+math.sin(.0114*s+.743)<.12:
            continue
        if not (s<2278. or separated(s)) or abs(r.kappa(s))>.02:
            continue
        if any(abs(s-v)<4.5 for v,_ in w.crossings):
            continue
        d=-5.04 if not highway(s) else -6.83
        p=r.pos(s,d,.114,True)
        if not deck_clear(w,p,.92) or abs((s-w.a-12.7+13.2)%26.4-13.2)<.89:
            continue
        if highway(s) and int(s/2.19)%4==0:
            scene.place('Cypress%d'%rng.randrange(3),r.pos(s,-8.85,.11,True),
                        un(-180.,180.),un(.61,1.12),maxD=167.)
        else:
            # Narrow topiary sits along the median instead of projecting
            # full-width leaf cards into either traffic lane.
            name='Shrub%d'%rng.randrange(3)
            yaw=r.az(s)+un(-5.,5.)
            h=un(.73,.96)
            scene.place(name,p,yaw,(h,.49,h),maxD=91.)
    w.report['chenar']=n


def side_streets(w):
    r=w.r;scene=w.scene
    rng=seed('Side streets off the survey routes')
    faces={}
    for s,side,width,slope,way,names in w.openings:
        name='AtlasSide%02d'%int((s-w.a)/480.)
        m=faces.setdefault(name,Mesh(name))
        rim=r.outside(s) if side>0 else other_edge(s)
        p=r.xy(s,rim+side*.228)
        forward=unit(side*r.right(s)+slope*r.tangent(s))
        normal=rotate(forward)
        depth=42. if width<7.9 else 63.
        u=stations(0.,depth,1.84)
        h=width*.5
        def lengthwise(material,yn,zs,colors):
            q=np.asarray(yn)
            x=u[None,:]-side*slope*q[:,None]*(1.-smooth(u[None,:]/11.))
            coordinates=p+x[...,None]*forward+q[:,None,None]*normal
            grade=r.grade(coordinates)+.146-.15*smooth(u[None,:]/30.)
            points=np.concatenate([coordinates,(grade+np.asarray(zs)[:,None])[...,None]],axis=-1)
            m.grid(material,points,color_field(colors,x.shape))
        lengthwise('Tar',[-h,-h+.216,-h*.52,0.,h*.52,h-.216,h],
                   [.0,.0,.003,.009,.003,.0,.0],
                   ['77766d','adaba3','c2beba','d1ceca','c4c3bc','a8a89f','737369'])
        for sign in [-1.,1.]:
            q=np.array([h-.025,h+.04,h+.078,h+.26,h+2.39])
            z=np.array([-.034,.13,.149,.146,.11])
            if sign<0:
                q=-q[::-1];z=z[::-1]
            lengthwise('Cement',q,z,['9e9a8f','d7d2c5','ddd7ca','b1ac9f','a7a295'])
        angle=average_tangent((0,0),forward)
        # A blade on the near corner, readable in Persian from the through lane.
        if names[1] and len(names[1])<28:
            u=s-.5*width-1.64
            p0=walk(r,u,rim+side*2.39)
            yaw=r.az(u)+side*3.
            with m.at(p0,yaw):
                m.tube('Metal',O,Z*3.13,.039,'8d9697',n=8)
                m.box('Metal',Z*2.84,(.065,1.89,.537),'e7ebea')
                m.box('Solid',Z*2.84-X*.04,(.022,1.818,.48),'175087')
                text(m,names[1],Z*2.84-X*.054,1.59,.326)
            scene.block(p0,(.071,.071),yaw)
            w.reserved.append((u,side,.582))
        # Keep a view along the observed street axis. A distant frontage
        # closes the contextual branch beyond the current playable curb.
        for sign in [-1.,1.]:
            for off in np.arange(15.,depth-1.,12.42):
                q=p+forward*off+normal*sign*(h+2.56)
                if w.active(q,10.) or not deck_clear(w,q,3.):
                    continue
                yaw=angle if sign>0 else angle+180.
                pp=np.r_[q,r.grade(q)+.139]
                scene.place('Hayat%d'%rng.randrange(5),pp,yaw,(1.04,.88,.97),maxD=167.)
                tree=q+normal*sign*1.93
                scene.place('CourtyardTree%d'%rng.randrange(5),np.r_[tree,r.grade(tree)],
                            rng.uniform(0.,360.),rng.uniform(.86,1.45),maxD=153.)
        if width>5.65 and rng.random()<.62:
            q=p+forward*rng.uniform(11.,18.)+normal*(h-1.22)
            if not w.active(q,7.) and deck_clear(w,q,1.5):
                z=r.grade(q)+.127
                dy=r.grade(q+forward*.65)-r.grade(q-forward*.65)
                scene.place(rng.choice(['Pearl','Lime','SkyBlue','Cedar']),
                            np.r_[q,z],(angle,math.degrees(math.atan(dy/1.3)),0.),maxD=139.)
    for m in faces.values():
        w.bake(m,scene,flags=2,maxD=421.)


def contextual_traffic(w):
    rng=seed('Waiting traffic, west carriageway')
    scene=w.scene;r=w.r
    for lo,hi in [FAST,MANDELA,WEST]:
        for s in np.arange(lo+22.,hi-14.,46.32):
            s+=rng.uniform(-11.,11.)
            if abs(r.kappa(s))>.013 or any(abs(s-a)<5.78 and side<0 for a,side,*_ in w.openings):
                continue
            edge=other_edge(s)
            d=edge+1.58 if not highway(s) else edge+rng.choice([1.84,4.91,8.45])
            car=rng.choice(['Pearl','Pearl','Citrus','Dena','Aftab','Cedar','Oxblood','Slate','Lime','Zard'])
            y=r.az(s)+180.
            p=r.pos(s,d,-.019,True)
            scene.place(car,p,(y,-r.pitch(s,d),0.),maxD=155.)


def construct(w):
    structures.construct(w)
    for s,fa,en,turn in w.guides:
        direction(w,s,fa,en,turn)
    stations_and_buses(w)
    reflector(w)
    lighting(w)
    side_streets(w)
    contextual_traffic(w)
    plant(w)
    architecture.construct(w)
    print('Civic objects',len(w.scene.lines),'side streets',len(w.openings),
          'wayfinding signs',len(w.guides),'stops',len(w.labels),flush=True)
