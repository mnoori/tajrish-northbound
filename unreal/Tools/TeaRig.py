"""Hand and sleeve donors for the terrace. All poses derive from the same rig
used to fit the cast. A seat with the same person's hands on the knees remains
available for transit. Source positions are in metres. The motion table uses cm.
"""
from Citizens import *
from Dressmaker import panels,output
from Tailor import unpack
import Levels,sys
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
from pathlib import Path
folder=cache.parent/'Terrace'
folder.mkdir(exist_ok=True)
models=(1,4,10)
# Radius of an istakan as a function of height from the underside. Measured here
# in cm. The same outline is consumed by the lathe and finger solver.
from Fill import VU,RU,pivot
def bottle(p):
    z=p[...,2]+pivot
    radial=dist(p[...,:2])-np.interp(z,VU,RU)
    return np.maximum(radial,np.maximum(-z,z-VU[-1]))
def grip(b,skin):
    # Map the local space of a vertical glass to the palm at bind.
    def local(p):return (p+b.offset)*b.scale*100.
    rest=b.rest(b.p,BW)
    o,r,t=b.transforms[8]
    def ref(name,suffix='head'):
        x=b.p[joints[name+'.R____'+suffix]].mean(0)
        return local(t+r@(x-o))
    down=unit(ref('finger3-1')-ref('metacarpal2'))
    wide=unit(ref('finger2-1')-ref('finger5-1'))
    inside=-unit(np.cross(wide,down))
    wide=-unit(np.cross(down,inside))
    wrist=b.rig[8]*100.
    X0=np.stack([down,-inside,wide],axis=1)
    assert np.linalg.det(X0)>.9999
    mid=.5*(ref('finger3-1')+ref('finger4-1'))
    # Keep clearance for the proximal phalanges. The small finger has a
    # slightly shorter reach, with a smaller bend at the innermost joint.
    gain=np.linalg.norm(ref('finger3-1')-wrist)/7.883
    # Fit hand span to the same adult proportions as the head. These seated
    # figures were scaled by hip-to-crown height. Keep each phalanx ratio
    # while refitting the entire hand about its measured wrist.
    size=1.-np.clip((gain-1.18)*.345,0.,.129)
    gain*=size
    target=wrist+(mid-wrist)*size+inside*(2.19+.959*gain)+.081*down+.274*wide
    def tohand(p):return (wrist+(p-wrist)*size-target)@X0
    def restspace(p):return p@X0.T+target
    original=local(next(g[1] for g in b.parts if g[0].startswith(('Young','Adult'))))
    relaxed=local(rest)
    adjusted=relaxed.copy()
    offsets=np.zeros_like(adjusted)
    for digit in [2,3,4,5,1]:
        keys=['finger%d-%d'%(digit,j) for j in range(1,4)]
        start=tohand(ref(keys[0]))
        lengths=np.array([dist(ref(k,'tail')-ref(k))*size for k in keys])
        fore=np.array([1.,.72,.54])*[0.,0.,-1.2,-.2,-1.,-4.3][digit]
        base=np.array([31.,82.,128.]) if digit!=1 else np.array([126.,162.,111.,-7.,-2.3,-5.])
        prior=ref(keys[0])
        def chain(deg):
            a=np.deg2rad(deg[:3])
            if digit!=1:
                side=np.deg2rad(fore)
                direction=np.stack([np.cos(a)*np.cos(side),-np.sin(a),np.cos(a)*np.sin(side)],axis=1)
            else:
                # The thenar joint opposes the other four across the axis.
                angle=np.deg2rad(deg[3:])
                direction=np.stack([np.cos(angle)*np.sin(a),np.cos(angle)*np.cos(a),np.sin(angle)],axis=1)
            return start+np.vstack([O,np.cumsum(lengths[:,None]*direction,axis=0)])
        thickness=np.array([.877,.772,.638])*gain*(1.12 if digit==1 else .864 if digit==5 else 1.)
        spans=np.linspace(.06,.96,11)
        def residual(deg):
            joint=chain(deg)
            pts=joint[:-1,None]+np.diff(joint,axis=0)[:,None]*spans[None,:,None]
            # Also enforce radial clearance ABOVE the rim. An end cap alone
            # cannot keep an opposing thumb out of the path of the tea.
            z=pts[:,:,2]+pivot
            clearance=dist(pts[:,:,:2])-np.interp(z,VU,RU)-thickness[:,None]
            hold=np.min(clearance,1)
            if digit==1:
                return np.r_[np.minimum(clearance,.0).ravel()*5.,hold*[.21,.72,1.8],.023*(deg-base),
                             np.maximum(0,joint[-1,1]+2.8),.67*(joint[-1,2]-1.71),
                             np.maximum(0.,joint[:,2]-3.25)*1.46,.49*(joint[-1,0]+.744)]
            return np.r_[np.minimum(clearance,.0).ravel()*4.,hold*[.88,.87,1.6],.0133*(deg-base)]
        bounds=([6.,42.,82.],[63.,129.,184.]) if digit!=1 else ([81.,116.,62.,-30.,-33.,-40.],[164.,199.,159.,26.,34.,27.])
        result=least_squares(residual,base,bounds=bounds,max_nfev=91)
        q=wrist+(restspace(chain(result.x))-wrist)/size
        for k,(lo,end) in enumerate(zip(q,q[1:])):
            key=keys[k]
            to=ref(key,'tail')
            turn=axisrot2(to-prior,end-lo)
            ids,w=arr(weights[key+'.R']).T
            ids=ids.astype(int)
            offsets[ids]+=((relaxed[ids]-prior)@turn.T+lo-relaxed[ids])*w[:,None]
            prior=to
    adjusted+=offsets
    # Keep the root shared with the wrist. Bent knuckles occasionally blend
    # across the exact glass wall, so also apply a soft vertex contact boundary.
    sel=(original[:,1]>.0)&(dist(original-wrist)<24.)
    root=original[sel]-wrist
    scale=lerp(1.,size,smooth(((root@down)+.35)/4.38))
    held=(wrist+(adjusted[sel]-wrist)*scale[:,None]-target)@X0
    half=held[:,:2]
    radius=dist(half)
    wall=np.interp(held[:,2]+pivot,VU,RU)
    edge=np.clip(held[:,2]+pivot,0.,VU[-1])
    span=smooth(1.+(held[:,2]+pivot-edge)*np.where(edge>0.,-1.,1.)/1.71)
    # Solve cylindrical clearance directly. The end-cap distance is
    # unsuitable for a finger touching the shoulder or the foot of the glass.
    half+=unit(half)*(np.maximum(.0,wall+.052-radius)*span)[:,None]
    delta=restspace(held)-original[sel]
    key,v,h,f=skin
    right=v['p'][:,1]>.0
    d,k=cKDTree(original[sel]).query(100.*v['p'][right])
    assert np.max(d)<.002,(d.max(),original[sel][k[d.argmax()]])
    diff=np.zeros_like(v['p'])
    diff[right]=delta[k]
    hand=(100.*v['p'][right]+diff[right]-target)@X0
    left=100.*v['p'][~right]-b.rig[2]*100.
    guide=down*[1.,-1.,1.]
    diff[~right]=left*((size-1.)*smooth((left@guide+.35)/4.38))[:,None]
    gap=bottle(hand)
    spans=hand[dist(hand[:,:2])<3.17]
    print('size, bottom, top cm',np.round([size,spans[:,2].min(),spans[:,2].max()],2))
    print(key,'hand scale %.3f'%gain,'glass/wrist',tohand(wrist).round(2),'gap (mm)',(np.percentile(gap,[0,1,25,50])*10).round(2),flush=True)
    return target,X0,diff
def shoes(k):return k.startswith('shoes')
def cloth(k):return k.startswith('male_')
def hand(k):return k.startswith(('Young','Adult'))
def build(i):
    b=prepare(i,True)
    body=[b.section(*part) for part in b.parts]
    original=next(q for q in body if hand(q[0]))
    shell=next(q for q in body if cloth(q[0]))
    target,frame,delta=grip(b,original)
    src=output/('Seated%02d.tj'%i)
    raw,levels=unpack(src)
    still=[s for s in levels[0] if not s[0].startswith('Thread_') and not hand(s[0]) and not cloth(s[0])]
    rest=next(s for s in Levels.read('Local%02d'%i)[0] if cloth(s[0]))
    fresh=panels(i,shell,still+[original],rest)
    skin=next(s for s in still if s[0].startswith('Portraiture'))
    face=skin[1]['p']*100.
    # Choose the forward boundary of the lower lip near the midline.
    head=faceplate(i)
    z=b.hp[2]*100.+(head.joints['FACIAL_L_LipCorner'][2]-head.pivot[2])*(1.019 if head.female else .994)
    centre=face[(abs(face[:,1])<.79)&(abs(face[:,2]-z)<2.05)]
    rim=centre[(centre[:,2]>z-.93)&(centre[:,2]<z+.46)]
    lip=rim[rim[:,0].argmax()]
    lip[1]=0.
    print('role',i,'lip',lip.round(2),'range',np.round(z,2),'brow pivot',np.round(b.hp*100.,2),flush=True)
    packet=dict(rig=b.rig*100.,lip=lip,hp=b.hp*100.,glass=target,frame=frame,mouth=centre,face=face)
    for n,(name,v,r,f) in enumerate(fresh+[original]):
        # A body's left and right chains never cross the vertical midline in bind space.
        ishand=hand(name)
        count=len(v)
        w=np.zeros_like(r)
        full=r[:,0]
        lower=r[:,1]
        w[:,0]=full-lower
        w[:,1]=lower
        if ishand:
            # All visible skin of these three outfits belongs to the two hands.
            w[:,1]=0.
            w[:,2]=lower
            w[:,4:7]=delta
        else:
            z=100.*v['p'][:,2]
            # Subtle wrist rotation in the last 26 mm of sleeve.
            q=b.rig[8]*100.
            x=(100.*v['p']-q)@unit(q-b.rig[7]*100.)
            w[:,2]=.33*lower*smooth((x+3.)/2.6)
            w[:,1]-=w[:,2]
        w[:,3]=np.where(v['p'][:,1]>.0,1.,-1.)
        w[:,7:10]=v['n']
        w[:,10:13]=v['n']
        if ishand:
            w[:,10:13]=normals3(v['p']+.01*delta,f.reshape(-1,3))
        assert np.max(np.sum(w[:,:3],1))<1.019
        packet['material%d'%n]=name
        packet['vertices%d'%n]=v
        packet['weights%d'%n]=w
        packet['faces%d'%n]=f
        print(name,count,'dynamic',np.sum(w[:,:3].sum(1)>.001))
    np.savez(folder/('Service%02d.npz'%i),**packet)
if __name__=='__main__':
    for index in (map(int,sys.argv[1:]) if len(sys.argv)>1 else models):build(index)
