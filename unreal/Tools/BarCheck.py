"""Replay every placement in the work area, with the other seven pieces on
both possible supports. The volumes are mutually exclusive and the union
therefore covers all 128 preceding orders for each transfer.
"""
from Weighing import *
from Taraz import side
def table(v):
    p=np.abs(v[:,0]-37.6);y=np.abs(v[:,1]);z=v[:,2]
    # Clearance to an upper support in cm. Include its full thin rim.
    plate=np.maximum.reduce([p-13.16,y-26.44,z-plane])
    tray=np.maximum.reduce([p-13.21,abs(y-39.48)-12.75,z-floorTrays])
    return min(plate.min(),tray.min())
def record(step=1,verify=False):
    hand=Fingers(makeBody())
    pos=np.load(warehouse/'Palms.npy')
    xyz=np.load(warehouse/'Matrices.npy')
    key=np.loadtxt(warehouse/'Transfer.tsv')
    objs=[Product(i) for i in range(8)]
    metrics=[]
    for i,f in enumerate(objs):
        sig=side(i)
        occupied=[(k,c,x.bound)for k,x in enumerate(objs) if k!=i for c in [x.start,x.end]]
        envelope=extent(f)
        J=5 if sig>0 else 2
        for t in range(0,span,step):
            m=i*span+t
            row=key[m]
            q=row[:3];turn=rot(row[3],row[4])
            a=int(row[5]);mix=row[5]-a
            P=lerp(pos[i*N+a],pos[i*N+min(a+1,N-1)],mix)
            if sig<0:P=(P-hand.xyz)[hand.mirrored]@mirror+hand.full[hand.left]
            p=P@xyz[m,J,:,:3].T+xyz[m,J,:,3]
            d=(p-q)@turn
            if sig<0:d=d@mirror
            skinGap=dist(d)-envelope(d)
            grouping=hand.digit if sig>0 else hand.digit[hand.mirrored]
            finger=[float(skinGap[grouping==k].min()) for k in range(1,6)]
            near,*_=sorted((float(np.min(dist(p-c)))-r,j)for j,c,r in occupied)
            air=min(float(dist(c-q))-r-f.bound for j,c,r in occupied)
            body=(f.points.reshape(-1,3)@mirror if sig<0 else f.points.reshape(-1,3))@turn.T+q
            metrics.append([i,t,m,table(p),skinGap.min(),near[0],near[1],air,table(body),*finger])
        q=arr(metrics[-((span-1)//step+1):])
        r=q[:,3:9]
        print(i,'hand table,fruit,other / id / air table',r.min(0).round(3),'t',q[r.argmin(0),1].astype(int),flush=True)
    m=arr(metrics)
    if verify:
        assert step==1
        assert np.min(m[:,[3,5,7]])>.07
        assert min(m[:,4])>-.016
        assert min(m[:,8])>-.003
    np.savetxt(warehouse/'Plates.tsv',m,fmt='%.6f',delimiter='\t',header='i t tick table hold other id air fruit thumb index middle ring little'.replace(' ','\t'),comments='')
if __name__=='__main__':record(5 if 'fast' in sys.argv else 1,'verify' in sys.argv)
