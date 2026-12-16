"""A kilo of summer. Customer side +x, the trader's right +y. Numeric
geometry in centimetres and grams until Mesh placement in metres.
"""
from Form import *
from itertools import combinations
warehouse=cache.parent/'Bar'
warehouse.mkdir(parents=True,exist_ok=True)
grams=np.array([180,105,210,145,90,160,195,165])
typeID=[0,1,2,3,1,0,3,2]
labels=('هلو','آلو سیاه','سیب گلاب','شلیل')
kinds=('peach','plum','apple','nectarine')
# Design densities, not food measurements. Each modeled fruit is a homogeneous
# body. The small wood stem and leaf are decorative and excluded from its mass.
density=(.963,.997,.864,.947)
target=(1000,500,750)
floorTrays=106.2
plane=115.5
wall=21.775
origin=-30.4
def frame():
    import MarketPlan as P
    a=P.az+180.
    point=P.pos(28.223,6.333,.022)+.01*rot(a)@(X*origin)
    return point,a
def side(i):return 1. if i<4 else -1.
def idle(i):return arr([31.31+12.57*(i%2), (32.93+12.94*((i%4)//2))*side(i),floorTrays])
def socket(i):return arr([31.31+12.57*(i%2), (6.65+13.18*((i%4)//2))*side(i),plane])
def quadrature(p):
    a=p.reshape(-1,3)
    ii=faces(*p.shape[:2])
    x,y,z=a[ii[:,0]],a[ii[:,1]],a[ii[:,2]]
    volume=np.sum(np.cross(x,y)*z,axis=1)/6.
    return volume.sum(),((x+y+z)*volume[:,None]).sum(0)/(4.*volume.sum())
def deform(k,seed,angles,lat):
    a,b=np.broadcast_arrays(angles,lat)
    u=np.cos(b);v=np.sin(b)
    # Malar grooves, stalk basin, the calyx and radial lobes are geometry.
    seam=np.exp(-((np.mod(a+.113*v+np.pi,tau)-np.pi)/.132)**2)
    lobes=(np.cos(5.*a+.388+seed)*(.42+.58*v*v)+.486*np.cos(3.*a-1.6*v))
    aspect=[.936,1.149,.951,.954][k]
    mass=[.012,-.075,.092,.043][k]
    off=[.068,.015,.0,.037][k]
    s=1.+.0062*np.sin(8.*a+7.*v+seed)*u+.002*np.sin(19.*a-3.*v)*u
    radial=(1.+mass*v+(.014 if k!=2 else .024)*lobes-off*seam)*s
    r=u*radial
    x=r*np.cos(a);y=r*np.sin(a)
    base=[.079,.038,.164,.088][k]
    dip=[.224,.083,.231,.191][k]
    z=aspect*v+base*np.exp(-((1.+v)/.058)**1.431)-dip*np.exp(-((1.-v)/.062)**1.51)
    z+=.014*(v*v)*lobes*u-.163*off*seam*u*v
    x+=u*.014*np.sin(b+seed);y+=u*.013*np.cos(2.*b-seed)
    return np.stack([x,y,z],axis=-1)
def seat(points):
    # A ripe peel gives slightly at its base. Flatten the lowest half
    # millimetre, preserving the lowest point and the stalk. Restore volume
    # with a redistribution over the lower shoulder. Signed tetra volumes
    # are affine when the displacement is parallel to one axis.
    from scipy.spatial import ConvexHull
    before,_=quadrature(points)
    p=points.copy()
    z=p[:,:,2]-p[:,:,2].min()
    p[:,:,2]-=z*(1.-smooth((z-.049)/.055))
    lost=quadrature(p)[0]-before
    ring=smooth((z-.119)/.153)*smooth((1.549-z)/.528)
    slope=(quadrature(p+ring[:,:,None]*Z*.124)[0]-quadrature(p)[0])/.124
    p+=ring[:,:,None]*Z*(-lost/slope)
    q,c=quadrature(p)
    assert abs(q-before)<1.e-9
    contact=p[z<=.049]
    e=ConvexHull(contact[:,:2]).equations
    margin=-(e[:,:2]@c[:2]+e[:,2]).max()
    assert margin>.43 and np.max(dist(p-points))<.062
    return p
class Product:
    def __init__(self,i,kind=None,weight=None,res=64):
        self.i=i
        k=self.k=int(typeID[i]if kind is None else kind)
        self.grams=float(grams[i]if weight is None else weight)
        self.init=i*2.317
        self.twist=rot((i*134.+51.)%232.-111.,.72*sin(i+1.),.81*cos(i))
        self.u=samples(res)
        self.v=np.linspace(-.5*pi,.5*pi,res//2+1)[:,None]
        v=deform(k,self.init,self.u,self.v)
        r=(self.grams/(density[k]*quadrature(v)[0]))**(1/3)
        self.nominal=r
        self.points=v*r@self.twist.T
        if kind is None and weight is None and res==64:self.points=seat(self.points)
        vol,self.centroid=quadrature(self.points)
        self.minimum=-self.points[:,:,2].min()
        self.top=self.points[:,:,2].max()
        self.bound=dist(self.points.reshape(-1,3)).max()
        self.mass=vol*density[k]
        assert abs(self.mass-self.grams)<1.e-7
        # The projected centre of mass is inside the patch of contact.
        self.root=self.points[-1,0]
        self.tip=self.points[0,0]
        self.start=idle(i%8)+Z*self.minimum
        self.end=socket(i%8)+Z*self.minimum
    def put(self,m,stem=True,shade=1.):
        v=self.points
        u=self.u
        b=self.v
        a=np.broadcast_to(u,v.shape[:2])
        t=np.broadcast_to(b,v.shape[:2])
        k=self.k
        # Keep the colour projection continuous down the rear meridian.
        ss=(a+pi-.361*self.i)%tau
        ux=.499+.45*np.cos(ss*.993)
        vy=.5-.459*t/(.5*pi)+.008*np.cos(ss*4.0)
        # Hand variation along the fruit. A single material draws the whole crate.
        uv=.5*(np.stack([ux,vy],axis=2)+np.array([k%2,k//2]))
        cut=np.exp(-((np.mod(a+.113*np.sin(t)+np.pi,tau)-np.pi)/.172)**2)
        stalk=smooth((np.sin(t)-.928)/.072)
        bottom=smooth((-np.sin(t)-.891)/.109)
        scatter=1.-.33*stalk-.46*bottom-.17*cut*(k in [0,3])
        scatter*=.944+.045*np.sin(ss+t+1.)+.018*np.sin(ss*5.+2.*t)
        rgb=tone(['ffede3','f3f5ff','fbffcd','fff4da'][k],scatter*shade,55+k*58)
        normal=unit(np.cross(np.gradient(v,axis=1),np.gradient(v,axis=0)))
        normal[:,0]=normal[:,-1]=unit(normal[:,0]+normal[:,-1])
        normal[-1]=Z;normal[0]=-Z
        m.grid('HarvestSkin',v*.01,rgb,uv=uv,n=normal)
        r=self.root*.01
        m.ball('Timber',r,(.00373,.00363,.00094),'594027',n=7,v=3)
        if stem:
            h=(.0065,.0082,.0128,.0043)[k]
            d=polar(.714*self.i,.541*h,h)
            pts=[r-Z*.002,r+d*.38+X*.0007,r+d,r+d*1.1+Y*.0003]
            m.pipe('Timber',pts,.00149,'624021' if k!=1 else '696021',n=7,caps=True)
            m.ball('Canvas',pts[-1],(.00134,.00135,.00069),'ac8f52',n=7,v=3)
def study(mesh=False):
    body=[Product(i)for i in range(8)]
    for f in body:
        if mesh:
            m=Mesh('BaghFruit%02d'%f.i)
            f.put(m)
            m.save()
        print(f.i,kinds[f.k],int(round(f.mass)),round(f.nominal,2),round(f.bound,2),round(f.minimum,2))
    print('Orders and bitmasks')
    for g in target:
        sol=[mask for mask in range(256)if sum(w for i,w in enumerate(grams) if mask&(1<<i))==g]
        print(g,sol)
        assert len(sol)>=2
    pts=[p for f in body for p in (f.start,f.end)]
    gaps=[dist(pts[j]-pts[i])-body[j//2].bound-body[i//2].bound for i,j in combinations(range(16),2)]
    print('Static minimum between fruit bounds',min(gaps))
    assert min(gaps)>3.
if __name__=='__main__':study(True)
