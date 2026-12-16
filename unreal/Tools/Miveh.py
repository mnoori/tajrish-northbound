"""A fruit seller beneath the eaves of Tajrish. Dimensioned in metres.
The shop points in local +X. All exposed writing is shaped Persian geometry.
"""
from Taraz import *
from Signsmith import script
from Taraz import frame as station
import Produce
green='0e514b';oxblood='891e30';gold='efba60';warm='fdedc2'
def face(m,txt,p,w,h,c='292529',style='NotoNastaliqUrdu',weight=570,mat='Solid',detail=4,depth=0.):
    script(m,txt,arr(p),w,h,c,-Y,Z,mat,depth=depth,style=style,weight=weight,detail=detail)
def digits():
    for j,letter in enumerate('۰۱۲۳۴۵۶۷۸۹'):
        m=Mesh('BaghNum%d'%j)
        face(m,letter,O,.0324,.0457,'6af779','Vazirmatn',776,'GrocerLED',6)
        m.save()
def machine(m):
    # A central instrument on four levelling feet with a stainless tray.
    for x in [.297,.542]:
        for s in [-1,1]:
            m.tube('Rubber',(x,s*.193,.883),(x,s*.193,.907),.021,'23252b',n=14)
    m.bevel('Rubber',(.433,0,.912),(.347,.486,.041),.018,'292c2a',steps=2)
    m.bevel('EnamelPaint',(.427,0,.991),(.348,.487,.144),.026,'d8c9a5',steps=3)
    m.bevel('Rubber',(.424,0,.974),(.351,.49,.007),.008,'424641')
    m.bevel('EnamelPaint',(.412,0,1.067),(.324,.483,.084),.019,'f4e6c8',steps=2)
    for s in [-1.,1.]:
        for k in range(13):
            m.box('Rubber',(.331+.012*k,s*.2445,1.014),(.005,.0016,.037),'564d43')
        for x in [.311,.438]:
            m.tube('Chrome',(x,s*.165,1.106),(x,s*.165,1.133),.019,'85877c',n=16)
    m.bevel('Rubber',(.376,0,1.134),(.251,.501,.017),.01,'484f4b')
    m.bevel('Metal',(.376,0,1.144),(.2632,.5288,.019),.009,'e0d5bb',steps=3)
    m.bevel('Chrome',(.376,0,1.1515),(.2619,.5281,.007),.003,'ebefe8',steps=2)
    # Slightly raised screen beneath a smoked plastic visor.
    with m.at((.614,0,1.018),rot(0,28)):
        m.bevel('EnamelPaint',(-.037,0,0),(.087,.492,.160),.016,'165149',steps=3)
        m.bevel('Metal',(.004,0,0),(.012,.463,.141),.006,'d9b975')
        m.bevel('Rubber',(.01,0,0),(.008,.459,.137),.003,'283836')
        m.bevel('Metal',(.015,.052,.0),(.005,.281,.102),.003,'577667')
        m.bevel('DarkGlass',(.018,.052,0),(.005,.269,.092),.002,'0f231c')
        face(m,'گرم',(.021,-.049,0.),.042,.027,'69e281','Vazirmatn',693,'GrocerLED')
        face(m,'میزان',(.0146,-.151,.036),.076,.033,'f7cf71','NotoNastaliqUrdu',680)
        for j,col in enumerate([oxblood,'7faca3','f2c367']):
            with m.at((.017,-.116-j*.036,-.019)):
                m.bevel('Rubber',O,(.008,.03,.035),.004,'121411')
                m.bevel('Car',(.005,0.,.001),(.008,.026,.03),.004,col,steps=2)
                m.box('Solid',(.0097,0,0),(.001,.015,.002),warm)
                if j==1:m.box('Solid',(.0099,0,0),(.001,.002,.016),warm)
        for y in [-.211,.211]:
            for z in [-.048,.048]:
                m.tube('Metal',(.013,y,z),(.017,y,z),.005,'aba77e',n=10)
                m.box('Rubber',(.0172,y,z),(.001,.008,.001),'695635',rot(0,0,-32))
    # Ribbed apple wood trays. Top planes match the physics to a tenth of mm.
    for s in [-1,1]:
        with m.at((.376,s*.3948,0)):
            m.bevel('Timber',Z*.951,(.251,.222,.136),.012,'c18046',steps=2)
            for k in range(3):
                m.box('Timber',(.129,0,.911+k*.04),(.01,.23,.03),'dda561')
            m.bevel('Timber',Z*1.032,(.2642,.255,.046),.009,'e4b871',steps=2)
            m.bevel('Canvas',Z*1.056,(.263,.253,.012),.005,'edf1c4',steps=2)
            for j in range(4):
                p=idle(j)/100.-vec(.376,.3948,0.)
                d=vec(p[0],s*p[1],1.0621)
                m.hoop('Canvas',d,.0481,.0008,'cca453',Z,n=32,sides=4)
                # Dots mark the original positions without identifying the mass.
                count=j+1+(4 if s<0 else 0)
                for dot in range(count):
                    m.disc('Solid',d+X*.0505+Y*((dot-(count-1)*.5)*.0057),.0018,green,Z,n=7)
            face(m,'شمیرون',(.1346,0.,.951),.134,.027,green,'NotoNastaliqUrdu',660)
    # A braided lead is clipped loosely to the back of the bench.
    m.pipe('Rubber',[(.271,.185,.94),(.238,.215,.904),(.25,.243,.891),(.29,.252,.887),(.559,.249,.887),(.632,.292,.887),(.67,.391,.887),(.689,.559,.887)],.0037,'313837',n=6)

def hem(m,L,w,hue,rng,edge):
    # Drop a folded vinyl cloth over the front of a table. A slack catenary
    # between snaps, bias wrinkles and a narrow stitched strip along the hem.
    n=round(135*w)+1
    y=np.linspace(-w*.5,w*.5,n)
    uu=np.linspace(.0,1.,29)
    def drape(u):
        x=L*.5
        roll=.021
        phase=rng.uniform(0,tau)
        p=np.linspace(-.065,.065,9)
        fold=.009*np.sin(37.*y+phase+u*1.331)+.007*np.sin(67.*y-3.*u)+.0033*np.sin(113.*y-2.*u*y)
        f=np.exp(-((abs(y)-w*.5)/.021)**2)
        sag=.037*np.sin(8.71*y+u+.11)+.013*np.sin(21.*y+u)
        z=-u*(edge+sag)-.008*f
        return np.stack([x+.009+fold*u**1.24-.031*f,y+u*u*sag*.107,z],1)
    p=np.stack([drape(t)for t in uu])
    sh=1.-.207*abs(np.sin(18.*p[:,:,1]))*(uu[:,None]**2)+.035*np.sin(87.*p[:,:,1])
    m.grid('MarketCloth',p,tone(hue,sh),flip=True)
    m.pipe('Canvas',p[-1],.0036,'d69f5b',n=5)
    m.pipe('Canvas',p[-2]+.002*X,.0011,'f2ddc3',n=4)
    m.bevel('MarketCloth',-.012*Z,(L+.015,w+.014,.024),.011,hue,steps=2)
def bench(m,x,y,z,L,w,hue,rng,edge):
    with m.at((x,y,z)):
        m.box('Timber',-.111*Z,(L,w,.182),'946038')
        for s in [-1,1]:
            for t in [-1,1]:
                a=vec(s*(L*.5-.044),t*(w*.5-.044),0)
                m.box('Metal',a-(z*.5+.019)*Z,(.059,.059,z-.025),'5a6555')
                m.box('Rubber',a-(z-.028)*Z,(.066,.066,.055),'4b473d')
            m.box('Timber',(0.,s*(w*.5-.041),-.84*z),(L-.12,.037,.096),'835636')
        for j in range(3):
            m.box('Timber',(.0,.0,-z+.143+j*.148),(L-.074,w-.107,.139),['774626','936031','79502b'][j])
        hem(m,L,w,hue,rng,edge)
def basket(m,L,w,h,col,rng):
    # Reusable stackable crates with real open lattice, drain slots and rims.
    m.box('Rubber',(0.,0.,.015),(L-.029,w-.029,.03),tone(col,.683))
    for d,du,r in [(L,w,0),(L,w,180),(w,L,90),(w,L,-90)]:
        with m.at(O,r):
            x=d*.5-.012
            for z,b,a in [(h-.011,.019,.019),(.022,.017,.023),(.009,.012,.015),(h-.045,.019,.009),(h*.499,.009,.009)]:
                m.box('Car',(x,0,z),(b,du-.012,a),col)
            n=max(5,int(du/.052))
            stations=np.linspace(-du*.5+.019,du*.5-.019,n+1)
            for k,y in enumerate(stations):
                edge=k in [0,n]
                m.box('Car',(x,y,h*.5),(.018 if edge else .012,.024 if edge else .007,h-.018),tone(col,1.036 if edge else .981))
                if k<n:
                    m.tube('Car',(x,y,.021),(x,stations[k+1],h-.047),.00375,col,n=4,caps=False)
                    m.tube('Car',(x,stations[k+1],.021),(x,y,h-.047),.00308,col,n=4,caps=False)
            for s in [-1.,1.]:
                m.box('Car',(x-.002,s*(du*.5-.044),h*.5),(.015,.014,h-.01),tone(col,.897))
            # Recess behind the handle keeps its outline legible.
            m.bevel('Rubber',(x-.008,0.,h-.029),(.016,.124,.031),.008,tone(col,.356))
    m.box('Canvas',(0.,0.,h-.064),(L-.035,w-.035,.016),'7c7143')
    # Brown paper inside each opening. Leave the front edge irregularly folded.
    for yy in [-1,1]:
        m.box('Canvas',(0.,yy*(w*.5-.028),h*.5),(L-.059,.008,h-.029),'c1ab72')
    for xx in [-1,1]:
        m.box('Canvas',(xx*(L*.5-.028),0.,h*.5),(.008,w-.061,h-.04),'cfb57c')
    n=43
    y=np.linspace(-w*.49,w*.49,n)
    fold=.0019*np.sin(102.*y+1)+.0026*np.sin(69.*y)+np.array([rng.uniform(-.0015,.0015) for i in y])
    depth=.028+.021*np.sin(21.*y+1.39)+.043*np.exp(-((y-w*.21)/.066)**2)
    sheets=[]
    for x,z,f in [(-.041,-.053,0.),(-.027,.004,0.),(-.019,.014,0.),(.0,.011,0.),(.006,.004,.07),(.009,0.,.53),(.017,0.,1.)]:
        sheets.append(np.stack([L*.5+x+fold*(f*2.+.5),y+fold*f*.7,h+z-depth*f+fold],1))
    m.grid('Canvas',np.stack(sheets),'f6e6ca')
def sprig(m,p,rng,scale=1.):
    with m.at(p,rot(rng.uniform(-180.,180.),rng.uniform(-13.,24.),rng.uniform(-48.,48.)),scale):
        u=np.linspace(0.,1.,10)[:,None]
        y=np.linspace(-1.,1.,5)[None,:]
        x=.113*u+0*y
        z=.012*np.sin(pi*u)+.006*abs(y)*np.sin(pi*u)-.016*u**3
        q=np.stack([x,.024*np.sin(pi*u)**.78*y+.009*np.sin(3.8*u),z],2)
        m.grid('Solid',q,tone(rng.choice(['33722a','759626','518732','567829']),.901+.16*u+.139*abs(y)))
        m.pipe('Solid',q[:,2]+Z*.0006,.00071,'afaf48',n=4)
        for j in (2,4,6):
            for s in [-1,1]:m.tube('Solid',q[j,2]+Z*.00061,q[j+2,s*2+2],.00029,'79943e',n=4,caps=False)
def tag(m,txt,p,rng,top=False):
    with m.at(p,rot(rng.uniform(-9.,9.),rng.uniform(7.5,17.),rng.uniform(-4.9,6.2))):
        col=rng.choice(['912d2b','202e74','133554'])
        m.box('Timber',(-.011,.006,-.112),(.008,.018,.222),'cd9543')
        m.bevel('Canvas',O,(.009,.239,.106),.0048,'fdedac' if top else 'faf4e6')
        m.box('Solid',(.0048,.0,.041),(.001,.215,.002),col)
        m.box('Solid',(.0048,.0,-.042),(.001,.201,.002),col)
        m.box('Solid',(.005,-.100,0),(.001,.009,.071),'df392d')
        face(m,txt,(.0054,.008,.0),.174,.078,col,'NotoNastaliqUrdu',682)
        m.box('Canvas',(.0058,.0,-.043),(.0015,.058,.026),'e4d090',r=rot(0,0,6.))
        m.tube('Metal',(.006,0,-.037),(.009,0,-.037),.0024,'816739')


def bounty(m,k,L,w,h,rng):
    # Crates carry two layers. Interstitial sockets on the top layer
    # are staggered over each group of four fruit below.
    d=[.0759,.0611,.0793,.0723][k]
    nx=int((L-.043)/d);ny=int((w-.044)/d)
    n=0
    for layer in range(2):
        for i in range(nx-layer):
            for j in range(ny-layer):
                idx=rng.randrange(555)
                x=(i-.5*(nx-layer-1))*d
                y=(j-.5*(ny-layer-1))*d
                r=.492*d*rng.uniform(.974,1.016)
                rad=100.*r
                weight=density[k]*4.*pi*rad**3/3.*[.945,1.112,.905,.936][k]
                if layer and rng.random()<.096:continue
                shape=Product(idx,k,weight,res=16 if layer else 12)
                p=vec(x+rng.uniform(-.0011,.0011),y+rng.uniform(-.0014,.0014),h-.056+.01*shape.minimum+d*.693*layer)
                with m.at(p,rot(rng.uniform(-180,180),rng.uniform(-18,17),rng.uniform(-16,18))):
                    shape.put(m,stem=layer and rng.random()<.786,shade=rng.uniform(.963,1.113) if layer else rng.uniform(.741,.914))
                if layer and rng.random()<.064:
                    sprig(m,p+vec(.0,.0,r-.006),rng,rng.uniform(.39,.864))
                n+=1
    return n
def brand(m,p,small=False):
    with m.at(p,0,.331 if small else 1.):
        # The two halves of an apricot are this shop's mark.
        for s in [-1.,1.]:
            a=Y*s*.033
            m.ball('EnamelPaint',a,(.014,.079,.086),'e95d31' if s<0 else 'ff963c',rot(0,0,s*24),n=25,v=12)
            m.ball('Car',a+vec(.012,.012*s,.017),(.004,.043,.044),'ffbe66',n=16,v=10)
        m.ball('Metal',(.012,.044,.109),(.008,.061,.023),'90b146',rot(0,0,-24),n=17,v=8)
        m.pipe('Timber',[(.018,.0,.051),(.019,.005,.098),(.019,-.019,.132)],.006,'67372a',n=8)
def awning(m,rng):
    for side in [-1,1]:
        y=1.358*side
        m.tube('Metal',(-.121,y,.018),(-.121,y,2.866),.033,green,n=8)
        m.tube('Metal',(-.121,y,2.047),(.662,y,2.587),.016,'8b8759',n=8)
        m.tube('Metal',(-.122,y,2.862),(.858,y,2.569),.021,green,n=8)
        for z in [.114,.983,1.815,2.042]:
            m.tube('Metal',(-.121,y,z-.028),(-.121,y,z+.028),.041,'dbb671',n=8)
        m.pipe('Rubber',[(-.156,y,2.541),(.39,y,2.58),(.766,y,2.483),(.86,1.335*side,2.496)],.008,'443921',n=6)
    m.bevel('Timber',(.83,0.,2.464),(.092,2.804,.341),.026,'743e29',steps=2)
    m.bevel('EnamelPaint',(.869,0.,2.466),(.031,2.769,.318),.012,green)
    for s in [-1.,1.]:
        m.tube('Metal',(.885,-1.363,2.465+s*.137),(.885,1.363,2.465+s*.137),.0061,gold,n=8)
        brand(m,(.887,s*.899,2.443))
        for j in range(6):
            p=vec(.893,s*(1.101+.034*j),2.464)
            m.ball('Metal',p,(.008,.007,.018+.021*(j%3)),gold,r=rot(0,0,-14*s),n=8,v=4)
    face(m,'باغ شمیرون',(.894,.0,2.471),1.351,.244,'ffdfa6','NotoNastaliqUrdu',710,'Sign',7,.008)
    # Alternating cotton widths. A pressed cotton scallop casts each shadow.
    for i in range(15):
        col='1f6862' if i%2==0 else 'efd9a3'
        v=(i-7)*.185
        x,y=np.meshgrid(np.linspace(-.168,.83,16),np.linspace(v-.0925,v+.0925,8),indexing='ij')
        z=2.857-.27*x-.044*np.sin(pi*(x+.168))+.007*np.cos(y*69.)
        m.grid('Canvas',np.stack([x,y,z],2),col,flip=True)
        r=np.linspace(-1.,1.,15)
        end=2.253-.064*np.sqrt(np.maximum(0.,1.-r*r))
        a=np.linspace(0.,1.,6)[:,None]
        q=np.stack([.861+.011*np.sin(4.*r+.128*i)+.009*a*a,v+r*.0925+a*.0,2.311+a*(end-2.311)],2)
        m.grid('Canvas',q,col,flip=True)
        m.pipe('Canvas',q[-1],.0039,gold,n=6)
    # A shallow fluorescent fitting plus period enamel shades.
    for j in [-1,1]:
        y=1.017*j
        m.tube('Rubber',(.26,y,2.704),(.26,y,2.258),.007,'35342b',n=6)
        m.lathe('Metal',(.26,y,2.081),[(.0,.159),(.014,.161),(.021,.153),(.097,.108),(.117,.057),(.184,.035),(.196,.013)],'c77c3e',n=28)
        m.hoop('Metal',(.26,y,2.083),.161,.006,gold,Z,n=32,sides=7)
        m.ball('Light',(.26,y,2.081),(.13,.13,.023),'ffdfa8',n=19,v=7)
        # Lift pins attach bunches to hooks at different heights.
        m.pipe('Metal',[(.646,y,2.56),(.646,y,2.228),(.673,y,2.203),(.688,y,2.219)],.0038,'b6b2a4',n=6)
        Produce.bunch_of_bananas(m,vec(.657,y,2.214),rng)
    m.bevel('Metal',(.62,0.,2.473),(.111,1.618,.036),.012,'c3ae83')
    m.bevel('Light',(.62,0.,2.457),(.08,1.601,.027),.012,'ffebd7')
def assembly():
    m=Mesh('BaghShop')
    rng=seed('A kilo of summer')
    # Fixed plate at the centre, shelves stepping down to the main aisle.
    bench(m,.541,0.,.884,.591,1.134,'b62436',rng,.247)
    machine(m)
    awning(m,rng)
    for s in [-1.,1.]:
        for j,(x,z,h,k,col) in enumerate([(-.015,1.008,.144,2 if s==1 else 1,'17748c'),(.407,.864,.153,0 if s==1 else 3,'efad21'),(.838,.713,.159,1 if s==1 else 2,'214883'),(1.178,.489,.178,3 if s==1 else 0,'157656')]):
            L=[.354,.456,.38,.285][j];w=.797
            y=s*.985
            bench(m,x,y,z,L,w,'aa2031' if s>0 else '8f2130',rng,.198)
            with m.at((x,y,z)):
                basket(m,L,w,h,col,rng)
                bounty(m,k,L,w,h,rng)
                if j in [0,1,3]:
                    tag(m,labels[k],(.054,.191*s,h+.159),rng,j==1)
    # Customers can rest a bag on the low rail above the crates at their feet.
    bench(m,1.078,0.,.474,.459,1.114,'b6212e',rng,.271)
    for s in [-1,1]:
        with m.at((1.078,s*.275,.474)):
            basket(m,.449,.532,.173,'187e99' if s==1 else 'bb2c28',rng)
            bounty(m,2 if s==1 else 1,.449,.532,.173,rng)
        m.tube('Metal',(.811,s*.5,.775),(.811,s*.5,.899),.011,'967351',n=8)
    m.tube('Chrome',(.811,-.501,.899),(.811,.501,.899),.013,'cec6a4',n=13)
    # Hand lettered shop card, set below the scale's sightline.
    m.bevel('Timber',(.862,.0,.783),(.029,.742,.184),.012,'713925')
    m.bevel('EnamelPaint',(.875,0,.783),(.014,.718,.158),.006,'f5d991')
    face(m,'یه کیلو تابستون',(.884,0.,.781),.461,.119,oxblood,'NotoNastaliqUrdu',704,detail=6)
    for s in [-1,1]:
        brand(m,(.886,.284*s,.774),True)
        m.tube('Metal',(.855,.237*s,.893),(.855,.237*s,.836),.006,'dbbf79')
        m.tube('Metal',(.881,.333*s,.786),(.887,.333*s,.786),.004,'b99566',n=9)
    print('BaghShop',m.save(),flush=True)
def produce():
    # Replacing this one stall must not shift the street plan or population.
    before={k:(data/('Fruit.'+k)).read_bytes()for k in ['residents','obstacles','lights']}
    Produce.furnish()
    assert all((data/('Fruit.'+k)).read_bytes()==b for k,b in before.items())
    line=next(t for t in (data/'Fruit.plan').read_text().splitlines()if t.startswith('BaghShop'))
    assert np.linalg.norm(arr(line.split()[1:4])-station()[0])<1.e-5
if __name__=='__main__':digits();assembly();produce()
