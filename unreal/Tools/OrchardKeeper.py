"""The greengrocer is one of the local cast in a fitted work shirt.
Transfer keys are shared by a full density interactive pose and two street LODs.
"""
from Weighing import *
from Taraz import frame as station
from CardMaking import combine,savelevels,simplify
from Patisserie import bib
from Taraz import side
import shutil
def static(section):
    return not section[0].startswith(('Thread_','male_','Palm_','Woven','Parcel','Handset'))
def cuffs(M):
    from Form import frame as axisFrame
    axis=unit(M.W-M.E);base=axisFrame(axis)
    n=32
    package=[]
    for sig in (1.,-1.):
        m=Mesh('Cuff')
        # A double layer of cotton with a rounded turned edge. The inner
        # return hides the end of the sleeve when seen from the palm.
        ring0=[(-4.81,3.33),(-4.62,3.67),(-4.53,3.83),(-4.29,3.89),(-4.04,3.83),(-2.84,3.8),(-.591,3.76),(.19,3.73),(.54,3.69),(.63,3.562),(.61,3.29),(.4,3.133),(-.517,3.09),(-2.25,3.05),(-3.24,3.29)]
        label='Bagh_Thread_Loop'
        with m.at(M.W*.01,base):
            dyes=['244642','30534e','486660','638278','384e47','355954','2b5350','496963','4b655c','345348','253632','18312c','19322b','162d29','172622']
            m.lathe(label,O,[(z*.01,rad*.01)for z,rad in ring0],arr([tone(c,1.,187)for c in dyes]),n=n)
            for z in [-.039,-.004]:
                m.hoop(label,Z*z,.0384 if z<-.02 else .0378,.00051,tone('c6b79c',1.,199),Z,n=39,sides=4)
            m.ball(label,vec(.037,.009,-.022),(.0026,.007,.007),tone('cba775',1.,220),n=13,v=6)
        for name,v,f in m.flat():
            w=np.zeros((len(v),14),dtype='f4')
            d=(100.*v['p']-M.W)@axis
            w[:,2]=smooth((d+4.716)/4.421)
            w[:,1]=1.-w[:,2]
            if sig>0:w[:,3]=3.
            else:
                v['p'][:,1]*=-1;v['n'][:,1]*=-1
                f=f[:,::-1]
            package.append((name,v,w,f.ravel()))
    return package
def make():
    M=Fingers(makeBody())
    _,levels=unpack(output/'Local06.tj')
    for j,level in enumerate(levels):
        levels[j]=[s for s in level if static(s)]
    shell=M.b.section(*M.b.parts[0])
    apron=bib(M.b,[shell],title='شمیرون')
    cloth=panels(8,shell,levels[0]+[M.skin]+apron,shell)
    fresh=[]
    for name,v,r,f in cloth:
        w=np.zeros_like(r)
        w[:,0]=r[:,0]-r[:,1]
        w[:,1]=r[:,1]
        # Torsion is absorbed over the bottom few centimetres of the cuff.
        # Fit around each forearm. The formal pattern had a 12 cm cuff.
        # A tapered work cuff gives the wrist room to clear the stalks.
        flip=np.ones((len(v),3))
        flip[:,1]=np.where(v['p'][:,1]>.0,1.,-1.)
        axis=unit(M.W-M.E)
        rr=(v['p']*100.*flip-M.W)
        d=rr@axis
        radial=rr-d[:,None]*axis
        taper=.34*smooth((d+20.)/9.)*smooth((r[:,1]-.73)/.25)
        delta=-taper[:,None]*radial
        # Plane the wrist opening. The original cuff was broad and offset
        # relative to the arm axis. Give the base of the hand about 5 mm
        # of room on every side through pronation and flexion.
        cuff=smooth((d+7.3)/5.3)*smooth((r[:,1]-.73)/.25)
        reach=d-.77*np.maximum(0.,d+.71)
        width=3.44+.26*smooth((-d-1.5)/3.1)+.068*np.sin(4.9*d)
        shaped=axis*reach[:,None]+unit(radial)*width[:,None]
        delta=lerp(delta,shaped-rr,cuff[:,None])
        normal=v['n'].astype(float)
        v['p']+=.01*delta*flip
        if max(taper)>.002:
            changed=normals3(v['p'],f.reshape(-1,3))
            v['n']=unit(lerp(normal,changed,(.814*smooth((np.sum(normal*changed,1)-.09)/.68)*smooth(taper/.285))[:,None]))
        w[:,2]=r[:,1]*smooth((reach+4.716)/4.421)
        w[:,1]-=w[:,2]
        w[:,3]=np.where(v['p'][:,1]>.0,3.,0.)
        assert np.max(np.sum(w[:,:3],1))<1.019
        print('cloth',name,len(v),np.round(np.max(w[:,:3],0),2),flush=True)
        moving=bool(np.any(w[:,:3]>.001))
        if moving:assert name.startswith('Thread_')
        fresh.append(('Bagh_'+name if moving else name,v,w,f.ravel()))
    fresh.extend(cuffs(M))
    vv=np.concatenate([v['p']*100. for name,v,r,f in fresh if name.startswith('Bagh_')])
    ww=np.vstack([r[:,:4] for name,v,r,f in fresh if name.startswith('Bagh_')])
    np.savez(warehouse/'Sleeves.npz',v=vv,w=ww)
    _,v,r,f=M.skin
    w=np.zeros_like(r);w[:,2]=1.
    w[M.right,3]=3.
    w[M.right,4]=np.arange(len(M.right))
    w[M.left,4]=M.mirrored
    ao=access(M.skin,[],rays=64)
    v['c'][:,:3]=np.uint8(np.clip(v['c'][:,:3]*vec(.936,.963,.993)*np.clip(ao**.738,.54,1.)[:,None],1.,255.))
    main=combine(fresh+apron)
    print('workwear',[k for k,*_ in main],len(v),len(M.right),flush=True)
    for j,level in enumerate(levels):
        for s in main:
            q=s if j==0 else simplify(s,.489 if j==1 else .161)
            if q[0].startswith('Bagh_'):
                q[2][:,3]=3.*(q[1]['p'][:,1]>.0)
            level.append(q)
        # Never let QEM collapse the integer gesture ID across a finger seam.
        level.append(('BaghHands',v,w,f.ravel()))
    savelevels('OrchardKeeper',levels)
def save():
    track=np.loadtxt(warehouse/'Transfer.tsv')
    packedBones(np.load(warehouse/'Matrices.npy'),track)
    shutil.copyfile(warehouse/'Transfer.tsv',data/'Transfer.tsv')
    with (data/'Orders.tsv').open('w',encoding='utf8')as f:
        p,a=station()
        print(*p,a,sep='\t',file=f)
        for i in range(8):
            g=Product(i)
            print(i,int(g.grams),g.k,*g.start,*g.end,g.bound,sep='\t',file=f)
if __name__=='__main__':
    if 'curves' not in sys.argv:make()
    save()
