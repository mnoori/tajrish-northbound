"""Metric expression rig and fitted UE character assembly.
Neutral meshes stay separate from the generated poses. Units of the face solve are cm.
"""
from Milliner import *
import Expressions
from Shirt import hem
from Wardrobe import *
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh
def diffuse_access(s,quality=94):
    file=char/(s.tag+'.occlusion.npy')
    if file.exists() and file.stat().st_mtime>s.source.stat().st_mtime:return np.load(file)
    f=s.f[np.isin(s.mats,[0,1,3,4])]
    scene=rtc.EmbreeScene()
    mesh=TriangleMesh(scene,np.float32(s.pos),np.int32(f))
    p,n=s.pos,s.normals
    t=unit(np.cross(n,np.where(abs(n[:,2:3])<.86,Z,X)))
    b=unit(np.cross(n,t))
    origin=np.float32(p+.008*n)
    rng=np.random.default_rng(983)
    phase=rng.uniform(0,2*pi,len(p))[:,None]
    occ=np.zeros(len(p))
    for i in range(quality):
        a=phase+i*2.39996323
        u=(i+.5)/quality
        ray=n*np.sqrt(1.-u)+(t*np.cos(a)+b*np.sin(a))*np.sqrt(u)
        hit=scene.run(origin,np.float32(ray),output=1)
        r=hit['tfar']
        occ+=np.where((hit['geomID']>=0)&(r<4.4),np.exp(-1.27*np.abs(r)),.0)
    # Keep the finer cavity occlusion yet allow the transmittance of thinner skin.
    occ/=quality
    np.save(file,occ.astype('f4'))
    return occ
def gauss(t):return np.exp(-t*t)
def satarray(t):return np.clip(t,0.,1.)
def pointmix(D,w,idx):return (D[idx]*w[...,None]).sum(axis=1)
def rig(s):
    p=s.pos
    front=s.front
    c=s.joints['FACIAL_L_LipCorner']
    x,y,z=p.T
    Y=abs(y)
    O=s.eyes[(y<0).astype(int)]
    dy=Y-abs(O[:,1]);dz=z-O[:,2]
    Z=z-c[2]
    eyeplane=smooth((x-front[0]+.77)/1.18)
    # The neutral upper lid rolls around the eye, the lower rises by about a millimetre.
    # Nose, mouth, lids and tongue are separate skinning regions in the sculpt.
    upper=s.mask('EyelidUpperA|EyelashesUpper')+.58*s.mask('EyelidUpperB')+.11*s.mask('EyelidUpperFurrow')
    lower=s.mask('EyelidLowerA')+.36*s.mask('EyelidLowerB')
    inner=s.mask('EyeCornerInner')
    outer=s.mask('EyeCornerOuter|EyelashesCornerOuter')
    u=smooth((abs(dy)-.52)/1.)
    roll=upper*(1.-.81*u)+.12*(1.-u)*outer
    close=lower*(1.-.87*u)
    lidZ=-.896*roll+.112*close
    lidX=(.113+.21*dz)*roll+.048*close
    # Position controls are solved ahead of time. Small changes in the v-shaped opening
    # are rounded out on the cheeks, under the chin and along the jaw line.
    up=s.mask('LipUpper')
    lo=s.mask('LipLower')
    edge=s.mask('LipCorner')
    lip=satarray(up+lo+edge)
    bite=s.mask('TeethLower|Tongue|Jaw$')
    teeth=s.mask('TeethUpper')
    jaw=s.joints['FACIAL_C_Jaw']
    chin=s.mask('Chin|JawBulge')
    support=gauss((Z+1.78)/2.36)*smooth((x-1.)/7.4)*smooth((-Z-.019)/1.46)
    lowerface=np.maximum(support*.923,chin*.76)
    muscle=np.clip(1.-(lip+bite+teeth),0,1)*lowerface
    pressure=gauss(Y/2.32)
    openK=lo*(.66+.32*pressure)+.32*edge+bite+muscle
    a=-.101*openK
    jawX=(x-jaw[0])*(np.cos(a)-1.)-(z-jaw[2])*np.sin(a)+.128*openK
    jawZ=(x-jaw[0])*np.sin(a)+(z-jaw[2])*(np.cos(a)-1.)+.084*up
    # Thread a smile along the outer corners and lift the cheek slightly into the lower lid.
    cheek=gauss((Y-3.25)/1.52)*gauss((Z-2.42)/2.2)*smooth((x-6.)/3.)
    corner=gauss((Y-c[1]) /1.43)*gauss((Z+.19)/1.19)*smooth((x-7.75)/2.97)*(1.-np.clip(teeth+bite,0.,1.))
    smileX=-.194*corner+.062*cheek
    smileY=np.sign(y)*(.342*corner+.067*cheek+.059*lip*smooth(Y/1.8))
    smileZ=.576*corner+.026*up+.163*cheek+.105*lower
    browcurve=1.58+.46*gauss((dy-.74)/1.25)
    brow=gauss((dz-browcurve)/.95)*gauss(dy/2.36)*eyeplane
    strain=gauss((Z-.06)/1.11)*gauss(Y/2.86)*smooth((x-9.37)/1.62)
    roundness=(.71*lip+.295*strain)*(1.-.141*smooth(Y/2.4))
    neck=smooth((z-front[2]+15.14)/6.27)
    liner=gauss((dz-(.448-.243*np.square(dy)+.102*dy))/.111)*gauss(dy/1.51)*eyeplane
    shadow=gauss((dz-.739)/.48)*gauss((dy-.37)/1.14)*eyeplane
    rouge=gauss((dz+1.93)/1.01)*gauss((dy-1.1)/1.14)*eyeplane
    # The dark channel follows the inner mouth and nostrils, while ambient accessibility is independent.
    occlusion=diffuse_access(s)
    ao=1.-occlusion
    baseEyebrow=gauss((dz-(1.8+.505*gauss((dy-.43)/1.19)-.373*smooth((dy-.745)/1.4)))/.292)*gauss((dy-.05)/1.762)*eyeplane
    if s.tag in ('Laleh','Roham'):baseEyebrow*=0.
    eyeShade=gauss((dz+.532)/.54)*gauss(dy/1.74)*eyeplane
    ao=np.clip(ao+.131*eyeShade-.487*baseEyebrow,.0,1.)
    tone=np.stack([satarray(s.mask('LipUpper|LipLower','Skin')+.27*edge),
                   satarray(.926*liner+.137*shadow+.022*lower+.083*baseEyebrow),rouge,satarray(ao)],axis=1)
    face=np.stack([jawX,jawZ,lidX,lidZ,roundness,smileX,smileY,smileZ,brow,neck,
                   np.zeros(len(p)),np.zeros(len(p)),np.zeros(len(p)),np.zeros(len(p))],axis=1)
    return face,tone
def knot(s,b,ratio):
    # The exact same pivot drives the GPU skin and the groom component.
    return lambda pts: (pts-s.pivot)*ratio*.01+b.hp
def strandset(s,b,hair,ratio,scalp,R,style,kind,seed=112):
    brow=kind=='Brow'
    lashes=kind=='Lash'
    beard=kind=='Beard'
    rng=np.random.default_rng(seed)
    pieces=[]
    for lengths,uv,p,r,roots,delta,N,idx,w in scalp.conform(style):
        # Uniformize the point count for efficient strip assembly.
        S=len(lengths)
        ns=8 if brow else 9 if lashes else 4
        rows=np.arange(S)
        if beard:rows=rows[rng.uniform(size=S)<.829]
        if lashes and getattr(s,'performance',None) is not None:
            upper0=(p[roots]+delta)[:,2]>s.front[2]-.08
            rate=np.where(upper0,.611 if s.female else .684,.209)
            rows=rows[rng.uniform(size=S)<rate]
        S=len(rows)
        u=np.linspace(0.,1.,ns)
        j=np.rint(roots[rows,None]+u*(lengths[rows,None]-1)).astype(int)
        q=p[j]+delta[rows,None,:]
        normals=N[rows]
        q-=(.027 if lashes else .031)*(1.-smooth(u/.44))[None,:,None]*normals[:,None,:]
        motion=pointmix(R,w,idx)[rows]
        if brow:
            motion[:,8]=np.maximum(motion[:,8],.6)
            if s.female:
                q[:,:,2]-=.152+.085*smooth((4.65-abs(q[:,0:1,1]))/1.96)
                q[:,:,0]+=.042
            center=q[:,0:1].copy()
            q=center+(q-center)*(.883 if s.female else .961)
        if beard:
            q=q[:,:1]+(q-q[:,:1])*(.392 if style.startswith('Mustache') else .41)
            # New stubble grows out through the skin instead of lying underneath its facets.
            q+=normals[:,None,:]*smooth(u[None,:,None]/.41)*.024
        if lashes:
            rootsZ=q[:,0,2]-s.front[2]
            side=abs(q[:,0,1])-abs(s.eyes[0,1])
            isUpper=(rootsZ-(.088*side-.1))>.0
            factor=1.-.83*smooth((abs(side)-.6)/1.04)
            motion[:,3]=np.where(isUpper,np.minimum(motion[:,3],-.81*factor),np.maximum(motion[:,3],.088*factor))
            motion[:,2]=np.where(isUpper,.182*factor,.043*factor)
        path=unit(np.gradient(q,axis=1))
        # Cross the two plies of each strand under the brow bone, out of the lash line.
        a=unit(np.cross(path,normals[:,None,:]))
        b2=unit(np.cross(path,a))
        handle=unit(np.cos(.52)*a+np.sin(.52)*b2)
        m=np.maximum(r[j],.0007)
        # Widen the coverage of follicles that are thinner than one output pixel.
        if lashes and s.tag in ('Laleh','Roham'):
            radii=np.maximum(m*1.117,.00386)*np.where(isUpper[:,None],1.,.69)
            q=q[:,:1]+(q-q[:,:1])*np.where(isUpper[:,None,None],.95,.69)
        elif lashes:radii=np.maximum(m*1.44,.0068)
        elif brow:radii=np.maximum(m*1.94,.00546)
        else:radii=np.maximum(m*1.132,.0051)
        radii*=.45+.55*smooth((1.-u)/.238)[None,:]
        radii*=rng.uniform(.76,1.22,S)[:,None]
        thickness=np.array([-1.,1.])
        points=q[:,:,None,:]+handle[:,:,None,:]*radii[:,:,None,None]*thickness[None,None,:,None]
        normal=unit(normals[:,None,:]*.52+unit(np.cross(handle,path))*.48)
        color=arr(tint('573629' if brow and s.female else '3b211c' if lashes else '554336'))
        g=rng.uniform(.831,1.511,size=S)
        colors=np.clip(g[:,None,None]*color[None,None,:]*(.95+u[None,:,None]*.17),2.,255.)
        colors[:,:,3]=255
        v=np.empty((S,ns,2),dtype=dt)
        v['p']=hair(points);v['n']=normal[:,:,None,:]
        v['uv'][:,:,:,0]=u[None,:,None]
        v['uv'][:,:,:,1]=rng.uniform(size=(S,1,1))
        v['c']=colors[:,:,None,:]
        rigging=np.broadcast_to(motion[:,None,None,:],(*v.shape,14)).copy()
        if lashes:
            flutter=u[None,:,None]*isUpper[:,None,None]
            rigging[:,:,:,3]-=flutter*.364
            rigging[:,:,:,2]-=flutter*.091
        rigging[:,:,:,:8]*=ratio
        if getattr(s,'performance',None) is not None:
            # Follicle motion comes from the same triangle as the underlying skin.
            g=pointmix(s.performance.reshape(len(s.pos),-1),w,idx)[rows].reshape(-1,11,3)
            if lashes:
                # Upper lashes rotate down with the rim of the lid during a blink.
                swing=q-q[:,:1]
                reach=np.sqrt(swing[:,:,0]**2+swing[:,:,2]**2)
                g2=np.broadcast_to(g[:,None],(S,ns,11,3)).copy()
                g2[:,:,1,2]-=.82*isUpper[:,None]*reach
                g2[:,:,1,0]-=.32*isUpper[:,None]*reach
                h=Expressions.encode(g2.reshape(-1,11,3)*ratio,1.)
                rigging[:]=h.reshape(S,ns,1,14)
            else:
                rigging[:]=Expressions.encode(g*ratio,1.)[:,None,None,:]
        rigging[:,:,:,12:14]=b.hp[[0,2]]*100
        index=np.arange(S*ns*2,dtype='i4').reshape(S,ns,2)[:,:-1,:1]
        f=index+np.array([0,2,3,0,3,1])[None,None,:]
        pieces.append(('Silhouette',v.ravel(),rigging.reshape(-1,14),f.ravel()))
    return pieces

def refine(s):
    if not s.female:return
    p=s.pos
    x,y,z=p.T.copy()
    dz=z-s.front[2]
    y0=abs(y)
    def radius(a,b,u,v):return gauss((y0-a)/u)*gauss((dz-b)/v)
    # Soft lower cheek taper. Preserve the mass of the upper malar plane.
    chin=smooth((x+.71)/6.81)*gauss((dz+7.012)/2.78)
    p[:,1]*=1.-chin*(.059+.015*smooth((y0-2.23)/2.6))
    p[:,2]-=.1*radius(0.,-9.91,2.5,1.3)*smooth((x-6.)/3.82)
    p[:,0]+=.105*radius(4.1,-2.,1.9,1.69)*smooth((x-5.4)/3.81)
    # Reposition the whole socket very slightly at the canthus.
    canthus=radius(4.34,.1,1.025,1.3)*smooth((x-6.86)/1.81)
    p[:,2]+=.098*canthus
    p[:,1]+=.066*np.sign(y)*canthus
    # Soft Cupid's bow and a slight dimple either side of the corners.
    lip=s.mask('LipUpper|LipLower','Skin')
    p[:,0]+=.093*lip*gauss(y/1.82)
    p[:,0]-=.083*radius(2.96,-6.2,.223,.436)*smooth((x-9.58)/1.23)
    weight=smooth((x-9.4)/2.92)
    bridge=radius(.0,-2.36,1.84,2.85)*weight
    p[:,1]*=1.-.047*bridge
    p[:,2]+=.048*bridge
    p[:,0]-=.129*bridge
    s.tree=cKDTree(p[s.heads])
def theatre(b,s,pose,local=False):
    seated=pose=='seat'
    label=s.tag+('Seat' if seated else '')
    ratio=(1.019 if s.female else .994)*(1.02452 if seated else 1.)
    hair=knot(s,b,ratio)
    out=[b.section(*part) for part in b.parts]
    acting=Expressions.sample(s) if not local or (Expressions.bank/s.tag/'seal.pose').is_file() else None
    if not local:refine(s)
    scarf=Scalp(s)
    R,T=rig(s)
    if not local:
        # A continuous base under the tiny strips. At distance, the follicle
        # density still reads even if a strand projects to a fraction of a pixel.
        def density(groom,scale,k):
            follicles=np.concatenate([q[root]+d for _,__,q,___,root,d,*z in scarf.conform(groom)])
            distances=cKDTree(follicles).query(s.pos,k=k)[0]
            return np.mean(np.exp(-(distances/scale)**2),axis=1)
        # Resolve eyebrows in a continuous optical-depth map. At conversation
        # distance a real 50 micron shaft cannot cover even one output pixel.
        from Follicles import field
        field(s,scarf)
        if s.tag=='Roham':T[:,2]=np.maximum(.884*density('Beard_S_Full',.316,22),.813*density('Mustache_S_Full',.269,26))
    # Preserve the neck down into the shirt. Close the base of the scoop neck.
    change=s.pos.copy()
    low=smooth((s.front[2]-11.63-change[:,2])/13.)
    change[:,0]+=(-2.84*low**.712 if local else 1.36*low) if s.female else -3.64*low**.672
    change[:,1]*=1.-(.13 if s.female and not local else .287)*low
    change[:,2]-=(2.1 if s.female and not local else .51)*low
    # The head scan includes a trapezius patch intended for a matching torso.
    # Tuck it underneath our shirt collar while preserving the whole front neck.
    q=change-s.pivot
    u=smooth((-q[:,2]-6.521)/4.35)
    mx=6.727 if s.female else 7.604
    back=np.maximum(0.,-q[:,0]-mx+1.041)
    q[:,0]+=u*(back-1.006*np.tanh(back/1.006))
    wide=np.maximum(abs(q[:,1])-4.5,0.)
    broad=1.28 if s.female else 1.79
    taper=u
    if s.female and not local:
        # The principal jacket is worn over an open V, preserve the visible clavicle.
        taper=u*smooth((-q[:,0]-.4)/3.72)
    q[:,1]-=np.sign(q[:,1])*taper*(wide-broad*np.tanh(wide/broad))
    if s.tag=='Roham':
        # Slight taper to the centre of the collar and round out the sternomastoid.
        # The full transition stays below the mandible.
        tx=smooth((-q[:,2]-5.16)/3.31)*smooth((12.1+q[:,2])/2.93)
        q[:,1]*=1.+.081*tx
        q[:,0]+=.309*tx*smooth((q[:,0]-1.51)/3.67)
    change=q+s.pivot
    def add(k,name):
        v,vi,f=s.section(k,points=change)
        r=R[vi].copy()
        r[:,:8]*=ratio
        if acting is not None and k not in (3,4):r=Expressions.encode(acting[vi]*ratio,R[vi,9])
        r[:,12:14]=b.hp[[0,2]]*100.
        v['c']=np.clip(T[vi]*255.,0.,255.).astype('u1')
        pos=v['p'].copy()
        if k in (3,4):
            # Polar eye coordinates in cm, independent from the sclera's UVs.
            o=s.eyes[k-3]
            off=pos-o
            off[:,1]+=np.sign(o[1])*(.039 if local else -.073 if s.female else -.039)
            off[:,2]-=.026
            r[:,10]=off[:,1]
            r[:,11]=-off[:,2]
            v['c'][:,2]=255*(off[:,0]>.36)
            r[:,:9]=.0
        elif k==1:
            v['c'][:,0]=np.clip(s.mask('Tongue')[vi]*255.,0.,255.)
            v['c'][:,1]=np.clip(s.mask('TeethUpper')[vi]*255.,0.,255.)
            v['c'][:,2]=np.clip(smooth((pos[:,0]-8.45)/2.62)*255.,0.,255.)
        elif k==7:
            v['c'][:,0]=np.clip(s.mask('EyeCorner')[vi]*255.,0.,255.)
        v['p']=hair(pos)
        out.append((name,v,r,f.ravel()))
    add(0,'Portraiture'+s.tag)
    add(1,'Dentine')
    add(3,'IrisGlass');add(4,'IrisGlass')
    add(7,'Waterline')
    add(8,'Waterline')
    s.performance=acting
    if local:return out,hair,ratio,scarf,R
    out.extend(strandset(s,b,hair,ratio,scarf,R,'Eyelashes_L_SlightCurl' if s.female else 'Eyelashes_S_Fine','Lash'))
    if s.female:
        out+=pendant(b)
    else:
        out.extend(strandset(s,b,hair,ratio,scarf,R,'Beard_S_Full','Beard'))
        out.extend(strandset(s,b,hair,ratio,scarf,R,'Mustache_S_Full','Beard',seed=373))
    (data/(label+'.scalp')).write_text(' '.join(str(x) for x in [*(b.hp*100.),ratio])+'\n')
    saveactor(label,out)
def prepareLaleh():
    b=geometry()
    b.h=1.722
    b.wear('clothes','shoes02','shoes02','fffce9')
    adjust(b)
    b.face('ffe5d0')
    jawline(b);b.finalize()
    theatre(b,calibrated('Laleh'),'stand')
def prepareRoham():
    s=calibrated('Roham')
    for pose in ('stand','seat'):
        b=Body('male',.09,.08,.086,pose,1.82)
        b.wear('clothes','male_casualsuit01','male_casualsuit01',fabric('2b6977','525766'))
        b.wear('clothes','shoes02','shoes02','ece8db')
        hem(b)
        b.face('f5dfcc')
        jawline(b);b.finalize()
        theatre(b,s,pose)
if __name__=='__main__':
    prepareLaleh()
    prepareRoham()
