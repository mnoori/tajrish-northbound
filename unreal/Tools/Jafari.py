"""Jafari. An old corner bookshop, deep balconies and the sloping street to Tandis.
All commercial names and the precise architecture, including the roof, are fictional.
"""
from West import *
from JafariPlan import wedge
from Books import windowset
from Signsmith import script
from Shahrdari import old_light,litter_bin
from Darband import at_slope
from Maleki import balcony
blue='204657';walnut='5d4232';red='843736';copper='8e5233';ochre='d9b895'
def dormer(m,q):
    with m.at(q):
        m.box('Stucco',(0.,.401,.556),(1.441,1.162,1.129),'f1e2cb')
        m.box('Timber',(0.,-.182,.576),(1.19,.102,.91),'cbbfa5')
        m.box('DarkGlass',(0.,-.245,.576),(.985,.055,.843),'374957')
        for x in np.linspace(-.51,.51,4):
            m.box('Metal',(x,-.291,.576),(.041,.103,.881),'ead4b4')
        m.box('Metal',(0.,-.289,.683),(1.079,.084,.058),'ead4b4')
        m.box('PaleStone',(0.,-.282,.107),(1.336,.227,.111),'decaa6')
        m.box('Timber',(0.,-.273,1.11),(1.588,.168,.117),'efd7ab')
        m.raw('Stucco',[[-.764,-.19,1.102],[.764,-.19,1.102],[0.,-.19,1.509]],[[0,1,2]],'d5b999')
        for s in [-1,1]:
            m.box('EnamelPaint',(.423*s,.427,1.283),(.995,1.641,.091),'9b4435',(0,-s*27.,0.))
            m.box('Metal',(.423*s,-.389,1.271),(1.012,.121,.097),'e5c48e',(0,-s*27.,0.))
        m.tube('Metal',(0,-.468,1.53),(0,1.237,1.53),.076,'774034',8)
def pavilions(m,mid,heading,roof):
    with m.at(np.r_[mid,roof],heading):
        # Folded metal roof with two dormers toward the fountain.
        m.box('PaleStone',O,(10.14,9.34,.288),'e7d0ab')
        for angle,w,d in [(0,10.217,9.446),(90,9.446,10.217),(180,10.217,9.446),(270,9.446,10.217)]:
            with m.at((0,0,.139),angle):
                base=-d*.5
                pts=arr([(-w*.5,base,0),(w*.5,base,0.),(w*.5-1.94,base+1.94,2.413),(-w*.5+1.94,base+1.94,2.413)])
                m.quad('EnamelPaint',pts,'8b3338')
                for j in np.linspace(-w*.5,w*.5,round(w/.29)+1):
                    q=vec(j,base,0.)
                    r=vec(j,base+1.94,2.413)
                    r=lerp(q,r,min(1.,(w*.5-abs(j))/1.94))
                    if dist(r-q)>.052:m.tube('Metal',q,r,.033,'b7534e',n=6,caps=False)
                m.tube('Metal',pts[0],pts[3],.077,'a64842',n=8)
                m.tube('Metal',pts[0],pts[1],.082,'703934',n=8)
                if angle==0:
                    for x in [-2.32,2.32]:dormer(m,(x,base+.349,.398))
                elif angle!=180:dormer(m,(.328,base+.349,.398))
        m.box('EnamelPaint',Z*2.557,(6.38,5.587,.169),'803732')
        m.box('Stucco',(1.984,1.511,2.981),(.59,.711,1.245),'bda88a')
        m.box('Metal',(1.984,1.511,3.597),(.673,.802,.138),'964539')
def bookshop(scene,rng):
    m=Mesh('JafariBooks',scene)
    shape=outline(596637311,.128);v=arr(shape.exterior.coords)
    c=arr(shape.centroid.coords[0]);h=4.667+4*3.144+altitude(*c)
    wallRim(m,shape,h,-.648,'Ochre','c19774',.63)
    base=h-4*3.144
    stoneband(m,shape,base,.356,.316,'e2cdad')
    stoneband(m,shape,h-.295,.343,.171,'dec7a6')
    stoneband(m,shape,h-.149,.274,.139,'a99778')
    for idx,(a,b) in enumerate(zip(v,v[1:])):
        w,yaw=facing(a,b)
        if idx==3:continue
        q=(a+b)*.5
        for j in range(2):
            p=atgrade(lerp(a,b,(.5+j)*.5),.118)
            with m.at(p,yaw):
                merch(m,w*.5,[2,12,2,10,11,21][idx*2+j],rng)
                scene.block(m.point([.548,0.,.0]),(.773,w*.251),yaw)
                scene.light(m.point([1.542,0.,2.536]),'fbd597',33.,3.2)
        p=atgrade(q,0.)
        with m.at([*q,base],yaw+90.):
            if idx==1:
                m.bevel('Timber',(0,-1.433,-.874),(w+.269,.261,1.027),.032,'40271d')
                m.box('EnamelPaint',(0,-1.576,-.874),(w+.091,.068,.876),'1c4453')
                script(m,'کتابفروشی شمیران',(0,-1.656,-.861),w*.826,.781,'ffdd8f',right=-X,depth=.063,mat='Light')
                for d in [-1,1]:
                    m.box('Metal',(0,-1.623,-.874+d*.441),(w+.162,.073,.033),'e2ba77')
                    for i in range(3):
                        m.hoop('Lustre',vec(d*(w*.403+i*.211),-1.64,-.874),.168,.023,'eab968',axis=Y,n=16,sides=6)
            for i in range(5):
                x=(-.5+i*.25)*w
                m.box('PaleStone',(x,-.284,6.127),(.356 if i%2==0 else .219,.84,12.43),'dfc7a4')
                for z in [.256,12.163]:
                    m.box('PaleStone',(x,-.317,z),(.536,1.084,.25),'edd1a5')
            for k in range(4):
                z=k*3.144
                m.box('PaleStone',(0.,-.416,z+.053),(w+.189,1.158,.217),'d4b799')
                m.box('Cement',(0.,-.914,z-.061),(w+.211,.163,.092),'685343')
                for j in range(4):
                    x=(j-1.5)*w*.25
                    bw=w*.25-.357
                    door=(j==1 or j==2) and (idx==1 or k%2==1)
                    zc=z+(1.521 if door else 1.809)
                    wh=2.481 if door else 1.895
                    m.box('Metal',(x,-.117,zc),(bw+.1,.204,wh+.222),'594337')
                    apartment_window(m,(x,-.241,zc),bw,wh,rng.randrange(16),rng.choice(['e3c7a6','ddd8ca','adbabc','e5d1b3']),.35 if (k+j)%4==0 else .028)
                    for d in [-.49,-.16,.16,.49]:
                        m.box('Timber',(x+d*bw,-.284,zc),(.051,.077,wh+.117),walnut)
                    for d in [-.5,.283,.5]:
                        m.box('Timber',(x,-.29,zc+d*wh),(bw+.101,.091,.054),walnut)
                    m.box('PaleStone',(x,-.284,zc-.51*wh),(bw+.137,.633,.102),'e6c99e')
                    if not door and (k+j+idx*3)%7==0:ac(m,x,z+.428,.79,rng)
                if idx==1 or k%2==1:
                    with m.at((0.,-.338,z+.206)):
                        depth=1.007
                        aw=w*.481
                        m.box('PaleStone',(0,-.48,.0),(aw+.159,1.21,.193),'ecd7b7')
                        for z1 in [.188,.268,.914,1.124]:
                            m.box('Lustre',(0,-depth,z1),(aw+.08,.057,.054),'674736')
                        for x in np.linspace(-aw*.499,aw*.499,27):
                            m.box('Lustre',(x,-depth,.631),(.041,.044,1.03),'775541')
                        for x in np.linspace(-aw*.414,aw*.414,6):
                            m.hoop('Lustre',vec(x,-depth-.05,.589),.213,.027,'c19454',axis=Y,n=12,sides=5)
                        for d in [-1,1]:
                            m.box('Metal',(d*.5*aw,-.489,1.124),(.052,1.149,.061),'624436')
                            if (idx+k+(d+1)//2)%3:
                                g=vec(d*aw*.254,-1.057,1.059)
                                m.box('EnamelPaint',g,(1.157,.266,.228),'985337')
                                scene.place('Bahari%d'%rng.randrange(4),m.point(g+.097*Z),yaw,(.502,.416,.516),maxD=119.)
        if idx==1:
            pavilions(m,c,yaw+90.,h)
            windowset(scene,m,p,yaw,w)
    m.bake(flags=2,maxD=371.)
    precinct(scene,'JafariSteps',outline(596637310),1,rng,[0,1],1,'d2bc99',12,True)
def rows(scene,rng):
    for k,lot,n,j,s in wedge():
        shape=orient(lot.simplify(.51),sign=-1.)
        p=arr(shape.exterior.coords)
        edges=[i for i,(a,b) in enumerate(zip(p,p[1:])) if ((facing(a,b)[1]<-42 or abs(facing(a,b)[1])>122.) if k<7 else (facing(a,b)[1]>51. or facing(a,b)[1]<-147.))]
        col=rng.choice(['c8b899','c3bcac','d5b68d','dccfb7','e4cca4','b6aea1'])
        precinct(scene,'JafariCommercial%02d'%k,shape,n,rng,edges,clad=j,hue=col,key=s,hero=k<4)
def street(scene,rng):
    m=Mesh('JafariFixtures',scene)
    for x,y in [(44.712,95.717),(45.19,108.651),(61.631,111.06),(62.11,92.57),(69.426,92.131),(78.32,91.072),(89.83,89.47),(102.74,87.658),(117.94,85.438),(130.71,83.503),(146.74,80.716)]:
        if masks().distance(Point(x,y))<.59:continue
        g=atgrade([x,y],.119)
        old_light(m,g,5.381)
        scene.block(g,(.146,.145))
        if x>78.:
            p=atgrade([x-2.4,y-.2],.12)
            scene.place('Chenar%02d'%rng.randrange(8),p,rng.randrange(360),rng.uniform(.647,.894),maxD=211.)
            scene.block(p,(.264,.261))
    for x,y in [(45.02,97.048),(47.38,109.169),(59.39,95.299),(75.88,90.931)]:
        g=atgrade([x,y],.114)
        litter_bin(m,g,-83.)
        scene.block(g,(.357,.674),-83.)
    for x,y,a in [(45.424,98.161,41.),(45.65,98.97,217.),(58.37,95.16,-41.),(50.191,95.268,96.),(44.69,102.77,6.61),(64.2,92.94,-51.),(60.667,113.23,-53.)]:
        scene.resident(atgrade([x,y],.119),a)
    m.bake(flags=2,maxD=180.)
if __name__=='__main__':
    rng=seed('The book in the window')
    scene=Layout('Jafari');bookshop(scene,rng);rows(scene,rng);street(scene,rng);scene.save()
