"""Authoring of the principal roles. Derive actions from the character-specific joint rig
and its pose-dependent correctives. The game needs only a compact displacement basis.
"""
from MetaMesh import *
bank=char/'Performances'
# No generated motion or face tracking data. Hand-keyed control combinations.
def pair(k,L,R=None):return {k+'L':L,k+'R':L if R is None else R}
def quad(k,u,d):return {**pair(k+'U',u),**pair(k+'D',d)}
poses={
 'voice':{'jawOpen':.312,'jawFwd':.035,'tongueDown':.14,**pair('mouthLowerLipDepress',.326),**pair('mouthUpperLipRaise',.218),**pair('mouthStretch',.094),**pair('noseNostrilDilate',.046)},
 'blink':pair('eyeBlink',1.),
 'joy':{**pair('mouthCornerPull',.739,.671),**pair('mouthDimple',.117,.152),**pair('eyeCheekRaise',.277,.342),**pair('eyeSquintInner',.074,.051),**pair('mouthUpperLipRaise',.066,.084),**pair('noseNasolabialDeepen',.039)},
 'round':{**quad('mouthFunnel',.702,.661),**quad('mouthLipsPurse',.371,.281),**pair('mouthCornerNarrow',.129)},
 'lift':{**pair('browRaiseIn',.482,.411),**pair('browRaiseOuter',.618,.334),**pair('eyeWiden',.123,.067)},
 'press':{**pair('browDown',.424,.383),**pair('eyeSquintInner',.432,.306),**pair('noseWrinkle',.027),**pair('eyeCheekRaise',.065)},
 'wide':{**pair('mouthStretch',.657,.591),**pair('mouthLowerLipDepress',.175),**pair('mouthUpperLipRaise',.344),**pair('mouthCornerWide',.066),**pair('mouthCornerUp',.106)},
}
combos={'talkingSmirk':('voice','joy'),'talkingRound':('voice','round'),'smilingBlink':('joy','blink')}
for k,(a,b) in combos.items():
    poses[k]={name:min(1.,poses[a].get(name,0.)+poses[b].get(name,0.)) for name in sorted(set(poses[a])|set(poses[b]))}
# Bilabial rest in Persian (meem, be, pe). Preserve the asymmetry of the rig.
poses['seal']={**quad('mouthLipsTogether',.762,.823),**pair('mouthLipsPress',.248,.223),
               **quad('mouthPress',.097,.119),**pair('mouthCornerNarrow',.038)}
def script(role):
    lab=bank/role
    lab.mkdir(parents=True,exist_ok=True)
    lookup=lab/'channels.txt'
    if not lookup.exists():lookup=bank/'Laleh'/'channels.txt'
    options=set(lookup.read_text().split())
    actions=[]
    for label,params in poses.items():
        parts=[label]
        for k,u in params.items():
            token='CTRL_expressions.'+k
            if token not in options:raise ValueError(token)
            parts.append('%s=%.5f'%(token,u))
        actions.append(' '.join(parts))
    (lab/'actions.txt').write_text('\n'.join(actions)+'\n')
def load(role,entry='bind'):
    meshes=[]
    with (bank/role/(entry+'.pose')).open('rb') as f:
        def size():return struct.unpack('<i',f.read(4))[0]
        for i in range(size()):
            key=f.read(size()).rstrip(b'\0').decode()
            geo=np.fromfile(f,'<f4',3*size()).reshape(-1,3)
            meshes.append(geo[:,[1,0,2]].astype('f8'))
    return np.vstack(meshes)
def sample(s):
    ref=load(s.tag)
    err,index=cKDTree(ref).query(s.pos)
    assert max(err)<.001,(s.tag,'FBX and DNA differ',max(err))
    disp={}
    for k in poses:
        d=(load(s.tag,k)-ref)[index]
        if k in combos:
            for a in combos[k]:d-=disp[a]
        disp[k]=d
    return np.stack(list(disp.values()),axis=1)
if __name__=='__main__':
    import sys
    for role in ('Laleh','Roham'):
        script(role)
        if 'review' in sys.argv:
            s=Sculpt(role)
            vecs=sample(s)
            for i,k in enumerate(poses):
                d=vecs[:,i]
                print(role,k,np.abs(d).max(0).round(4),'mean',np.mean(dist(d)).round(4))

# Eleven 24-bit packets per vertex in full-precision UVs. One signed byte per axis.
# Narrow ranges for coupled expression residuals retain sub-millimetre precision.
extent=np.array([1.714,2.403,1.283,1.057,.918,.44,1.137,.283,.461,.531,.289])
def encode(delta,neck):
    u=delta*(127./extent[None,:,None])
    overflow=np.count_nonzero(np.abs(u)>127.)
    if overflow>0:raise ValueError('face packet overflow %d %.2f'%(overflow,abs(u).max()))
    q=np.rint(u).astype('i4')+128
    code=((q[:,:,0]<<16)|(q[:,:,1]<<8)|q[:,:,2])/16777216.
    code[:,9]*=-1.
    out=np.zeros((len(code),14))
    out[:,:10]=code[:,:10]
    out[:,10]=neck
    out[:,11]=code[:,10]
    return out

def remap_packets(data,indices,weights):
    # Positions use barycentric weights. Applying them to encoded 24-bit packets
    # mixes carries between coordinates. Average signed components separately.
    cols=(0,1,2,3,4,5,6,7,8,9,11)
    rgb=np.rint(np.abs(data[indices][:,:,cols])*16777216.).astype('i4')
    mixed=np.zeros((len(weights),11),dtype='i4')
    for b in (16,8,0):
        component=(rgb>>b)&255
        mixed|=np.rint((component*weights[:,:,None]).sum(1)).astype('i4')<<b
    mixed[:,9]*=-1
    return cols,mixed/16777216.
