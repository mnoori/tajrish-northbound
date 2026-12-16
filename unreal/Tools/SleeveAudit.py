"""Conservative checks for a sleeve in the full set of 1,024 combinations
of adjacent fruit placement, sampled through all unique trajectories."""
from BarCheck import *
from Taraz import side
def audit():
    package=np.load(warehouse/'Sleeves.npz')
    v=package['v'].astype(float)
    w=package['w'].astype(float)
    poses=dual(np.load(warehouse/'Matrices.npy'))
    keys=np.loadtxt(warehouse/'Transfer.tsv')
    fruits=[Product(i)for i in range(8)]
    def clearance(h,centre):return np.sqrt(np.sum((h-centre)**2,axis=-1).min())
    record=[]
    left=v[:,1]<0.
    for i,f in enumerate(fruits):
        choose=(left==(side(i)<0))&((w[:,:3].sum(1)>.001)|(v[:,0]>17.))
        points=v[choose];weight=w[choose]
        other=[(c,x.bound)for k,x in enumerate(fruits) if i!=k for c in (x.start,x.end)]
        for t in range(span):
            m=i*span+t
            h=skin(points,weight,poses[m])
            end=h[(h[:,0]>12.)&(h[:,2]<146.)]
            if len(end)==0:continue
            rim=table(end)
            guard=min(clearance(end,c)-r for c,r in other)
            free=clearance(end,keys[m,:3])-f.bound
            ext=end[(end[:,2]<114.)]
            length=ext[:,0].max()if len(ext)else 0.
            width=np.abs(ext[:,1]).max()if len(ext)else 0.
            record.append([i,t,rim,guard,free,length,width])
        log=np.array([v for v in record if v[0]==i])
        print(i,'support,stationary,held',log[:,2:5].min(0).round(3),'envelope',log[:,5:].max(0).round(2),flush=True)
    entries=arr(record)
    np.savetxt(warehouse/'Sleeve.tsv',entries,fmt='%.5f',header='id tick support stationary held length width')
    assert np.min(entries[:,2:5])>.035
if __name__=='__main__':audit()
