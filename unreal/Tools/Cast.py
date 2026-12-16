"""Clothed adult character assembly and GPU walk rig baking.
All adapted source topology is CC0 MakeHuman. See Art/Cast/credits.json.
Pivot is on the ground between the ankles. The cooked meshes contain only
visible surfaces. Rig geometry is in centimetres, rest geometry in metres.
"""
from Form import *
from scipy.spatial.transform import Rotation
import re,sys
base=art/'Cast'/'Core';lib=art/'Cast'/'Library'
@lru_cache(None)
def obj(f):
    verts=[];st=[];index=[];grp=None
    for line in f.read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('g '):grp=line.strip()[2:]
        if line.startswith('v '):verts.append([float(x) for x in line.split()[1:4]])
        if line.startswith('vt '):
            u,v=map(float,line.split()[1:3]);st.append([u,1-v])
        if line.startswith('f ') and (f.name!='base.obj' or grp=='body'):
            tri=[tuple(int(v)-1 for v in corner.split('/')[:2]) for corner in line.split()[1:]]
            for i in range(1,len(tri)-1):index.append([tri[0],tri[i+1],tri[i]])
    return arr(verts),arr(st),np.array(index,dtype=np.int32)
V,UV,F=obj(base/'base.obj')
@lru_cache(None)
def target(shape):
    t=np.zeros_like(V)
    for line in (base/(shape+'.target')).read_text().splitlines():
        a=line.strip().split()
        if a and a[0].isdigit():t[int(a[0])]=[float(j) for j in a[1:4]]
    return t
def shaped(sex,age=.0,a=.2,b=.08):
    return V+sum(p*target(ancestry+'-'+sex+'-'+era) for p,ancestry,era in [(1.-age-a-b,'caucasian','young'),(age,'caucasian','old'),(a,'asian','young'),(b,'african','young')])
# L side, R side, free body & head
joints=json.loads((base/'default.mhskel').read_text())['joints']
weights=json.loads((base/'default_weights.mhw').read_text())['weights']
BW=np.zeros((len(V),14))
for name,ww in weights.items():
    side=0 if name.endswith('.L') else 6
    if name.startswith('upperarm'):ix=side
    elif name.startswith('lowerarm'):ix=side+1
    elif name.startswith(('wrist','metacarpal','finger')):ix=side+2
    elif name.startswith('upperleg'):ix=side+3
    elif name.startswith('lowerleg'):ix=side+4
    elif name.startswith(('foot','toe')):ix=side+5
    elif name.startswith(('eye','head','jaw','levator','oculi','orbicular','oris','risorius','special','tongue','neck03')):ix=13
    else:ix=12
    w=arr(ww)
    BW[w[:,0].astype(int),ix]+=w[:,1]
BW/=np.maximum(1.e-9,BW.sum(1)[:,None])
def influence(*prefix):
    r=np.zeros(len(V))
    for k,ww in weights.items():
        if k.startswith(prefix):
            a=arr(ww);r[a[:,0].astype(int)]+=a[:,1]
    return partfit(r)
def expression(pos,mask):
    # Relax the corners and widen the smile gently across both cheeks.
    out=pos.copy()
    lip=influence('oris03','oris07','levator05')
    curve=np.abs(pos[:,1])
    smile=(lip*.0036+influence('risorius03')*.0017)*np.clip((curve-.007)/.01,0.,1.)
    out[:,2]+=smile
    out[:,1]+=.48*smile*np.sign(pos[:,1])
    return out
def game(q):return np.asarray(q)[...,[2,0,1]]*np.array([.1,-.1,.1])
def axisrot2(a,b):
    n=unit(a);m=unit(b)
    w=np.cross(n,m)
    return Rotation.from_rotvec(unit(w)*atan2(dist(w),np.dot(n,m))).as_matrix()
@lru_cache(None)
def garment(folder,key):
    p=lib/folder/key
    maps=[];offsets=[];edges=[];delete=[];mode=0
    for line in (p/(key+'.mhclo')).read_text().splitlines():
        ss=line.split()
        if not ss or ss[0].startswith('#'):continue
        if ss[0].endswith('_scale'):
            edges.append(('xyz'.index(ss[0][0]),int(ss[1]),int(ss[2]),float(ss[3])))
        elif ss[0]=='verts':mode=1
        elif ss[0]=='delete_verts':mode=2
        elif ss[0]=='obj_file':mesh=p/ss[1]
        elif mode==1 and ss[0].isdigit():
            if len(ss)==1:maps.append([int(ss[0]),0,0,1,0,0,0,0,0])
            else:maps.append([float(x) for x in ss[:9]])
        elif mode==2:delete.extend(ss)
    drop=np.zeros(len(V),bool)
    for i,tok in enumerate(delete):
        if tok=='-':drop[int(delete[i-1]):int(delete[i+1])+1]=True
        else:drop[int(tok)]=True
    m=arr(maps)
    ov,uv,tri=obj(mesh)
    assert len(m)==len(ov),(key,len(m),len(ov))
    return edges,m[:,:3].astype(int),m[:,3:6],m[:,6:],drop,uv,tri
def dress(body,folder,key):
    edges,id,w,off,drop,uv,tri=garment(folder,key)
    scale=np.ones(3)
    for ax,a,b,s in edges:scale[ax]=abs(body[a,ax]-body[b,ax])/s
    pos=np.einsum('ijk,ij->ik',body[id],w)+off*scale
    skin=np.maximum(0,np.einsum('ijk,ij->ik',BW[id],w))
    skin/=np.maximum(skin.sum(1)[:,None],1.e-7)
    return game(pos),skin,drop,uv,tri
def partfit(q):return np.maximum(0.,np.minimum(q,1.))
class Body:
    def __init__(self,gender,age=.0,a=.12,b=.08,posture='stand',height=1.74):
        self.v=shaped(gender,age,a,b);self.posture=posture;self.h=height
        self.p=game(self.v);self.gender=gender;self.age=age
        self.hide=np.zeros(len(V),bool)
        self.parts=[];self.pivots=[];self.transforms=[]
        for ix,sgn in enumerate((-1,1)):
            def pivot(bone):return self.p[joints[bone+('.R' if ix else '.L')+'____head']].mean(0)
            ua,la,wr,hip,knee,ank=[pivot(n) for n in ['upperarm01','lowerarm01','wrist','upperleg01','lowerleg01','foot']]
            # The wrist inherits the forearm reference. No twist is introduced at the seam.
            seat=posture in ('seat','drive')
            def chain(a,b,c,dir1,dir2):
                r=axisrot2(b-a,dir1);newb=a+r@(b-a)
                t=axisrot2(r@(c-b),dir2)@r;newc=newb+t@(c-b)
                self.transforms.extend([(a,r,a),(b,t,newb),(c,t,newc)])
                self.pivots.extend([a,newb,newc])
            if posture=='drive':
                chain(ua,la,wr,[.53,.109*sgn,-1.],[1.,-.082*sgn,-.049])
            else:
                chain(ua,la,wr,[.15 if seat else -.09,.215*sgn,-1.],[.85 if seat else .24,.045*sgn,-.45 if seat else -1.])
            chain(hip,knee,ank,[1.,.013*sgn,-.06] if seat else [.064,.025*sgn,-1.],[.08 if seat else -.057,.035*sgn,-1.])
            # Restore shoes to a level stance.
            self.transforms[-1]=(ank,I3,self.pivots[-1])
        self.pivots=arr(self.pivots)
        self.head=self.p[joints['head____head']].mean(0)
        self.scale=1.
        self.offset=O
    def rest(self,v,w):
        po=v*w[:,12:].sum(1)[:,None]
        for i,(o,r,t) in enumerate(self.transforms):po+=((v-o)@r.T+t)*w[:,i,None]
        return po
    def wear(self,folder,key,label,color=W):
        q,w,drop,st,ff=dress(self.v,folder,key)
        if folder=='clothes':self.hide|=drop
        if folder=='hair' or folder=='eyebrows' or folder=='eyes':
            w*=0;w[:,13]=1.
        pos=self.rest(q,w)
        if callable(color):
            # The jacket, blouse, and jeans are separate patterns in the garment.
            import trimesh
            if key!='male_casualsuit01':
                src=obj(lib/'clothes'/key/(key+'.obj'))[0]
                groups=trimesh.graph.connected_components(trimesh.geometry.faces_to_edges(ff[:,:,0]),min_len=1)
                cm=color(np.array([[0,0,-1.],[0,0,3.]]))
                swatch=np.tile(cm[1],(len(pos),1))
                for group in groups:
                    if src[group,1].max()<3.7:swatch[group]=cm[0]
                    elif key=='male_casualsuit05' and len(group)<430:swatch[group]=tint('e7e7da09')
                color=swatch
            else:
                p0,p1=color(np.array([[0,0,-1.],[0,0,3.]]))
                isshirt=(q[:,2]>.161)|((w[:,:3]+w[:,6:9]).sum(1)>.02)
                color=mix(p0,p1,isshirt)
        if folder=='hair' and key in ('short03','bob01'):
            left=self.p[joints['eye.L____head']].mean(0)
            frontal=smooth((pos[:,0]-left[0]+.063)/.064)
            trim=smooth((left[2]+.094-pos[:,2])/.114)
            pos[:,2]+=(.038 if key=='short03' else .064)*frontal*trim
        if key.startswith('shoes'):
            a=smooth((pos[:,2]-self.pivots[5,2]-.024)/.104)
            ankle=self.pivots[np.where(pos[:,1]>0.,11,5)]
            pos[:,0]=lerp(pos[:,0],ankle[:,0],.4*a)
            pos[:,1]=lerp(pos[:,1],ankle[:,1],.24*a)
        self.parts.append((label,pos,w,st,ff,color))
    def face(self,tone):
        upper=(BW[:,0:3]+BW[:,6:9]).sum(1)
        lower=(BW[:,4:6]+BW[:,10:12]).sum(1)
        allowed=(self.p[:,2]>.46)|(upper>.08)|((lower>.1)&(self.p[:,2]<-.15))
        neck=(self.p[:,2]>.53)&(abs(self.p[:,1])<.1)
        ff=F[((~self.hide|neck)&allowed)[F[:,:,0]].all(1)]
        label=('Adult' if self.age>.22 else 'Young')+self.gender
        rest=expression(self.rest(self.p,BW),ff)
        self.relax(rest)
        self.parts.append((label,rest,BW,UV,ff,tone))
    def relax(self,rest):
        # Per-phalanx rotations about the measured knuckles. The end of each
        # transformed segment locates the following joint. No scaling of skin
        # or shortening the fingers to suggest a curl. Transfer the weighted
        # displacements in the same frame as the posed wrist and the sleeves.
        delta=np.zeros_like(rest)
        for side,letter in enumerate(('L','R')):
            o,r,t=self.transforms[6*side+2]
            def ref(name,suffix='head'):
                c=self.p[joints[name+'.'+letter+'____'+suffix]].mean(0)
                return t+r@(c-o)
            down=unit(ref('finger3-1')-ref('metacarpal2'))
            width=unit(ref('finger2-1')-ref('finger5-1'))
            # Orthogonal basis with palm toward midline.
            inside=unit(np.cross(width,down))*(1.-2.*side)
            width=unit(np.cross(down,inside))*(1.-2.*side)
            for digit in range(1,6):
                prev=ref('finger%d-1'%digit)
                origin=prev
                tr=I3
                # The little finger closes more at rest. These are absolute
                # flexions along each successive segment, in the palm frame.
                flex=[None,None,(13,38,54),(17,45,60),(23,56,73),(27,64,81)][digit]
                if self.posture=='drive' and digit>1:flex=(61+digit,119+digit,167)
                if side==1 and hasattr(self,'grasp') and digit>1:flex=self.grasp[digit]
                for segment in range(1,4):
                    key='finger%d-%d'%(digit,segment)
                    tail=ref(key,'tail')
                    if digit==1:
                        # Thenar eminence and tip of the opposing thumb.
                        goal=([.67,.63,.39],[.38,.48,.79],[.08,.26,.962])[segment-1]
                        if self.posture=='drive':goal=([.52,.83,.19],[.34,.91,.02],[.13,.62,.72])[segment-1]
                        if side==1 and hasattr(self,'grasp'):goal=([.58,.69,.39],[.26,.69,.673],[-.57,.312,.76])[segment-1]
                        target=unit(goal[0]*width+goal[1]*inside+goal[2]*down)
                    else:
                        bend=np.deg2rad(flex[segment-1])
                        spread=np.deg2rad([0,0,10.,1.,-7.,-16.][digit]*(1.32-.29*segment))
                        target=(down*np.cos(spread)+width*np.sin(spread))*np.cos(bend)+inside*np.sin(bend)
                    tr=axisrot2(tail-origin,target)
                    ids,w=arr(weights[key+'.'+letter]).T
                    ids=ids.astype(int)
                    q=rest[ids]
                    delta[ids]+=((q-origin)@tr.T+prev-q)*w[:,None]
                    prev=prev+tr@(tail-origin)
                    origin=tail
        rest+=delta
    def finalize(self,scarf=None):
        lo=min(p[1][:,2].min() for p in self.parts if p[0].startswith('shoes'))
        top=self.rest(self.p,BW)[F[:,:,0],2].max()
        if self.posture in ('seat','drive'):
            span=top-self.pivots[3,2]
            self.scale=(self.h*.473)/span;self.offset=-self.pivots[3]*[1,0,1]
        else:
            self.scale=self.h/(top-lo);self.offset=vec(-self.pivots[5,0],0,-lo)
        self.rig=(self.pivots+self.offset)*self.scale
        self.hp=(self.head+self.offset)*self.scale
        if scarf:self.wrap(scarf)
    def deco(self,m,atHead=False):
        for key,v,f in m.flat():
            pos=v['p']/self.scale-self.offset
            w=np.zeros((len(pos),14));w[:,13 if atHead else 12]=1.
            self.parts.append((key,pos,w,v['uv'],np.stack([f,f],axis=-1),v['c']))
    def wrap(self,color):
        # Soft scarf wound around the collar with short striped ends.
        m=Mesh('Scarf')
        at=self.hp+vec(-.019,0,-.093)
        for j in range(2):
            angles=samples(52)
            rad=.095+j*.014
            centers=at+vec(.003,0,-.025*j)+np.stack([.98*rad*np.cos(angles),rad*np.sin(angles),-.031*np.cos(angles)+.011*np.sin(angles+j*2)],axis=1)
            A0,A1=np.meshgrid(angles,samples(17))
            strip=centers[None,:,:]+np.stack([np.cos(A0)*np.cos(A1),np.sin(A0)*np.cos(A1),np.sin(A1)],axis=-1)*(.023+.004*np.sin(A0*8.+2.*A1)[:,:,None])
            m.grid('Shawl',strip,tone(color,1.+.11*np.sin(4.*A1+A0)))
            m.pipe('Shawl',centers+Z*.023,.0028,'ffce70',n=5,closed=True)
        for i in range(2):
            us,vs=np.meshgrid(np.linspace(-1.,1.,19),np.linspace(0.,1.,65))
            ribbon=at+np.stack([.159+.008*np.cos(6.*us+5*vs)-.063*np.exp(-vs*10.)+.008*np.sin(vs*4.4)+.008*i,
                us*.040+(.065-.025*vs)*(1 if i==1 else -1)-.013*np.sin(vs*6.1)-.02, -.012-vs*(.315+.079*i)+.009*us],axis=-1)
            cc=tone(color,1.+.06*np.cos(8.*us+vs*3.))
            cc[(vs>.93)&(vs<.968)]=tint('ffbf5e')
            cc[(vs>.85)&(vs<.875)]=tint('fff2c9')
            cc[(abs(us)>.95)]=tint('b8d7c5')
            m.grid('Shawl',ribbon,cc)
        self.deco(m)
        studs=Mesh('Gold')
        eye=(self.p[joints['eye.L____head']].mean(0)+self.offset)*self.scale
        for j in [1,-1]:
            studs.hoop('Shawl',(.009+eye[0]-.087,j*.0805,eye[2]-.055),.013,.0025,'f9b83f',X,n=16)
        self.deco(studs,True)
    def section(self,label,pos,w,st,ff,color):
        p=(pos+self.offset)*self.scale
        ix=ff[:,:,0];geo=p[ix];ff=ff[dist(np.cross(geo[:,1]-geo[:,0],geo[:,2]-geo[:,0]))>2e-10]
        norm=normals3(p,ff[:,:,0])
        # Compact split-UV vertices only at the seams of each atlas.
        uu,f=np.unique(ff.reshape(-1,2),axis=0,return_inverse=True)
        pi,ti=uu.T
        v=np.empty(len(pi),dtype=dt)
        v['p']=p[pi];v['n']=norm[pi];v['uv']=st[ti]
        if callable(color):color=color(p)
        cols=tint(color)
        v['c']=cols[pi] if cols.ndim>1 else cols
        rm=w[pi];ww=rm[:,:6]+rm[:,6:12]
        role=ww[:,:3].sum(1)>ww[:,3:].sum(1)
        rig=np.zeros((len(pi),14),dtype='<f4')
        rig[:,0]=ww[:,:3].sum(1);rig[:,1]=ww[:,1:3].sum(1)
        rig[:,2]=ww[:,3:6].sum(1);rig[:,3]=ww[:,4:6].sum(1)
        rig[:,4]=ww[:,5];rig[:,5]=rm[:,13]
        ids=(v['p'][:,1]>0).astype(int)*6+(~role)*3
        for i in range(3):rig[:,6+i*2:8+i*2]=self.rig[ids+i][:,[0,2]]*100
        rig[:,12:14]=self.hp[[0,2]]*100
        # Head vertices don't need leg or arm pivots. Reuse those four channels for blend shapes.
        rig[rig[:,5]>.06,6:12]=0
        if st is UV:
            ok=rig[:,5]>.06
            blink=influence('orbicularis03')-.39*influence('orbicularis04')
            jaw=influence('jaw','oris07','levator05')
            rig[ok,6]=blink[pi][ok]
            rig[ok,7]=jaw[pi][ok]
            rig[ok,8]=influence('oculi')[pi][ok]
        elif label.startswith('eyebrow'):rig[:,8]=.8
        assert np.isfinite(rig).all() and np.isfinite(p).all()
        return label,v,rig,f.ravel().astype('<u4')
    def save(self,name):
        assert self.parts
        b=bytearray(struct.pack('<II',0x34324a54,len(self.parts)))
        tri=0
        for a in self.parts:
            m,v,r,f=self.section(*a)
            b+=struct.pack('<III',len(m),len(v),f.size)+m.encode('ascii')+v.tobytes()+r.tobytes()+f.tobytes()
            tri+=f.size//3
        (cache/(name+'.tj')).write_bytes(b)
        print(name,tri,'tris,',round(self.h,2),'metres, head',np.round(self.hp,2), flush=True)
# Distinct cast. Clothes and personal colours are consistent across all poses.
def make(name,gender='female',age=.02,a=.12,b=.09,outfit='male_casualsuit05',hair='bob01',shoes='shoes01',brow='eyebrow002',skin='ffefe8',cloth=W,dye='483634',feet=W,scarf=None,pose='stand',height=1.74):
    B=Body(gender,age,a,b,pose,height)
    B.wear('clothes',outfit,outfit,cloth)
    B.wear('clothes',shoes,shoes,feet)
    B.wear('eyes','low-poly','Iris')
    B.wear('eyebrows',brow,brow,'63423a')
    B.wear('hair',hair,hair,dye)
    B.face(skin)
    B.finalize(scarf)
    B.save(name)
def fabric(top,bottom='566682',level=1.02):
    return lambda p:mix(bottom+'05',top+'05',smooth((p[:,2]-level)/.022))
def archetypes():
    keys=[
    ('male',.40,.05,.05,'male_casualsuit03','short04','shoes01','eyebrow001','fbd7bf',W,'ded7cb',None,1.76),
    ('female',.05,.27,.08,'male_casualsuit03','bob02','shoes02','eyebrow004','ffe4da',fabric('ff7964','727787',.94),'624337',None,1.71),
    ('male',.18,.17,.12,'male_casualsuit01','short01','shoes03','eyebrow004','e1bfac',fabric('fffce4','474e61',1.04),'a9734d',None,1.82),
    ('female',.12,.08,.10,'male_casualsuit05','bob02','shoes05','eyebrow001','ffd5bc',fabric('2ccbb3','3c465b',.91),'ba7444','ba474a',1.65),
    ('male',.09,.03,.11,'male_casualsuit05','short02','shoes01','eyebrow001','ffdbbb',fabric('cb4d33','727482',1.02),'735249',None,1.77),
    ('female',.06,.12,.035,'male_casualsuit03','ponytail01','shoes04','eyebrow002','fff1e5',fabric('2b63bf'),'cd8a6c',None,1.66),
    ('male',.31,.15,.09,'male_elegantsuit01','short04','shoes03','eyebrow004','f8dbb7',W,'865749',None,1.85),
    ('female',.26,.08,.06,'male_casualsuit05','bob01','shoes01','eyebrow002','ffefee',fabric('b0a9cc','746464',.94),'d89979','eec588',1.71),
    ('male',.025,.21,.10,'male_casualsuit03','short03','shoes02','eyebrow002','ffe4dc',fabric('5faedc','516080',.99),'744836',None,1.74),
    ('female',.18,.12,.10,'male_casualsuit01','ponytail01','shoes04','eyebrow001','ffd8bf',fabric('fffbe2','317897',.96),'806450','af6c90',1.688),
    ('male',.02,.2,.13,'male_casualsuit01','short03','shoes05','eyebrow002','dbb696',W,'765342',None,1.87),
    ('female',.04,.26,.1,'male_casualsuit05','bob02','shoes03','eyebrow004','fbcdbc',fabric('ef8375','675d70',.90),'947654',None,1.67)]
    return keys
def cast():
    for i,(gender,age,a,b,outfit,hair,shoes,brow,skin,cloth,dye,scarf,h) in enumerate(archetypes()):
        make(f'Local{i:02d}',gender,age,a,b,outfit,hair,shoes,brow,skin,cloth,dye,scarf=scarf,height=h)
    m=Mesh('ShoeShadow')
    m.rect('Shadow',vec(0,0,.006),.93,.74,'130f0da4',right=X,up=Y)
    m.save()
if __name__=='__main__':cast()
