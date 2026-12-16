"""Upper Valiasr, two carriageways and drain crossings.
Uses the same paving section as the title route, with a different alignment.
"""
from FerdowsRoute import *
import Civil as kit
import Median
from Signsmith import script
from types import FunctionType,SimpleNamespace
def branches():
    selected=[]
    for i,(p,t) in ways.items():
        if i in in_ids+out_ids or t.get('highway') not in ('tertiary','secondary','residential','living_street'):continue
        if not (p[:,0].min()<-42 and p[:,1].min()<-330):continue
        j=np.argmin(near.query(p)[0])
        s,d=project(p[j])
        if not a+8<s<s1-9 or abs(d)>9.21 or abs(s-museum_gate+8)<25:continue
        for section in (p[j:],p[j::-1]):
            if len(section)<2:continue
            path=LineString(section)
            if path.length<16.3:continue
            sample=arr(path.interpolate(min(path.length,20.4)).coords[0])
            site,w=project(sample)
            if w<9.95 or site<a+8 or site>s1-7 or abs(site-museum_gate+6)<22:continue
            offset=np.clip((site-s)*(10.45/w),-9.,9.) if abs(site-s)<64. else .0
            mouth=site-np.clip((site-s)*((w-10.7)/w),-6.,6.) if abs(site-s)<64. else site
            if min([abs(mouth-z[0]) for z in selected]+[90.])<11.96:continue
            selected.append((mouth,{'secondary':9.4,'tertiary':6.94}.get(t['highway'],4.96),float(np.clip(offset/10.5,-.62,.62)),i,t.get('name','')))
    return sorted(selected)
junctions=branches()
cross=[477.,625.,792.,921.,1142.,1280.,1514.]
crossings=sorted(cross+[float(project(pos(s,-10.18))[0]) for s in cross])
# Inferred accessible crossing and drain bridges. Extend the entrance grate.
bays=[(s,3.24) for s in crossings]
bays.append((museum_gate-6.8,5.81))
for k,w,branch_angle,i,n in junctions:
    if min(abs(k-j)-size*.5 for j,size in bays)>3.12:bays.append((k,3.91))
for k in np.arange(a+13.,s1-4.,31.16):
    if min(abs(k-j)-size*.5 for j,size in bays)>6.24:bays.append((k,2.47))
def gap(k):
    return min(abs(k-j)-size*.5 for j,size in bays)
def opening(k,margin=.0):
    if abs(k-museum_gate+8.)<16.+margin:return True
    return any(abs(k-x)<w+margin for x,w,s,i,n in junctions)
def paving():
    # Bind the existing functions in an independent namespace. Importing this
    # generator must never mutate the original mystery road or its survey.
    scope=vars(kit).copy()
    scope.update({k:globals()[k] for k in ('L','pos','inner','width','walk','angle','Ustart','Uend','on_curve','crossings')})
    scope['curb_drop']=lambda p:np.zeros_like(p[...,0])
    for name in ['strip','paint','curb','road','deck']:
        fn=getattr(kit,name)
        scope[name]=FunctionType(fn.__code__,scope,name,fn.__defaults__)
    return SimpleNamespace(**{k:scope[k] for k in ('road','deck','strip')})
def island(scene):
    m=Mesh('LongDivider',scene)
    poly=Median.split_island(Polygon(xy_at(at[:-1],-inner(at[:-1])-.192)))
    assert poly.is_valid
    tris=shapely.get_parts(shapely.constrained_delaunay_triangles(poly))
    v=shapely.get_coordinates(tris).reshape(-1,4,2)[:,:3,:].reshape(-1,2)
    cells=np.arange(len(v)).reshape(-1,3)
    v3=np.column_stack([v,height(*v.T)+.090])
    dirs=np.cross(v3[cells[:,1]]-v3[cells[:,0]],v3[cells[:,2]]-v3[cells[:,0]])[:,2]
    cells[dirs<0]=cells[dirs<0][:,::-1]
    m.raw('Soil',v3,cells,'b3b6a1',Z,v/2.4)
    m.bake(flags=3)
def boulevard(scene,only=None):
    bridge=paving()
    rng=seed('Trees and drain bridges of Upper Valiasr')
    intervals=np.linspace(a,s1,44)
    for j,(lo,hi) in enumerate(zip(intervals,intervals[1:])):
        m=Mesh('Valiasr%02d'%j,scene)
        bridge.road(m,lo,hi,rng)
        for x,w in bays:
            if lo<=x<hi:bridge.deck(m,x,w,x not in crossings and rng.random()>.26)
        for step0 in [.21,.64]:
            x=lo+(hi-lo)*step0
            scene.place('Drain',*align(x,4.47,.007,True),maxD=59.,flags=1)
        x=lo+rng.uniform(4,50);d=rng.choice([.34,1.539,-2.188])
        scene.place('Cover',*align(x,d,.006,True),maxD=48.,flags=1)
        s=kit.stations(lo,hi,2.6)
        bridge.strip(m,'Dust',s,[11.3,14.1,24.,39.,61.,96.],[-.071,-.129,-.213,-.527,-1.63,-4.57],['856e56','95846f','999182','b2a08e','928361','988670'])
        if only is None or m.name in only:
            Median.open_kerb(m)
            m.bake(flags=2,maxD=311.)
    island(scene)
def streetlights(scene):
    for k in np.arange(a+21.5,Ustart-25.,26.4):
        p=pos(k,-inner(k)-.47,.096,flat=True)
        scene.place('AvenuePole',p,az(k),maxD=255.)
        scene.block(p,(.216,.216),az(k))
        for s in [-1.,1.]:scene.light(p+rot(az(k))[:,1]*s*2.92+Z*7.65,'ffda9e',361,9.)
    for k in np.arange(Ustart-19.,Uend+24.,15.22):
        p=walk(k,5.269)
        scene.place('RingLamp',p,az(k),maxD=223.)
        scene.block(p,(.214,.215),az(k));scene.light(p-rot(az(k))[:,1]*2.94+Z*7.65,'ffd18b',365,9.)
    for k in crossings:
        p=walk(k+2.06,5.18)
        scene.place('AvenueSignal',p,az(k+.25),maxD=184.)
        scene.block(p,(.226,.22),az(k))
    # Passenger shelters and accessible boarding decks live in the Seven layer.
def arrows(m,y,z,step=1):
    col='f4ece3'
    m.box('White',(-.249,y,z-.11),(.033,.087,.667),col)
    for s in [-1.,1.]:
        m.box('White',(-.249,y+s*.108,z+.098),(.033,.097,.391),col,(0.,0.,-s*39.))
def direction(scene,k,fa,en,sub=''):
    s=k
    m=Mesh('ValiasrGuide%04d'%k,scene)
    p=walk(s,5.267)
    scene.block(p,(.21,.22),az(s))
    with m.at(p,az(s)):
        m.box('Granite',Z*.126,(.42,.43,.286),'cac5be')
        m.tube('Metal',O,Z*6.347,.094,'808889',n=14,r2=.073)
        m.tube('Metal',Z*.27,Z*.63,.115,'b09961',n=10)
        m.tube('Metal',Z*.65,Z*1.6,.096,'226e73',n=12)
        for z in [5.29,6.17]:
            m.tube('Metal',(0,0,z),(0,-5.701,z),.051,'949b9a',n=10)
        for i in range(9):
            m.tube('Metal',(0,-.622*i,5.29+.88*(i%2)),(0,-.622*(i+1),5.29+.88*(1-i%2)),.031,'737a76',n=6)
        base=vec(-.127,-3.167,5.764)
        m.bevel('Metal',base,(.124,5.45,1.46),.04,'869a9c')
        m.bevel('Solid',base-X*.069,(.036,5.384,1.399),.015,'f4f0ec')
        m.bevel('Solid',base-X*.09,(.039,5.299,1.321),.015,'02604f')
        for sgn in [-1.,1.]:
            arrows(m,-3.167+sgn*2.191,5.753)
        script(m,fa,base+vec(-.115,0,.207),3.526,.536,'fffcf6',Y,Z,'White',.0,style='Vazirmatn',weight=721,detail=4)
        script(m,en,base+vec(-.115,0,-.354),3.654,.312,'fffcf6',Y,Z,'White',.0,style='Vazirmatn',weight=612,detail=4)
        for y in [-5.02,-3.16,-1.23]:
            p=vec(0,y,6.4)
            m.pipe('Metal',[p-Z*.24,p+Z*.05,p-X*.423+Z*.16],.023,'40444a',n=6)
            m.box('Metal',p+vec(-.427,0,.142),(.128,.46,.099),'77777d')
            m.box('Light',p+vec(-.427,0,.087),(.12,.39,.024),'ffecce')
    m.bake(flags=3,maxD=238.)
def garden(scene):
    rng=seed('Valiasr century trees');un=rng.uniform
    positions=[]
    k=a+3.1
    while k<s1-6.:
        if gap(k)>1.709 and not opening(k,1.) and min(abs(k-c-1.6) for c in crossings)>2.11 and min(abs(k-j) for j in (572.,761.,877.,1346.,2128.,2401.,2786.))>3.7:
            positions.append(k)
        k+=un(7.34,13.14)
    for i,k in enumerate(positions):
        radius=un(.927,1.47)
        if on_curve(k):radius*=.89
        p=walk(k,5.419)
        scene.place('Chenar%02d'%rng.randrange(8),p,un(-180,180),(radius,radius,radius*un(.94,1.15)),maxD=278.)
        scene.place('TreeBase',p,angle(k,5.42),maxD=78.)
        scene.block(p,(.39*radius,.39*radius),az(k))
        for j in range(rng.randint(1,3)):
            u=k+un(-1.68,1.68);d=un(7.1,8.93)
            scene.place('SycamoreLitter',walk(u,d,.022),angle(u,d),un(.68,1.31),maxD=37.,flags=1)
        if rng.random()<.55:scene.place('SycamoreLitter',pos(k,4.561,.009),angle(k,4.56),maxD=54.,flags=1)
        if rng.random()<.39:
            for u in [k-.72,k+.73]:
                if gap(u)>.38:scene.place('Shrub%d'%rng.randrange(3),walk(u,5.47),az(u),un(.622,.873),maxD=68.)
    for k in np.arange(a+25.,Ustart-20.,1.707):
        if cos(k*.027)<.194 or min(abs(k-j) for j in crossings)<4.81:continue
        p=pos(k,-inner(k)-.476,.123,True)
        scene.place('Shrub%d'%rng.randrange(3),p,un(-180.,180.),un(.707,1.08),maxD=81.)
    for j in range(8):
        k=Ustart+.1+j*4.83
        scene.place('Cypress%d'%rng.randrange(3),pos(k,-7.,.083,True),un(-180,180),un(.61,1.02),maxD=134.)
    for k,fa,en in [(572.,'ولیعصر','Valiasr'),(761.,'باغ فردوس','Bagh-e Ferdows'),(877.,'زعفرانیه','Zafaraniyeh'),(1346.,'ولیعصر','Valiasr'),(2128.,'پسیان','Pesyan'),(2401.,'باغ فردوس','Bagh-e Ferdows'),(2786.,'میدان تجریش','Tajrish Sq.')]:direction(scene,k,fa,en)
def parking():
    rng=seed('Ferdows parking')
    k=558.;row=[]
    while k<533.+offset:
        if not opening(k,6.71) and not on_curve(k) and gap(k)>1.46 and all(abs(k-x)>6.2 for x in crossings):
            row.append(k);k+=rng.choice([7.21,7.65,11.33,17.,23.5,35.59,54.69])
        else:k+=4.135
    (data/'Bays.tsv').write_text('\n'.join(fmt([k]) for k in row)+'\n')
    print('Parked',len(row),'side roads',len(junctions),'crossings',len(crossings))
def build_civil():
    scene=Layout('SouthCivil')
    boulevard(scene);streetlights(scene);garden(scene);parking()
    Median.install(scene)
    scene.save()
if __name__=='__main__':build_civil()
