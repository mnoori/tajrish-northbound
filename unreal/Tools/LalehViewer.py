"""CPU review of the authored Laleh surfaces in centimetres.

Run with the studio tools environment. No Unreal, asset import, network or GPU.
Views are offline approximations of the staged and original sources under
fixed soft light. Do the final colour, movement and transparency checks in-game.
"""
from pathlib import Path
import os,sys,math,gc,argparse,time
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh
from LalehProof import root,original,ready,review,mesh,hair,cards
from LalehDesign import local,length,neck,smooth,unpack,loadlocks,read_cards
from scipy.ndimage import map_coordinates

def unit(a):return a/np.maximum(1e-8,length(a)[...,None])
def clamp(a):return np.clip(a,0.,1.)
def step(lo,hi,x):return smooth((x-lo)/(hi-lo))
def dot(a,b):return (a*b).sum(-1)
def mix(a,b,t):
    t=np.asarray(t)
    return a+(b-a)*t[...,None]
def linear(x):
    return np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)
def display(x):
    y=1.-np.exp(-np.maximum(0.,x)*1.12)
    return np.uint8(np.rint(255.*np.where(y<.0031308,y*12.92,1.055*y**(1./2.4)-.055)))
def load(path,width=2048):
    with Image.open(path) as im:
        f=max(1,im.width//width)
        small=im.reduce(f) if f>1 else im
        return np.asarray(small.convert('RGB'))
def texture(im,uv):
    coord=[uv[:,1]*im.shape[0]-.5,uv[:,0]*im.shape[1]-.5]
    return np.stack([map_coordinates(im[:,:,k],coord,order=1,mode='nearest',output=np.float32) for k in range(3)],1)/255.

class Dermis:
    def __init__(self):
        d=root/'_work'/'Characters'
        self.base=load(d/'Performances/Laleh/Laleh_Basecolor.png',3072)
        self.cavity=load(d/'Performances/Laleh/Laleh_Cavity.png',2048)
        self.follicles=load(d/'LalehFollicles.png',2048)
    def colour(self,uv,vc,new):
        # Evaluate the same masks, colour math and local fill as the shaders.
        skin=linear(texture(self.base,uv))
        r,g,b=texture(self.cavity,uv).T
        fr,fg,fb=texture(self.follicles,np.clip((uv-[.25,.23])*[2.,5.],.004,.996)).T
        lip=step(.061,.784,vc[:,0])
        eye=clamp(vc[:,1]*.893)
        cheek=vc[:,2]
        ao=vc[:,3]
        value=skin*[1.178,1.122,1.047]
        grain=np.clip(1.+(.128+(.037*lip if new else 0.))*(g-r)+.074*(.326-b),.818,1.143)
        value*=grain[:,None]
        dx=np.abs(uv[:,0]-.5)
        y=uv[:,1]
        nose=np.exp2(-(dx/.067)**2-((y-.477)/.051)**2)
        hue=clamp((.29 if new else .312)*cheek+.145*nose)
        def tint(v,f):return 1.+(np.array(v)-1.)*f[:,None]
        value*=tint([1.073,.964,.984],hue)
        shade=clamp(1.-ao)
        mascara=step(.12,.82,eye)*(.487 if new else .658)+(.124 if new else .167)*eye
        smoke=np.array([.027,.0091,.0062] if new else [.021,.0064,.0051])
        value*=tint([.692,.61,.603] if new else [.67,.569,.578],clamp((1.096 if new else 1.17)*eye))
        value=mix(value,smoke,mascara)
        value*=tint([1.082,.922,.931] if new else [1.09,.91,.924],cheek)
        rose=value*([1.071,.684,.701] if new else [1.114,.584,.626])
        rose[:,1]*=1.-(.043 if new else .064)*clamp(1.41*(skin[:,0]-skin[:,1]))
        value=mix(value,rose,lip)
        value*=1.+cheek[:,None]*([.034,-.017,-.021] if new else [.039,-.021,-.024])
        value*=tint([.871,.821,.8],shade)
        lower=np.exp2(-((dx-.119)/.066)**2-((y-.398)/.033)**2)
        extra=value*([1.184,1.227,1.192] if new else [1.176,1.221,1.184])
        value=mix(value,extra+([.022,.011,.007] if new else [.021,.009,.004]),lower)
        cavity=step(.12,.71,shade)
        if new:
            malar=np.exp2(-((dx-.136)/.081)**2-((y-.452)/.082)**2)
            wing=np.exp2(-((dx-.042)/.027)**2-((y-.498)/.028)**2)
            fill=clamp(.894*lower+.692*malar+.562*wing)*(1.-step(.59,.84,shade))
            cavity*=1.-.156*fill
            value*=tint([1.026,1.042,1.044],step(.78,.884,y))
        value*=1.-.673*cavity[:,None]
        hairtone=np.array([.044,.018,.0093])
        value*=tint([.196,.134,.112],clamp(.792*fg+.279*fr))
        ink=hairtone*(.672+1.09*(1.-fr)+.24*skin[:,0])[:,None]
        value=mix(value,ink,clamp(.976*fr+.369*fg))
        value=mix(value,hairtone*.52,clamp(fb*(1.175 if new else 1.589)))
        return np.maximum(.0005,value),lip,clamp(fr+fg)

def facepose(p,r,blink):
    # Rest tracking from Facial.ush. Shoots use a neutral gaze and attitude.
    sel=r[:,9]<-.001
    if not np.any(sel):return p
    q=p.copy()
    def packed(j,scale):
        code=(np.abs(r[sel,j])*16777216.).astype('i4')
        return (np.stack([code>>16,(code>>8)&255,code&255],-1)-128)*(scale/127.)
    side=np.clip(q[sel,1]*.397,-1.,1.)
    smile=.048*(.973+.084*side)
    b=clamp(blink+.126+(.087+.017*side)*smile*smile)
    lift=.058+.063*np.maximum(0.,side)*smile
    offset=packed(1,2.403)*b[:,None]+packed(2,1.283)*smile[:,None]
    offset+=packed(4,.918)*lift[:,None]+packed(9,.531)*(smile*b)[:,None]
    q[sel]+=offset/neck()[3]
    return q

def eye_rgb(marker,vc,view):
    angle=view[:,1:3]*[1.,-1.]
    xy=marker-[0.,.027]
    xy-=angle*(.066*(1.-step(.272,.7,length(xy))))[:,None]
    xy+=angle*(.226*dot(xy,angle))[:,None]
    r=length(xy)*(1.-.103*(1.-step(.172,.414,length(xy))))/1.344
    theta=np.arctan2(xy[:,1],xy[:,0])
    detail=.915+.162*np.sin(theta*73.+.7*np.sin(53.*r+theta*7.))+.078*np.cos(theta*195.+r*17.)
    iris=np.array([.158,.069,.027])*detail[:,None]
    iris*=1.-.823*step(.382,.452,r)[:,None]
    iris*=1.-.62*step(-.025,.461,-marker[:,1])[:,None]
    iris=mix(np.array([.002,.001,.001]),iris,step(.147,.181,r))
    white=np.array([.519,.448,.408])*(1.-step(.56,1.183,np.abs(marker[:,0]))[:,None]*[.24,.48,.52])
    rgb=mix(iris,white,step(.436,.494,r))
    shade=clamp(step(-.083,.344,-marker[:,1])+.53*step(.116,.532,marker[:,1]))
    rgb*=(1.-.504*shade[:,None])*np.clip(vc[:,3:4]*1.291,.353,1.)
    pole=marker-.395*angle
    h=pole+[.192,.154]
    aperture=np.maximum(abs(h[:,0]-.27*h[:,1])*.81,abs(h[:,1])*1.31)
    spec=(1.-step(.031,.077,aperture))*(.48+.52*step(.003,.011,abs(h[:,0]-.29*h[:,1]+.016)))
    gloss=.74*spec+.087*np.exp2(-dot(h,h)*61.)+.38*(1.-step(.013,.044,length(pole-[.207,-.081])))
    arc=pole*[1.8,3.9]+[0.,-1.09]
    gloss+=.052*np.exp2(-dot(arc,arc))
    return rgb+gloss[:,None]*[.93,.96,1.]

def interp(data,faces,w):
    return (data[faces]*w[:,:,None]).sum(1)

class Portrait:
    def __init__(self,derm,new,mode,yaw,blink=0.,density=6):
        self.derm=derm
        self.new=new
        self.base=ready if new else original
        az=math.radians(yaw)
        self.axis=unit(np.array([np.cos(az),np.sin(az),.032]))
        self.right=unit(np.array([np.sin(az),-np.cos(az),0.]))
        self.up=np.cross(self.right,self.axis)
        self.key=unit(np.array([.78,.48,.76]))
        self.scene=rtc.EmbreeScene()
        self.groups=[]
        raw,levels=unpack(self.base/mesh)
        for name,v,r,f in levels[0]:
            p=local(v)
            if np.max(p[:,2])<-48.:continue
            if name in ('PortraitureLaleh','Silhouette','Waterline','Dentine'):p=facepose(p,r,blink)
            attr=np.column_stack((v['n'],v['uv'],v['c']/255.,r[:,10:12])).astype('f4')
            self.add(name,p,f.reshape(-1,3),attr)
        del raw,levels
        if mode=='strands':self.strands(density)
        if mode=='cards':
            v,f=read_cards(self.base/cards)
            attr=np.column_stack((v['n'],v['uv'],v['c']/255.)).astype('f4')
            self.add('Brushed',v['p']*100.,f,attr)
    def add(self,name,p,f,attr):
        p=np.ascontiguousarray(p,dtype='f4')
        f=np.ascontiguousarray(f,dtype='i4')
        geo=TriangleMesh(self.scene,p,f)
        self.groups.append((name,geo,f,attr,p))
    def strands(self,stride):
        n,uv,raw,_=loadlocks(self.base/hair)
        rng=np.random.default_rng(3137)
        ids=np.where(rng.random(len(n))<(1./stride))[0]
        seed=rng.random(len(n))
        fibres=raw[np.repeat(np.isin(np.arange(len(n)),ids),n)]
        n=n[ids]
        row=np.repeat(np.arange(len(n)),n)
        first=n.cumsum()-n
        root=first[row]
        tip=root+n[row]-1
        i=np.arange(len(fibres))
        p=fibres[:,:3].copy()
        tan=unit(p[np.minimum(i+1,tip)]-p[np.maximum(i-1,root)])
        perp=unit(np.cross(tan,self.axis))
        # Wider camera-facing fibre ribbons approximate subpixel coverage.
        radius=np.maximum(fibres[:,3]*np.sqrt(stride)*1.32,.0025)
        width=perp*radius[:,None]
        ribbon=np.stack([p-width,p+width],1).reshape(-1,3)
        strip=(i[i!=tip]*2)[:,None]+np.array([0,2,3,0,3,1])[None,:]
        param=(i-root)/np.maximum(1,tip-root)
        state=np.column_stack((tan,param,seed[ids][row],uv[ids][row]))
        # Fibre tangent, normalized arc, seed and static root UV.
        self.add('Strands',ribbon,strip.reshape(-1,3),np.repeat(state.astype('f4'),2,axis=0))
    def strand_rgb(self,p,attrs,view):
        tangent=unit(attrs[:,:3])
        L,R,x,y=attrs[:,3:].T
        h=unit(view+self.key)
        v=np.mod(R*78.12926,1.)
        k=step(.37,.91,L)
        a=.54*k+.366*v**8+.19*R
        base=np.array([.0294,.0107,.00576])
        tone=mix(base*[.65,.78,.83],base*[2.15,1.606,1.471],a)*(.81+.52*v[:,None])
        q=np.mod(R*7.7123,1.)
        if self.new:
            phase=33.5*x+4.126*np.sin(9.4*y+.93)+2.17*np.sin(12.56*x+5.32*y)
            streak=clamp(.46+.45*np.sin(phase)+.09*np.cos(13.7*y-5.3*x))**2
            a=.243*q+.618*streak*step(.084,.61,L)
            tone*=mix(np.array([.692,.717,.706]),np.array([1.399,1.195,.991]),a)
            rough=.359+.113*R
        else:
            streak=clamp(.467+.556*np.sin(44.1*x+6.48*np.sin(y*8.1)))**2
            a=.31*q+.887*streak*step(.02,.561,L)
            tone*=mix(np.array([.584,.63,.582]),np.array([1.59,1.247,.914]),a)
            rough=.289+.137*R
        radial=unit((p-[.21,0.,3.41])*[1.,1.,.74])
        radial=mix(radial,unit(np.column_stack((np.ones(len(p)),np.sign(p[:,1])*.41,np.zeros(len(p))))),step(-.71,9.12,-p[:,2]))
        front=clamp(dot(radial,self.key))
        dif=.41+.63*front+.15*clamp(1.-np.abs(dot(tangent,self.key)))
        glint=clamp(1.-dot(tangent,h)**2)**(2.1/(rough**2))
        sheen=(.01+.134*front**3.4)*glint*(.31+.67*v)*(.36/rough)
        return tone*dif[:,None]+sheen[:,None]*[1.,.719,.489]
    def shade(self,name,attrs,p,view):
        if name=='Strands':return self.strand_rgb(p,attrs,view)
        n=unit(attrs[:,:3])
        uv=attrs[:,3:5]
        col=attrs[:,5:9]
        nv=dot(n,view)
        if name in ('Brushed','Silhouette'):
            n[nv<0.]*=-1.
            nv=np.abs(nv)
        nl=dot(n,self.key)
        nh=clamp(dot(n,unit(view+self.key)))
        ambient=.48+.09*n[:,2]+.09*clamp(nv)
        direct=.49*clamp((nl+.29)/1.29)
        rgb=linear(col[:,:3])
        if name=='IrisGlass':return eye_rgb(attrs[:,9:11],col,view)
        if name=='PortraitureLaleh':
            rgb,lip,brow=self.derm.colour(uv,col,self.new)
            # A soft fill with a broad, weak dielectric lobe.
            shade=ambient[:,None]*[.957,.956,1.037]+direct[:,None]*[1.093,.987,.912]
            sheen=(.021*nh**28+.013*lip*nh**43)*(1.-.88*brow)
            return rgb*shade+sheen[:,None]*[1.,.961,.947]
        if name=='Silhouette':return rgb*(.69+.29*clamp(nl[:,None]))
        if name=='Waterline':return (.54+.18*col[:,3:4])*[.38,.133,.101]+.071*nh[:,None]**48
        if name=='Dentine':return (.183+col[:,2:3]*.4)*[.661,.574,.508]
        if name=='Brushed':
            h=col[:,3]
            u,v=uv.T
            tone=.951+.074*h+.134*np.sin(21.9*u+77.1*h+np.sin(v*5.13))+.076*np.sin(45.2*u+7.17*h)
            return rgb*(.61+.49*clamp(nl[:,None]))*tone[:,None]+.013*nh[:,None]**16
        if name=='Earring':
            return rgb*(.48+.71*clamp(nl[:,None]))+1.91*nh[:,None]**59
        if name=='Pearl':rgb=np.array([.006,.282,.222])
        if name in ('Thread_Jersey','Thread_Summer','Woven'):rgb=rgb*.91+.05
        if name=='Jacket':rgb*=np.array([1.237,1.18,.74])
        return rgb*(ambient+direct)[:,None]+.009*nh[:,None]**13
    def render(self,w,h,centre,height,distance,ss):
        w,h=w*ss,h*ss
        eye=np.array(centre)+self.axis*distance
        out=np.zeros((h,w,3),dtype='u1')
        scale=height/h
        slab=max(2,47000//w)
        for j in range(0,h,slab):
            y,x=np.mgrid[j:min(h,j+slab),0:w]
            x,y=(x.ravel()+.5-w*.5)*scale,(h*.5-y.ravel()-.5)*scale
            ray=unit(x[:,None]*self.right+y[:,None]*self.up-self.axis*distance).astype('f4')
            origin=np.tile(eye.astype('f4'),(len(ray),1))
            hits=self.scene.run(origin,ray,output=1)
            geometry=hits['geomID']
            tone=(.73+.21*y/height-.29*(x/height)**2)
            rgb=tone[:,None]*[.294,.351,.359]
            for idx,(name,geo,f,attrib,p) in enumerate(self.groups):
                sel=geometry==idx
                if not sel.any():continue
                u,v=hits['u'][sel],hits['v'][sel]
                bary=np.stack([1.-u-v,u,v],1)
                faces=f[hits['primID'][sel]]
                a=interp(attrib,faces,bary)
                pos=origin[sel]+hits['tfar'][sel,None]*ray[sel]
                rgb[sel]=self.shade(name,a,pos,-ray[sel])
            out[j:j+slab]=display(rgb).reshape(-1,w,3)
        im=Image.fromarray(out)
        return im.resize((w//ss,h//ss),Image.Resampling.LANCZOS) if ss>1 else im

views={
    'Front':('strands',0,0.,548,702,(0.,0.,-9.1),55.,108.),
    'Quarter':('strands',-29,0.,548,702,(0.,0.,-8.2),53.,115.),
    'Reverse':('strands',29,0.,548,702,(0.,0.,-8.2),53.,115.),
    'Fallback':('cards',0,0.,548,702,(0.,0.,-9.1),55.,108.),
    'EyeStudy':('none',0,0.,656,254,(8.,0.,3.18),5.36,115.),
    'HalfBlink':('none',0,.392,656,254,(8.,0.,3.18),5.36,115.),
    'Blink':('none',0,1.,656,254,(8.,0.,3.18),5.36,115.),
    'Skin':('strands',-7,0.,574,663,(8.,0.,.19),21.61,89.),
}
def font(size):
    f=Path(os.getenv('WINDIR','C:/Windows'))/'Fonts/segoeui.ttf'
    return ImageFont.truetype(str(f),size) if f.is_file() else ImageFont.load_default()

def compare(derm,label,ss,stride):
    mode,angle,blink,width,height,centre,size,distance=views[label]
    board=Image.new('RGB',(width*2+2,height+37),(22,31,36))
    d=ImageDraw.Draw(board)
    for i,name in enumerate(('Original','Staged')):
        stamp=time.perf_counter()
        model=Portrait(derm,i==1,mode,angle,blink,stride)
        picture=model.render(width,height,centre,size,distance,ss)
        del model
        gc.collect()
        print(label,name,round(time.perf_counter()-stamp,1),'s',flush=True)
        board.paste(picture,(i*(width+2),0))
        d.text((i*(width+2)+14,height+6),name+'      /      '+label+'      /      offline reference',font=font(16),fill=(226,223,210))
    board.save(review/(label+'.png'))

def run():
    cmd=argparse.ArgumentParser()
    cmd.add_argument('labels',nargs='*')
    cmd.add_argument('--ss',default=2,type=int,choices=range(1,5))
    cmd.add_argument('--stride',default=6,type=int,choices=range(3,15))
    a=cmd.parse_args()
    selected=a.labels or list(views)
    if set(selected)-set(views):raise ValueError('Unknown views')
    review.mkdir(parents=True,exist_ok=True)
    print('Loading recorded material channels',flush=True)
    m=Dermis()
    for label in selected:compare(m,label,a.ss,a.stride)
if __name__=='__main__':run()
