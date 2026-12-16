"""Offline groom and lid finishing in the existing neck frame, in centimetres.

The previous detailed expression mesh and authored hairstyle are the input.
No head, body, clothing, teeth, eye, mouth or speech coordinates are refit.
"""
import hashlib,math
import numpy as np
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh
from LalehProof import original,ready,mesh,hair,cards
from Tailor import unpack
from Manes import loadlocks,savelocks
import Form,Locks

def smooth(x):
    y=np.clip(x,0.,1.)
    return y*y*(3.-2.*y)
def length(x):return np.sqrt((x*x).sum(-1))
def bell(x):return np.exp(-(x*x))
def quantiles(a):return np.percentile(a,[2,25,50,75,98]).round(5).tolist()
def neck():return np.loadtxt(original/'Content/Drive/Laleh.scalp')
def local(v):return (v['p']*100.-neck()[:3])/neck()[3]
def lash_channels(v,r):
    # The packed blink remains relative to the original expression rig.
    q=v['p'].copy().reshape(-1,9,2,3).astype(float)*100.
    c=q.mean(2)
    rig=r.reshape(-1,9,2,14)
    code=np.rint(rig[:,:,0,1]*16777216.).astype('i4')
    blink=(np.stack([code>>16,(code>>8)&255,code&255],-1)-128)*(2.403/127.)
    return c,q[:,:,1]-c,rig,blink
def refine_lashes(v,r):
    c,h,rig,blink=lash_channels(v,r)
    rng=np.random.default_rng(307471)
    n=len(c)
    upper=(blink[:,-1,2]-blink[:,0,2])<-.031
    side=np.sign(c[:,0,1])
    y=np.abs(c[:,0,1])
    inner=1.-smooth((y-2.029)/.721)
    outer=smooth((y-4.06)/.536)
    temple=bell((y-3.88)/.457)
    root=c[:,:1]
    u=np.linspace(0.,1.,9)[None,:]
    # Retain each follicle. Secondary lashes are shorter, finer and softer
    # in value. Small groupings of adjacent fibres break up a straight edge.
    guard=rng.random(n)<(.773-.21*inner-.094*outer)
    reach=(.864+.12*temple-.16*inner-.073*outer)*rng.uniform(.877,1.075,n)
    reach*=np.where(guard,1.,rng.uniform(.52,.78,n))
    reach=np.where(upper,reach,.791+.142*rng.random(n))
    width=(.728+.043*temple-.207*inner-.09*outer)*rng.uniform(.799,1.144,n)
    width*=np.where(guard,1.,.637)
    width=np.where(upper,width,.678)
    widths=width[:,None]*(1.-.529*smooth((u-.43)/.565))
    sweep=np.zeros(n)
    curl=np.zeros(n)
    for sign in (-1.,1.):
        ids=np.where(upper&(side==sign))[0]
        # Per-eye groups follow the arc of the upper lid. The lashes never
        # move at the base, including during a full blink.
        centres=[1.89]
        while centres[-1]<4.99:centres.append(centres[-1]+rng.uniform(.095,.217))
        centres=np.array(centres)
        offset=np.abs(y[ids,None]-centres[None,:]).argmin(1)
        sweep[ids]=.621*(centres[offset]-y[ids])+.024*np.sin(centres[offset]*29.9)
        curl[ids]=rng.uniform(-.026,.044,len(centres))[offset]
    sweep+=rng.normal(0.,.016,n)
    curl+=rng.normal(.0,.018,n)
    # Keep a faint, varying curl above the iris and fan out at the temple.
    shoulder=.041*temple-.029*inner+.022
    tip=(c-root)*reach[:,None,None]
    tip[:,:,1]+=side[:,None]*(sweep+.027*temple)[:,None]*u**1.477
    tip[:,:,2]+=(curl+shoulder*upper)[:,None]*u**1.86
    tip[:,:,0]-=.197*(curl+shoulder*upper)[:,None]*u**2.24
    q=root+tip
    h1=h*widths[:,:,None]
    closed=c+blink
    target=closed[:,:1]+(closed-closed[:,:1])*reach[:,None,None]
    target[:,:,1]+=side[:,None]*(sweep+.027*temple)[:,None]*u**1.477
    target[:,:,2]-=.37*upper[:,None]*curl[:,None]*u**1.68
    # Avoid exceeding the existing signed quantization range in a long curl.
    delta=np.clip(target-q,-2.403,2.403)
    q=target-delta
    out=q[:,:,None,:]+np.array([-1.,1.])[None,None,:,None]*h1[:,:,None,:]
    packed=np.rint(128.+delta*127./2.403).clip(1.,255.).astype('i4')
    packed=((packed[:,:,0]<<16)+(packed[:,:,1]<<8)+packed[:,:,2])/16777216.
    v['p']=(out*.01).reshape(-1,3)
    rig[:,:,:,1]=packed[:,:,None]
    # Loosen near-black pigment towards the finer tips.
    colour=v['c'].reshape(n,9,2,4)
    shade=np.where(guard,1.186,1.394)[:,None]+.23*u
    colour[:,:,:,:3]=np.clip(colour[:,:,:,:3]*shade[:,:,None,None]+np.array([2,1,1]),0.,255.)
    q1,h2,_,blink1=lash_channels(v,r)
    pin=float(np.max(length(q1[:,0]-c[:,0])))
    error=float(np.max(length(q1+blink1-target)))
    assert pin<.00004 and error<.0165,(pin,error)
    return dict(follicles=n,upper=int(upper.sum()),full_upper=int((upper&guard).sum()),
        centre_shift_mm=round(pin*10.,6),blink_error_mm=round(error*10.,6),
        before_width_mm=quantiles(length(h[upper,0])*20.),
        after_width_mm=quantiles(length(h2[upper,0])*20.),
        before_length_mm=quantiles(length(c[upper,-1]-c[upper,0])*10.),
        after_length_mm=quantiles(length(q1[upper,-1]-q1[upper,0])*10.))

def head():
    raw,levels=unpack(original/mesh)
    assert len(levels)==1
    changed=0
    for k,v,r,f in levels[0]:
        if k=='Silhouette':
            assert len(v)==7956 and v['uv'][2,0]==.125 and r[0,9]<0
            stats=refine_lashes(v,r)
            changed+=1
    assert changed==1
    (ready/mesh).parent.mkdir(parents=True,exist_ok=True)
    (ready/mesh).write_bytes(raw)
    del raw
    _,source=unpack(original/mesh)
    _,result=unpack(ready/mesh)
    assert len(source[0])==len(result[0])
    for (a,v,r,f),(b,v1,r1,f1) in zip(source[0],result[0]):
        assert a==b and f.tobytes()==f1.tobytes()
        assert np.isfinite(v1['p']).all() and np.isfinite(r1).all()
        if a=='Silhouette':
            assert np.array_equal(r[:,2:],r1[:,2:]) and np.array_equal(r[:,0],r1[:,0])
            assert np.array_equal(v['uv'],v1['uv']) and np.array_equal(v['n'],v1['n'])
        else:
            assert v.tobytes()==v1.tobytes() and r.tobytes()==r1.tobytes(),a
    stats['unchanged_sections']=len(source[0])-1
    return stats

class Scalp:
    def __init__(self):
        _,levels=unpack(original/mesh)
        self.scene=rtc.EmbreeScene()
        self.dress=rtc.EmbreeScene()
        self.cloth=[]
        self.anchor=np.array([-.42,0.,5.26],dtype='f4')
        for name,v,r,f in levels[0]:
            if name in ('Jacket','Tailor','Woven','Thread_Summer','Thread_Jersey'):
                self.cloth.append(TriangleMesh(self.dress,np.float32(local(v)),np.int32(f.reshape(-1,3))))
            if name=='PortraitureLaleh':
                self.body=TriangleMesh(self.scene,np.float32(local(v)),np.int32(f.reshape(-1,3)))
        assert self.body is not None and self.cloth
    def clothing(self,q,sign,first,last):
        mask=(q[:,2]<-6.)&(sign!=0.)
        if not np.any(mask):return
        start=np.float32(q[mask])
        direction=np.zeros_like(start)
        start[:,0]=sign[mask]*45.
        direction[:,0]=-sign[mask]
        hit=self.dress.run(start,direction,output=1)
        sep=45.-hit['tfar']+.331-sign[mask]*q[mask,0]
        correction=np.zeros(len(q))
        correction[mask]=np.where(hit['geomID']<0,0.,np.clip(sep,0.,4.21))
        # Move the neighbouring samples with a raised lock so it flows
        # over a lapel instead of kinking at one isolated stitch.
        for _ in range(3):
            correction=np.maximum(correction,.756*np.maximum(correction[first],correction[last]))
        q[:,0]+=sign*correction*smooth((-q[:,2]-5.0)/3.36)
    def depth(self,p):
        d=np.ascontiguousarray(p-self.anchor,dtype='f4')
        mag=length(d)
        dr=d/np.maximum(.0001,mag[:,None])
        origins=np.tile(self.anchor,(len(d),1))
        hits=self.scene.run(origins,dr,output=1)
        return np.where(hits['geomID']<0,1.,mag-hits['tfar']),dr
    def conform(self,v,q,w):
        # Preserve the existing penetration at the root. Keep modified curve
        # segments level with or outside the authored cranium.
        mask=(v[:,2]>-1.82)&(v[:,0]>-4.81)&(w>.007)&(length(q-v)>.003)
        if not mask.any():return
        origin,_=self.depth(v[mask])
        edited,d=self.depth(q[mask])
        desired=np.minimum(origin,.042*w[mask])
        adjust=np.maximum(0.,desired-edited)
        q[mask]+=d*np.minimum(adjust,1.137)[:,None]


def guide_layers(n,p):
    # Groups come from the temple crossing, not a periodic curve per vertex.
    roots=n.cumsum()-n
    tips=roots+n-1
    end=p[tips,:3]
    head=p[roots,:3]
    frontal=((end[:,0]>7.)&(end[:,2]<-9.))
    station=1.1
    crossing=np.where((p[:-1,2]>station)&(p[1:,2]<=station))[0]
    parent=roots.searchsorted(crossing,'right')-1
    ok=(crossing<tips[parent])&frontal[parent]
    ix=crossing[ok]
    a=p[ix,:3]
    b=p[ix+1,:3]
    xx=np.zeros(len(n))
    xx[parent[ok]]=a[:,0]+(b[:,0]-a[:,0])*(station-a[:,2])/(b[:,2]-a[:,2])
    side=np.sign(end[:,1])
    # A few thin pieces stay loose on the tucked side. Leave more softness
    # around the other cheek, especially in the shorter tier.
    overlap=.052*np.sin(head[:,0]*3.21+head[:,2]*.98)
    ribbon=smooth((xx+overlap-np.where(side<0,4.194,4.81))/.58)
    cross=np.cos(.37*head[:,1]+.57*head[:,0]+.37*end[:,1])
    layer=(.54*np.sin(.72*end[:,0]+.94*end[:,1]+side*1.27)+.46*cross)
    second=np.sin(.71*head[:,2]+.48*head[:,0]+.67*end[:,1])
    # Let one inner tier fall behind her right shoulder. Select a contiguous
    # section by its temple position, keeping the wind and root bindings.
    behind=frontal&(side<0.)&(xx+overlap<1.977)&(end[:,2]<-19.5)
    return frontal,side,ribbon,layer,second,behind

def curl(p,n,frontal,side,ribbon,layer,second,behind,scalp):
    roots=n.cumsum()-n
    owner=np.repeat(np.arange(len(n)),n)
    start=p[roots,:3]
    v=p[:,:3]
    x,y,z=v.T
    grow=smooth(length(v-start[owner])/3.66)
    outer=np.abs(y)
    a,b,k,h,j=[data[owner] for data in (frontal,side,ribbon,layer,second)]
    fore=a*grow
    tucked=(b<0)*fore*(1.-k)
    near=(b>0)*fore*(1.-k)
    fine=k*fore
    q=v.astype(float)
    # A loose, diagonal curve at the part, away from the exposed ear. Let
    # a few of the shorter loops and wisps lift off the denser layer.
    crown=grow*smooth((x+3.42)/6.86)*smooth((z-6.12)/5.43)
    twist=crown*bell((y-.12*x)/5.66)
    q[:,1]+=twist*(.956+.497*np.sin(.28*x-.44*y)+.096*h)
    q[:,2]+=crown*(.158+.356*bell((y-2.4)/3.7)+.109*j)
    q[:,0]+=twist*(.143+.203*bell((x-6.)/4.2))
    # A bank gathered towards the rear. Preserve volume at the ear and let
    # the hair fall forward again beside the gold hoop and clavicle.
    sweep=smooth((10.47-z)/8.31)*smooth((z+11.3)/8.58)
    bank=tucked*sweep
    q[:,0]-=bank*(3.36+.517*h+.283*j)
    q[:,1]+=b*bank*(.383+.102*h+.15*j)
    q[:,2]+=.21*bank
    relief=near*bell((z-.81)/6.91)
    q[:,0]+=relief*(.31+.392*h)
    q[:,1]+=b*relief*(.43+.17*j)
    # Face-framing strands trace a shallow S around the cheek, then turn
    # outward at the jaw. Their roots, length order and tip radii stay fixed.
    cheek=fine*bell((z-3.04)/6.26)
    q[:,0]+=cheek*(1.054+.38*h+.27*j)
    q[:,1]-=b*cheek*(1.319+.137*j+.224*h)
    q[:,1]+=b*fine*(.281+.172*h)*bell((z+7.)/3.62)
    q[:,2]+=.19*cheek
    # Longer curls separate on the shoulder, with a wider gap on the side
    # that was drawn behind the ear. Keep the jacket and necklace free.
    tier=fore*smooth((-z-1.27)/11.86)
    shoulder=tier*bell((z+17.75)/10.68)
    front_edge=smooth((x-8.67)/6.44)
    lobe=tier*(.649*h+.281*j)*(.614+.386*front_edge)
    wave=tier*(.281+.123*np.abs(h))*np.sin(.318*z+b*.843+.591*j)
    q[:,1]+=b*(lobe+wave+.633*shoulder+.52*tucked*shoulder-.876*fine*tier)
    q[:,0]+=tier*(.429+.182*h+.292*j+.223*np.sin(.284*z+b))+.235*shoulder
    # A softer termination at the shorter layers on the collar.
    ends=p[roots+n-1,2][owner]
    u=(np.arange(len(v))-roots[owner])/(n[owner]-1.)
    shorten=smooth((u-.42)/.58)*tier*(1.445+.614*h+.399*j)*smooth((ends+41.)/18.)
    q[:,2]+=shorten
    q[:,0]-=.09*shorten*front_edge
    # Keep the shoulder open on the tucked side. Pull the forward tier into
    # a narrower lock. This eases out over the collar and down to the ends.
    fold=(b<0)*tier
    q[:,1]+=fold*(.371*(outer-9.11)+.31*h-.22*np.sin(z*.31+.2))
    q[:,2]+=fold*1.671*smooth((u-.37)/.63)
    # The gathered inner tier passes behind the ear, over the existing
    # drape on the back, clear of the jacket. Retain individual waves.
    ids=behind[owner]
    if ids.any():
        zz=z[ids]
        hh,jj=h[ids],j[ids]
        current=q[ids]
        weight=smooth((5.86-zz)/8.97)*grow[ids]
        lift=smooth((2.-zz)/15.41)
        rear=np.interp(zz,[-50.,-38.,-28.,-21.,-16.,-13.,-9.,-5.,-1.,3.,7.],[-15.,-14.5,-14.06,-13.7,-12.9,-11.77,-9.06,-6.14,-3.62,-2.2,-1.1])
        flank=np.interp(zz,[-50.,-39.,-28.,-20.,-11.,-5.,0.,4.,7.],[-11.,-11.4,-12.1,-12.8,-12.5,-11.08,-9.96,-9.31,-8.6])
        rear+=(.531*hh+.517*jj+.322*np.sin(.411*zz+hh))*(.535+.644*lift)
        flank+=.386*(10.+y[ids])+.673*jj+.53*hh+.237*np.sin(.386*zz+.69*hh)
        current[:,0]+=weight*(rear-current[:,0])
        current[:,1]+=weight*(flank-current[:,1])
        current[:,2]+=weight*lift*(.537+.782*hh)
        q[ids]=current
    # Back lengths stay draped beneath the same shoulders.
    assert np.isfinite(q).all()
    q[roots]=v[roots]
    # Fair the displacement over neighbours, retaining fine waviness and
    # the existing distribution of lengths on the source curves.
    d=q-v
    first=np.maximum(np.arange(len(v))-1,roots[owner])
    last=np.minimum(np.arange(len(v))+1,roots[owner]+n[owner]-1)
    for _ in range(2):
        d=.549*d+.2255*(d[first]+d[last])
        d[roots]=0.
    q=v+d
    scalp.conform(v,q,grow)
    # Route the inner tier outside the ear, the moving hoop and the drop.
    # The loose tendrils in front of the hoop are left in their own plane.
    ear=smooth((6.65-q[:,2])/2.76)*smooth((q[:,2]+8.44)/2.65)
    ear*=smooth((5.6-q[:,0])/2.08)*smooth((q[:,0]+6.71)/2.99)
    clearance=np.maximum(0.,9.549+.166*h-np.abs(q[:,1]))*ear*fore*(b<0)
    for _ in range(2):clearance=np.maximum(clearance,.623*np.maximum(clearance[first],clearance[last]))
    q[:,1]-=clearance*grow
    scalp.clothing(q,np.where(a,np.where(ids,-1.,1.),0.),first,last)
    q[roots]=v[roots]
    return q

def groom():
    n,uv,p,g=loadlocks(original/hair)
    roots=n.cumsum()-n
    assert len(n)==75005 and len(p)==2243603 and len(uv)==len(n)
    layers=guide_layers(n,p)
    result=p.copy()
    tracker=Scalp()
    z=3200
    for i in range(0,len(n),z):
        tail=min(i+z,len(n))
        ids=slice(roots[i],roots[tail] if tail!=len(n) else None)
        result[ids,:3]=curl(p[ids],n[i:tail],*[a[i:tail] for a in layers],tracker)
    (ready/hair).parent.mkdir(parents=True,exist_ok=True)
    savelocks(ready/hair,n,uv,result,g)
    nn,coords,rev,gg=loadlocks(ready/hair)
    assert np.array_equal(n,nn) and np.array_equal(uv,coords) and np.array_equal(result,rev)
    assert np.isfinite(result).all() and gg==g and np.array_equal(p[:,3],result[:,3])
    assert np.array_equal(result[roots],p[roots])
    def segments(v):
        s=length(np.diff(v[:,:3],axis=0))
        s[roots[1:]-1]=0.
        return s
    src,dst=segments(p),segments(result)
    stretch=np.add.reduceat(dst,roots)/np.maximum(np.add.reduceat(src,roots),.0001)
    offset=length(result[:,:3]-p[:,:3])
    front=layers[0]
    lengths=np.add.reduceat(dst,roots)
    assert np.all(lengths>0.) and np.max(dst)<1.95*np.max(src) and np.max(offset)<38.
    return dict(curves=len(n),front=int(front.sum()),loose=int((front&(layers[2]>.6)).sum()),
                back_tier=int(layers[-1].sum()),
                fixed_root_uv=True,fixed_radii=True,pivot_unchanged=True,
                median_curve_shift_mm=round(float(np.median(np.maximum.reduceat(offset,roots)[front])*10),3),
                original_curve_length_ratio=quantiles(stretch[front]),
                worst_segment_cm=[round(float(x.max()),4) for x in (src,dst)])

def read_cards(path):
    import struct
    raw=path.read_bytes()
    sig,sz=struct.unpack_from('<II',raw,0)
    assert sig==0x34314a54 and sz==1
    nb,nv,nf=struct.unpack_from('<III',raw,8)
    assert raw[20:20+nb]==b'Brushed'
    off=20+nb
    v=np.frombuffer(raw,dtype=Form.dt,count=nv,offset=off)
    f=np.frombuffer(raw,dtype='<u4',count=nf,offset=off+nv*Form.dt.itemsize).reshape(-1,3)
    assert len(raw)==off+nv*Form.dt.itemsize+nf*4
    return v,f

def fallback():
    # Reuse the authored haircut construction. Both read and write paths are
    # private to staging, including the Mesh implementation's own globals.
    target=(ready/cards)
    target.parent.mkdir(parents=True,exist_ok=True)
    # Match the weighted selection to the previous cut. A change to
    # strand length must not reshuffle several thousand fallback strips.
    from types import FunctionType
    n,_,p,_=loadlocks(original/hair)
    a=n.cumsum()-n
    xyz=p[:,:3].astype(float)
    drop=Locks.dist(xyz[a+n-1]-xyz[a])
    def stable_drop(x):
        assert x.shape==(len(drop),3)
        return drop
    oldcache=Form.cache
    try:
        Form.cache=target.parent
        assert Locks.Mesh is Form.Mesh
        env={**Locks.swatch.__globals__,'char':(ready/hair).parent,'dist':stable_drop}
        FunctionType(Locks.swatch.__code__,env)('Laleh')
    finally:
        Form.cache=oldcache
    v,f=read_cards(target)
    v0,f0=read_cards(original/cards)
    assert len(v)==len(v0) and np.array_equal(f,f0)
    assert np.all(f<len(v)) and np.isfinite(v['p']).all() and np.isfinite(v['n']).all()
    assert np.array_equal(v['c'],v0['c']) and np.array_equal(v['uv'],v0['uv'])
    return dict(vertices=len(v),triangles=len(f),fixed_topology=True)


def contact_counts():
    # Count geometric crossings from ear level down. Use line segments,
    # excluding roots and retaining pre-existing contact as a reference.
    _,levels=unpack(original/mesh)
    body=rtc.EmbreeScene()
    kept=[]
    for name,v,r,f in levels[0]:
        if name not in ('PortraitureLaleh','Jacket','Tailor','Woven','Thread_Jersey','Thread_Summer','Earring','Pearl'):continue
        geo=TriangleMesh(body,np.float32(local(v)),np.int32(f.reshape(-1,3)))
        kept.append((name,geo))
    n,uv,p,g=loadlocks(original/hair)
    _,_,q,_=loadlocks(ready/hair)
    a=n.cumsum()-n
    sty=guide_layers(n,p)
    result={}
    for tag,sel in [('back',sty[-1]),('forward',sty[0]&~sty[-1])]:
        active=np.repeat(sel,n)
        active[a+n-1]=False
        result[tag]={'curves':int(sel.sum())}
        for label,raw in [('original',p),('staged',q)]:
            crossing=np.where(active&(raw[:,2]<3.1))[0]
            hit_count={}
            for i in range(0,len(crossing),50000):
                j=crossing[i:i+50000]
                origin=np.ascontiguousarray(raw[j,:3])
                direction=np.ascontiguousarray(raw[j+1,:3]-origin)
                hits=body.run(origin,direction,output=1)
                names=hits['geomID'][(hits['tfar']<=1.)&(hits['geomID']>=0)]
                for k,num in zip(*np.unique(names,return_counts=True)):
                    name=kept[k][0]
                    hit_count[name]=hit_count.get(name,0)+int(num)
            result[tag][label]=hit_count
    return result
