"""Set the cut, lift and curl of the strand groom in the neck frame."""
from Milliner import *
import scipy.ndimage as ndi
def loadlocks(file):
    with file.open('rb') as f:
        magic,n,k,a=struct.unpack('<iiif',f.read(16))
        lengths=np.fromfile(f,'<i4',n)
        uv=np.fromfile(f,'<f4',n*2).reshape(-1,2)
        points=np.fromfile(f,'<f4',4*k).reshape(-1,4)
    return lengths,uv,points,a
def savelocks(file,n,uv,points,a):
    with file.open('wb') as f:
        f.write(struct.pack('<iiif',0x31435254,len(n),len(points),a))
        np.asarray(n,dtype='<i4').tofile(f)
        np.asarray(uv,dtype='<f4').tofile(f)
        np.asarray(points,dtype='<f4').tofile(f)
def soften(points,roots,tips):
    prev=np.roll(points,1,axis=0)
    prev[roots]=points[roots]
    next=np.roll(points,-1,axis=0)
    next[tips]=points[tips]
    w=smooth((9.5-points[:,2])/8.)[:,None]*.31
    points[:,:3]=lerp(points[:,:3],.5*(prev[:,:3]+next[:,:3]),w)
def waves(lengths,uv,p,front):
    # Each lock is a smooth group in tip space. Long waves flow out from the jaw.
    rand=np.random.default_rng(201709 if front else 642036)
    tips=lengths.cumsum()-1;roots=tips+1-lengths
    tIdx=np.arange(len(p))
    parent=np.repeat(np.arange(len(lengths)),lengths)
    tip=p[tips]
    root=p[roots]
    x,y,z=p[:,:3].T.copy()
    tx,ty,tz=tip[:,:3].T
    distance=dist(p[:,:3]-root[parent,:3])
    side=np.sign(y)
    # Roots are fixed. The two sides of the part are deliberately not mirrored.
    grow=smooth(distance/5.25)
    crown=grow*smooth((z-4.)/6.4)
    tilt=.92+.155*np.sin(x*.81+y*.23-.61)
    p[:,2]+=crown*tilt*(1.37+.39*np.cos(y*.41))
    p[:,1]+=side*grow*(.55+.74*smooth((z+9.)/9.))*smooth((abs(y)-1.)/6.)
    p[:,0]+=.63*crown*smooth((x+3.)/6.)
    if front:
        # Vary the ends of each layer and splay shorter hairs at the temples.
        t=smooth((-tz+.57)/6.25)
        family=tx*.79+np.abs(ty)*.86+.89*np.sin(ty*.62)+np.sign(ty)*1.816
        sidewave=np.sin(family*1.53+tx*.91+.58)
        scale=.96+.075*sidewave
        extension=(18.66+2.31*np.cos(family*1.61)+2.43*np.sin(tx*1.483+ty*.73)+1.33*np.sign(ty))
        extension-=np.maximum(.0,tx-4.2)*2.58
        extension+=np.clip(rand.normal(.0,1.48,len(lengths)),-3.6,4.38)
        extension=np.clip(extension,5.5,25.54)*t
        u=(tIdx-roots[parent])/np.maximum(1,lengths[parent]-1)
        m=np.clip((3.99-z)/np.maximum(4.,3.99-tz[parent]),.0,1.)
        p[:,2]-=extension[parent]*m**1.66*grow
        drop=p[:,2]
        # Turn the hair forward at the trapezius. Clearance follows a sampled lapel profile.
        enter=grow*smooth((4.-drop)/13.)
        width=abs(y)
        sig=family[parent]
        r1=.401*drop+.441*sig+1.32*side+.444*np.cos(ty[parent]*.476)
        r2=.527*drop+sig*.793+side*.943
        bow=1.21*np.cos(r1)+.96*np.sin(r2)+.29*np.cos(2.49*r1+.3*sig)
        arc=.81*np.sin(r1)+.74*np.cos(.96*r2)+.27*np.sin(.88*sig+1.9*r1)
        profile=np.interp(-drop,[-7.,-1.,4.,8.,12.,17.,21.,25.,29.,36.,44.],[0.,.15,1.32,5.7,8.5,10.6,12.15,13.21,14.57,16.7,17.35])
        flow=smooth((5.44-drop)/10.44)*grow
        waviness=smooth((9.-drop)/10.46)*grow
        p[:,1]+=side*waviness*(.822+1.42*bow+.59*arc-.383*smooth((-drop-27.)/6.))
        forward=profile+(x-3.8)*.804+2.0+arc*1.329
        p[:,0]=lerp(p[:,0],forward,flow)
        p[:,0]+=waviness*arc*.502*(1.-flow)
        p[:,1]+=side*.784*enter*np.cos(.244*drop+1.271+side*.4)
        edge=np.maximum(.0,4.326+p[:,0]*.033-np.abs(p[:,1]))
        p[:,1]+=side*edge*flow*.81
        # Part the wisps and vary the two sides, with some shorter layers curling out.
        taper=(1.-smooth((np.abs(drop+2.65)-1.3)/6.))
        p[:,1]+=side*grow*taper*np.where(y<0.,1.34,.56)
        p[:,0]-=grow*taper*np.where(y<0.,1.26,.073)
        p[:,1]+=np.clip(rand.normal(.0,.21,len(lengths)),-.63,.63)[parent]*waviness
        p[:,0]+=np.clip(rand.normal(.0,.212,len(lengths)),-.62,.62)[parent]*waviness
        # Several rippling sections overlap one another. A small halo of flyaways
        # disrupts the otherwise hard edge of each section around the ears.
        twirl=waviness*smooth((-drop+6.)/18.)
        spiral=.431*drop+side*1.683+.43*sig
        k=1.013+1.481*(rand.random(len(lengths))>.962)[parent]
        p[:,1]+=k*twirl*np.sin(spiral)*1.026
        p[:,0]+=twirl*(1.27*np.cos(spiral+.415)+.486*np.cos(2.*spiral-.71))
        p[:,3]*=(1.-.54*smooth((u-.58)/.416))
    else:
        group=ty*.45+tx*.435
        phase=group[parent]*1.153
        length=13.68+2.1*np.sin(group*1.81)-.28*abs(ty)+rand.normal(0.,1.226,len(tz))
        m=smooth((2.-z)/24.)
        p[:,2]-=grow*m*length[parent]
        drop=p[:,2]
        p[:,0]+=grow*smooth((6.2-z)/11.)*(2.79*np.sin(.218*drop+phase*.47)+.813*np.sin(phase*1.35+.41*drop))
        p[:,1]+=grow*smooth((7.-z)/13.)*(2.14*np.sin(.27*drop+phase+.21)+1.18*np.cos(.379*drop+phase*.563)+side*.93)
    # Divide the sleek root into a broken pattern of ribbons. The field follows
    # the strand in material space, with the smaller flyaways on independent curves.
    t=(tIdx-roots[parent])/np.maximum(1,lengths[parent]-1)
    theta=(root[:,1]*.361+root[:,0]*.556+tx*.914+1.326*ty)[parent]
    wave=.286*p[:,2]+.149*theta+side*.46
    free=(.23+.77*smooth((11.-p[:,2])/19.))*grow
    tiny=rand.standard_normal(len(lengths))[parent]
    whisp=rand.random(len(lengths))[parent]
    phase=rand.uniform(-pi,pi,len(lengths))[parent]
    part=.38*np.sin(1.16*theta+.51)+.189*np.sin(2.416*theta)
    fly=1.78*(whisp>.987)+.7*(whisp>.916)+.075
    stray=fly*grow*np.sin(pi*t*.961)
    p[:,2]+=stray*(.472+.611*np.sin(.328*x+phase))+.134*grow*np.sin(.871*z+theta)
    p[:,1]+=stray*side*(.644+.516*np.cos(.39*z+phase))
    p[:,0]+=stray*(.639*np.cos(.326*z+phase)+.28*np.sin(.124*z+phase))
    p[:,1]+=free*(.536*np.sin(wave+.943*theta)+part*np.sin(wave*1.619))
    if front:
        layer=tx*.91+ty*.83+1.93*np.cos(ty*1.23)
        layer=layer[parent]
        thick=np.cos(layer*2.33+.5)
        shift=smooth((13.-p[:,2])/24.)*grow
        p[:,0]+=shift*(.927*thick+.574*np.cos(wave+layer))
        p[:,1]+=shift*side*(1.42*np.sin(layer*.751)+.637*thick+1.26*np.cos(layer+.117*p[:,2]))
        # A face framing section slips just ahead of each ear and curls outward.
        curl=smooth((2.68-layer%11.)/1.591)*smooth((12.-p[:,2])/12.)*grow
        p[:,0]+=curl*(2.41+.94*np.sin(.342*z+side))
        p[:,1]-=curl*side*(1.463-.881*np.cos(.362*z))
        p[:,2]+=curl*smooth(-p[:,2]/19.)*(2.79+1.01*np.cos(ty[parent]))
    else:
        p[:,1]+=free*side*(1.04+.63*np.cos(theta*.77))
    p[:,3]*=np.clip(.947+.144*tiny,.591,1.189)
    for t in range(2):soften(p,roots,tips)
    return p
def salon():
    saved=char/'LalehStraight.saved'
    if not saved.exists():
        Scalp(calibrated('Laleh')).fitted('Hair_L_Straight',lockDrop=5.3)
        saved.write_bytes((char/'Laleh.locks').read_bytes())
    n,uv,points,a=loadlocks(saved)
    k=read_groom('Hair_L_Straight')[0][0].shape[0]
    b=n[:k].sum()
    front=waves(n[:k],uv[:k],points[:b].copy(),True)
    back=waves(n[k:],uv[k:],points[b:].copy(),False)
    p=np.vstack([front,back])
    assert np.isfinite(p).all()
    savelocks(char/'Laleh.locks',n,uv,p,.00927)
    print(len(n),len(p),p.min(0).round(2),p.max(0).round(2))
if __name__=='__main__':salon()
