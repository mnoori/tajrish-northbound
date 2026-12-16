"""Cut a single continuous square or wrap falling from crown to both shoulders.
Cloth wraps around the actual jacket projection in sagittal sections.
All construction below in cm relative to the head pivot, X forward.
"""
from Groom import *
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh

def tucked(p):
    # The nape is pinned under the silk. Leave the visible part and fringe intact.
    t=smooth((3.2-p[:,0])/6.1)
    return p*(1.-t[:,None]*vec(.374,.162,.263))+t[:,None]*vec(.228,0.,.55)
class DressForm:
    def __init__(self,b,garment):
        p=(garment[1]['p']-b.hp)*100.
        idx=np.int32(garment[-1].reshape(-1,3))
        self.rays=rtc.EmbreeScene()
        self.shell=TriangleMesh(self.rays,np.float32(p),idx)
    def skin(self,fabric,extra=0.):
        # The shoulders are convex at this scale. Work in y slices through each sleeve
        # so we lift draped fabric up over the ridges instead of driving it into the arms.
        P=fabric.reshape(-1,3)
        d=P-vec(-2.,0.,-22.5)
        d[:,1]=0.
        d[:,2]=np.maximum(0.,d[:,2])
        ray=unit(d)
        origins=np.float32(P+ray*45.)
        res=self.rays.run(origins,np.float32(-ray),output=1)
        z=P[:,2]
        gap=45.-res['tfar']
        rise=np.clip(extra+1.12+gap,0.,13.1)*smooth((-z-2.3)/6.)
        rise[res['geomID']<0]=0.
        # A bias toward tension means no pockets punched out by the seam over a button.
        arr2=rise.reshape(fabric.shape[:2])
        offset=gaussian_filter(arr2,(1.63,1.97),mode='nearest')
        rise=.594*offset+.406*np.maximum(arr2,offset)
        rise=np.maximum(.82*arr2,rise)
        return (P+rise.ravel()[:,None]*ray).reshape(fabric.shape)
def fall_on_hair(arch,i,head,U,T):
    """Fit a sewn crown to this person's hair and skull, in centimetres.
    A low-tension cloth rests on the outer hair envelope, not on scalp vertices.
    Estimate a support function in direction space, smooth under tension, then
    enforce positive clearance before the asymmetric folds loosen at the ears.
    """
    from Manes import loadlocks
    from scipy.spatial import cKDTree
    from scipy.ndimage import maximum_filter
    center=vec(.41,.0,3.66)
    p=head[head[:,2]>.0]
    _,_,fibres,_=loadlocks(root/'_work'/'Characters'/('Local%02d.locks'%i))
    fibre=fibres[:,:3]*1.019
    p=np.vstack([p,fibre[fibre[:,2]>1.4]])
    q=p-center
    polar=unit(q)
    d=unit(arch-center)
    # A spherical search avoids a singularity on the centre part. The 0.038-radian
    # catchment covers about 4 mm between neighboring guide directions at the crown.
    dirs=d.reshape(-1,3)
    radius=dist(arch-center)
    grid=181
    x=(polar[:,0]*(grid//2-1)+grid//2).round().astype(int)
    y=(polar[:,1]*(grid//2-1)+grid//2).round().astype(int)
    idx=x*grid+y
    field=np.zeros(grid*grid)
    np.maximum.at(field,idx,dist(q))
    ids=np.nonzero(field>0.)[0]
    key=np.c_[ids//grid-grid//2,ids%grid-grid//2]/(grid//2-1)
    key=np.c_[key,np.sqrt(np.maximum(0.,1.-(key**2).sum(axis=1)))]
    near,inds=cKDTree(key).query(dirs,k=16)
    cap=(field[ids[inds]]*(1.-near**2*.5)-near*1.6).max(axis=1).reshape(U.shape)
    crest=gaussian_filter(cap,(1.73,1.61))
    crest=np.maximum(crest,maximum_filter(cap,(2,2))-.079)
    target=crest+.176+.085*np.cos(U*21.+T*6.27)+.043*np.sin(38.*U+T*3.61)
    # Pin an off-centre tuck, allow more slack behind the pin and near the ears.
    tension=smooth((.833-U)/.33)*smooth((1.41-abs(T))/.735)
    tension*=smooth((d[:,:,2]-.097)/.287)
    tuck=.054*U+.51*smooth((U-.26)/.351)+.208*np.sin(T*1.766+.46)**2
    r=lerp(radius,target+tuck,tension)
    r=gaussian_filter(r,(.805,.64),mode='nearest')
    fitted=center+d*r[:,:,None]
    # Continue the arc into the nape with a single convex upper outline.
    # The fabric is not supported by a second bundle of hair behind the crown.
    z=fitted[:,:,2]
    x=fitted[:,:,0]
    ceiling={3:16.07,7:14.96,9:16.24}[i]-.0327*np.maximum(.0,1.92-x)**2-.019*fitted[:,:,1]**2
    gap=z-ceiling
    fitted[:,:,2]-=smooth((2.2-x)/3.2)*.5*(gap+np.sqrt(gap*gap+.156))
    # Ease the free end over the occiput. Avoid vertical kinks seen in profile.
    current=gaussian_filter(fitted,(3.77,1.4,0.),mode='nearest')
    fitted=lerp(fitted,current,(smooth((U-.236)/.38)*smooth((1.-U)/.12))[:,:,None])
    fitted[:,:,1]+=.116*np.sin(1.44*T+37.*U)*np.sin(T)**2
    return fitted

def veil(b,i,garment,head=None):
    form=DressForm(b,garment)
    cloth,edge,gold,lip,crown,balloon,long,fall,trim={
        3:('Pashmina','b93833','e4a169',6.21,17.63,1.047,1,34.,'652839'),
        7:('Termeh','fff8eb','c29862',8.236,16.28,.0,-1,28.,'cdb68d'),
        9:('Pashmina','15858b','e4cda4',3.244,19.23,1.49,-1,36.,'155764')}[i]
    m=Mesh('Veil')
    def actor(p):return b.hp+arr(p)*.01
    u=np.linspace(0.,1.,76)
    t=np.linspace(-.5*pi,.5*pi,67)
    U,T=np.meshgrid(u,t,indexing='ij')
    x=lerp(lip,-11.71,U)+.249*np.sin(6.2*U)
    k=np.sqrt(np.maximum(.013,1.-((x-.811)/12.82)**2))
    gather=smooth((1.-U)/.165)
    ripple=.083*np.sin(36.*U+.86*np.cos(T*6.26))+.081*np.cos(49.*U-.43*T)
    z=2.32+ripple
    high=lerp(crown,8.67,smooth((U-.654)/.358))
    if i==7:high-=2.32*smooth((.33-U)/.4)
    if i==9:high+=1.374*np.exp(-((U-.384)/.21)**2)-1.17*np.exp(-((U-.02)/.22)**2)
    thick=9.37+1.21*balloon+.25*np.cos(T*4.6+U*8.)
    dx=(1.85+1.44*U)*np.sin(T)**2+.182*np.sin(4*T+5.33*U)
    # At the rear cusp the last row shrinks to a shared seam.
    arch=np.stack([x+dx*gather,((thick*k+ripple+.541*(1.-U)+U*1.522)*np.sin(T)+.169*np.cos(3.184*T+12.*U))*gather,
                   z+((high-z)*(.93+.07*k)*np.cos(T)+.123*np.sin(12*T+23*U)+.127*np.cos(6*T+7*U))*gather],-1)
    # Seal the rounded nape behind the hair.
    arch[:,:,0]-=smooth((U-.62)/.381)*2.17*(.66+.34*np.cos(T))
    if i==3:arch[:,:,2]-=1.561*smooth((.314-U)/.316)*np.cos(T)
    if head is not None:arch=fall_on_hair(arch,i,head,U,T)
    arch[-1]=vec(-12.91,0.,2.58)
    ends=[]
    for sign in [-1,1]:
        seam=arch[:,0 if sign<0 else -1]
        wide=sign*(.233*np.sin(30.*u)+.141*np.cos(42.*u-.13))*smooth((1.-u)/.131)
        extra=sign==long
        f=(1.-u)**1.61
        drop=6.*f+(6.48 if extra else 2.05)*np.exp(-((u-.071)/.183)**2)
        roll=sign*long*.491
        def row(front,back,width,z,angle,power=.95):
            phase=lerp(angle,pi,u**power)
            center=.5*(front+back)
            x=center+.5*(front-back)*np.cos(phase)
            y=sign*width*np.sin(phase)
            return np.stack([x,y,np.broadcast_to(z,u.shape)],1)
        slices=[
            seam,
            row(12.13,-12.711,11.29+balloon,-3.331-.59*u,.818 if i!=7 else .721,.941),
            row(12.28,-13.741,13.81+balloon,-7.85-.71*u,.625 if i!=9 else .846,.943),
            row(12.968,-14.856,16.03+balloon,-11.431+.717*np.sin(u*pi)-2*f+.153*roll,.427 if i!=7 else .193,.958),
            row(13.667,-15.624,18.143+balloon,-14.+2.167*np.sin(u*pi)-5.12*f+.317*roll,.197 if i!=9 else .488,1.12),
            row(15.763,-16.326,19.37+balloon,-17.311+3.18*np.sin(u*pi)-8.23*f-1.11*drop,.15 if i!=7 else -.045,1.073),
            row(16.472,-17.326,19.649+balloon,-22.741+5.41*np.sin(u*pi)-f*(fall-26.)-1.297*drop,.057 if i!=7 else -.157,1.006)]
        path=np.linspace(0.,6.,96)
        p=PchipInterpolator(np.arange(len(slices)),arr(slices),axis=0)(path).transpose(1,0,2)
        u1,v1=np.meshgrid(u,path/6.,indexing='ij')
        rear=smooth((1.-u1)/.169)
        lift=smooth(v1*4.65)*rear
        side=smooth((v1-.51)/.46)
        p[:,:,1]+=lift*(wide[:,None]+sign*(.462*np.sin(20.*u1+3.*v1+.657)+.397*np.sin(43.*u1-1.63*v1))+.628*sign*side*np.sin(u1*8.41+4.1))*rear
        # Pleats turn at the shoulder. The weave gathers over the clavicle.
        normal=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))*sign
        wave=.714*np.sin(31.406*u1+1.521*sign+1.67*side+.427*np.cos(8.*v1))
        wave+=.284*np.sin(62.14*u1-3.217*v1+2.13)+.233*np.cos(47.3*u1+6.8*v1)
        p+=normal*((.53+.877*side)*lift*wave)[:,:,None]
        p[:,:,0]+=lift*(.45*np.cos(v1*16.63+sign)+1.64*side*np.exp(-((u1-.143)/.174)**2))
        p[:,:,1]+=sign*lift*(.394*np.cos(v1*11.157+u1*21.361)+.262*roll)
        # Lift the continuous hem onto the upper arm near the shoulder line.
        shoulder=smooth((np.abs(p[:,:,1])-11.)/6.5)*smooth((.941-np.abs(u1-.55))/.582)
        p[:,:,2]+=smooth((v1-.522)/.39)*(2.86+2.8*side)*shoulder
        p[:,:,1]*=1.-.025*shoulder
        settled=form.skin(p,.71)
        settled=gaussian_filter(settled,(.72,.47,0.),mode='nearest')
        settled[:,0]=seam
        ends.append(settled)
    # Sew the rear edge of the two panels together down to the nape.
    u,v=ends
    weld=(u[-1]+v[-1])*.5
    weld[:,1]=0.
    u[-1]=v[-1]=weld
    cap=np.concatenate([u[:,:0:-1],arch,v[:,1:]],axis=1)
    roll=np.linspace(0.,1.,cap.shape[1])
    # Drape surface UVs by median arc length in each direction.
    a=np.r_[0,np.cumsum(np.median(dist(np.diff(cap,axis=1)),axis=0))]*.01743
    side=np.r_[0,np.cumsum(np.median(dist(np.diff(cap,axis=0)),axis=1))]*.01743
    uv=texgrid(a,side)
    U,V=np.moveaxis(uv,-1,0)
    base=tone(edge,.901+.032*np.cos(55*V+1.43*np.sin(11.*U))+.045*np.sin(38.*V+15.*U))
    # Continuous woven borders at the lip and across both hanging edges.
    r=np.arange(cap.shape[0])[:,None]
    e=np.minimum(np.arange(cap.shape[1]),np.arange(cap.shape[1])[::-1])[None,:]
    hue=np.zeros(base.shape[:2])
    hue+=np.where((r<4)|(e<4),.617,.0)
    hue+=np.where((r==5)|(e==6),.42,.0)
    panel=mix(base,trim,np.minimum(1.,hue))
    # Contact occlusion under the fold, in the deep well behind the neck.
    inside=smooth((5.-cap[:,:,0])/8.)*smooth((11.-np.abs(cap[:,:,1]))/3.5)
    panel[:,:,3]=255.*(1.-.73*inside)
    m.grid(cloth,actor(cap),panel,uv,flip=True)
    # Round the selvedge back on itself. Double stitching is slightly raised.
    stitch=cap[1]-cap[0]
    tangent=unit(np.gradient(cap[0],axis=0))
    raise0=unit(np.cross(tangent,stitch))
    over=cap[0]+raise0*.081
    m.pipe('Tailor',actor(over),.00118,trim,n=7)
    m.pipe('Tailor',actor(over+.08*unit(stitch)+raise0*.063),.000478,gold,n=5)
    for j in (0,2,5):
        m.pipe('Tailor',actor(cap[j]),.00091 if j==0 else .00046,gold if j!=2 else trim,n=5)
    for j in [0,-1]:
        m.pipe('Tailor',actor(cap[:,j]),.00116,gold,n=5)
    # A loose tail wraps over one side. Control height from the collar curve,
    # allowing overlap to continue behind both shoulder folds.
    if i==7:
        t,g=np.meshgrid(np.linspace(-1.,1.,93),np.linspace(0.,1.,36))
        y=t*(13.3+1.13*g)+.415*np.sin(t*14.+g*2.)
        z=-11.66-6.34*(1.-t**2)-g*(9.69-1.281*t)+1.668*np.sin(t*3.+.8)+.337*np.cos(t*14.-g)
        x=13.64+3.623*g-6.6*t*t+.814*np.sin(10.49*g+2.93*t)+.233*np.sin(26.*g+5.35*t)
        x+=1.62*np.cos(t*2.)+.62*np.sin(t*5.7+g*3.)*t**2+.78
        layer=form.skin(np.stack([x,y,z],-1),1.31)
        # The hem crosses behind the outer fabric, with no projecting corner.
        layer[:,:,0]-=smooth((abs(t)-.724)/.274)*5.31
        m.grid(cloth,actor(layer),tone(edge,.947),texgrid(np.linspace(0.,.491,t.shape[1]),np.linspace(.0,.172,t.shape[0])))
        for j in [0,-1]:m.pipe('Tailor',actor(layer[j]),.00088,gold,n=5)
    result=asrig(m,b)
    for name,v,r,f in result:
        r[:,5]=smooth((v['p'][:,2]-b.hp[2]+.12)/.119)
    return result
