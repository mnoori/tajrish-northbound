"""Reproduce the fruit mass, placement and release checks.
Contact checks are at the authored keys. The runtime replay separately
proves input, reversibility, order progression, weight display and exit.
"""
from Taraz import *
from scipy.spatial import ConvexHull
import csv,json,hashlib

def layout():
    items=[Product(i)for i in range(8)]
    rows=[]
    tsv=np.loadtxt(data/'Transfer.tsv').reshape(8,120,7)
    assert (data/'Transfer.tsv').read_bytes()==(warehouse/'Transfer.tsv').read_bytes()
    take=np.asarray([q.split() for q in (data/'Orders.tsv').read_text().splitlines()[1:]],float)
    t=2.023/119.
    vel=np.gradient(tsv[:,:,:3]*.01,t,axis=1)
    accel=np.gradient(vel,t,axis=1)
    assert abs(accel[:,:,2].min())<9.79
    for i,f in enumerate(items):
        body=f.points
        volume,centroid=quadrature(body)
        q=body[(body[:,:,2]+f.minimum)<.0001]
        eq=ConvexHull(q[:,:2]).equations
        margin=-(eq[:,:2]@centroid[:2]+eq[:,2]).max()
        assert margin>.43 and abs(f.mass-take[i,1])<.00001
        assert np.linalg.norm(np.r_[f.start,f.end]-take[i,3:9])<1.e-5
        assert max(dist(tsv[i,0,:3]-f.start),dist(tsv[i,-1,:3]-f.end))<.00001
        assert np.max(dist(tsv[i,83:,:3]-f.end))<1.e-4
        rows.append(dict(fruit=i+1,kind=kinds[f.k],nominal_g=f.grams,game_density_g_per_cm3=density[f.k],
                     volume_cm3=round(volume,7),support_margin_mm=round(10.*margin,3),
                     peak_speed_m_per_s=round(dist(vel[i]).max(),3),
                     peak_force_N=round(.001*f.grams*dist(accel[i]+9.796*Z).max(),3)))
    with (warehouse/'Support.tsv').open('w',encoding='utf8',newline='')as f:
        a=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t')
        a.writeheader();a.writerows(rows)
    for g in target:
        assert sum(sum(int(x.grams) for i,x in enumerate(items)if mask&(1<<i))==g for mask in range(256))==2
    hands=np.loadtxt(warehouse/'Plates.tsv',skiprows=1)
    cuffs=np.loadtxt(warehouse/'Sleeve.tsv')
    assert len(hands)==960 and len(cuffs)==960 and (hands[:,:2]==cuffs[:,:2]).all()
    assert np.min(hands[:,[3,5,7]])>.07 and min(hands[:,4])>-.016 and min(hands[:,8])>-.003
    assert np.min(cuffs[:,2:5])>.035
    print('min support margin',min(r['support_margin_mm']for r in rows),'mm, min sleeve clearance',round(np.min(cuffs[:,2:5])*10,2),'mm')
    print('peak speed, peak resultant force',max(r['peak_speed_m_per_s']for r in rows),max(r['peak_force_N']for r in rows))
    return rows

def replay(table):
    # This routine is also called by the release report on the packaged executable.
    values=[]
    seen=set()
    for row in table:
        mask,count=int(row['mask']),int(row['grams'])
        assert count==sum(int(g) for i,g in enumerate(grams)if mask&(1<<i))
        if row['transfer']!='-1':seen.add(int(row['transfer']))
        if row['solved']=='1':
            i=int(row['round'])
            assert count==target[i] and abs(float(row['display'])-count)<.51
            if not values or values[-1]!=count:values.append(count)
    assert sorted(seen)==list(range(8))
    assert values==list(target),values
    assert table[-1]['busy']=='0'and table[-1]['score']=='7'
    assert any(row['active']=='1'for row in table)
    return len(values)

def include(package):
    for name in ['Support.tsv','Plates.tsv','Sleeve.tsv']:
        package.write(warehouse/name,'Tajrish market/'+name)

if __name__=='__main__':
    import sys
    layout()
    if len(sys.argv)>1:
        with Path(sys.argv[1]).open(encoding='utf-8-sig',newline='')as f:
            print('orders',replay(list(csv.DictReader(f,delimiter='\t'))))
