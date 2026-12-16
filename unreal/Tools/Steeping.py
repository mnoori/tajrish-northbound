"""Runtime terrace pieces. The glass sits inside the hand and the porcelain
stays on the table. A prop can be re-used with any palm sized by TeaRig.
"""
from Form import *
from Fill import VU,RU,pivot,thickness,bottom
import Adab,Samovar
import shutil
ivory='fae7c5';gilt='c8914a';red='862713';teal='105157'
def place(m,i,turn):
    # Keep the original chair angle when transforming a saucer from the
    # visitor's wrist space back into the table assembly.
    people=np.loadtxt(data/'Covers.tsv')
    A=people[people[:,0]==i][0]
    rot0=rot(A[4])
    w=Adab.Seat(i)
    point=A[1:4]+.01*rot0@vec(*w.at,0.)
    p=rot(turn).T@(point-m.P);p[2]=.758
    assert dist(p[:2])<.345
    table=(rot0.T@(m.P+.758*Z-A[1:4]))*100.
    assert dist(table-w.table)<.008,(table,w.table)
    with m.at(p,A[4]-turn):
        # The foot of the glass lands on this 12.9 mm flat base.
        m.lathe('EnamelPaint',O,[(.0,.038),(.004,.043),(.010,.071),(.018,.079),(.024,.080),(.023,.071),
                  (.014,.049),(.0129,.0337),(.0129,.001)],ivory,n=42)
        m.disc('EnamelPaint',Z*.0129,.0015,ivory,Z,14)
        m.hoop('Lustre',Z*.02365,.079,.00156,gilt,n=54,sides=6)
        m.hoop('Lustre',Z*.01898,.059,.00123,gilt,n=46,sides=5)
        for n in range(28):
            a=n*tau/28.
            m.ball('EnamelPaint',polar(a,.069,.02221),(.0029,.0059,.00135),teal if n%2 else gilt,degrees(a),n=8,v=4)
        # Occlusion toward the centre of the plate, fading before the gold rim.
        for r0,r1,a,b in [(.0,.026,'2a110554','2a110542'),(.026,.043,'2a110542','2a110500')]:
            rings=arr([ring(36)*q+Z*(.0133 if q<=.026 else .0142) for q in (r1,max(.0001,r0))])
            tint0=np.repeat(arr([tint(b),tint(a)])[:,None],37,axis=1)
            m.grid('Shadow',rings,tint0,uv=np.full((2,37,2),.5))
        # Keep sugar cubes on the side opposite the knuckles.
        for n in range(2):
            m.bevel('Canvas',(.018*n-.009,-.048,.0238),(.014,.014,.015),.00141,'fff8df',-12.+21*n)
def estekan():
    m=Mesh('Estekan')
    # The origin is half way up the waist where the palm closes.
    with m.at(-.01*pivot*Z):
        outer=list(zip(VU*.01,RU*.01))
        inner=list(zip(VU[2:][::-1]*.01,(RU[2:][::-1]-thickness)*.01))
        m.lathe('Tulip',O,[(.0,.0001)]+outer+inner+[(.01*bottom,.019),(.01*bottom,.0001)],'e9e3d345',n=48)
        for z,r,size,col in [(.21,2.91,.082,gilt),(.44,2.91,.038,gilt),(9.68,3.,.063,'f1c585'),
                             (9.23,2.925,.066,gilt),(8.98,2.89,.028,gilt)]:
            m.hoop('Lustre',.01*z*Z,.01*r,.01*size,col,n=48,sides=6)
        m.hoop('Tulip',Z*.004,.026,.00245,'dfdece45',n=40,sides=8)
        # Top of the amber liquid. UV.u measures the row position between the
        # narrow waist and the surface, whose height comes from the current tilt.
    a=samples(48)
    ray=np.stack([np.cos(a),np.sin(a),0*a],axis=-1)
    rows=[];coords=[]
    for z in [.53,.64,1.17,2.44,4.82,6.1,6.55,7.08,7.74,8.181]:
        r=np.interp(z,VU,RU)-thickness
        rows.append(.01*(ray*r+(z-pivot)*Z))
        h=max(0.,(z-6.1)/(8.181-6.1))
        coords.append(np.array([[h,angle/tau] for angle in a]))
    m.grid('Chai',arr(rows),'681602',uv=arr(coords))
    N=len(a)
    v=np.vstack([Z*.01*(8.181-pivot),rows[-1]])
    uv=np.vstack([[-1.,.5],coords[-1]])
    m.raw('Chai',v,[(0,j,j+1) for j in range(1,N)],'762609',np.tile(Z,(N+1,1)),uv)
    print('Estekan',m.save())
    m=Mesh('EstekanMist')
    Samovar.warm(m,O,.364,.728)
    print('Mist',m.save())
def plan():
    from Barg import garden
    centres=[]
    for i,x,y,z,h,_,s in np.loadtxt(data/'Covers.tsv'):
        table=garden(*((3.705,4.328) if s else (3.221,-4.611)))
        centres.append((rot(h).T@(table+.758*Z-vec(x,y,z)))*100.)
    np.savetxt(Adab.work/'Saucers.dat',centres,fmt='%.8f')
    print('shared table reference',arr(centres).round(4))
def install():
    import TeaSequence
    plan()
    TeaSequence.generate()
    for index in Adab.seats:
        leaf='Patio%02d.tj'%index
        assert (Adab.work/leaf).exists(),'Run TeaRig and TeaSequence first'
        shutil.copyfile(Adab.work/leaf,cache/leaf)
    shutil.copyfile(Adab.work/'Samovar.tsv',data/'Samovar.tsv')
    estekan()
    import Barg
    Barg.build()
if __name__=='__main__':install()
