"""Author the talking close-ups as a packed table of measured vertex offsets.
A single 30 Hz frame selects all 24 components of the animated pose.
No inference, decoder library, audio service or copy of the face solver ships.
Use a working folder on a fast local disk, away from the shipped project.
"""
import os,sys
os.environ['OPENBLAS_NUM_THREADS']='5'
os.environ['MKL_NUM_THREADS']='5'
import numpy as np
from scipy.linalg import eigh
from scipy.spatial import cKDTree
from pathlib import Path
import hashlib,json,time,struct
from DialogueData import *
import Dressmaker
from Tailor import unpack,source as garment
from MetaMesh import Sculpt
import Expressions as e
fields=24
reserved=262144
stage=work/'Articulation'
stage.mkdir(exist_ok=True)
parts=work/'Oratory'
parts.mkdir(exist_ok=True)
def vertices(path):
    data=path.read_bytes()
    num=struct.unpack_from('<i',data)[0];start=4
    chunks=[]
    for j in range(num):
        n=struct.unpack_from('<i',data,start)[0]
        start+=4+n
        m=struct.unpack_from('<i',data,start)[0]
        start+=4
        chunks.append(np.frombuffer(data,'<f4',m*3,start).reshape(m,3))
        start+=12*m
    assert start==len(data)
    return np.concatenate(chunks)[:,[1,0,2]]
def scan(who,sourcefiles):
    folder=source/who
    rest=vertices(folder/'bind.pose')
    table=np.empty((len(sourcefiles),len(rest),3),np.float32)
    for j,n in enumerate(sourcefiles):
        table[j]=vertices(folder/(n+'.pose'))-rest
    assert np.isfinite(table).all()
    return rest,table
def ratio(i,seat=False):
    return (1.019 if i==0 or (i!=1 and i%2) else .994)*(1.02452 if seat else 1.)
def motion_basis(i):
    who=roles[i];samples=clips(who)
    start=time.time()
    lookup=[k for take in samples for k in take['names']]
    rest,m=scan(who,lookup)
    # Every variant of this actor uses the same calibrated scan. Bind by position,
    # then check the full-resolution material wedges before attaching the indices.
    s=Sculpt(who)
    d,ref=cKDTree(rest).query(s.pos)
    assert d.max()<.001
    # Keep the almost rigid dentition and the rapidly changing tongue separate
    # from the skin. Both use the same shader loop and synchronized sample index.
    maximum=np.max(np.abs(m),axis=(0,2))
    take=np.zeros(len(rest),'i4')
    blocks=[];curves=[];report=[]
    for group in range(2):
        member=np.unique(ref[np.unique(s.f[s.mats==group])])
        used=member[maximum[member]>.003]
        assert len(used)<(24576 if group==0 else 8191)
        take[used]=np.arange(len(used))+1+24576*group
        x=np.ascontiguousarray(m[:,used,:].reshape(len(lookup),-1))
        block,curve,metrics=factor(who,i,x,len(used),group,len(samples))
        blocks.append(block)
        curves.append(curve)
        report.append(metrics)
        del x
    del m
    print('Completed',who,round(time.time()-start,2),'seconds',flush=True)
    (stage/(who+'.json')).write_text(json.dumps(report,indent=1))
    np.savez(stage/(who+'.npz'),basis=np.concatenate(blocks),frames=np.stack(curves,axis=1),indices=take[ref],offset=blocks[0].size//4)
def factor(who,i,x,nv,group,lines):
    # Direct factorization of the per-frame deformations including the character's
    # joint correctives. Use a symmetric temporal Gram matrix, never the much larger
    # spatial one. Its columns are orthonormal, so their transpose is the inverse.
    a=x@x.T
    w,c=eigh(a.astype('f8'),subset_by_index=(len(x)-fields,len(x)-1),driver='evr')
    c=c[:,::-1].astype('f4').copy()
    mag=np.max(abs(c),axis=0)
    table=c.T@x
    field=table.reshape(fields,-1,3)*mag[:,None,None]
    field*=ratio(i)
    # Range code per three-component vector. A small tug at a lip corner must
    # not lose its precision to a much larger displacement of the tongue.
    base=np.max(abs(field),axis=2)
    assert base.max()<8.0 and nv<32768
    amplitude=np.maximum(1,np.ceil(np.sqrt(base*.125)*255)).astype('u1')
    gain=(amplitude.astype('f4')/255)**2*8.
    color=np.rint(128+field*(127./gain)[:,:,None]).clip(1,255).astype('u1')
    block=np.zeros((nv+1,fields,4),'u1')
    block[0,:,:3]=128
    block[1:,:,:3]=color.transpose(1,0,2)
    block[1:,:,3]=amplitude.T
    block[0,:,3]=1
    coefficients=np.rint(128+c*(127./mag)[None,:]).clip(1,255).astype('u1')
    # Validate after quantization, in physical millimetres. Count the largest
    # error at each point in each frame, plus aggregate and high percentiles.
    y=(color.astype('f4')-128.)*(gain/127.)[:,:,None]
    u=(coefficients.astype('f4')-128.)*(1./127.)
    maximum,rms,count,worst=0.,0.,0,0
    h=np.zeros(2001,'i8')
    for j in range(0,len(x),96):
        est=u[j:j+96]@y.reshape(fields,-1)
        err=((est-x[j:j+96]*ratio(i)).reshape(-1,3)**2).sum(-1)*100.
        h+=np.bincount(np.minimum(2000,np.rint(np.sqrt(err)*1000).astype('i4')),minlength=2001)
        rms+=err.sum(dtype=np.float64);count+=len(err)
        if np.max(err)>maximum:maximum=float(np.max(err));worst=j+int(err.argmax())//nv
    p99=float(np.searchsorted(np.cumsum(h),count*.99))/1000
    metrics=dict(actor=who,section=group,takes=lines,frames=len(x),moving_points=nv,
            rms_mm=round(float(np.sqrt(rms/count)),5),p99_mm=p99,
            maximum_mm=round(maximum**.5,5),worst_frame=worst,peak_cm=round(float(base.max()),4))
    print('Projected',metrics,flush=True)
    return block,coefficients,metrics
def fit(i,model):
    who=roles[i]
    path=Path(model+'.tj')
    src=next((work/d/path for d in ('Couture','Wardrobe','Fitted') if (work/d/path).exists()),garment(model))
    original=src.read_bytes();check=hashlib.sha256(original).hexdigest()
    raw,levels=unpack(src)
    data=np.load(stage/(who+'.npz'))
    indices=data['indices']
    s=Sculpt(who)
    act=e.sample(s)
    seated=model=='RohamSeat'
    scale=ratio(i,seated)
    face=None
    for section,(k,v,r,f) in enumerate(levels[0]):
        if k not in ['Dentine','Portraiture'+who]:continue
        kind=1 if k=='Dentine' else 0
        b,ix,_=s.section(kind)
        assert len(v)==len(ix) and np.max(abs(b['uv']-v['uv']))<.0001,(who,k,len(v),len(ix))
        srcpack=e.encode(act[ix]*scale,1.)
        assert abs(srcpack[:,:10]-r[:,:10]).max()<.00001,(who,k)
        # A negative value in the existing neck-weight field identifies the detailed
        # stream. Even integer steps leave 0..1 available for the true neck weight.
        # UVs use full precision in StreetBaker. Coarser meshes retain their packets.
        motion=r.copy()
        motion[:,10]=-(indices[ix]*2+(65537 if seated else 1)+r[:,10])
        if not kind:face=(v['p'],indices[ix])
        levels[0][section]=(k,v,motion,f)
    assert face is not None
    if who=='Roham':
        skin,slot=face
        tree=cKDTree(skin)
        # Keep each whisker's root and tip fixed to the same moving skin point.
        # Cards for eyebrow or eyelash have no mouth displacement.
        count=0
        for section,(k,v,r,f) in enumerate(levels[0]):
            if k!='Silhouette':continue
            motion=r.copy()
            sel=np.flatnonzero((v['uv'][:,0]<.0001)&(np.arange(len(v))%2==0))
            if len(sel)==0:continue
            span=np.diff(np.append(sel,len(v)))
            roots=sel[span==8]
            if len(roots)==0:continue
            P=(v['p'][roots]+v['p'][roots+1])*.5
            d,j=tree.query(P)
            match=(d<.005)&(slot[j]>0)
            group=roots[match,None]+np.arange(8)[None,:]
            motion[group,10]=-(slot[j[match],None]*2+(65537 if seated else 1)+motion[group,10])
            levels[0][section]=(k,v,motion,f)
            count+=len(group)
        print('Whiskers',model,count,flush=True)
    Dressmaker.output=parts
    Dressmaker.finish(model,raw,levels,check)
    print(model,'verified against',src.parent.name,flush=True)

def put_rgba(file,table):
    # A numeric, unfiltered lookup table. BGRA32, bottom row first as read by
    # UE's Targa importer. Every signed byte is offset by 128.
    h,w=table.shape[:2]
    with file.open('wb') as f:
        f.write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,w,h,32,8))
        for row in table[::-1]:
            f.write(row[:,[2,1,0,3]].tobytes(order='C'))
def collect(actors):
    base=reserved
    metadata=[];values=[];first=8
    head=np.zeros((reserved//16,16,4),'u1')
    head[:,1:7,:]=128;head[:,9:15,:]=128
    for i in actors:
        who=roles[i]
        path=stage/(who+'.npz')
        with np.load(path) as blob:
            shape=blob['basis'].reshape(-1,4)
            onset=blob['frames']
            dental=base+int(blob['offset'])
        values.append(shape)
        index=0
        for sample in clips(who):
            key=sample['key'];n=len(sample['names'])
            original=load(key)
            assert original['wave']==sample['wave']
            # The four boundary frames (including the guards) make a smooth
            # return to the resting expression when a new line follows.
            alpha=np.minimum(1.,np.minimum((np.arange(n)+.17)/2.36,(n-np.arange(n)-.73)/2.75))
            p=head[first:first+n]
            p[:,0,:3]=[base>>16,(base>>8)&255,base&255]
            p[:,0,3]=np.rint(alpha*255).clip(1,255)
            p[:,1:7,:]=onset[index:index+n,0].reshape(n,6,4)
            p[:,8,:3]=[dental>>16,(dental>>8)&255,dental&255]
            p[:,8,3]=p[:,0,3]
            p[:,9:15,:]=onset[index:index+n,1].reshape(n,6,4)
            # Upper lids are still driven by the live gaze and blink controller.
            # Keep the low-amplitude brow phrasing of each individual recording.
            d=np.array(original['values'])
            def channel(label):
                return np.maximum(0,d[:,original['names'].index('CTRL_expressions_'+label)])
            for j,side in enumerate('LR'):
                raised=channel('browRaiseIn'+side)*.6+channel('browRaiseOuter'+side)*.4
                pressed=channel('browDown'+side)
                p[:,7,j]=np.rint(128+127*np.clip(raised-pressed,-1.,1.)).clip(1,255)
            p[:,7,2]=np.rint(255.*np.minimum(1.,.5*(channel('eyeWidenL')+channel('eyeWidenR'))))
            p[:,7,3]=np.rint(255.*np.minimum(1.,.5*(channel('mouthLipsTogetherUL')+channel('mouthLipsTogetherUR')))).clip(1,255)
            p[:,15]=p[:,7]
            head[first+n]=p[-1];head[first+n,0,3]=head[first+n,8,3]=0
            metadata.append([key,who,first,n,'%.6f'%sample['duration']])
            first+=n+2
            index+=n
        assert index==len(onset)
        base+=len(shape)
    assert base<2**24 and len(head)>first
    w=4096;h=1<<int(np.ceil(np.log2(base/w)))
    table=np.zeros((h*w,4),'u1')
    table[:reserved]=head.reshape(-1,4)
    p=reserved
    for shape in values:
        table[p:p+len(shape)]=shape
        p+=len(shape)
    put_rgba(stage/'Cadence.tga',table.reshape(h,w,4))
    text=''.join('\t'.join(map(str,row))+'\n' for row in metadata)
    (drive/'Diction.tsv').write_text(text,encoding='ascii')
    print('Dialogue frames',first,'rows',len(metadata),'table',w,h,'used',base,flush=True)
def main():
    todo=select_tracks(sys.argv[1] if len(sys.argv)>1 else 'all')
    for i in todo:
        if 'assemble' in sys.argv:break
        if 'fits' not in sys.argv:motion_basis(i)
        if 'matrix' in sys.argv:continue
        for item in [models[i]]+(['RohamSeat'] if i==1 else ['Masoud'] if i==2 else ['Barista05'] if roles[i]=='Niki' else []):fit(i,item)
    if 'collect' in sys.argv or 'assemble' in sys.argv:collect(todo)
if __name__=='__main__':main()
