from TarazHands import *
from Taraz import side
def finishPose(f,ratio):
    # Height of the fruit in the display. Z rotation changes with placement
    # so the seller's hold remains rigid throughout the transport.
    pt=lerp(f.start,f.end,ratio)
    return degrees(atan2(abs(pt[1])-30.81,pt[0]-4.61))*.891-3.97
class Rig:
    def __init__(self,f,hand=None):
        self.f=f
        self.M=hand or Fingers(makeBody())
        self.P=self.M.axis
        self.S,self.E,self.W=self.M.S,self.M.E,self.M.W
        self.time=[]
        self.data=[]
    def move(self,t):
        from Adab import ramp,window,quat
        f=self.f
        sig=side(f.i)
        # Palm axis in the right hand. Reflect the solved chain for left picks.
        q,T=frame(f.i)
        start=f.start*vec(1.,sig,1.)
        end=f.end*vec(1.,sig,1.)
        flow=ramp(t,.356,.663)
        lift=window(t,.31,.472,.526,.697)
        grasp=window(t,.258,.308,.69,.749)
        approach=window(t,.002,.213,.79,.993)
        over=window(t,.026,.139,.163,.23)+window(t,.774,.823,.862,.975)
        raise0=window(t,.037,.151,.169,.258)+window(t,.748,.827,.853,.98)
        carry=window(t,.009,.169,.837,.986)
        # Over the front and back ranks. Leave the fruit level during flight.
        p=lerp(start,end,flow)+Z*(lift*(10.49+6.524*(1.-flow)))
        angle=lerp(finishPose(f,0.),finishPose(f,1.),flow)
        tilt=16.494*window(t,.359,.476,.557,.683)
        R=rot(angle,tilt)
        W=p-R@q@T
        resting=vec(10.5,25.4,131.9)
        W=lerp(resting,W,approach)+Z*(8.57*raise0)+vec(-1.7,3.1,.0)*over
        theta=rot(lerp(-7.6,angle,approach),-15.32-9.48*approach+tilt+13.83*over,-13.97*(1.-approach))@Di
        orig=theta@self.P.T
        # Lower the idle hands below the counter, keeping the shoulders soft.
        # The free hand stays down throughout each reach.
        def home(s):
            pos=vec(11.41,26.9,100.77)if s>0 else vec(8.73,25.53,98.69)
            provisional=self.pose(pos,np.eye(3))[0][1,:,:3]
            return pos,provisional
        initial,Q0=home(sig)
        base,H=home(-sig)
        blend=window(t,.0,.132,.882,1.)
        # First lift the wrist clear of the ledge, then move forward.
        high=window(t,.006,.061,.104,.168)+window(t,.832,.895,.939,.994)
        W=lerp(initial,W,blend)+vec(-6.4,4.21,1.06)*high
        rotUnit=Rot.from_matrix(orig@Q0.T).as_rotvec()
        orig=Rot.from_rotvec(rotUnit*window(t,.032,.146,.859,.974)).as_matrix()@Q0
        a,facts=self.pose(W,orig)
        b,facts0=self.pose(base,H)
        def reflect(g):
            return [np.column_stack([mirror@h[:,:3]@mirror,mirror@h[:,3]])for h in g]
        self.time.append(t)
        self.bones.append(np.vstack([reflect(b),a])if sig>0 else np.vstack([reflect(a),b]))
        self.data.append([*(p*vec(1.,sig,1.)),sig*angle,tilt,carry+grasp*(N-2),approach])
        self.facts.append(facts)
    def pose(self,w,turn):
        S,E,W=self.S,self.E,self.W
        a,bb=dist(E-S),dist(W-E)
        arrow=w-S
        x=unit(arrow);d=dist(arrow)
        assert d<=a+bb-.12,(self.f.i,d,a+bb,w,self.time[-1:])
        p=(a*a+d*d-bb*bb)/(2*d)
        pole=vec(-.393,.743,-.861)
        y=unit(pole-x*(pole@x))
        e=S+x*p+y*sqrt(a*a-p*p)
        A=shortest(E-S,e-S)
        B=shortest(A@(W-E),w-e)@A
        tangent=unit(w-e)
        twist=Rot.from_matrix(turn@B.T).as_rotvec()@tangent
        B=around(tangent,twist*.91)@B
        err=angle(turn@(W-E),w-e)
        return np.stack([np.column_stack((q,m-q@v))for q,m,v in [(A,S,S),(B,e,E),(turn,w,W)]]),[d,err,angle(S-e,w-e),degrees(twist),*w,*e]
    def build(self,n=116):
        self.bones=[];self.facts=[]
        for t in np.linspace(0.,1.,n):self.move(t)
        self.samples=arr(self.bones)
        self.rows=arr(self.data)
        self.details=arr(self.facts)
        self.time=arr(self.time)
        return self
def report():
    hand=Fingers(makeBody())
    for i in range(8):
        p=Rig(Product(i),hand).build(68)
        h=p.details
        print(i,'reach angle elbow twist',np.round(h[:,:4].min(0),1),np.round(h[:,:4].max(0),1),'rest,under',p.details[0,7:].round(1),round(h[:,-1].min(),1))
if __name__=='__main__' and 'report' in sys.argv:report()
