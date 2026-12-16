"""The animation is reversible. Each source tray index owns a permanent
place on the scale. Independent occupancy makes every combination possible.
"""
from CrateReach import *
from Taraz import side
from TeaSequence import dual,times,skin
import struct
span=120
width=2048
def tga(f,pixels):
    h,w=pixels.shape[:2]
    with (warehouse/(f+'.tga')).open('wb') as out:
        out.write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,w,h,32,8))
        out.write(pixels[::-1,:,[2,1,0,3]].tobytes(order='C'))
def ushort(values):
    assert np.max(abs(values))<1.0001, np.max(abs(values))
    compact=np.uint16((values*32767.+32768.).round())
    return np.uint8(np.stack([compact//256,compact%256],axis=1).reshape(-1,values.shape[-2],4))
def packedBones(samples,rows):
    # Full height rotation axes require a wider translation range than seated
    # reaches. Bound the rounded result to 0.5 mm over a two metre radius.
    keys=dual(samples)
    units=arr([1.,1.,1.,1.,192.,192.,192.,192.])
    quant=np.round(keys/units*32767.)/32767.*units
    q=quant[:,:,:4];d=quant[:,:,4:]
    norm=dist(q)[...,None]
    xyz=times(2.*d/norm,q*[-1.,-1.,-1.,1.]/norm)[...,:3]
    orientation=Rot.from_quat(q.reshape(-1,4)).as_matrix().reshape(*q.shape[:-1],3,3)
    mm=10.*(dist(samples[...,3]-xyz)+200.*np.linalg.norm(samples[...,:3]-orientation,axis=(-1,-2)))
    print('wrist position bound',round(mm.max(),3),'mm at 2 m')
    assert mm.max()<.52
    t=(keys/units).reshape(len(keys),-1,4).transpose(1,0,2)
    # One extra key curve gives the grip phase. The same time sample
    # drives both the articulated wrist and the individual phalanges.
    extra=np.zeros((1,len(keys),4))
    extra[0,:,0]=rows[:,5]*.1
    tga('BaghArms',ushort(np.vstack([t,extra])))
def palmCues(M,f):
    closed,wide=M.solve(f,0.),M.solve(f,1.)
    Q,T=frame(f.i)
    def pose(u):
        v=M.morph(f,closed,wide,u)
        return (v@Q+T)@M.axis.T+M.W
    # First sample is shared by all hands and all activities.
    base=M.W+(M.xyz-M.W)*lerp(1.,wristScale,smooth((M.delta@M.axis[:,0]+.2)/4.))[:,None]
    return np.stack([base]+[pose(w)for w in np.linspace(0.,1.,N-1)])
def reflectPoints(M,p):
    out=M.full.copy()
    out[M.right]=p
    out[M.left]=(p-M.xyz)[M.mirrored]@mirror+M.full[M.left]
    return out
def packPalms(M,P):
    buffer=np.zeros((len(P),2,width,4))
    n=len(M.right)
    assert n<=width
    for j,v in enumerate(P):
        pos=reflectPoints(M,v)
        norm=normals3(pos,M.idx.reshape(-1,3))
        # Weld any split seams when calculating normal changes.
        ids,un=np.unique(np.round(pos[M.right],4),axis=0,return_inverse=True)
        fixed=np.zeros_like(ids)
        np.add.at(fixed,un,norm[M.right])
        ang=unit(fixed)[un]
        buffer[j,0,:n,:3]=(v-M.xyz)*.0625
        buffer[j,1,:n,:3]=ang
    tga('BaghGrip',ushort(buffer.reshape(-1,width,4)))
def hands():
    print('Begin finger contacts',flush=True)
    M=Fingers(makeBody())
    samples=[]
    for i in range(8):
        samples.extend(palmCues(M,Product(i)))
        print(i,flush=True)
    samples=arr(samples)
    packPalms(M,samples)
    np.save(warehouse/'Palms.npy',samples)
def rig():
    moves=[]
    M=Fingers(makeBody())
    for i in range(8):
        p=Rig(Product(i),M).build(span)
        moves.append(p)
    matrices=np.vstack([p.samples for p in moves])
    rows=np.vstack([p.rows for p in moves])
    packedBones(matrices,rows)
    contacts=np.vstack([p.details for p in moves])
    print('forearm bend %.2f, elbow %.2f, twist %.2f, reach %.2f'%(contacts[:,1].max(),contacts[:,2].max(),contacts[:,3].max(),contacts[:,0].max()))
    assert contacts[:,1].max()<42.
    np.savetxt(warehouse/'Transfer.tsv',rows,fmt='%.7f',delimiter='\t')
    np.savetxt(warehouse/'Measure.tsv',contacts,fmt='%.6f',delimiter='\t')
    np.save(warehouse/'Matrices.npy',matrices)
    for j in range(8):
        assert np.linalg.norm(matrices[j*span]-matrices[(j+1)*span-1])<.0001
if __name__=='__main__':
    if len(sys.argv)==1 or 'hands'in sys.argv:hands()
    rig()
