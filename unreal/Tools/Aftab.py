"""Original shops at the western end of the story route.
The low wall follows the outer kerb. The jewel box, teahouse and mural are fictional.
Store coordinates face the street, with local +X out and -Y to the reader's right.
"""
from Frontage import *
from Souk import lamp
from Signsmith import script
from Books import table,jacket,slab
from Parterre import bunch

teal='085461';leaf='22755c';crimson='a43124';wh='fff0cd';gold='d39e49';walnut='643e29';black='212828'
def lightbox(m,line,p,w,h,col=wh,classic=False):
    script(m,line,p,w,h,col,mat='Light',depth=.028 if h>.239 else .008,
           style='NotoNastaliqUrdu' if classic else 'Vazirmatn',weight=684 if classic else 750,stroke=1.6 if classic else .0,detail=5)
def bookshelf(scene):
    # Physical point of contact for the game's first fork. The moon sign and the
    # hand-bound books belong to the same street that is visible in free drive.
    record=min(json.loads((root/'_work'/'addresses.json').read_text()),key=lambda a:abs(a['station']-191.))
    assert record['shop']==2,record
    m=Mesh('MahBooks',scene)
    yaw=record['yaw']-90.
    rng=seed('Half moon on the spines')
    center=arr(record['xyz'])
    with m.at(center,yaw):
        for bayno,y in enumerate([-.014,-1.16,1.161,2.175,-2.174]):
            size=.921 if bayno<3 else .658
            if bayno==2:continue
            with m.at((-.101,y,0.)):
                m.box('Timber',(-.338,0.,1.278),(.064,size,2.051),walnut)
                for d in [-1,1]:
                    m.box('Timber',(-.18,d*size*.49,1.28),(.311,.039,2.121),'986c44')
                for n,z in enumerate([.291,.641,.991,1.341,2.026,2.391]):
                    m.box('Wood',(-.178,0.,z),(.327,size+.011,.037),'956532')
                    if n==3:
                        with m.at((-.035,0.,z+.347),0,.567):jacket(m,(bayno+1)%4)
                    elif n<5:
                        for j in range(2):slab(m,vec(-.224,(j-.5)*size*.465,z+.019),size*.455,.288,rng,j)
                m.box('Light',(-.058,0.,2.34),(.032,size-.092,.021),'ffe3b7')
        # A golden moon over the threshold.
        m.tube('Metal',(.044,-2.54,2.49),(.856,-2.54,2.49),.025,'b58d5b',10)
        with m.at((.619,-2.54,2.133),90.):
            m.tube('EnamelPaint',(-.046,0,0),(.046,0,0),.342,'142340',n=48)
            for d in [1.,-1.]:
                with m.at((d*.051,0,0),0 if d>0 else 180.):
                    m.hoop('Lustre',O,.301,.013,'ffd993',axis=X,n=40)
                    m.disc('Light',X*.003,.221,'ffe7b6',X,n=48)
                    m.disc('EnamelPaint',X*.006+Z*.057+Y*.062,.184,'122340',X,n=48)
                    script(m,'ماه',X*.032+Y*.054+Z*.041,.254,.177,'ffdd95',mat='Light')
    g=walk(192.73,10.12,.014)
    table(scene,m,g,yaw)
    scene.light(g+1.39*Z,'ffdf9a',9.,1.681)
    m.bake(flags=2,maxD=111.)

def drink(m,p,shade,seed0=0):
    with m.at(p):
        m.lathe('Glaze',O,[(0.,.023),(.004,.028),(.032,.031),(.104,.036),(.137,.043),(.142,.043)],shade,18)
        for v in [.005,.107,.139]:
            m.hoop('Chrome',Z*v,.027+v*.107,.0019,'d7ebe0',Z,24,4)
        m.disc('White',Z*.142,.042,wh,Z,n=18)
        m.ball('Plaster',(0,.003,.147),(.032,.032,.024),'fff2bd',n=10)
        m.tube('Silk',(.005,.014,.137),(.021,.031,.226),.0024,crimson if seed0%2 else teal,n=6)
        m.tube('Silk',(.021,.031,.226),(.041,.055,.247),.0024,crimson if seed0%2 else teal,n=6)
def cantaloupe(m,p,s,rng):
    with m.at(p,rng.uniform(-36.,36.),s):
        m.ball('Cement',O,(.119,.124,.124),rng.choice(['cfce6f','e2c677','c6c171','caba61']),n=15,v=10)
        a=np.linspace(-1.47,1.473,9)
        for b in np.arange(0.,tau,tau/9):
            r=polar(b,.121)
            q=r[None,:]*np.cos(a[:,None])+Z*.124*np.sin(a[:,None])
            m.pipe('Cement',q,.0041,'a19a51',n=3)
        m.tube('Timber',Z*.118,Z*.138+.01*X,.009,'5e5331',n=5,r2=.006)
def cornice(m,w,rng):
    # Louvered deep shade and scalloped crimson awning with ivory end binding.
    for s in [-1.,1.]:
        for k in range(3):
            y=s*(.5*w-.13-k*1.51)
            m.tube('Metal',(-.248,y,2.36),(1.04,y,2.619),.022,teal,n=8)
            m.tube('Metal',(-.211,y,3.113),(1.04,y,2.627),.018,teal,n=8)
    m.tube('Metal',(1.021,-w*.5,2.626),(1.021,w*.5,2.626),.032,teal,n=9)
    for j in range(21):
        y0=w*(j/21-.5)
        y1=w*((j+1)/21-.5)
        col='9c3029' if j%2 else 'f5deaf'
        ys=np.linspace(y0,y1,9)
        drape=np.cos(np.linspace(-pi*.5,pi*.5,9))
        mesh=arr([np.stack([np.full(9,x),ys,z-drop*drape],axis=1) for x,z,drop in
                   [(-.214,3.191,.001),(.324,2.869,.029),(1.053,2.663,.01),(1.057,2.592,.005),(1.057,2.531,.087)]])
        m.grid('Canvas',mesh,col)
        m.pipe('Silk',mesh[-1],.009,'f6ce8a',n=5)
def shop(scene):
    s=506.36;rise=.257
    g=walk(s,11.728,rise)
    yaw=az(s)-90.
    m=Mesh('PaludehHouse',scene);rng=seed('Summer cantaloupe')
    with m.at(g,yaw):
        # White stone plinth and recessed brass and jade storefront.
        m.box('Stone',(-.962,0.,-.538),(2.785,9.47,1.086),'9a8878')
        m.box('PaleStone',(.414,0.,-.426),(.637,9.426,.637),'d9cbac')
        m.box('Granite',(.304,0.,.028),(.336,9.403,.081),'dfd5be')
        m.box('Metal',(.468,.0,.047),(.029,9.404,.039),'8c7859')
        m.box('Timber',(-2.014,0.,1.63),(.25,9.327,3.311),walnut)
        m.rect('JuiceBar',(-1.847,0.,1.562),9.149,3.05,W,(.002,.003,.996,.994),right=-Y)
        m.box('White',(-.7,.0,3.163),(2.54,9.27,.194),'edd4ae')
        for d in [-1.,1.]:
            m.box('Brick',(-1.461,d*4.588,1.62),(3.94,.4,4.516),'d5b292')
            m.box('PaleStone',(.276,d*4.596,1.701),(.706,.568,3.81),'e9d3ad')
            for y in [-.134,.134]:m.box('Metal',(.639,d*4.596+y,1.732),(.037,.03,3.274),gold)
            m.box('Granite',(.261,d*4.59,.281),(.816,.716,.571),'b6ab95')
            for j in range(3):
                m.box('Metal',(.281,d*4.595,3.131+j*.1),(.884,.73,.068),'b58b54')
        # Pairs of service hatches, paper stacks and the fresh fruit on the counter.
        m.box('EnamelPaint',(.028,0.,.516),(.472,8.748,1.018),teal)
        m.bevel('PaleStone',(.052,0.,1.019),(.821,8.745,.086),.017,'faedce')
        m.box('Lustre',(.474,0.,.991),(.014,8.764,.013),gold)
        for y in np.arange(-4.24,4.29,.181):
            m.box('Glaze',(.279,y,.503),(.042,.162,.917),rng.choice(['337f70','478b74','4b9178','388876','3c8076']))
        for y in np.linspace(-4.3,4.3,7):
            m.box('EnamelPaint',(.218,y,1.981),(.108,.071,2.312),'116457')
            m.box('Lustre',(.276,y,1.991),(.018,.016,2.184),gold)
        for z in [2.479,2.961]:m.box('Metal',(.261,0,z),(.135,8.673,.061),gold)
        for j in range(6):
            y=(j-2.5)*8.6/6.
            if j not in (1,4):m.rect('ShowWindow',(.144,y,1.772),1.383,1.386,'9ccee720',right=-Y)
            lamp(m,(-.279,y,3.059),.47,brim=True)
            if j in (0,3,5):
                for k in range(4):
                    for b in range(2):
                        cantaloupe(m,(.123-.237*b,y+(k-1.5)*.256,1.183),rng.uniform(.871,1.043),rng)
                    if k<3:cantaloupe(m,(.007,y+(k-1.)*.256,1.365),.97,rng)
            else:
                for k,col in enumerate(['e7aa31','b4d873','ecb350','e9e5c2','a5cd69']):
                    drink(m,(.193,y+(k-2)*.168,1.063),col,k)
            scene.light(m.point((.331,y,2.352)),'ffd8ac',12.7,2.23)
        cornice(m,9.182,rng)
        m.bevel('Timber',(-.081,0.,3.812),(1.213,9.877,1.421),.064,'573a26')
        m.bevel('EnamelPaint',(.477,0.,3.847),(.272,9.721,1.259),.045,'145b4c')
        for z in [3.297,3.338,4.339,4.39]:m.box('Lustre',(.634,0.,z),(.072,9.571,.032),'fee3a8')
        lightbox(m,'آبمیوه و بستنی شمیرون',(.701,.0,3.86),6.83,.861,'ffdb86',True)
        for d,word in [(-1.,'فالوده'),(1.,'بستنی')]:
            m.tube('Metal',(.62,d*4.07,3.833),(.677,d*4.07,3.833),.44,'c03828',n=32)
            m.hoop('Light',(.691,d*4.07,3.833),.397,.013,'ffd492',axis=X,n=32)
            lightbox(m,word,(.733,d*4.07,3.847),.581,.371,wh,True)
        for k in range(6):
            y=(k-2.5)*1.591
            m.tube('Metal',(.43,y,4.26),(.996,y,4.624),.037,'473524',n=6)
            m.ball('Metal',(1.0,y,4.579),(.097,.142,.066),black,n=10)
            m.disc('Fire',(1.,y,4.522),.073,'ffe6a8',-Z,n=12)
        m.box('Brick',(-3.678,.0,5.25),(6.398,9.793,4.075),'cfa57e')
        m.box('Stone',(-3.682,0.,7.367),(6.652,10.,.288),'dfceae')
        for k in range(5):
            y=(k-2.)*1.83
            m.box('Timber',(-.438,y,5.783),(.161,1.542,1.829),'71422a')
            with m.at((-.337,y,5.78),90.):apartment_window(m,O,1.414,1.673,k+4,'e6dcb7',.169)
            for t in [-.683,0.,.683]:
                m.box('Timber',(-.282,y+t,5.795),(.07,.048,1.702),'784c35')
            m.box('Stone',(-.25,y,4.911),(.531,1.698,.119),'d7bf97')
            m.box('Metal',(-.011,y,5.287),(.047,1.676,.049),black)
            for t in np.arange(-.791,.802,.16):m.tube('Metal',(-.013,y+t,4.944),(-.013,y+t,5.29),.012,black,n=5)
            for n in range(4):bunch(m,vec(-.138,y+(n-1.5)*.365,5.),rng.randrange(4),.407,rng)
        scene.block(m.point((-.6,0.,0.)),(.99,4.813),yaw)
    m.bake(flags=2,maxD=218.)

def ticket(scene):
    s=513.66
    g=walk(s,11.283,.041);yaw=az(s)-90.
    m=Mesh('StopKiosk',scene)
    # A municipal service and charging point. The circular amber pulse
    # repeats the icon on the lacquered housing of the robot.
    with m.at(g,yaw):
        m.bevel('Cement',(-.092,0.,.003),(1.352,2.551,.346),.031,'ded6c7')
        for u in [-.927,.927]:
            m.bevel('EnamelPaint',(-.152,u,1.402),(.307,.213,2.68),.043,'163939')
            for z in [.283,2.373,2.49]:m.box('Lustre',(-.156,u,z),(.323,.225,.033),'db9c55')
        m.bevel('EnamelPaint',(-.112,0.,1.334),(.59,1.789,2.349),.072,'337a77')
        m.bevel('Glaze',(.191,0.,1.382),(.116,1.657,1.837),.053,'e5dbc3')
        m.bevel('Rubber',(.26,.183,1.593),(.073,.926,.689),.029,'141f22')
        m.box('EnamelPaint',(.302,.183,1.592),(.018,.83,.614),'062a31')
        for v in [.118,.146]:
            m.hoop('Light',(.327,.363,1.613),v,.009,'ffbc4b',axis=X,n=32)
        for j in range(12):
            p=vec(.332,.361,1.611)+Y*.187*cos(j*tau/12)+Z*.187*sin(j*tau/12)
            m.ball('Fire',p,(.009,.012,.012),'a6eeee',n=6)
        lightbox(m,'روز',(.329,.361,1.619),.165,.109,'ffd58d',True)
        lightbox(m,'۲۰:۱۷',(.328,-.063,1.686),.252,.085,'f3f7c1')
        for i,k in enumerate([.135,.219,.203,.111]):
            m.box('Light',(.324,-.159+k*.5,1.584-i*.037),(.009,k,.015),['4fa5a5','2d9991','ffd58d','2e827c'][i])
        m.bevel('Metal',(.296,-.546,1.397),(.096,.298,.524),.024,'415056')
        m.bevel('DarkGlass',(.348,-.546,1.483),(.044,.252,.281),.017,'142333')
        for i in [-1,0,1]:
            for j in [-1,0,1]:m.bevel('Light',(.371,-.546+j*.062,1.461+i*.051),(.011,.041,.03),.004,'43a3ad',steps=1)
        m.bevel('Metal',(.274,0.,1.026),(.16,1.516,.081),.032,'676868')
        m.box('Rubber',(.257,.17,1.121),(.037,.469,.06),'242c2e')
        for z in np.arange(.541,.871,.051):m.box('Metal',(.251,0.,z),(.039,1.42,.017),'776b5c')
        m.bevel('EnamelPaint',(.022,0.,2.536),(.849,2.15,.497),.09,'163939')
        m.bevel('Metal',(.162,0.,2.836),(1.466,2.441,.156),.069,gold)
        m.box('Light',(.714,.0,2.739),(.08,2.239,.032),'f1ecca')
        for y in np.linspace(-1.,1.,6):m.box('DarkGlass',(.182,y,2.924),(1.28,.371,.029),'272e42')
        lightbox(m,'ایستگاه ولیعصر',(.502,0.,2.551),1.886,.312,'ffe7ae')
        for y in [-1.312,1.312]:
            m.tube('Metal',(.422,y,-.177),(.422,y,.733),.069,teal,12)
            m.hoop('Light',(.422,y,.651),.069,.011,wh,axis=Z,n=12)
            m.ball('Lustre',(.422,y,.733),(.072,.072,.063),gold,n=12)
            scene.block(m.point((.422,y,0)),(.085,.085),yaw)
        scene.light(m.point((.822,0.,2.547)),'fde6bf',27.,2.74)
        scene.block(m.point((-.121,.0,.0)),(.592,1.111),yaw)
    m.bake(flags=2,maxD=167.)
def arc_walls(scene):
    m=Mesh('PomegranateWall',scene)
    rng=seed('Homa over water')
    from Sundown import festoon
    wall=11.432
    def interval(a,b,H,stone,shade,k):
        # Distance across the real outer arc, including the additional length gained
        # on the outside of a bend. Use it for brick courses, coping and lamp spacing.
        stations=np.linspace(a,b,int((b-a)*8)+2)
        span=cumulative(walk(stations,wall))
        n=max(1,int(round(span[-1]/3.243)))
        cuts=np.interp(np.linspace(0,span[-1],n+1),span,stations)
        basez=np.max(walk(stations,wall)[:,2])+.033
        points=[]
        for j in range(n):
            u,v=cuts[j:j+2]
            a1=walk(u,wall+.232);b1=walk(v,wall+.232)
            ctr=(a1+b1)*.5
            length=dist(b1[:2]-a1[:2])
            yaw=degrees(atan2(b1[1]-a1[1],b1[0]-a1[0]))-90.
            centre=vec(ctr[0],ctr[1],basez)
            with m.at(centre,yaw):
                w=length+.147
                m.box(stone,(0.,0.,H*.5-.612),(.472,w,H+1.193),tone(shade,rng.uniform(.963,1.046)))
                m.box('Stone',(.202,.0,-.113),(.316,w+.022,1.229),'b19d7f')
                m.box('Granite',(.221,0.,.514),(.39,w+.044,.078),'c1ae8e')
                m.box('PaleStone',(.026,0.,H+.018),(.676,w+.081,.172),'dbc399')
                if k==0:
                    for x in [-.482,.482]:m.box('Brick',(.234,x*w,H*.48),(.226,.212,H*1.021),'caa280')
                    m.box('Metal',(.122,0.,H+.639),(.036,w,.069),black)
                    for y in np.arange(-.484*w,.491*w,.163):
                        m.tube('Metal',(.122,y,H+.119),(.122,y,H+.821),.017,black,n=6)
                        m.tube('Metal',(.122,y,H+.716),(.122,y,H+.89),.041,gold,n=5,r2=.001)
                elif k==2:
                    y=1.46+.13*np.cos(j)
                    m.bevel('Timber',(.234,0.,y),(.211,1.386,1.559),.025,'564438')
                    m.box('EnamelPaint',(.344,0.,y),(.019,1.318,1.478),'134039')
                    with m.at((.372,0.,y),0.,1.244):jacket(m,j%4)
                scene.block(centre,(.358,length*.501),yaw)
                if j%3==1 and k!=1:
                    lamp(m,(.434,.0,H+.041),.173,brim=True)
                    scene.light(m.point((.58,0.,H-.327)),'ffcf8f',13.,2.863)
            points.append(centre+Z*(H+.831))
            if k!=1:
                st=(u+v)*.5
                scene.place('CourtyardTree%d'%rng.randrange(5),walk(st,16.716),yaw+36.,rng.uniform(.92,1.234),maxD=329.)
                if k==0 or j%2==0:scene.place('Chenar%02d'%rng.randrange(8),walk(st+.27,15.83),yaw,rng.uniform(.822,1.043),maxD=222.)
                if k==0 and j%2==0:
                    z=walk(v,10.872)
                    scene.place('Shrub%d'%rng.randrange(3),z,yaw,.861,maxD=97.)
        return stations,span,basez
    interval(496.,502.21,2.432,'Brick','daa575',0)
    interval(511.2,521.37,2.936,'Ochre','cdc095',0)
    interval(521.37,530.21,3.604,'Brick','f2cda6',2)
    # Curved mosaic ahead of the garden entrance.
    a,b=530.21,536.27
    stations,span,ground=interval(a,b,5.188,'Brick','d59e71',1)
    s=stations[::-1]
    def edge(k,z):
        q=walk(s,wall-k)
        q[:,2]=ground+z
        return q
    bottom=.628
    H=dist(np.diff(edge(.036,bottom),axis=0)).sum()/3.
    def band(key,z0,z1,offset,c,texture=False):
        u=edge(offset,z0);v=edge(offset,z1)
        f=cumulative(u)
        UV=texgrid(f/f[-1],[1.,0.]) if texture else None
        # The ascending axis of the image is -s. Facing inwards.
        m.grid(key,[u,v],c,UV,n=np.tile(-np.c_[right(s),s*0.],(2,1,1)),flip=True)
    band('Parvaz',bottom,bottom+H,.138,'fff6e5',True)
    for h in (bottom,bottom+H):
        m.pipe('EnamelPaint',edge(.119,h),.055,'054362',n=7)
        m.pipe('Lustre',edge(.164,h),.013,'e5b453',n=6)
    for t in [a,b]:
        g=walk(t,wall-.132)
        g[2]=ground
        with m.at(g,az(t)-90.):
            m.box('Granite',Z*2.27,(.381,.362,5.812),'c8a782')
            m.box('Stone',Z*5.171,(.681,.684,.211),'efdec3')
            m.hoop('Light',(.0,.0,5.378),.18,.022,wh,Z,n=20,sides=6)
            m.ball('Glaze',Z*5.472,(.214,.214,.246),'358288',n=16)
    for t in np.linspace(a+.51,b-.51,5):
        q=walk(t,wall)
        q[2]=ground+5.123
        with m.at(q,az(t)-90.):
            m.tube('Metal',(-.16,0.,-.02),(.692,0.,.281),.028,black,6)
            m.bevel('Metal',(.673,0.,.217),(.189,.493,.131),.024,black,r=(0,37.,0.))
            m.box('Fire',(.638,0.,.162),(.115,.414,.073),'ffdc95',r=(0,37.,0.))
            scene.light(m.point((.849,0.,-.396)),'ffddac',32.,4.328)
        scene.place('CourtyardTree%d'%rng.randrange(5),walk(t,19.43),az(t),rng.uniform(1.246,1.87),maxD=344.)
    interval(b,543.991,3.928,'Brick','e8b682',0)
    interval(543.991,550.632,3.6,'Brick','d1b697',2)
    interval(550.632,562.56,2.729,'Ochre','e6d2ab',0)
    interval(575.11,589.797,2.701,'Brick','cba382',0)
    for u,v in [(516.,527.),(527.,539.),(539.,551.),(551.,562.)]:
        x=walk(u,5.524,5.51);y=walk(v,5.517,5.49)
        for p in [x,y]:
            m.tube('Metal',p+Z*.206,p-5.732*Z,.038,'2c5553',n=7)
            scene.block(p,(.069,.063))
        festoon(m,x,y,.913,rng,False)
    m.bake(flags=2,maxD=287.)
def apartments(scene):
    rng=seed('Return toward the square')
    st=568.915;yaw=az(st)
    g=walk(st,11.568,.183)
    w=dist(xy_at(575.229,11.6)-xy_at(562.32,11.6))
    scene.place('Imarat02',g,yaw,(w/base,1.,1.),maxD=292.)
    for k in range(2):
        scene.place('Dokan%02d'%([10,21][k]),g+rot(yaw)@vec((k-.5)*.5*w,0.,0.),yaw,(w/base,1.,1.),maxD=158.)
    scene.block(g+rot(yaw)@vec(0.,4.42,.0),(w*.5,5.011),yaw)
    # Window ledges, footings, foliage and the worn lower part of the district.
    m=Mesh('PocketGarden',scene)
    for t in [499.,518.449,522.11,529.117,537.218,541.318,551.86,554.826,557.682,578.858,582.331,586.636]:
        c=walk(t,10.542);yaw=az(t)
        with m.at(c,yaw):
            m.bevel('Granite',Z*.179,(2.019,.712,.522),.038,'ccb8a3')
            m.box('Soil',Z*.455,(1.884,.594,.081),'654322')
            for g in range(8):
                bunch(m,vec((g-3.5)*.239,rng.uniform(-.13,.13),.49),rng.randrange(4),rng.uniform(.63,.94),rng)
            scene.block(c,(1.01,.367),yaw)
    m.bake(flags=2,maxD=125.)
def main():
    scene=Layout('Aftab')
    bookshelf(scene);shop(scene);ticket(scene);arc_walls(scene);apartments(scene);scene.save()
    path=data/'districts.txt'
    if 'Aftab' not in path.read_text().split():
        path.write_text(path.read_text().rstrip()+'\nAftab\n')
if __name__=='__main__':main()
