"""Wearable props, tailored to the pose of each resident.
X toward the front of the wearer, Y across. Work in metres, as for the
body meshes. Measurements are taken from the final clothed bind pose.
"""
from Form import *
import Levels
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh
G='Earring'; H='Tailor'; C='Jacket'; E='Enamel'; R='Pearl'; V='Optics'
brass='d0a567';steel='b9b5ad';dark='292122';tortoise='48281c'
def curve(points,n=32):
    q=arr(points)
    t=np.r_[0.,np.cumsum(dist(np.diff(q,axis=0)))]
    return PchipInterpolator(t,q)(np.linspace(0.,t[-1],n))
def define(m,pivot,head=False):
    result=[]
    for key,v,ix in m.flat():
        r=np.zeros((len(v),14),dtype='<f4')
        r[:,5]=float(head)
        r[:,12:14]=pivot
        result.append((key,v,r,ix.ravel()))
    return result
def readskin(k,sections,name):
    # Match the hand colour to the same actor's own neutral cheek albedo.
    report=json.loads((cache.parent/'Pigments.json').read_text())[name]
    goal=arr(report['cheek'])*[1.081,1.126,1.123]
    base=arr(report['base'])
    # A slight lift on the palm is anatomical. The back receives the same
    # light as the face, independent of exposure or time of day.
    factor=np.clip((goal/base)**(1./2.2),.261,1.)
    results=[]
    for label,v,r,f in sections:
        if label.startswith(('Young','Adult')):
            label='Palm_'+label
            v=v.copy()
            knuckle=smooth((-.01*r[:,11]+v['p'][:,2]+.156)/.067)
            inside=smooth((-.33-np.sign(v['p'][:,1])*v['n'][:,1])/.626)
            redness=1.-.047*(1.-knuckle)
            scale=(1.+.046*inside)*(.987+.013*knuckle)
            tone0=factor*scale[:,None]
            tone0[:,1:]*=redness[:,None]
            v['c'][:,:3]=np.rint(np.clip(255.*tone0,.0,255.))
            # Ankles underneath trouser hems should never be a flash
            # of exposed skin in the dark back of a shoe.
            stocking=v['p'][:,2]<.34
            v['c'][stocking,:3]=np.uint8([33,30,31])
            v['c'][stocking,3]=4
        results.append((label,v,r,f))
    return results

def eyewear(m,k,base,high=True):
    # Lens centres from the actual corneas of this fitted face. The frame
    # sits clear of the nose, temples curve in over the ears.
    eye=np.vstack([v['p'] for key,v,r,f in base if key=='IrisGlass'])
    head=next(v['p'] for key,v,r,f in base if key.startswith('Portraiture'))
    p=eye[eye[:,1]>.0]
    x=p[:,0].max()
    y,z=np.median(p,0)[1:]
    nose=head[np.abs(head[:,2]-z)<.005,0].max()
    ear=head[np.argmax(head[:,1])]
    halfwidth=max(.0664,abs(ear[1])-.015) 
    classic=k==0
    rx,rz=((.0264,.0172) if classic else (.0272,.0208))
    depth=.00133 if classic else .00243
    framecol='947552' if classic else '351d16'
    accent=brass if classic else 'ae8551'
    front=max(nose+.0037,x+.0214)
    # Both the wire and the curved lens meet at the same rebate.
    def rim(t,side,scale=1.):
        g=spow(np.cos(t),.68 if classic else .756)
        v=spow(np.sin(t),.69 if classic else .771)
        centre=abs(y)+.00166
        X0=front-.00192-.00315*scale*scale-(.0044*scale)*g+.00261*v*scale
        Y0=side*(centre+rx*g*scale*(1.+.066*v))
        Z0=z-.0029+rz*v*scale+.0014*g*scale
        return np.stack([X0,Y0,Z0],axis=-1)
    for side in (-1,1):
        sample=samples(44 if high else 22)
        points=rim(sample,side)
        m.pipe(G if classic else E,points,depth,framecol,9 if high else 5,closed=True)
        if high and not classic:
            m.pipe(E,rim(np.linspace(.0,pi,28),side)+Z*.00121,.00194,framecol,7)
            m.pipe(G,rim(np.linspace(.021,pi-.052,28),side)+X*.00188+Z*.0017,.000276,accent,4)
        if high:
            t,q=np.meshgrid(sample,np.linspace(.006,.988,7))
            shape=rim(t,side,q)
            m.grid(V,shape,'eff6fd' if classic else 'e2edef',n=unit((shape-vec(front-.079,side*y,z))*[1.,.621,.533]),flip=side<0)
        outside=points[0]+Z*.006
        start=vec(outside[0]-.005,side*(abs(outside[1])+.003),outside[2])
        end=vec(ear[0]-.014,side*(abs(ear[1])-.012),ear[2]-.012)
        mid=vec(max(ear[0]+.041,.072),side*halfwidth,z+.006)
        hook=curve([outside,start,vec(start[0]-.037,side*halfwidth,z+.005),mid,
               vec(ear[0]+.015,ear[1]*side*.855,ear[2]+.019),vec(ear[0]-.004,ear[1]*side*.847,ear[2]+.011),end],26 if high else 9)
        m.pipe(G if classic else E,hook,.001244 if classic else .00271,framecol,n=7 if high else 5)
        m.box(G,start,(.007,.0027,.0043),accent)
        if high:
            m.pipe(E,hook[-9:],.00242,dark,n=7,caps=True)
            m.disc(G,start+side*Y*.0017,.000972,steel,Y*side,9)
            if not classic:
                for d in (0.,.0034):
                    m.disc(G,outside+vec(.0034,-side*.001,d),.00078,accent,X,8)
            pad=rim(np.array([pi+.289]),side)[0]
            m.tube(G,pad,pad-X*.0081,.00096,accent,7)
            m.ball(R,pad-X*.0085,(.0034,.0018,.0054),'c6ad87',n=8,v=5)
        m.pipe(E,[points[0],outside],.00163,framecol,6)
    ends=[rim(np.array([pi-.287]),side)[0] for side in (-1.,1.)]
    bridge=curve([ends[0],vec(front+.001,-.004,z+.006),vec(front+.001,.004,z+.006),ends[1]],13)
    m.pipe(G if classic else E,bridge,.00121 if classic else .00271,accent if classic else framecol,n=8)
    if classic:m.pipe(G,bridge+Z*.005,.000641,accent,n=7)

def finishing(k,name,lod,items,garments):
    from Visage import eyelids
    current=eyelids(readskin(k,items,name),k,lod)
    current=shawl(garments,removeold(current,k),k,lod==0)
    current+=addons(garments,k,lod==0)
    if k in [0,6]:
        glass=Mesh('Eyewear')
        eyewear(glass,k,items,lod==0)
        current+=define(glass,garments[0][2][0,12:14],True)
    return current

class Pattern:
    # Probe the freshly tailored panels without including arms, props,
    # head or inner skin. A projected seam must follow its own panel.
    def __init__(self,panels,h):
        self.h=h;vertices=[];tri=[];start=0
        for key,v,r,f in panels:
            t=f.reshape(-1,3)
            ok=(r[:,0]<.52)&(v['p'][:,2]>h-.739)
            tri.append(t[ok[t].all(1)]+start);vertices.append(v['p']);start+=len(v)
        self.scene=rtc.EmbreeScene()
        self.buffer=TriangleMesh(self.scene,np.float32(np.vstack(vertices)),np.int32(np.vstack(tri)))
    def touch(self,P,D,maxdist=.467):
        d=unit(np.broadcast_to(D,P.shape))
        start=P+maxdist*d
        hit=self.scene.run(np.float32(start),np.float32(-d),output=1)
        ok=(hit['geomID']>=0)&(hit['tfar']<maxdist+.171)
        offset=np.where(ok,maxdist-hit['tfar'],0.)
        out=P+offset[:,None]*d
        return out,ok
    def front(self,y,z,side=1.,pad=.003):
        y,z=np.broadcast_arrays(y,z)
        p=np.stack([np.zeros_like(y),y,z],axis=-1)
        shape=p.shape
        q,ok=self.touch(p.reshape(-1,3),side*X)
        if not np.all(ok) and ok.any():
            ids=np.arange(len(q))
            q[:,0]=np.interp(ids,ids[ok],q[ok,0])
        return (q+X*side*pad).reshape(shape)
    def loop(self,y,slope=.0,shift=.0,cross=False):
        # Intersection of a sloped strap plane with the torso. This curve
        # starts in front and ends at the back. Grading covers both edges.
        t=np.linspace(-.824,pi+.756,147)
        h=self.h
        mid=h-.376
        centre=vec(.006,y-.218*slope,mid)
        direction=np.stack([np.cos(t),np.zeros_like(t),np.sin(t)],axis=-1)
        d=direction.copy();d[:,1]=slope*direction[:,2]+shift*direction[:,0]
        a,b,c=unit(vec(-shift,1.,-slope))
        plane=vec(a,b,c)
        origin=np.tile(centre,(len(t),1))
        if cross:
            # The front passes near the centre closure. The rear approaches
            # the outside hip. Blend the two strap planes at the shoulder.
            part=smooth((t-pi/2+.19)/.47)
            origin[:,1]=y-.273*(slope+.318*part)
            d[:,1]=direction[:,2]*(slope+.318*part)+direction[:,0]*shift
        contact=self.touch(origin,d)
        middle,valid=contact
        height=np.sum((middle-origin)*direction,axis=1)
        for side in [-.012,.012]:
            edge,ok=self.touch(origin+plane*side,d)
            dist0=np.sum((edge-origin-plane*side)*direction,axis=1)
            height=np.maximum(height,np.where(ok,dist0,0.))
        # A taut strap bridges small hollows between seams, preserving a
        # consistent clearance from the outer envelope of the shoulders.
        extent=np.maximum.reduce([np.interp(t,t[valid],height[valid]),gaussian_filter1d(height,2.81)])
        extent=gaussian_filter1d(extent,.973)
        line=origin+d*(extent[:,None]+.0047)
        return line
def band(m,line,wide,tint0,high=True,texture=C,metal=brass):
    # Parallel-transport the ribbon to avoid sudden twists at the shoulder.
    if not high:line=np.vstack([line[::4],line[-1]]) if len(line)%4!=1 else line[::4]
    T=unit(np.gradient(line,axis=0))
    direction=unit(np.cross(T,np.tile(vec(-.037,1.,-.311),(len(T),1))))
    B=unit(np.cross(direction,T))
    # Front rises along +Z. Normal is outward (+X).
    N=-direction
    total=np.r_[0.,np.cumsum(dist(np.diff(line,axis=0)))]
    ext=wide*.5*B
    paths=np.stack([line-ext,line+N*.001,line+ext])
    for side in (-1,1):
        p=line+side*ext
        m.pipe(texture,p,.00151 if high else .002,tone(tint0,.682),n=5 if high else 3)
        if high:m.pipe(H,line+.766*side*ext+N*.0015,.000435,tone(tint0,1.682),n=4)
    m.grid(texture,paths,tint0,texgrid(total,[.0,wide*.5,wide]),n=np.broadcast_to(N,paths.shape),flip=True)
    if high:
        j=int(len(line)*.238)
        centre=line[j]+N[j]*.0031;u,v=B[j],T[j]
        for d in [-1.,1.]:
            m.tube(G,centre+u*d*(wide*.51)-v*.011,centre+u*d*(wide*.51)+v*.011,.0021,metal,9)
            m.tube(G,centre+v*d*.011-u*wide*.51,centre+v*d*.011+u*wide*.51,.00198,metal,9)
        m.tube(G,centre-u*wide*.52,centre+u*wide*.52,.00174,metal,9)
def purse(m,P,k,high):
    h=P.h
    saddle=k==0
    hue='593825' if saddle else '9a4931'
    width=.197 if saddle else .152
    height=.165 if saddle else .132
    thickness=.068 if saddle else .056
    centre=vec(.202,-.063,h-.643) if saddle else vec(.160,-.062,h-.643)
    angle=-14. if saddle else -19.
    latch='caa366' if saddle else 'e5c985'
    sid=.47*width
    D=.5*thickness;M=.5*height
    with m.at(centre,angle):
        p1=m.point(vec(.0,sid,M+.006))
        p2=m.point(vec(.0,-sid,M+.006))
        m.bevel(C,O,(thickness,width,height),.017,hue,steps=3 if high else 1)
        # Separate bellows and folded flap with working hardware.
        for j in (-1.,1.):
            m.hoop(G,(.0,sid*j,M+.006),.01,.00179,latch,X,16 if high else 8,6 if high else 3)
            m.box(C,(.0,sid*j,M-.012),(.022,.012,.039),tone(hue,.768))
            if high:
                m.bevel(C,(.0,j*width*.476,-.006),(thickness*.764,.015,height-.012),.006,tone(hue,.893),steps=2)
                m.pipe(C,curve([(-.031,sid*j,M-.009),(-.031,sid*j,-M+.017),(.0,sid*j,-M+.003),(.03,sid*j,-M+.017),(.031,sid*j,M-.009)],29),.0025,tone(hue,.674),n=6)
        flap=M*.089
        m.bevel(C,(D-.003,0,(M+flap)*.5),(.021,width+.007,M-flap+.007),.009,tone(hue,1.08),steps=3 if high else 1)
        if high:
            line=curve([(D+.007,-sid,M-.009),(D+.008,-sid,flap+.012),(D+.008,-sid+.025,flap+.001),(D+.008,sid-.025,flap+.001),(D+.008,sid,flap+.012),(D+.007,sid,M-.009)],48)
            m.pipe(C,line,.00114,tone(hue,.724),n=5)
            m.pipe(H,line+vec(.001,0,.003),.000501,tone(hue,1.714),n=4)
            for j in [-1.,1.]:
                m.tube(G,[D+.007,sid*.85*j,M-.014],[D+.010,sid*.85*j,M-.014],.00327,latch,n=11)
        m.bevel(G,(D+.008,.0,.0),(.008,.037,.026),.0036,latch,steps=2)
        m.bevel(E,(D+.013,.0,.0),(.004,.022,.013),.0019,tone(hue,.492))
        m.box(G,(D+.016,0,.001),(.006,.011,.004),latch)
    mid=P.loop(.122,.268,.044,True)
    # Trim the lower part just above the attachment before hanging the ends.
    mid=mid[(mid[:,2]>p1[2]+.067)]
    a,b=mid[0],mid[-1]
    t=curve([p1+Z*.006,p1+Z*.015,lerp(p1,a,.47)+X*.003,a],19)
    x=.003 if saddle else -.002
    u=curve([b,vec(b[0]+.006,b[1]-.021,b[2]-.022),vec(-.067,-.145+x,h-.515),vec(.013,-.187+x,h-.532),
             vec(.096,-.177+x,h-.536),p2+vec(-.011,-.005,.024),p2+Z*.009],47)
    band(m,np.vstack([t[:-1],mid,u[1:]]),.029 if saddle else .022,hue,high)
def bookbag(m,P,k,high):
    h=P.h
    tone0='39423a';leather='6d432a'
    with m.at([-.183,0,h-.398],r=(0,-3.,0)):
        m.bevel(H,O,(.168,.298,.399),.062,tone0,steps=5 if high else 2)
        m.bevel(C,(0.,0.,-.179),(.174,.299,.09),.038,leather,steps=3 if high else 1)
        m.bevel(H,(-.086,.0,-.051),(.068,.248,.197),.027,'515948',steps=4 if high else 2)
        m.pipe(C,curve([(-.11,-.104,.019),(-.121,-.081,.041),(-.121,.079,.041),(-.11,.104,.019)],24),.004,'372922',n=7)
        m.bevel(C,(-.119,-.061,-.029),(.007,.059,.03),.003,leather)
        m.pipe(H,curve([(-.019,-.044,.186),(-.022,-.039,.229),(-.023,.04,.229),(-.02,.047,.186)],24),.009,'393a31',7)
        if high:
            m.box(G,(-.122,.091,.024),(.008,.009,.037),steel,(0.,0.,-19.))
            for side in [-1,1]:
                path=curve([(-.022,side*.146,-.16),(-.022,side*.146,.135),(-.022,side*.129,.182),(-.022,.04*side,.198),(-.022,0.,.198)],33)
                m.pipe(C,path,.005,'232627',8)
                m.pipe(H,path+X*.007,.00182,'7a7e66',6)
                m.bevel(C,(.019,.146*side,-.106),(.116,.031,.146),.013,'6e604b')
    for side in (-1.,1.):
        path=P.loop(.122*side,-.157*side,.008)
        start=path[0]
        tail=curve([vec(-.158,side*.13,h-.582),vec(.0,side*.199,h-.542),start],20)
        end=curve([path[-1],vec(-.155,.123*side,h-.522)],9)
        band(m,np.vstack([tail[:-1],path,end[1:]]),.047,'363932',high,H,steel)


blouses=(0,1,2,5,8,10)
coats=(3,4,7,11)
def fixings(m,P,k,high):
    from Dressmaker import looks
    _,_,hue,_,under,trim,*_=looks[k]
    start=P.h-.214
    end=P.h-.565
    warm='e7d9be'
    edge=mix(tone(trim,.914),hue,.51)
    thread=tone(hue,1.342)
    def stitch(y,z,w=.00081,col=edge,depth=.0022):
        line=P.front(y,z,pad=depth)
        m.pipe(H,line,w,col,n=5 if high else 3)
        return line
    def shell(y,z,r,col,pearl=True,base=.0034):
        a=P.front(y,z,pad=base)
        normal=unit(np.cross(P.front(y+.002,z)-P.front(y-.002,z),P.front(y,z+.002)-P.front(y,z-.002)))
        p0=a-normal*.0026
        p1=a+normal*.0012
        m.tube(H,p0,a,r*1.106,tone(hue,.513),n=11 if high else 6)
        m.tube(R if pearl else E,a-normal*.0012,p1,r,col,n=14 if high else 7)
        if not high:return
        m.hoop(R if pearl else G,p1,r*.869,.000608,tone(col,1.09),normal,n=13,sides=5)
        for j in (-1.,1.):m.disc(E,p1+normal*.000224+j*.343*r*Z,r*.185,'39281d',normal=normal,n=7)
        m.tube(H,p1+normal*.00036-Z*.31*r,p1+normal*.00036+Z*.31*r,.000538,under,n=5)
        m.tube(H,a-Y*r*1.29-normal*.0018,a+Y*r*1.29-normal*.0018,.000669,tone(trim,.86),n=4)
    if k in blouses:
        collar=.0 if k not in (2,10) else -.057
        front=np.linspace(end,start+collar,79 if high else 22)
        zinc=k in [8,10]
        if k==8:
            # Half zip with a folded tab, short seams either side.
            track=np.linspace(P.h-.376,P.h-.195,47)
            line=stitch(.0,track,.0037,'3a413b',.0032)
            for sign in [-1.,1.]:stitch(sign*.006,track,.00147,'273734')
            if high:
                for j,a in enumerate(line):
                    m.tube(E,a+X*.0031,a+vec(.0031,.0036*(-1)**j,0.),.00113,'aeaea8',n=5)
            pt=line[-1]
            m.bevel(G,pt+X*.004,(.006,.011,.009),.00191,steel)
            m.box(C,pt+vec(.009,.003,-.011),(.005,.009,.027),'5d402a',(0.,.0,11.))
        else:
            for sign in [-1.,1.]:
                stitch(sign*.0127,front,.000827 if sign<0. else .000531,edge)
                if high:stitch(sign*.0109,front,.000491,thread)
            col={0:'bca380',1:'f5dbb3',2:'485367',5:'cca875',10:'6b472d'}[k]
            for j,z in enumerate(np.linspace(end+.026,start+collar-.012,6 if k==1 else 5)):
                if P.front(.0,z)[0]<.072:continue
                shell(.0,z,.00582 if k==1 else .00658,col,not zinc)
        if k in (0,2,10):
            for side in ([1.,-1.] if k==10 else [-1.]):
                y=side*(.088 if k==0 else .092)
                z=P.h-.288
                # Sloped pocket perimeter, rolled top and parallel stitches.
                shape=curve([(-.052,z),(-.052,z-.113),(-.039,z-.125),(.0,z-.135),(.04,z-.123),(.052,z-.115),(.052,z)],49 if high else 18)
                stitch(shape[:,0]+y,shape[:,1],.000881)
                ys=np.linspace(-.052,.052,31 if high else 11)
                stitch(y+ys,z,.00181,mix(trim,hue,.32),.0031)
                if high:
                    stitch(y+ys,z-.012,.000499,edge)
                    stitch(y+.968*shape[:,0],z+.969*(shape[:,1]-z),.000413,thread)
                if k==10:
                    stitch(ys+y,z-.032+.008*(ys/.052)**2,.00141)
                    shell(y,z-.019,.00567,'866045',False)
                if k==0 and high:
                    # A dark green fountain pen clipped to the pocket.
                    y+=.029
                    z0=np.linspace(z-.005,z+.037,13)
                    line=P.front(y,z0,pad=.004)
                    m.pipe(E,line,.0041,'123236',n=8)
                    m.hoop(G,line[-2],.004,.000669,brass,Z,n=9,sides=4)
                    clip=P.front(y,np.linspace(z-.013,z+.027,15),pad=.009)
                    m.pipe(G,clip,.00123,brass,n=6)
    if k in coats:
        # Narrow folded tape inside the snap fastening placket.
        side={3:-1.,4:1.,7:1.,11:-1.}[k]
        pitch={3:.067,4:.087,7:.086,11:.069}[k]
        for j in range(5):
            z=start-.042-j*pitch
            y=side*np.interp(j,[0.,1.,4.],[.051,.044,.038])
            if P.front(y,z)[0]<.062:continue
            shell(y,z,.00792 if k in [4,7] else .00641,'a77b4e' if k==4 else 'b49870',False)
        if k==11:
            # Bar tack and a tiny woven sun over the breast pocket.
            y=.107;z=P.h-.267
            m.ball(G,P.front(y,z,pad=.005),(.0017,.0052,.0052),brass,n=8,v=5)
            for t in samples(9)[:-1]:
                width=np.linspace(.0067,.0127,4)
                stitch(y+width*cos(t),z+width*sin(t),.000922,'bd7948',.0031)
def addons(garments,k,high):
    if k not in blouses+coats:return []
    m=Mesh('Trims')
    pivot=garments[0][2][0,12:14]
    fit=Pattern(garments,pivot[1]*.01)
    if k in (0,1,8):
        (bookbag if k==8 else purse)(m,fit,k,high)
    if high:fixings(m,fit,k,high)
    return define(m,pivot)
def removeold(items,k):
    return [s for s in items if s[0] not in (C,G,H)] if k in blouses else items


def shawl(garments,items,k,high):
    # Let the front ends rest near the shirt while preserving the ridges
    # formed at the shoulder. The lining and all stitches share the field.
    if k not in (3,7,9):return items
    from scipy.ndimage import gaussian_filter,maximum_filter
    from scipy.interpolate import RegularGridInterpolator
    pivot=garments[0][2][0,12:14]
    P=Pattern(garments,pivot[1]*.01)
    y=np.linspace(-.205,.205,117)
    z=np.linspace(P.h-.606,P.h-.092,128)
    table=P.front(y[None,:],z[:,None],pad=.0)[:,:,0]
    table=gaussian_filter(np.maximum(table,maximum_filter(table,(6,4))-.006),(3.173,2.1))
    layer=RegularGridInterpolator((z,y),table,bounds_error=False,fill_value=.116)
    out=[]
    for name,v,r,f in items:
        if name not in (H,'Termeh','Pashmina'):
            out.append((name,v,r,f))
            continue
        v=v.copy()
        q=arr(v['p'])
        x,y,z=q.T
        drop=P.h-z
        floor=layer(np.stack([z,y],-1))
        mask=smooth((drop-.171)/.209)*smooth((.173-abs(y))/.073)*smooth((x-.095)/.061)
        if k==7:mask*=.786
        gap=x-floor
        # Reduce air space over the abdomen as the fabric turns downward.
        # A slight outward curl remains along the rolled edges.
        press=.628 if k==3 else .814
        ridge=.0053+.0026*np.sin(y*106.+16.*drop+.48*k)+.00142*np.cos(y*173.-29.*drop)
        shift=(np.maximum(.0,gap-ridge)*press-np.maximum(.0,ridge-gap))*mask
        q[:,0]-=shift
        q[:,1]+=mask*(.0039*np.sin(22.*drop-.821*k)+.0053*np.sin(y*63.+3.2*drop))
        q[:,2]-=(.0125 if k==3 else .0165)*mask
        v['p']=q
        if name!='Tailor':
            from Dressmaker import normals3
            n=normals3(q,f.reshape(-1,3))
            sign=np.where((n*v['n']).sum(1)>.0,1.,-1.)
            v['n']=unit(lerp(arr(v['n']),n*sign[:,None],mask[:,None]))
            depth=1.-mask*.14
            v['c'][:,:3]=np.uint8(depth[:,None]*v['c'][:,:3])
        out.append((name,v,r,f))
    # Small knotted silk tassels. Vary length and bend in millimetres.
    if k in (3,9) and high:
        m=Mesh('Tassels')
        v=next(s[1] for s in out if s[0]=='Pashmina')
        panel=v['p'][:19532].reshape(76,257,3)
        under,shine=('9b3330','d2966b') if k==3 else ('1b666f','a9c8b3')
        for j in [0,-1]:
            end=panel[:,j]
            for t in range(1,26):
                a=lerp(end[t],end[t-1],.34)
                if abs(a[1])>.159:continue
                d0=.0143+.00423*sin(t*9.791+1.431*j)
                tip=a+vec(-.0003,.00213*cos(t*1.731),-d0)
                stem=lerp(a,tip,.21)
                m.ball(H,stem,(.00124,.00157,.00167),shine,n=6,v=4)
                m.tube(H,a,stem,.000752,under,n=4)
                m.tube(H,stem,tip,.00102,under,n=6,r2=.000529)
                m.tube(H,stem,tip+vec(.0012,.0014,-.000721),.000602,shine,n=5,r2=.000329)
        out+=define(m,pivot)
    return out
