"""Stage only. Add placements from existing meshes on the inner approach to Vanak."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'VanakArt'),str(HERE.parent/'CornerArt')]
from plaza import *
import grade
from mobile import unpack,alias
HERE=Path(__file__).resolve().parent
BASE_PACKET=HERE.parents[2]/'web/data/survey/city.tjz'
BASE_PLAN=RUNTIME/'Corners.plan'
PHONE=HERE/'Mobile'/'city.tjz'
def guard():
    assert filehash(BASE_PACKET)=='1702e834811747a2877c0310f0497f65ff9583abc55bc3e5b1cd8beb17e454ff'
    assert filehash(BASE_PLAN)=='724606fb32a64b3e6ebff39e30f5e1700154286cf2d6ef598abb8ace2bfb6473'
class Wedge(Layer):
    def __init__(self):
        super().__init__()
        guard()
        self.scene=Layout('Wedge')
        self.previous+=BASE_PLAN.read_text('utf8').splitlines()
        self.sites=[]
        for line in self.previous:
            f=line.split()
            if not f: continue
            a=arr(f[1:3])-CENTER
            if -42.<a[0]<65. and 38.<a[1]<185.:self.sites.append((f,footprint(f)))
        self.safe=shp.union_all([self.v_roi,Point(CENTER).buffer(RAD+6.21,quad_segs=196),
               ribbon(self.r,6770.,6874.15,-13.08,-5.57,.245)])
        self.models=set(f.split()[0] for f in self.previous if f.strip())
        self.models.update(f.split()[0] for f in (DRIVE/'Shared.plan').read_text('utf8').splitlines() if f.strip())
        self.rng=seed('North awning · Saye-ye Chenar')
    def place(self,n,p,r=0.,s=1.,limit=146.,flags=0):
        assert n in self.models and (ROOT/'Content'/'Tehran'/'Objects'/(n+'.uasset')).is_file(),n
        self.scene.place(n,p,r,s,maxD=limit,flags=flags)
    def put(self,n,x,y,a=0.,z=.072,s=1.,limit=146.,level=False):
        p=ph(self,x,y,z)
        self.place(n,p,a if level else ramp(self.r,p[:2],a),s,limit)
    def plant(self,x,y,z=.072,s=1.,n='Chenar02',bed=True):
        self.put(n,x,y,self.rng.uniform(0.,360.),z-.014,s,229.,True)
        if bed:self.put('TreeBase',x,y,90.,z-.008,(1.382,1.437,1.35),98.)
    def flowers(self,x0,y0,x1,y1,count,z=.085,s=.9):
        rng=self.rng
        for i,t in enumerate(np.linspace(0.,1.,count)):
            name='CornerAgave' if i%6==3 else 'CornerBloom%d'%[1,0,1,2,2,0][i%6]
            self.put(name,x0+t*(x1-x0)+rng.uniform(-.085,.085),
                     y0+t*(y1-y0)+rng.uniform(-.085,.085),rng.uniform(0.,360.),z,
                     rng.uniform(.84,1.14)*s,92.)
    def wall(self,idx,x,y,angle,sx,sy=1.,z=.072):
        self.put('CornerMountain%d'%idx,x,y,angle,z,(sx,sy,1.185),194.,True)
    def shop_pair(self,f,side,shops):
        row=arr(f[1:11]);base=row[:3];yaw=row[3];sx,sy,sz=row[6:9]
        R=rot(yaw);normal=R[:,0]*side;along=R[:,1]
        top=base[2]+4.303*sz
        middle=base+normal*(5.965*sx+1.274)+along*(7.61*sy)
        for side0,index in zip((-1.,1.),shops):
            q=middle+along*(side0*3.042*sy)
            p=ground(self.r,q[:2],.089)
            self.place('Dokan%02d'%index,p,yaw+90.*side,(1.083*sy,1.,(top-p[2])/4.24),194.)
    def save(self):
        guard()
        assert not self.scene.blocks and not self.scene.lamps and not self.scene.actors
        lines=self.scene.lines
        assert all(x.split()[0] in self.models and x not in self.previous for x in lines)
        assert len(set(lines))==len(lines)
        write(HERE/'Wedge.plan','\n'.join(lines)+'\n')
        report={'plan':filehash(HERE/'Wedge.plan'),'base':filehash(BASE_PLAN),
                'placements':len(lines),'models':Counter(x.split()[0] for x in lines)}
        write(HERE/'manifest.json',encoded(report,True))
        print(len(lines),'new placements for',len(report['models']),'existing meshes',flush=True)
    def by(self,pt):return self.project(arr(pt)+CENTER)
