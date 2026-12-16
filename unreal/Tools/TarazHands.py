"""Build the fruit seller's two hand puppets. All lengths are cm.
The thumb, four fingers, tiny pose corrections and surveyed fruit shapes live in the
same wrist frame. The grip table stores the fitted vertices, not an image.
"""
from Taraz import *
from Citizens import *
from Adab import shortest,around,Rot,angle,mirror
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from Tailor import unpack
from Dressmaker import output,panels,access
from pathlib import Path
import struct
Di=np.stack((X,Z,-Y),axis=1)
name='OrchardKeeper'
N=11
def makeBody():
    # Keep Ahmad's original neck and hand locations, replacing the suit with a
    # dark work shirt. The same eyeglass frame and facial solve stay usable.
    gender,age,a,e,outfit,trim0,shoes,brow,skin,cloth,dye,scarf,height=archetypes()[6]
    b=Body(gender,age*.67,a,e,'stand',height)
    b.wear('clothes','male_casualsuit03','male_casualsuit03',fabric('f1f8e0'))
    b.wear('clothes',shoes,shoes)
    cuts(b,8)
    b.face('d2b498')
    jawline(b)
    b.finalize()
    return b
wristScale=.938
def frame(i):
    f=Product(i)
    # Measured arc of reach. Keep a little open room for the stalk near +Z.
    return rot(0.,-24.8)@Di,vec(11.01,-1.671-(.612*f.top+.388*f.nominal),1.432)

def extent(f):
    # Support on a radial lattice for contact. A convex radial envelope around
    # the dimple prevents slipping under the calyx. Padded only near the stalk.
    q=f.points.reshape(-1,3)
    sphere=unit(q);rad=dist(q)
    tree=cKDTree(sphere)
    def radius(p):
        u=unit(p)
        t,ids=tree.query(u,5)
        w=1./(t**2+.000019)
        r=np.sum(w*rad[ids],axis=-1)/w.sum(-1)
        # Ill-defined polar ray at a deep stem or petal depression.
        return r+(smooth((u[...,2]-.86)/.11)*np.maximum(0.,f.top+.14-r))
    return radius
class Fingers:
    def __init__(self,b):
        self.b=b
        self.rig=b.rig*100.
        self.p=b.p
        self.S,self.E,self.W=self.rig[6:9]
        self.o,self.r,self.t=b.transforms[8]
        self.rest=self.local(b.rest(self.p,BW))
        self.skin=b.section(*next(x for x in b.parts if x[0].startswith('Young')))
        _,v,r,ix=self.skin
        self.v=v;self.idx=ix
        self.full=100.*v['p']
        self.right=np.flatnonzero(self.full[:,1]>.0)
        down=unit(self.ref('finger3-1')-self.ref('metacarpal2'))
        wide=unit(self.ref('finger2-1')-self.ref('finger5-1'))
        inside=-unit(np.cross(wide,down))
        wide=-unit(np.cross(down,inside))
        self.axis=np.stack([down,-inside,wide],axis=1)
        self.xyz=self.full[self.right];self.delta=self.xyz-self.W
        orig=self.local(next(x[1] for x in b.parts if x[0].startswith('Young')))
        d,self.keys=cKDTree(orig).query(self.xyz)
        assert np.max(d)<.002,d.max()
        # Match each split left vertex to its reflected counterpart. UV seams
        # may duplicate a vertex, so use positions rather than ordinal indices.
        self.left=np.flatnonzero(self.full[:,1]<.0)
        error,self.mirrored=cKDTree(self.xyz).query(self.full[self.left]@mirror)
        assert max(error)<.026, max(error)
        weightsByDigit=np.zeros((6,len(self.p)))
        for i in range(1,6):
            for j in range(1,4):
                ids,w=arr(weights['finger%d-%d.R'%(i,j)]).T
                weightsByDigit[i,ids.astype(int)]+=w
        weightsByDigit=weightsByDigit[:,self.keys]
        self.assign=weightsByDigit.argmax(0)
        self.fingers=weightsByDigit.max(0)
        self.digit=np.where(self.fingers>.272,self.assign,0)
    def local(self,p):return (p+self.b.offset)*self.b.scale*100.
    def ref(self,name,suffix='head'):
        x=self.p[joints[name+'.R____'+suffix]].mean(0)
        return self.local(self.t+self.r@(x-self.o))
    def hand(self,p):return (p-self.W)@self.axis*wristScale
    def relax(self):
        print('wrist',self.W.round(1),'span',self.S.round(1),self.E.round(1))
    def solve(self,f,opened):
        Q,T=frame(f.i)
        result=[]
        for digit in (1,2,3,4,5):
            keys=['finger%d-%d'% (digit,j) for j in range(1,4)]
            o=(self.hand(self.ref(keys[0]))-T)@Q.T
            length=arr([dist(self.ref(k,'tail')-self.ref(k)) for k in keys])*wristScale
            # PIP and DIP flexion are coupled, with limited splay radially.
            base=arr([[55.,68.,76.,-39.,-4.,29.],[37.,82.,119.,-8.,-8.,3.],
                       [39.,85.,126.,2.,.0,.0],[41.,85.,121.,5.,7.,4.],
                       [48.,89.,125.,7.,8.,4.]][digit-1])
            if digit==1:
                base=[53.,68.,93.,-31.,31.,32.]
                lo=[20.,38.,23.,-94.,-66.,-104.];hi=[91.,141.,151.,14.,121.,121.]
            else:
                lo=[4.,22.,49.,-29.,-42.,-51.];hi=[92.,149.,179.,30.,43.,50.]
            def endpoints(v):
                a,b=np.deg2rad(np.reshape(v,(2,3)))
                dx=np.cos(a)*np.cos(b)
                da=np.stack([dx,np.cos(a)*np.sin(b),-np.sin(a)],axis=1)
                return np.vstack([o,o+np.cumsum(da*length[:,None],axis=0)])
            kappa=1.127 if digit==1 else .854 if digit==5 else 1.
            buf=arr([.968,.811,.633])*kappa
            spans=np.linspace(.056,.984,9)
            # Smooth analytic contact during fitting. Apply the measured
            # relief from the tetrahedral mesh after linear skin blending.
            R=f.nominal
            h=(f.top+f.minimum)*.5
            oval=vec(R,R,h)
            # Index and middle keep the front of the fruit, the thumb brings
            # the opposite side in. Smaller fingers are allowed to curl free.
            phi=radians([-141.,-24.,13.,50.,78.][digit-1])
            goal=arr([cos(phi),sin(phi),.0])*(R+buf[-1]+opened*1.276)
            goal[2]=-.994+.847*opened
            def fun(v):
                k=endpoints(v);d=np.diff(k,axis=0)
                p=k[:-1,None]+d[:,None]*spans[None,:,None]
                sep=(dist(p/oval)-1.)*R-buf[:,None]-opened*.82
                near=sep.min(1)
                table=(p[:,:,2]-buf[:,None]+f.minimum-.32)
                weight=1. if digit in (1,3)else .796 if digit==2 else .432 if digit==4 else .157
                a=v[:3]
                return np.r_[np.minimum(.0,sep).ravel()*4.761,np.minimum(table,.0).ravel()*3.2,
                      weight*near*[.081,.269,.783],(k[-1]-goal)*weight*[.945,.827,.686],
                      np.maximum(.0,a[0]-a[1]+8.)*.02,np.maximum(.0,a[1]-a[2]-7.)*.02,
                      (v-base)*[.031,.022,.033,.048,.026,.029]]
            rr=least_squares(fun,base,bounds=(lo,hi),max_nfev=71,ftol=5.e-6)
            result.append(endpoints(rr.x))
        return arr(result)
    def morph(self,f,closed,wide,part):
        Q,T=frame(f.i)
        signed=lerp(wide,closed,part)
        extra=np.zeros_like(self.rest)
        for digit in range(1,6):
            chain=signed[digit-1]
            orig=np.vstack([self.ref('finger%d-%d'%(digit,j))for j in (1,2,3)]+[self.ref('finger%d-3'%digit,'tail')])
            target=(chain@Q+T)@self.axis.T/wristScale+self.W
            for k,(a,b)in enumerate(zip(orig,orig[1:])):
                turn=axisrot2(b-a,target[k+1]-target[k])
                ids,w=arr(weights['finger%d-%d.R'%(digit,k+1)]).T
                ids=ids.astype(int)
                extra[ids]+=((self.rest[ids]-a)@turn.T+target[k]-self.rest[ids])*w[:,None]
        adjusted=(self.rest+extra)[self.keys]
        q=adjusted-self.W
        p=q*lerp(1.,wristScale,smooth((self.delta@self.axis[:,0]+.2)/4.))[:,None]
        v=(p@self.axis-T)@Q.T
        # Final clearance against the specific peach, apple, nectarine or plum.
        extra=.043+.31*(1.-part)
        outward=extent(f)(v)
        v+=unit(v)*np.maximum(.0,outward+extra-dist(v))[:,None]
        v[:,2]=np.maximum(v[:,2],.164-f.minimum)
        return v
    def test(self,ix):
        for i in ix:
            f=Product(i)
            Q,T=frame(i)
            pts=self.solve(f,0.)
            wide=self.solve(f,1.)
            for ratio in [0.,1.]:
                v=self.morph(f,pts,wide,ratio)
                gaps=(dist(v)-extent(f)(v))*10.
                print(i,int(ratio),'gaps mm',np.round([min(gaps[self.digit==d])for d in range(1,6)],2),'floor mm %.1f'%((min(v[:,2])+f.minimum)*10.),'wrist',np.round(-Q@T,1))
                if i==0 and ratio:
                    print('tips',pts[:,-1].round(2))
if __name__=='__main__':
    f=Fingers(makeBody());f.relax()
    f.test(list(map(int,sys.argv[1:]))or [0,1,2])
