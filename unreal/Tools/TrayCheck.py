"""Independent check of arm and prop motion above the terrace geometry.
Lengths in this program are cm, printed contact measurements in mm.
"""
from TeaSequence import *
from pathlib import Path
def nearest(s,a,table,p,dock,spin,face,sign):
    # Table edge, saucer, coffee glass and book clearance.
    local=s-table
    tablegap=np.maximum.reduce([dist(local[:,:2])-43.7,local[:,2],-5.-local[:,2]])
    radius=dist((s-dock)[:,:2])
    b=local[:,2]
    h=np.interp(radius,[.0,3.37,4.9,6.9,7.24,7.65,7.96,8.],[1.25,1.26,1.38,2.33,2.463,2.463,2.42,2.])
    traygap=np.maximum.reduce([radius-8.,b-h,-b])
    tea=(s-p)@spin
    r=dist(tea[:,:2])
    h=tea[:,2]+support
    # The contour is shared by the visible glass and the solver.
    ur=np.interp(h,[0.,.22,.64,1.17,2.44,4.82,6.1,7.72,9.,9.48,9.71],
                    [2.72,2.91,2.86,2.63,2.36,2.13,2.20,2.46,2.87,2.97,3.01])
    glassgap=np.maximum.reduce([r-ur,-h,h-9.71])
    book=(s-arr([66.69,4.13,table[2]]))@rot(2.)
    bookgap=np.maximum.reduce([abs(book[:,0])-10.8,abs(book[:,1])-14.4,book[:,2]-2.75,-book[:,2]])
    val=[float(x.min())*10. for x in [tablegap,traygap,glassgap,bookgap]]
    return val
def check(p,inc=2):
    shoulder=[];hand=[];arm=[]
    for name,v,w,f in p.boss:
        s=np.c_[100.*v['p']+w[:,4:7],w[:,:4]]
        if name.startswith('Young'):hand.append(s)
        elif np.any(w[:,:3]>.001):
            arm.append(s[(w[:,1]+w[:,2])>.017])
            shoulder.append(s[w[:,0]>.001])
    palms=np.vstack(hand);sleeves=np.vstack(arm)
    collect=[];touch=[]
    poses=dual(p.samples)
    for j,(row,q) in enumerate(zip(p.rows,poses)):
        if j%inc!=0:continue
        glass=row[12:15]
        M=Rot.from_quat(row[15:]).as_matrix()
        t=p.observations[j,0]
        aa=skin(palms[:,:3],palms[:,3:],q)
        bb=skin(sleeves[:,:3],sleeves[:,3:],q)
        parts=[aa[palms[:,6]>0],aa[palms[:,6]<0],bb[sleeves[:,6]>0],bb[sleeves[:,6]<0]]
        values=[]
        for h in parts:
            values.extend(nearest(h,None,p.table,glass,p.dock,M,None,None))
        face=p.hp+(p.face-p.hp)@radrot(*row[3:5]).T+vec(.42,.32,.18)*row[2]
        values.append(nearest(face,None,p.table,glass,p.dock,M,None,None)[2])
        if p.observations[j,2]>=.99:touch.append(values[-1])
        values.extend([min(aa[:,2])-p.table[2],max(parts[1][:,0])])
        collect.append([t]+values)
    result=arr(collect)
    names=['time']+[x+y for x in ['R','L','A','B'] for y in ['top','dish','cup','book']]+['head','dy','reach']
    out=work/('Check%02d.tsv'%p.i)
    np.savetxt(out,result,fmt='%.5f',delimiter='\t',header='\t'.join(names),comments='')
    print(p.i,'table / saucer / glass / left page = gaps in mm. Right hand, left hand, right sleeve, left sleeve')
    print(result[:,1:17].min(0).reshape(4,4).round(1))
    print('Head',round(result[:,17].min(),2),'at',round(result[result[:,17].argmin(),0],2),'at sip',np.round([min(touch),max(touch)],2), 'farthest reach %.1f cm'%max(result[:,-1]))
    if len(result)==N:
        shipped=np.loadtxt(data/'Samovar.tsv')[p.k*N:(p.k+1)*N]
        assert shipped.shape==(N,21) and np.all(np.isfinite(result))
        assert np.max(abs(shipped[:,:19]-p.rows))<.000001
        assert np.min(result[:,1:18])>-.028,('interference',p.i)
        assert np.min(result[:,3])<.69 and np.max(result[:,3])<.86,('grip',p.i)
        assert max(touch)<1.97 and min(touch)>.31 and len(touch)>=32,('sip',p.i)
        near=result[:,8 if p.reader else 5]
        assert .49<near.min()<1.015 and np.count_nonzero(near<1.12)>500,('left',p.i)
        width=shipped[:,14]-shipped[0,14]
        assert (width>=-1e-5).all() and np.sum(width>.14)>160
        assert abs(width[0])+abs(width[-1])<.001
        for b in range(12):
            assert np.max(abs(np.diff(shipped[:,b])))<1.025
    return result
if __name__=='__main__':
    import hashlib,json
    names=[]
    for i in seats:
        p=Seat(i).play(130 if 'quick' in sys.argv else N)
        check(p,1 if 'quick' in sys.argv or 'full' in sys.argv else 4)
        names.extend([work/('Check%02d.tsv'%i),cache/('Patio%02d.tj'%i)])
    if 'full' in sys.argv and 'quick' not in sys.argv:
        names.extend([data/'Samovar.tsv',data/'Covers.tsv',work/'Samovar.tga',cache/'Estekan.tj'])
        def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
        (work/'ServiceCheck.json').write_text(json.dumps({str(n.relative_to(work.parent.parent).as_posix()):sha(n) for n in names},indent=2))
