"""Direction and kinematics for a table shared between different activities.
Coordinates are relative to each seated hip, in cm. No live generation.
"""
from Form import *
from scipy.spatial.transform import Rotation as Rot
from scipy.spatial import cKDTree
import sys
work=cache.parent/'Terrace'
seats=[1,4,10]
cycle=26
rate=40
N=cycle*rate
U=4.68
R=3.01
support=5.03
base=1.29
def degrees0(x):return float(np.rad2deg(x))
def shortest(u,v):
    a=unit(u);b=unit(v)
    w=np.cross(a,b)
    return Rot.from_quat(np.r_[w,1.+a@b]).as_matrix()
def around(u,a):return Rot.from_rotvec(unit(u)*a).as_matrix()
def radrot(yaw=.0,pitch=.0,roll=.0):return rot(degrees(yaw),degrees(pitch),degrees(roll))
def quat(q):return Rot.from_matrix(q).as_quat()
def angle(a,b):return degrees0(np.arccos(np.clip(unit(a)@unit(b),-1.,1.)))
def ramp(t,a,b):
    u=sat((t-a)/(b-a))
    return u**3*(10.+u*(-15.+u*6.))
def window(t,a,b,c,d):return ramp(t,a,b)*(1.-ramp(t,c,d))
def clip(x,y):return float(np.clip(x,-y,y))
mirror=np.diag([1.,-1.,1.])
class Seat:
    def __init__(self,i):
        self.i=i
        self.k=seats.index(i)
        self.file=np.load(work/('Service%02d.npz'%i))
        for k in ['rig','lip','face','frame','glass','hp']:setattr(self,k,self.file[k].astype(float))
        self.S,self.E,self.W=self.rig[6:9]
        self.small=i==1
        self.reader=i==10
        # Teatime remeasures the terrace and writes the same origins to the plan.
        self.table=arr([[74.54,.72,24.719],[74.54,.72,19.049],[72.76,16.2,15.37]][self.k])
        plan=work/'Saucers.dat'
        if plan.exists():self.table=np.loadtxt(plan)[self.k]
        self.at=arr([[43.35,12.36],[44.5,14.6],[46.3,28.5]][self.k])
        self.dock=np.r_[self.at,self.table[2]+support+base]
        self.yaw0=arr([1.,-3.,6.])[self.k]
        self.under=0.
        self.lengths=dist(self.E-self.S),dist(self.W-self.E)
        self.inGrip=self.frame.T@(self.W-self.glass)
        self.boss=self.armdata()
        # Map the fingertip that sits lowest to the illustrated left leaf.
        # Local yaw is free to turn around the point without breaking contact.
        name,v,w,f=next(x for x in self.boss if x[0].startswith('Young'))
        hand=(v['p']*100.+w[:,4:7])[w[:,3]<0]
        self.local=(hand-self.rig[2])@(mirror@self.frame@mirror)
        u=rot(0.,-3.,76.)
        self.tip=self.local[(self.local@u[2]).argmin()]
        self.last=None
        self.reset()
    def reset(self):
        self.samples=[];self.rows=[];self.observations=[]
    def armdata(self):
        arm=[]
        for k in range(9):
            if 'material%d'%k not in self.file:break
            f=self.file['faces%d'%k].reshape(-1,3)
            v=self.file['vertices%d'%k]
            w=self.file['weights%d'%k]
            arm.append((str(self.file['material%d'%k]),v,w,f))
        return arm
    def shot(self,t):
        k=self.k
        j=t-[1.4,10.58,5.84][k]
        slow=2.*pi*t/cycle
        move=window(j,.83,2.45,3.97,5.62)
        clear=window(j,.63,1.53,4.95,5.95)
        touch=window(j,2.30,2.89,3.72,4.21)
        lift=window(j,2.67,3.44,3.53,4.01)
        look=window(j,.09,1.,5.31,6.32)
        side=window(t,17.6,18.6,20.7,21.6)
        r=window(t,20.5,21.5,23.1,24.1)
        beat=1.-window(j,.03,.81,5.8,6.63)
        # The two voices have separate turns with a listening pause,
        # a shared smile and a glance at the passing street.
        answer=(window(t,7.8,8.4,10.7,11.2)+window(t,12.1,12.8,14.5,15.1)+window(t,19.94,20.9,21.85,22.6)) if self.small else (window(t,.38,1.36,5.4,6.2)+window(t,15.39,15.8,17.6,18.24)+window(t,23.3,23.9,24.85,25.49)) if not self.reader else 0.
        talk=answer*beat
        listen=(1.-talk)*beat
        nod=listen*(.5+.5*sin(5*slow+.68))*(max(0.,sin(16*slow))**2)
        y0=.009+.031*sin(7*slow+1.22*k)
        p0=(-.354-.028*cos(slow*6.)) if self.reader else -.037*nod+.021*sin(9.*slow+.56*k)-.103*self.small+.083*(k==1)
        y0+=(-.544*side if self.small else .309*side if k==1 else .304*r)
        if self.reader:p0+=.268*r
        yaw=lerp(y0,.112-.11*move,look)
        pitch=lerp(p0,-.209+.132*move+.075*lift,look)
        breath=sin(6.*slow+1.82*k)-.205*cos(13.*slow+.7)
        blink=0.
        for b in ([.77,3.84,9.,13.9,16.4,19.17,22.84] if self.small else [1.62,5.49,10.69,14.22,19.52,21.64,25.47] if k==1 else [1.96,5.9,9.77,13.2,16.47,21.36,24.63]):
            blink+=window(t,b-.086,b-.005,b+.035,b+.146)
        blink+=.213*touch*(1.-blink)
        mouth=talk*(.275+.132*sin(slow*65.+1.1*k)+.121*cos(slow*104.)+.082*sin(slow*33.))
        round0=.241*talk*cos(81*slow-.79)+.274*touch
        smile=(.255+.101*sin(4*slow+.61*k)+.28*window(t,15.7,16.2,17.47,18.74))*(1.-.87*move)
        eyeX=.125*cos(12.*slow+.42*k)*(1.-touch)
        eyeZ=lerp(-.37 if self.reader else -.038,-.413,look)*(.98-.5*move)
        pose=np.array([0.,.0,breath,yaw,pitch,talk*.314,blink,mouth,round0,smile,eyeX,eyeZ])
        a=radrot(yaw,pitch)
        lip=self.hp+a@(self.lip-self.hp)+vec(.42,.32,.18)*breath
        tilt=(.149*move+.078*touch+.238*lift)
        cover=radrot(yaw*move,tilt)
        # The nearest inner rim meets the lower lip. Keep a little separation
        # through the approach and withdrawal. The origin rises before it slides.
        dest=lip-cover@vec(-R,0.,U)+a@vec(3.36*(1.-touch)+.152,.0,-1.53*(1.-touch))
        p=lerp(self.dock,dest,move)+vec(.0,2.4,6.18)*(clear-move)
        # Wrist goes around the outside of the glass during the lift.
        spin=radians(lerp(self.yaw0,-76.,move))
        hand=cover@radrot(spin)@self.frame.T
        w=p+hand@(self.W-self.glass)
        right=self.chain(w,hand,1,move)
        # Open hand, with a different rhythm for every listener.
        gesture=talk*(.42+.58*(.5+.5*cos(13.*slow+1.83*k)))
        idle=.5+.5*cos(9.*slow+1.4*k)
        if self.reader:
            turn=rot(2.5+1.21*idle,-3.,76.)
            check=window(t,16.4,17.39,18.23,19.3)
            trace=window(t,11.3,13.6,18.3,20.2)
            left=vec(60.064+1.62*trace,-8.24+1.117*trace,self.table[2]+2.818+1.37*check)-turn@self.tip
        else:
            # Two fingertips support the relaxed hand. Let the wrist
            # roll over them as the speaker lifts the forearm to gesture.
            turn=rot(9.1+2.72*idle+3.3*gesture,23.2*gesture-3.,(60.9 if self.small else 62.8)-106.*gesture)
            low=(self.local@turn[2]).min()
            up=lerp(.079-low,15.39,gesture)
            left=vec(30.1+2.53*gesture+.132*idle,-17.37-.41*idle+3.95*gesture,self.table[2]+up)
        hr=turn@mirror@self.frame.T@mirror
        other=self.chain(left,hr,-1,.0)
        self.observations.append([t,move,touch,tilt,*right[1],*other[1],*p,*w,*right[2]])
        bones=np.vstack([other[0],right[0]])
        self.samples.append(bones)
        self.rows.append(np.r_[pose,p,quat(cover)])
    def chain(self,W,Q,side,lift):
        # Solve the elbow on the intersection of the two bone-length spheres.
        A=I3 if side==1 else mirror
        s,e,w=(A@self.S,A@self.E,A@self.W)
        delta=W-s
        axis=unit(delta)
        a,b=self.lengths
        d=dist(delta)
        assert d<a+b+.0001,(self.i,side,d,a+b)
        along=(a*a-b*b+d*d)/(2.*d)
        h=np.sqrt(max(0.,a*a-along*along))
        guide=vec(.09+.535*lift,side*(.47+1.186*lift),-1.+.416*lift)
        pole=unit(guide-axis*(guide@axis))
        elbow=s+axis*along+pole*h
        A0=shortest(e-s,elbow-s)
        B0=shortest(A0@(w-e),W-elbow)@A0
        # Share pronation with the forearm without changing its length.
        tip=unit(W-elbow)
        twist=Rot.from_matrix(Q@B0.T).as_rotvec()@tip
        B0=around(tip,twist*.89)@B0
        transforms=[np.column_stack([r,to-r@src]) for r,src,to in [(A0,s,s),(B0,e,elbow),(Q,w,W)]]
        err=angle(Q@(w-e),W-elbow)
        release=degrees0(np.linalg.norm(Rot.from_matrix(Q@B0.T).as_rotvec()))
        return np.stack(transforms),[err,d,angle(s-elbow,W-elbow),release],elbow
    def play(self,frames=N):
        self.reset()
        for u in range(frames):self.shot(u*cycle/frames)
        self.rows=arr(self.rows);self.samples=arr(self.samples);self.observations=arr(self.observations)
        return self
def preview():
    for i in seats:
        p=Seat(i).play(212)
        q=p.observations
        print(i,'range r / l in bend, reach, elbow interior, wrist')
        print(np.vstack([q[:,4:12].min(0),q[:,4:12].max(0)]).round(1))
        if i==1:
            for t in [1.,2.8,3.,3.2,3.4,4.,4.6]:
                x=q[np.argmin(abs(q[:,0]-t))]
                print(x[[0,1,3,4,6,7,15,16,17,18,19,20]].round(1))
if __name__=='__main__':preview()
