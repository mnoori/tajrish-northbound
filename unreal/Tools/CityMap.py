"""The three maps in the dashboard are compiled from geometry in metres.
The car, foot paths, prints, bridge, square, garden and pins share the frame
of the simulation. Lines for surrounding streets are context only.
"""
from FerdowsRoute import *
import Square as sq
import Footing,MarketPlan as baz,RiverPlan,OrchardSpace as bagh
from Horizon import sample_terrain
from scipy.ndimage import gaussian_filter
import skia,contourpy
from shapely.ops import unary_union
from collections import Counter
# (north at centre, east at centre, pixels per m at 1080p)
sheets=[(-31.,47.,2.62),(-516.,-418.,.651),(-421.,-609.,3.24)]
# id, district, north, east, height, yaw, pitch, station where the car is parked, spawn in car
def destinations():
    def foot(n,x,y,z,yaw,pitch,s):return (n,x,y,z,yaw,pitch,s,0)
    def drive(s):return (1,*pos(s),az(s),0.,s,1)
    def route(k):return np.loadtxt(data/(k+'.walk'))
    garden=route('Ferdows')
    bridge=route('CrossBridge')
    import ShopPlan as shop
    places=[
        foot(0,-.327,13.74,.121,82.83,7.67,51.75),
        foot(0,64.35,57.793,.56,-9.,-8.,3456.),
        foot(0,-33.339319,141.103214,6.192,-73.48,1.8,3396.25),
        foot(0,-102.,87.463,-1.34,168.5,6.9,3396.25),
        foot(0,*route('MarketWalk')[26],124.87,7.9,3396.25),
        drive(153.),drive(1779.),
        foot(2,*garden[2],bagh.yaw0,4.86,museum_gate-62.67),
        foot(2,*garden[107],bagh.yaw0-180.,-13.25,museum_gate-62.67),
        foot(0,*shop.entrance,shop.angle-181.,1.1,51.75),
        foot(0,*walk(3342.44,8.505),az(3336.)-139.,-2.81,3277.41),
        foot(0,-51.749,-29.663,.623,-54.31,12.17,3273.68),
        foot(0,-57.8179,71.8531,.1095,112.0167,-4.69,3277.41)]
    (data/'Stops.tsv').write_text(''.join(str(i)+'\t'+fmt(v)+'\n' for i,v in enumerate(places)))
    (data/'MapFrame.tsv').write_text(''.join(fmt(v)+'\n' for v in sheets))
    return places
def color(x,opacity):
    return skia.Color(int(x[0:2],16),int(x[2:4],16),int(x[4:],16),int(opacity*255))
def vector(q,close=False):
    t=skia.Path()
    t.moveTo(*q[0])
    for p in q[1:]:t.lineTo(*p)
    if close:t.close()
    return t
class Card:
    def __init__(self,ref):
        self.i=ref
        self.x,self.y,self.r=sheets[ref]
        self.w,self.h=1344,1080
        self.s=skia.Surface(2016,1620)
        self.c=self.s.getCanvas()
        self.c.scale(1.5,1.5)
        self.c.clear(color('0d202b',1.))
        self.bounds=rect(self.x-550/self.r,self.y-682/self.r,self.x+550/self.r,self.y+682/self.r)
        self.rng=np.random.default_rng(86115+ref)
    def uv(self,v):
        z=arr(v)[...,:2]
        return (z-[self.x,self.y])@arr([[0.,-self.r],[self.r,0.]])+[self.w/2,self.h/2]
    def paint(self,c,b=0.,o=1.):
        ink=skia.Paint(Color=color(c,o),AntiAlias=True)
        if b:
            ink.setStyle(skia.Paint.kStroke_Style)
            ink.setStrokeCap(skia.Paint.kRound_Cap)
            ink.setStrokeJoin(skia.Paint.kRound_Join)
            ink.setStrokeWidth(b)
        return ink
    def line(self,v,c,b=1.,o=1.):
        self.c.drawPath(vector(self.uv(v)),self.paint(c,b,o))
    def dot(self,v,r,c,o=1.,b=0.):
        self.c.drawCircle(*self.uv(v),r,self.paint(c,b,o))
    def fill(self,geo,c,b=0.,o=1.,offset=None):
        for p in shapely.get_parts(geo):
            if p.geom_type!='Polygon' or p.is_empty:continue
            off=arr(offset) if offset is not None else arr([0.,0.])
            f=vector(self.uv(np.asarray(p.exterior.coords))+off,True)
            for inside in p.interiors:f.addPath(vector(self.uv(np.asarray(inside.coords))+off,True))
            f.setFillType(skia.PathFillType.kEvenOdd)
            self.c.drawPath(f,self.paint(c,b,o))
    def relief(self):
        # Contours intentionally subdued so small streets stay legible.
        x=np.linspace(*self.bounds.bounds[::2],282);y=np.linspace(*self.bounds.bounds[1::2],351)
        u,v=np.meshgrid(x,y)
        h=gaussian_filter(sample_terrain(u,v).astype(float),max(1.5,5.4*self.r))
        cg=contourpy.contour_generator(x,y,h)
        for z in np.arange(floor(h.min()),h.max(),1.68 if self.i!=1 else 4.):
            for line in cg.lines(z):
                self.line(line,'68b5bd',.86,.126)
        # Small registration marks in a measured grid.
        pitch=[50.,200.,50.][self.i]
        for a in np.arange(ceil(x[0]/pitch)*pitch,x[-1],pitch):
            for b in np.arange(ceil(y[0]/pitch)*pitch,y[-1],pitch):
                p=self.uv((a,b))
                for w in [arr([0.,4.]),arr([4.,.0])]:
                    self.c.drawLine(*(p-w),*(p+w),self.paint('96dae3',1.,.275))
    def district(self,allways):
        shapes=[];streets=[];parks=[];rivers=[]
        rq=self.r
        road=LineString(xy[::5]).buffer(11.5)
        planned=road.union(bagh.park).union(sq.land).union(baz.plot(baz.interior())).union(RiverPlan.channel_area())
        shapely.prepare(planned)
        for k,(p,t) in allways.items():
            if len(p)<2:continue
            xmin,ymin,xmax,ymax=self.bounds.bounds
            if p[:,0].max()<xmin or p[:,1].max()<ymin or p[:,0].min()>xmax or p[:,1].min()>ymax:continue
            if 'building' in t and len(p)>=4:
                g=Polygon(p).buffer(0)
                if g.is_empty or g.area*rq*rq<3.:continue
                if planned.intersects(g):g=g.difference(planned.buffer(.15))
                if not g.is_empty:shapes.append(g)
            elif 'highway' in t:
                h=t['highway']
                if k in in_ids+out_ids:continue
                if h in ['path','steps','pedestrian','footway','cycleway']:rad=1.1
                elif h in ['trunk','primary','secondary','trunk_link']:rad=6.38
                elif h in ['tertiary','residential']:rad=4.53
                else:rad=3.15
                streets.append((p,rad))
            elif t.get('leisure') in ('park','garden') or t.get('landuse') in ('grass','recreation_ground'):
                if len(p)>3:parks.append(Polygon(p).buffer(0))
            elif 'waterway' in t:rivers.append(p)
        for g in parks:self.fill(g,'1c564d',o=.66)
        for p in rivers:self.line(p,'267998',max(2.6,3.91*rq),.75)
        for p,r in streets:self.line(p,'425865',max(2.,r*rq+2.3),.74)
        for p,r in streets:self.line(p,'213544' if r>1.3 else '4a6b74',max(1.,r*rq),.98)
        self.fill(bagh.park,'16473f')
        areas=['203947','243f4b','1d3441','243c47','274754']
        for g in shapes:
            self.fill(g,'07131f',o=.94,offset=(1.3*rq,2.*rq))
        for g in shapes:
            self.fill(g,areas[self.rng.integers(len(areas))])
            self.fill(g,'577282',b=1.18 if self.i!=1 else .69,o=.67)
        if self.i==0:
            for g in (Footing.boundary(),):
                self.fill(g,'629995',o=.31)
                self.fill(g,'86cbba',b=1.5,o=.48)
            self.fill(RiverPlan.channel_area(.44),'74e9fc')
            self.fill(RiverPlan.channel_area(-.3),'1ca0ca')
            self.fill(RiverPlan.channel_area(-1.23),'2383a5')
            import JoubPlan as j
            self.fill(j.parking(),'495a65')
            self.fill(j.landscaping(),'23634e')
            self.fill(j.landscaping(),'6dab82',b=1.08,o=.84)
            self.fill(j.stair,'79a591')
            for q in j.steps:
                self.line([j.at(q,-2.1),j.at(q,2.1)],'e2e9c6',.84,.76)
            self.fill(j.channel_area(.43),'82dbde')
            self.fill(j.channel_area(-.27),'269bb9')
            self.fill(j.channel_area(-1.1),'207999')
            import Golge
            rows=(data/'Terminal.obstacles').read_text().splitlines()[:29]
            self.fill(Golge.promenade(rows),'478763')
            self.fill(Golge.court(),'74937b')
            self.fill(Golge.outside(),'ffd182')
            self.fill(sq.land,'226553')
            self.fill(sq.land.buffer(-1.),'57a077',b=1.9)
            for ends in [[(-20,41.96),(-2,41.84),(27.8,41.64)],[(-5.34,4.46),(1.48,18.11),sq.C[:2],(.57,82.3)],[(-20.,14.93),sq.C[:2],(23.42,62.06)],[(21.8,17.76),sq.C[:2],(-19.06,62.52)]]:
                self.line(ends,'b4d6ba',2.41*rq,.79)
            for diameter,c in [(21.,'cdebcf'),(17.83,'286480'),(14.26,'65cadd'),(8.,'3498bd'),(3.1,'d2fdfb')]:self.dot(sq.C,diameter*rq*.5,c)
            self.fill(baz.plot(baz.interior()),'906d47')
            self.fill(baz.plot(baz.hall()),'e9bf7a',b=2.3)
        if self.i==2:
            for sign in (-1,1):
                for j in range(12):
                    q=42.4+j*10.32
                    block=bagh.to_scene(rect(q,min(4.16*sign,13.06*sign),q+9.219,max(4.16*sign,13.06*sign)))
                    self.fill(block,'388062');self.fill(block,'58976b',b=1.3)
                    for j1 in range(3):self.dot(gardenxy(q+1.34+j1*3.4,sign*6.51),3.25,'da9f68')
                self.line([gardenxy(22.,sign*3.29),gardenxy(181.,sign*3.29)],'87bb9e',9.67)
            self.line([gardenxy(39.,0.),gardenxy(172.3,0.)],'6fdfdf',7.17)
            for x in (46.,87.,131.,170.):
                self.dot(gardenxy(x,0.),10.92,'87dfe0');self.dot(gardenxy(x,0.),7.23,'2d8fa8')
            for leftEdge,rightEdge in ((-15.,15.),(-8.6,8.6)):
                block=bagh.to_scene(rect(191.1 if leftEdge<-12. else 188.,leftEdge,211.8,rightEdge))
                self.fill(block,'5e675b');self.fill(block,'fff2bd',b=1.84)
        # Driveable ribbon and the exact surveyed driving line. Broadening relates line weight to zoom.
        for lw,col,alpha in [(26.7,'4ab997',.23),(21.,'71888b',.97),(19.2,'243d49',1.),(6.81,'ffb839',.17),(3.38,'fbb952',1.)]:
            self.line(xy[::3],col,lw*rq if lw>13 else lw,alpha)
        for st in np.arange(12.46,L,51.1 if self.i!=1 else 216.1):
            x=center(st)
            if not self.bounds.contains(Point(x)):continue
            f=tangent(st);r=right(st)
            self.line([x+(-f*4.36+r*3.53)/rq,x+f*1.46/rq,x+(-f*4.36-r*3.53)/rq],'fff2bc',1.94)
        if self.i==0:
            self.trail('DarbandStroll');self.trail('MarketWalk',limit=37)
            self.trail('CrossBridge',limit=4,structure=True)
        if self.i==2:self.trail('Ferdows',limit=108)
    def trail(self,key,limit=None,structure=False):
        v=np.loadtxt(data/(key+'.walk'))[:limit,:2]
        if structure:
            self.line(v,'13202c',13.4)
            self.line(v,'d9c594',9.4)
            self.line(v,'334954',6.4)
        cum=cumulative(v)
        for s in np.arange(0.,cum[-1],7.5/self.r):
            pt=[np.interp(s,cum,d) for d in v.T]
            self.dot(pt,2.49,'0f2734');self.dot(pt,1.71,'98f4dd')
    def save(self):
        self.s.makeImageSnapshot().save(str(art/'Type'/('Chart%d.png'%self.i)),skia.kPNG)
def build():
    destinations()
    allways={}
    for key in ['Heights','Surrounds']:
        for i,pts,t in json.loads((art/'Map'/(key+'.json')).read_text(encoding='utf8'))['ways']:
            allways[i]=(arr([basis@(ecef(*v)-origin) for v in pts]),t)
    allways.update(ways);allways.update(Footing.ways)
    for i in range(3):
        sheet=Card(i);sheet.relief();sheet.district(allways);sheet.save();print('Sheet',i)
if __name__=='__main__':build()
