"""Scene dressing for the produce hall. One module is a 2.96 m wide trestle.
An underlay is always visible beneath the individually modeled fruit.
"""
from Tekiyeh import *
from Souk import produce
colors=['f98b14','a41314','ecc741','a61220','7aa72f','c4a269','970b27','f8cf20']
labels=['نارنگی','سیب قرمز','سیب زرد','انار','لیمو ترش','گردو','گیلاس','لیمو']
def fruitcloud(m,base,k,rng):
    # Alternating rows of soft ellipsoids. Dim the backs and contact areas per vertex.
    r0=[.047,.048,.048,.062,.041,.033,.023,.044][k]
    z0=[1.,.96,.96,1.,1.32,.92,1.,1.28][k]
    ratio=.916 if k not in (4,7) else .85
    rows=max(2,round(.37/(r0*1.76)))
    cols=max(3,round(.53/(r0*1.99)))
    samples=[];radii=[];shades=[]
    for i in range(rows):
        for j in range(cols-i%2):
            x=(i-(rows-1)*.5)*r0*1.733+rng.uniform(-.14,.14)*r0
            y=(j-(cols-i%2-1)*.5)*r0*1.983+rng.uniform(-.14,.14)*r0
            z=.169+r0*.51+rng.uniform(-.27,.26)*r0+.11*(1.-abs(x*4.99)**1.67)*(1.-abs(y*3.3)**1.61)
            r=r0*rng.uniform(.901,1.104)
            samples.append(vec(x,y,z));radii.append(vec(r*ratio,r,r*z0));shades.append(rng.uniform(.812,1.154))
            if k==3 and (i+j)%3!=0:
                p=base+vec(x,y,z+r*.872)
                m.tube('Solid',p,p+Z*.023,.008,rng.choice(['68170d','781f23']),n=5,r2=.013)
            if (k in (0,1,2,4)) and rng.random()<.145:
                p=base+vec(x,y,z+r*.878)
                m.ball('EnamelPaint',p+vec(.02,.007,.006),(.039,.015,.0033),'34671a',r=(rng.randrange(0,360),3,41),n=6,v=4)
    n=9
    a,b=np.meshgrid(np.linspace(0.,tau,n+1),np.linspace(-pi/2,pi/2,6))
    u=np.stack([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)],axis=-1)
    if k in [1,2,3]:u[:,:,2]*=1.-.171*np.power(u[:,:,2],8.)
    xyz=base+arr(samples)[:,None,None,:]+u[None,:,:,:]*arr(radii)[:,None,None,:]
    nrm=unit(u[None,:,:,:]/arr(radii)[:,None,None,:])
    sh=arr(shades)[:,None,None]*(.836+.217*u[:,:,2])*(1.-.641*abs(u[:,:,2])**21)
    f=faces(6,n+1)[None,:,:]+np.arange(len(samples))[:,None,None]*6*(n+1)
    m.raw('EnamelPaint',xyz,f,tone(colors[k],sh),nrm,uv=xyz[...,:2]*8.44)
def bunch_of_bananas(m,p,rng):
    with m.at(p,rng.randrange(180),rng.uniform(.89,1.34)):
        m.tube('Solid',O,Z*-.251,.024,'837437',n=6)
        for i in range(3):
            z=-.036-i*.083
            for j in range(7):
                phi=360./7*(j+.5*i)
                with m.at((0,0,z),phi,rng.uniform(.81,1.14)):
                    path=arr([(.007,0.,.0),(.049,0.,-.033),(.088,0.,-.081),(.109,0.,-.139),(.14,0.,-.181),(.17,0.,-.192)])
                    m.pipe('EnamelPaint',path,[.009,.023,.026,.024,.019,.007],tone('f6c624',rng.uniform(.858,1.1)),n=6,caps=True)
                    m.ball('Solid',path[-1],(.009,.008,.007),'392d22',n=5,v=3)
def stand(index):
    m=Mesh('Harvest%02d'%index);close=Mesh('Bushel%02d'%index)
    rng=seed(m.name);width=2.96
    col=['923428','23595b','224b69','ac6c2e','813847','3d6142','206d94','594236'][index]
    m.box('Timber',(0.,0.,.379),(1.296,2.943,.719),'684830')
    for i in range(4):
        for s in (-1.,1.):
            m.box('Timber',(.643,s*.726,.137+i*.172),(.038,1.396,.124),'b28654')
            m.box('Timber',(.0,s*1.471,.126+i*.177),(1.33,.028,.117),'aa8053')
    for f in [-1,1]:
        m.box('Metal',(.629,f*1.411,.367),(.117,.124,.754),'6d6558')
        m.box('EnamelPaint',(-.616,f*1.464,1.497),(.036,.059,2.99),'416a50')
        m.tube('Metal',(-.616,f*1.464,2.423),(.176,f*1.464,2.917),.014,'9c947a',6)
        m.tube('Metal',(-.623,f*1.464,2.948),(.471,f*1.464,2.947),.018,'6b6054',6)
    m.box('EnamelPaint',(.376,0.,2.949),(.044,width,.032),'567564')
    for j in range(3):
        p=vec(.381,(j-1)*.937,2.917)
        lamp(m,p,rng.uniform(.091,.488),rng.choice(['ffdaa1','ffefce','ffefd0','fff6e4']),j==1)
        if index%3 and j!=0:
            p-=vec(.138,.341,.0)
            m.tube('Rubber',p,p-Z*.543,.005,'3c342e',4,caps=False)
            bunch_of_bananas(m,p-Z*.543,rng)
    m.box('Timber',(.0,0.,.73),(1.364,2.974,.083),'8d6338')
    # Tiered sloping displays, with the front edge visible under an overhanging cloth.
    m.box('Canvas',(.673,0.,.584),(.022,width,.39),col)
    for z,d in [(.432,.024),(.482,.009),(.734,.017)]:
        m.box('Canvas',(.689,0.,z),(.009,width+.004,d),'f7d691')
    palette=[[3,4,0,1,3],[7,6,4,0,2],[0,2,1,7,0],[1,4,3,2,4],[2,4,7,3,0],[6,1,3,0,2],[4,7,1,4,3],[0,1,4,2,3]][index]
    for i in range(5):
        y=(i-2)*.586
        for j in range(3):
            x=.498-j*.466
            h=.84+.315*j
            tilt=-(18.5+4.46*j)
            k=palette[(i+(1 if j>1 and index%2 else 0))%5]
            if j>0:
                from Pallet import trestle
                trestle(m,x,y,index,i,k,j,col)
                m.box('Timber',(x+.157,y,.823+.17*j),(.036,.568,.321*j),'ba895c')
            with m.at((x,y,h),(0.,tilt,.0)):
                highbox(m,O,.571,.461,.179,'d6ae71' if j%2==0 else 'c39460',side=False)
                produce(m,k,.457,.573,.171,rng,.107,False)
            with close.at((x,y,h),(0.,tilt,.0)):fruitcloud(close,O,k,rng)
        if (index+i)%4==2:
            z=rng.uniform(1.871,1.917)
            m.tube('Metal',(-.52,y,1.41),(-.43,y,z),.009,'524137',n=5)
            with m.at((-.409,y,z),(rng.uniform(-7,7),0,rng.uniform(-7,7))):
                m.box('Timber',O,(.029,.422,.217),'d7ac64')
                m.box('Solid',(.016,0,0),(.007,.402,.193),'1b2520')
                channel(m,labels[k],vec(.022,0,0),.351,.142,'fff1d3','fff2d4',0.,'White',w=422)
    for j in range(2):
        with m.at((.929,(-1 if j==0 else 1)*.973,.023),rng.uniform(-6,6)):
            n=rng.randrange(1,3)
            for f in range(n):highbox(m,Z*f*.236,.534,.473,.231,'b48245')
            tray(m,0.,0.,.233*n,palette[j],rng,.552,.482,3.,.196,full=True)
    for y in [-.605,.364]:
        m.rect('Shadow',vec(.0,y,.026),3.35,3.217,'120c08fb',right=X,up=Y)
    return m,close
def build():
    for index in range(8):
        m,d=stand(index)
        print(m.name,m.save(),d.save(),flush=True)
if __name__=='__main__':build()

def counters(scene,rng):
    m=Mesh('HallEquipment',scene)
    level=P.floorZ+.022
    with m.at(np.r_[P.a,level],P.az):
        # Two banks of paired trestles separated by a stocking aisle. Vendors stand behind the mounds.
        seq=list(range(8))*4;rng.shuffle(seq)
        for j in range(2):
            center=(6.396,15.934)[j]
            for i in range(6):
                x=30.453+i*3.064+(.429 if i>2 else 0.)
                k=rng.random()
                if i in (2,3) and j==1:continue
                if rng.random()<.541:
                    scene.resident(m.point([x+rng.uniform(-.514,.51),center,0.]),P.az+rng.choice([-93,101])+rng.randrange(-29,22))
                for sign in [-1,1]:
                    y=center+sign*1.592
                    yaw=P.az+sign*90.
                    p=m.point([x,y,.0])
                    variant=seq.pop()
                    if i+j*3+(2 if sign==1 else 0) in (5,6,8):
                        scene.place('Besat%02d'%rng.choice([2,3,6,7]),p,yaw,maxD=61.)
                        scene.block(p,(.806,1.401),yaw)
                    else:
                        scene.place('Harvest%02d'%variant,p,yaw,maxD=78.)
                        scene.place('Bushel%02d'%variant,p,yaw,maxD=16.31)
                        scene.block(p,(.779,1.489),yaw)
                        for d in [-.965,.975]:
                            scene.block(p+rot(yaw)@vec(.923,d,0),(.273,.289),yaw)
                    if i%2==0:
                        scene.light(m.point([x+.392,y+.79*sign,2.268]),rng.choice(['ffe1b8','fff2dc','ffe0b2']),66.,4.84)
                    if rng.random()<.526:
                        scene.resident(m.point((x+rng.uniform(-.742,.746),y+sign*rng.uniform(1.392,1.724),.0)),yaw+180.+rng.uniform(-46.,22.))
                    for a in [-1,1]:
                        q=vec(x+1.278*a,y-.552*sign,.0)
                        m.tube('Metal',q,q+Z*2.928,.029,'3e5e46',n=5)
                        m.tube('Rubber',q+Z*2.918,q+Z*3.449+Y*(center-q[1]),.009,'27251e',n=4)
                if (i+j)%3==1:
                    p=vec(x+.82,center,.0)
                    with m.at(p,0.):
                        highbox(m,O,.657,.604,.324,'bf966b')
                        highbox(m,Z*.33,.663,.604,.324,'c29360')
                        m.box('Metal',Z*.71,(.641,.659,.105),'827d72')
                        m.tube('Metal',Z*.706,Z*1.093,.078,'66645f',8)
                        m.box('Solid',Z*.934,(.284,.471,.147),'445549')
                        m.box('White',Z*.924,(.296,.388,.088),'83e654')
                        m.tube('Chrome',Z*1.013,Z*1.152,.151,'c3c6c2',n=19,r2=.316)
                        m.hoop('Chrome',Z*1.144,.317,.019,'faf4d6',Z,n=20)
                    scene.block(m.point(p),(.326,.354),P.az)
            for x,l in ([(28.8,47.683)] if j==0 else [(28.801,35.157),(40.981,47.765)]):
                m.tube('EnamelPaint',(x,center,3.471),(l,center,3.471),.035,'427455',6)
                for d in [x,l]:
                    m.tube('EnamelPaint',(d,center,.064),(d,center,3.472),.059,'427455',7)
                    m.tube('Metal',(d,center,3.353),(d,center,3.49),.079,'929e8d',6)
                    scene.block(m.point([d,center,0]),(.067,.067))
                for x0 in np.arange(x+.71,l-.65,1.46):
                    lamp(m,(x0,center,3.472),rng.uniform(.472,.973),'fff1cd',rng.random()<.326)
        for j,(x,y,yaw,k) in enumerate([(28.223,6.333,180.,0),(28.341,15.978,180.,2),(48.36,6.173,0.,6),(48.14,15.741,0.,3),
                                      (35.623,16.12,0.,5),(40.741,16.,180.,3),(38.17,22.939,-90.,7),(43.568,23.093,-90.,2),
                                      (36.641,-.542,90.,2),(32.928,-.534,90.,5),(26.886,23.034,-90.,3)]):
            p=m.point((x,y,.0));r=P.az+yaw
            if j==0:
                scene.place('BaghShop',p-rot(r)@vec(.304,0.,0.),r,maxD=69.,flags=2)
            else:scene.place('Besat%02d'%k,p,r,maxD=78.)
            scene.block(p+rot(r)@vec(.249,0,0),(.778,1.413),r)
        for x,y,r in [(24.17,4.76,-132),(26.308,17.013,-17),(28.948,20.47,-74),(30.16,11.488,-118),
                        (34.518,20.941,86),(33.758,19.98,-101),(37.086,10.942,104),(37.56,12.201,-170),
                        (41.62,11.705,75),(46.78,1.301,-31),(47.108,10.677,111),(49.817,12.277,34),
                        (49.819,20.104,59),(38.566,17.662,-27),(38.188,16.223,177)]:
            scene.resident(m.point([x,y,0.]),P.az+r)
    m.bake(flags=2,maxD=106.)

def furnish():
    scene=Layout('Fruit')
    counters(scene,seed('Shamiran orchard'))
    scene.save()
