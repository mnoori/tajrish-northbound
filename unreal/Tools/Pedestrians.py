"""Distinct street characters. Shared materials, per-actor likeness and clothing."""
from Roham import *
# Front plates. Columns are centreline, pupil height, pupil half spacing, base of nose, lips, jaw.
fplates=[(263,207,70,322,369,462),(771,202,72,316,361,462),(1278,215,72,329,371,464),(265,705,76,823,871,981),(775,711,72,814,865,962),(1292,719,73,832,881,981)]
mplates=[(264,207,68,302,344,463),(769,204,65,295,343,453),(1284,227,66,321,364,472),(273,715,68,824,866,978),(775,710,68,811,861,958),(1292,703,66,798,844,974)]
def retain(a,no,gender):
    male=gender=='male'
    cx,cy,half,nose,lip,base=(mplates if male else fplates)[no]
    film=a.face(0)
    label,v,rig,idx=film
    u,y=(v['uv']*[1122.,1402.]).T
    axes=[655,909,1018,1264] if male else [598,871,980,1185]
    plateScale=half/164.
    sx,sy=([573.,655.] if male else [570.,598.])
    ux=cx+(u-sx)*plateScale
    uy=np.interp(y,[0,*axes,1402],[cy-sy*plateScale,cy,nose,lip,base,base+64])
    v['uv']=np.stack([ux/1536.,uy/1024.],axis=1)
    v['c'][:,0]=(v['c'][:,0]*smooth((203.-abs(ux-cx))/29.)*smooth((uy-(cy-195.))/27.)).astype(np.uint8)
    # Individual soft tissue widths in the lower cheeks and jaw.
    pos=v['p'];hp=a.b.hp
    y=pos[:,1];z=pos[:,2]-hp[2]
    lower=np.exp(-((z+.035)/.048)**2)
    midtone=([1.11,.972,1.,1.044,.941,1.124] if male else [.947,1.074,.974,1.066,1.092,.974])[no]
    y*=1.+(midtone-1.)*lower
    pos[:,0]+=(.0024 if no%2 else -.0021)*lower*smooth((pos[:,0]-.04)/.034)
    pos[:,2]-=.004*(no%3-1)*smooth((-.022-z)/.022)*smooth((z+.135)/.031)
    chosen='M' if male else 'F'
    # Short scalp layer follows the face even between locks at grazing angles.
    front=smooth((pos[:,0]-hp[0]+.029)/.111)
    limit=.017+.081*front-(.013*smooth((abs(y)-.035)/.034))
    if male:limit+=.0015
    limit+=.0038*np.cos(y*185.)
    cap=smooth((z-limit+.002)/.006)
    v['c'][:,3]=np.rint(255.*(1.-cap)).astype(np.uint8)
    return ('PortraitLocals'+chosen,v,rig,idx)
class Resident(Likeness):
    name='LocalsF'
    def __init__(self,b):
        super().__init__(b)
        original=geometry()
        self.ref=original.p*1000.
        self.eye=b.p[joints['eye.L____head']].mean(0)*1000.
        self.scale=vec(1.,1.,1.)
        self.delta=self.eye-original.p[joints['eye.L____head']].mean(0)*1000.
        self.delta[1]=0.
    def prep(self,pos):
        neutral=pos-self.delta
        t=smooth((neutral[:,0]-52.)/49.)*smooth((neutral[:,2]-550.)/39.)
        return lerp(neutral,self.ref,t[:,None])
    def warp(self,q):
        p,uv,mask=super().warp(q)
        return p+self.delta,uv,mask
class Customer(Brother):
    name='LocalsM'
def veil(a,color,no):
    # Lightweight draped or closely pinned scarf. For a loose wrap the fringe remains visible.
    b=a.b
    m=Mesh('Drape')
    closed=no==3
    p=(a.eye[2]-675.)
    u=np.linspace(-1.,1.,81)
    theta=u*pi*.97
    X0=102. if closed else 63.
    rows=[]
    for j in np.linspace(-1.,1.,27):
        theta1=.5*pi*(j+1.)
        xx=X0-((X0+76.)*sin(theta1*.5)**1.55)
        R=sqrt(max(.15,1.-((xx-28.)/121.)**2))
        ys=95.*R*np.sin(u*1.61)
        zs=666.+130.*R*np.cos(u*1.61)
        rows.append(np.stack([xx+15.*np.abs(u)**1.5,ys,zs],axis=1))
    # Build instead as one continuous horseshoe from the crown through both folded tails.
    Xs=np.linspace(X0,-83.,36)
    theta=np.linspace(-pi*.5,pi*.5,37)
    st=[]
    for i,xx in enumerate(Xs):
        R=sqrt(max(.15,1.-((xx-28.)/121.)**2))
        spread=(i/(len(Xs)-1))**1.15
        q=[]
        for sg in (-1,1):
            x=xx+14.-11.*spread
            r=95.*R
            x1=139.-228.*spread
            shoulder=vec(161.-269.*spread,sg*(110.-12.*spread+23.*sin(pi*spread)),502.)
            drape=vec(190.-311.*spread,sg*(97.-6.*spread+65.*sin(pi*spread)),432.)
            if spread<.41:
                push=smooth(spread/.41)
                shoulder=vec(141.-82.*push,sg*(69.+118.*push),536.-24.*push)
                drape=vec(172.-27.*push,sg*(57.+130.*push),427.+17.*push)
                mid=vec(204.-58.*push,sg*(67.+120.*push),350.+104.*push)
            elif spread<.58:
                mid=vec(156.-268.*smooth((spread-.41)/.17),sg*191.,451.)
                shoulder=vec(53.-93.*smooth((spread-.41)/.17),sg*194.,506.)
                drape=vec(136.-240.*smooth((spread-.41)/.17),sg*193.,485.)
            else:
                push=smooth((spread-.58)/.42)
                shoulder=vec(-51.-47.*push,sg*(183.-172.*push),511.)
                drape=vec(-91.-39.*push,sg*(173.-162.*push),457.)
                mid=vec(-103.-27.*push,sg*(170.-164.*push),451.-84.*push)
            upper=vec(x,sg*r,666.)
            xstart=x+19.*(1.-spread)
            points=curve([upper,vec(xstart,sg*(r+4.),610.),vec(x1,sg*(104.-28.*spread),577.),shoulder,drape,mid],23)
            points[:,0]+=3.55*np.sin(np.linspace(0.,6.,len(points))+i*1.09)
            points[:,1]+=sg*3.15*np.sin(np.linspace(0.,6.,len(points))+i*.86)
            q.append(points)
        top=np.stack([xx+14.*np.abs(np.sin(theta))-11.*spread,95.*R*np.sin(theta),666.+135.*R*np.cos(theta)+2.*np.sin(i+theta)],axis=1)
        band=np.concatenate([q[0][:0:-1],top,q[1][1:]])
        st.append(band)
    box=arr(st)
    from scipy.ndimage import gaussian_filter1d
    box=gaussian_filter1d(box,1.21,axis=0)
    box[:,:,2]+=p
    ends=abs(box[:,:,1])
    box[:,:,2]+=smooth((ends-116.)/57.)*smooth((548.+p-box[:,:,2])/44.)*9.
    box[:,:,1]*=1.-.111*smooth((ends-116.)/61.)
    c=tone(color,1.+.047*np.sin(np.indices(box.shape[:2])[0]+np.indices(box.shape[:2])[1]*.55))
    stripe='d7b086' if no!=1 else 'f7dbb1'
    c[0,:,:]=tint(stripe);c[2,:,:]=tint(stripe);c[-1,:,:]=tint(stripe)
    c[:,1,:]=tint(stripe);c[:,-2,:]=tint(stripe)
    m.grid('Tailor',rigPoint(b,box),c,uv=texgrid(np.linspace(0.,.9,len(band)),np.linspace(0.,.31,len(st))))
    # Close the rear at the nape behind the head.
    back=box[-1]
    m.grid('Tailor',rigPoint(b,lerp(back[:,None,:],(back*vec(.9,0.,1.))[:,None,:]+vec(-11.,0.,0.),np.linspace(0,1,9)[None,:,None])),tone(color,.86))
    # A loop at the collar ties both sides into the fall.
    for j in range(2):
        t=samples(36)
        rr=vec(38.,0,549.+p+j*11.)+np.stack([117.*np.cos(t),105.*np.sin(t),-53.*np.cos(t)+11.*np.sin(t+1.*j)],axis=1)
        m.pipe('Tailor',rigPoint(b,rr),.0239,color,n=7,closed=True)
    # A low, dark cloth cap fills the narrow seam behind the crown in motion.
    inner=vec(-13.,0.,666.+p)
    with m.at(rigPoint(b,inner)):
        m.ball('Tailor',O,(.087,.083,.107),tone(color,.61),n=20,v=15)
    sections=asrig(m,b)
    for _,v,rig,f in sections:rig[:,5]=smooth((v['p'][:,2]-b.hp[2]+.134)/.137)
    return sections
def cityHair(a,i):
    data=Mesh('NeighbourHair')
    b=a.b;r=seed('hair'+str(i));sgn=-1 if i==2 else 1
    if i in (1,3,4):
        # Hair is drawn back to leave the face open.
        return veil(a,['a93c43','b8433f','e7aa4e','203042','517b8a','b48962'][i],i)
    for sg in (-1,1):
        for k in range(25):
            t=k/24.
            q,fr=longGuide(sg,t,r.uniform(-.5,.41),r)
            q=q[::2].copy()
            if i==2:
                q=q[:15]
                q[:,1]*=1.12
            if i==5:
                q=q[:18] if fr else q[:22]
                q[:,1]+=sg*6.*np.sin(np.linspace(0,5,len(q)))
            q+=a.delta
            _,w,n=axesFor(q,sg,fr,r.uniform(-.35,.35))
            col=['a98775',W,'ffc4a1',W,W,'7b685f'][i]
            ribbon(data,'Locks',b,q,n,w,col,r.choice([0,0,1]),16.,.2)
    return asrig(data,b,mode='hair')
def packs(b,i):
    # Woven leather cross-body satchels. Strap, panel, flap, corner rivets and key ring.
    if i not in (0,1,8):return []
    m=Mesh('Case')
    color=['4b3028','a45829','322020','6c3030','5d3c2d','452923'][i%6]
    h=b.hp[2]
    q=curve([[-.052,.091,h-.185],[.016,.107,h-.105],[.070,.112,h-.15],[.122,.106,h-.216],[.155,.087,h-.263],[.169,.066,h-.325],[.169,.024,h-.389],
             [.162,-.066,h-.48],[.141,-.129,h-.56],[.124,-.149,h-.62]])
    m.pipe('Jacket',q,.0083,color,n=6)
    p=vec(.135,-.149,h-.70)
    with m.at(p,r=-25):
        m.bevel('Jacket',O,(.071,.232,.168),.018,color)
        m.bevel('Jacket',(.037,0,.034),(.012,.222,.096),.005,tone(color,1.13))
        for j in [-1,1]:m.ball('Earring',(.044,.094*j,.001),(.002,.0045,.0045),'faca6b',n=6)
        m.bevel('Earring',(.043,0,.0),(.009,.023,.023),.003,'c48650')
        m.hoop('Earring',(.053,0,.0),.0115,.0021,'ffd483',X,n=13)
    return asrig(m,b,head=0.)
def individual(i,rec):
    gender,age,a,e,outfit,hair,shoes,brow,skin,cloth,dye,scarf,height=rec
    male=gender=='male'
    b=Body(gender,age*.67,a,e,'stand',height)
    if i in [2,9]:cloth=W
    if i==1:
        outfit='male_casualsuit01'
        cloth=fabric('e89475')
    if i==5:cloth=fabric('707f9a')
    b.wear('clothes',outfit,outfit,cloth)
    b.wear('clothes',shoes,shoes)
    if not male and i//2 not in (1,3,4):b.wear('hair','ponytail01','ponytail01',('c58b4e' if i==5 else '997666'))
    elif i in (0,6,8):b.wear('hair',('short04' if i!=8 else 'short01'),('short04' if i!=8 else 'short01'),'f1eeef' if i!=8 else '65443a')
    b.face(skin);jawline(b);b.finalize()
    center=b.head+Z*.038
    for k,(lab,q,w,u,t,c) in enumerate(b.parts):
        if lab.startswith(('short','ponytail')):
            scale=1.+.053*smooth((q[:,2]-center[2]+.014)/.068)
            b.parts[k]=(lab,center+(q-center)*scale[:,None],w,u,t,c)
    a=Customer(b) if male else Resident(b)
    out=[b.section(*p) for p in b.parts]
    out.extend([retain(a,i//2,gender),*a.eyes3d(),*a.dentition()])
    if male and i not in (0,6,8):out+=quiff(a,low=True)
    elif not male:out+=cityHair(a,i//2)
    from Errands import task
    out+=packs(b,i)
    out+=task(b,i)
    saveactor('Local%02d'%i,out)
if __name__=='__main__':
    for i,row in enumerate(archetypes()):individual(i,row)
