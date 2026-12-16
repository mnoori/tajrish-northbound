"""Closed right-hand morph for a 28 mm diameter umbrella grip.
Generate a weighted phalanx solve over the existing relaxed topology for each cast
member. Store local displacement in the unused leg channels of palm points only.
The solver never changes the source outfit or any articulated dialogue stream.
"""
from Citizens import *
from scipy.optimize import least_squares
from Tailor import unpack
from pathlib import Path
import hashlib
work=cache.parent
store=work/'RainGloves'
store.mkdir(exist_ok=True)
def grip(i):
    b=prepare(i)
    original=next(p for k,p,*_ in b.parts if k.startswith(('Adult','Young')))
    def local(p):return (p+b.offset)*b.scale*100
    o,r,t=b.transforms[8]
    def ref(name,suffix='head'):
        x=b.p[joints[name+'.R____'+suffix]].mean(0)
        return local(t+r@(x-o))
    down=unit(ref('finger3-1')-ref('metacarpal2'))
    wide=unit(ref('finger2-1')-ref('finger5-1'))
    inside=-unit(np.cross(wide,down))
    wide=-unit(np.cross(down,inside))
    wrist=b.rig[8]*100.
    size=b.hp[2]/1.602
    # The cane axis is almost perpendicular to the extended fingers. First solve
    # the curl, then angle the wrist to keep the knuckles aligned with the shaft.
    start=ref('finger3-1')
    mid=.5*(ref('finger3-1')+ref('finger4-1'))
    center=mid+inside*(1.476+1.839*size)+down*.04
    axis=rot(0.,-degrees(1.942),0.)@rot(7.9,0.,-10.4)[:,2]
    roll=axisrot2(wide,axis)
    def upright(points):return wrist+(points-wrist)@roll.T
    b.grasp={}
    errors=[]
    for digit in range(2,6):
        keys=['finger%d-%d'%(digit,j) for j in range(1,4)]
        basepoint=ref(keys[0])
        L=np.array([dist(ref(k,'tail')-ref(k)) for k in keys])
        def residual(deg):
            bends=np.deg2rad(deg)
            sep=np.deg2rad(np.array([1.03,.74,.45])*[0,0,10.,1.,-7.,-16.][digit])
            dirs=(down*np.cos(sep[:,None])+wide*np.sin(sep[:,None]))*np.cos(bends[:,None])+inside*np.sin(bends[:,None])
            joint=basepoint+np.vstack([O,np.cumsum(L[:,None]*dirs,axis=0)])
            span=np.linspace(.21,.93,5)
            samples=joint[:-1,None]+np.diff(joint,axis=0)[:,None]*span[None,:,None]
            dirs=samples-center
            radii=dist(dirs-(dirs@wide)[:,:,None]*wide)
            clearance=radii-(1.431+np.array([.874,.713,.56])[:,None]*size)
            return np.r_[np.minimum(clearance,.0).ravel()*3.6,np.min(clearance,1),.014*(deg-[46.,111.,164.])]
        sol=least_squares(residual,[44.,111.,159.],bounds=([8.,71.,117.],[77.,151.,193.]),max_nfev=41)
        b.grasp[digit]=sol.x
        errors.append(sol.cost)
    pos=b.rest(b.p,BW)
    b.relax(pos)
    rest=local(original)
    hold=local(pos)
    align=smooth(((hold-wrist)@down+.913)/3.08)*(hold[:,1]>0.)
    hold+=(upright(hold)-hold)*align[:,None]
    # Apply a cylindrical contact limit after blending knuckle weights. This
    # prevents a soft web between two phalanges from cutting into the cane.
    knuckle=upright(center)
    ray=hold-knuckle
    length=ray@axis
    radial=ray-length[:,None]*axis
    rad=dist(radial)
    cap=np.interp(length,[-8.8,-7.,-4.9,3.6,6.1,8.1],[1.597,1.588,1.386,1.295,1.497,1.591])
    cap*=smooth((9.1-abs(length))/.81)*align
    hold+=unit(radial)*np.maximum(0.,cap-rad)[:,None]
    match=(rest[:,1]>0.)&(rest[:,2]<wrist[2]+4.)&(rest[:,2]>wrist[2]-26.)&(dist(rest-wrist)<27.)
    prior=rest[match];delta=(hold-rest)[match]
    kdt=cKDTree(prior)
    path=work/'Oratory'/('Local%02d.tj'%i)
    raw,levels=unpack(path)
    before=hashlib.sha256(raw).hexdigest()
    counts=[]
    for level in levels:
        k,v,r,f=next(q for q in level if q[0].startswith('Palm'))
        sel=(v['p'][:,1]>.09)&(r[:,1]>.60)&(v['p'][:,2]*100.<wrist[2]+3.11)
        q=v['p'][sel]*100.
        d,ix=kdt.query(q)
        limit=2.21 if len(counts) else .0018
        assert d.max()<limit,(i,k,len(counts),d.max(),q[d.argmax()])
        assert (r[sel,2:5]==0.).all()
        if len(counts):
            # At lower settings simplified vertices may lie between the fingers.
            dr,ind=kdt.query(q,k=5)
            w=1./(.0001+dr**2)
            dmove=np.sum(delta[ind]*w[:,:,None],axis=1)/np.sum(w,axis=1)[:,None]
        else:dmove=delta[ix]
        r[sel,2]=-120.-dmove[:,0]
        r[sel,3:5]=dmove[:,1:3]
        assert np.isfinite(r).all() and np.max(np.abs(delta[ix]))<24.
        counts.append(len(ix))
        if len(counts)==1:
            vector=hold[match][ix]-knuckle
            gap=dist(vector-(vector@axis)[:,None]*axis)
            nearest=np.percentile(gap,[0,1,5,20])
    out=store/path.name
    out.write_bytes(raw)
    out.with_suffix('.sha').write_text(before)
    coords=np.r_[b.rig[6,[0,2]]*100,b.rig[7,[0,2]]*100,knuckle,b.hp[2]*100]
    print(i,'sv',counts,'radius mm',(nearest*10).round(1),'pose',knuckle.round(2),flush=True)
    return coords
def build():
    sockets=np.loadtxt(data/'Chatr.tsv')
    for i in range(12):sockets[i,1:]=grip(i)
    np.savetxt(data/'Chatr.tsv',sockets,fmt=['%d']+['%.6f']*8,delimiter='\t')
if __name__=='__main__':
    if len(sys.argv)>1:grip(int(sys.argv[1]))
    else:build()
