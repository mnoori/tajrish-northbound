"""Second lead: garment positions share an identity with the seated passenger."""
from Wardrobe import *
remapR=[(0,-10),(112,132),(193,266),(353,410),(495,581),(550,615),(598.,656.),(640,687),(735,786),(804,853),(870,911),(896,943),(938,987),(979.,1018.),(1045,1073),(1096,1148),(1185,1263)]
archR=[(x,z,d+(.5*smooth(d/18.)-3.8*smooth((v-560)/30.)*smooth((705-v)/54.)),float(np.interp(v,*arr(remapR).T))) for x,z,d,v in archL]
class Brother(Likeness):
    name='Roham'
    picture='RohamPortrait'
    skin='Youngmale'
    centre=573.;level=655.;density=5.59
    align=archR
    def __init__(self,b):
        super().__init__(b)
        ref=geometry()
        self.ref=ref.p*1000.
        self.eye=b.p[joints['eye.L____head']].mean(0)*1000.
        self.scale=vec(1.069,1.053,1.097)
        self.delta=vec(self.eye[0]-111.83*1.069,0.,self.eye[2]-675.8*1.097)
    def prep(self,pos):
        base=(pos-self.delta)/self.scale
        # Correspondence uses the constant CC0 topology. Retain natural neck and ear outlines.
        x,y,z=base.T
        k=smooth((x-47.)/55.)*smooth((z-543.)/36.)*smooth((799.-z)/50.)
        return lerp(base,self.ref,k[:,None])
    def warp(self,q):
        P,uv,mask=super().warp(q)
        x,y,z=q.T
        u=abs(y)
        P[:,0]+=smooth((x-89.)/32.)*(2.4*np.exp(-((z-650.)/18.)**2-(y/9.)**2)+2.9*np.exp(-((z-587.)/24.)**2-(y/30.)**2))
        P[:,1]*=1.+.057*smooth((627.-z)/34.)*smooth((z-550.)/38.)
        lin=arr([[.0,277.],[186.,310],[360.,369],[585.,361],[814.,366],[923.,343],[1052.,308],[1131.,242],[1197.,167],[1261.,84],[1280.,18]])
        pix=uv*[1122,1402]
        top=np.interp(pix[:,1],*lin.T)
        mask=smooth((x-43.)/42.)*smooth((z-563.)/11.)*smooth((786.-z)/37.)*smooth((top-abs(pix[:,0]-self.centre)+10.)/46.)*smooth((1279.-pix[:,1])/23.)
        mask*=smooth((x-69.+.38*(z-618.).clip(-36.,0.))/19.)
        return P*self.scale+self.delta,uv,mask
def chin(a,low=False):
    # Short dimensional guard hairs on the cheeks and around the jaw.
    m=Mesh('Beard')
    base,face,rig,idx=a.face(0)
    p=(face['p']/a.b.scale-a.b.offset)*1000.
    neutral=(p-a.delta)/a.scale
    normals=face['n'].astype(float)
    x,y,z=neutral.T
    valid=(z>567.)&(z<645.)&(x>63.)&((z<599.)|(abs(y)>33+(z-599.)*.5))
    valid&=normals[:,2]<.23
    tri=idx.reshape(-1,3)[valid[idx.reshape(-1,3)].all(1)]
    if not len(tri):return []
    rng=np.random.default_rng(4289)
    pt=p[tri]
    areas=dist(np.cross(pt[:,1]-pt[:,0],pt[:,2]-pt[:,0]))
    count=2200 if not low else 776
    selection=tri[rng.choice(len(tri),size=count,p=areas/areas.sum())]
    vals=rng.exponential(1.,size=(count,3))
    vals/=vals.sum(1)[:,None]
    v=np.sum(p[selection]*vals[:,:,None],axis=1)
    n=unit(np.sum(normals[selection]*vals[:,:,None],axis=1))
    t=unit(-Z+.41*n+rng.normal(0,.44,size=(count,3)))
    w=unit(np.cross(t,n))
    j=rng.uniform(1.48,4.24,size=(count,1))
    origin=v+.13*n
    P=np.stack([origin-.19*w,origin+.19*w,origin+t*j+n*.83],axis=1)
    C=tone('35261d',rng.uniform(.51,1.25,size=count))
    m.raw('FineHair',rigPoint(a.b,P),np.arange(len(P)*3).reshape(-1,3),np.repeat(C,3,axis=0),np.repeat(n,3,axis=0))
    return asrig(m,a.b)
def quiff(a,style=1,low=False):
    b=a.b
    r=seed('Roham hair')
    m=Mesh('Waves')
    head=b.p*1000.
    # Use a fitted cap beneath the locks.
    data,w,d,uv,t=dress(b.v,'hair','short02')
    original=data*1000.
    original[:,0]-=9.*smooth((original[:,0]-90.)/48.)
    original[:,2]+=10.*smooth((original[:,0]-82.)/32.)*smooth((904.-original[:,2])/47.)
    original[:,2]+=7.*smooth((original[:,2]-839.)/46.)
    original[:,0]+=3.*smooth((original[:,2]-846.)/50.)
    pos=rigPoint(b,original)
    m.raw('FineHair',pos,t[:,:,0],'322520')
    # Coils sit in tangent frames on the complete scalp instead of one strip at the front.
    norm=normals3(pos,t[:,:,0])
    picks=list(range(len(pos)));r.shuffle(picks)
    for id in picks[:(179 if low else 1430)]:
        center=original[id]
        outward=unit(norm[id])
        if np.dot(outward,center-[55,0,855])<0.:outward=-outward
        crown=smooth((center[2]-815.)/96.)
        crest=smooth((center[0]-83.)/59.)*smooth((center[2]-839.)/41.)
        up=unit(np.cross(outward,vec(-.4,-.2,1))+.19*r.uniform(-.9,.9)*Y)
        lateral=unit(np.cross(outward,up))
        if lateral[2]>0.:lateral*=-1
        alpha=np.linspace(0.,1.,12 if low else 17)
        twist=r.uniform(.31,.73)*tau
        radius=r.uniform(3.,7.3)*(.61+crown+.72*crest)
        zdir=(np.sin(alpha*pi)*radius*.837-2.)
        sweep=(alpha-.35)*radius*2.35
        q=center+zdir[:,None]*outward+(sweep*np.cos(twist)+radius*np.sin(4.82*alpha))[:,None]*up+(sweep*np.sin(twist)+radius*(1.-np.cos(4.71*alpha))*.53)[:,None]*lateral
        q[:,2]+=3.*crest
        q[:,2]+=6.*smooth((q[:,0]-103.)/44.)
        q[:,1]*=.994
        dd=unit(np.gradient(q,axis=0))
        W=unit(np.cross(dd,outward+Z*.1))
        for j in range(1,len(W)):
            if np.dot(W[j],W[j-1])<0.:W[j]*=-1.
        N=unit(np.cross(W,dd))
        tint0=r.choice(['746359','57453d','8c7968','614e43','715f58'])
        ribbon(m,'Locks',b,q,N,W,tint0,r.choice([0,0,1,1,2]),r.uniform(1.15,3.31),.135)
        if not low:
            ribbon(m,'FineHair',b,q+N*2.15,N,W,r.choice(['201817','463735','654737']),0,r.uniform(.132,.26),0.,True)
    ey=a.eye
    z=ey[2]
    h=head[:,2].max()
    # Tousled short curls sweep over the forehead.
    for i in range(31 if low else 174):
        q=r.uniform(-.92,.97);f=r.random()
        radius=41.+36.*(1.-abs(q))
        y=q*80.
        zz=h-28*q*q
        cap=zz-37.*f*f
        dr=r.uniform(-7.,9.)
        pts=curve([[51-40.*(1.-f),.87*y,zz-22.],[61.+38.*f,.98*y,zz+6.+dr],
                   [86.+39.*f,1.*y+6.,zz+22.+dr-27.*f*f],[121.+25.*f,1.027*y-4.,cap+4.+dr+17.*f],
                   [130.+24.*f,.98*y-17.,cap-17.+dr],[119.+23.*f,.97*y-22.,cap-27.-2.*r.random()]],17 if low else 25)
        pts[:,0]-=(abs(q)**2)*23.
        pts[:,0]+=5.57
        pts[:,2]=np.maximum(pts[:,2],863.)
        pts[:,2]-=5.*smooth((pts[:,2]-921.)/33.)
        pts+=np.sin(np.linspace(0,r.uniform(6.,14.),len(pts))[:,None]+dr)*vec(3.,3.,2.)
        T=unit(np.gradient(pts,axis=0));N=unit(pts-vec(54.,0,z))
        W=unit(np.cross(T,N))
        for j in range(1,len(W)):
            if np.dot(W[j],W[j-1])<0.:W[j]*=-1.
        N=unit(np.cross(W,T))
        ribbon(m,'Locks',b,pts,N,W,r.choice(['6e584b','4f433c','897660','8c7764']),r.choice([0,0,1,1,2]),r.uniform(1.7,4.6),.214)
        if not low:
            for j in range(2):
                ribbon(m,'FineHair',b,pts+W*r.uniform(-8.,8.)+N*r.uniform(.3,6.),N,W,r.choice(['372822','291e18','5a4134']),0,r.uniform(.108,.194),0.,True)
    return asrig(m,b)
def brother(pose):
    b=Body('male',.09,.08,.086,pose,1.82)
    b.wear('clothes','male_casualsuit01','male_casualsuit01',fabric('2b6977','525766'))
    b.wear('clothes','shoes02','shoes02','ece8db')
    b.face('f5dfcc')
    jawline(b)
    b.finalize()
    a=Brother(b)
    out=[b.section(*part) for part in b.parts]
    out+= [a.face(),*a.eyes3d(),*a.dentition(),*quiff(a),*chin(a)]
    saveactor('Roham'+('Seat' if pose=='seat' else ''),out)
if __name__=='__main__':
    brother('stand');brother('seat')
