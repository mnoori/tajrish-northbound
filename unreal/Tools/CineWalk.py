"""Screenprints along the avenue. A brass and enamel installation. The six
films, their dates and graphic designs are all fictional, prepared for this game.
Forms are right-handed from +X, with letters drawn by HarfBuzz.
"""
from OrchardSpace import *
from Souk import lamp
from Sundown import festoon
black='202728'
green='153f3e'
gold='e5b55b'
white='fff1cd'
ribbon='9e351f'
pictures=[
    ('زیر پوست چنار','Under the Plane Tree','۱۳۵۱',32.032,1,117.),
    ('تا پرواز','Lift Off','۱۳۵۴',46.411,-1,99.),
    ('یک بلیت برای دو نفر','One Ticket for Two','۱۳۵۶',66.761,1,108.),
    ('بادبادک قرمز','The Red Kite','۱۳۶۸',78.535,-1,96.),
    ('یک چشم باز','One Eye Open','۱۳۷۳',98.989,1,108.),
    ('رقص نور','Dance of Light','۱۳۸۰',113.24,-1,117.)]
def print_panel(m,p,w,h,k,col=W):
    # Coordinates correspond to six separate panels on the square print plate.
    a=arr(p);q=vec(.0,-w*.5,.0);d=Z*h*.5
    m.quad('Cinema',[a-q-d,a+q-d,a+q+d,a-q+d],col,
           (1./3*(k%3)+.004,.5*(k//3)+.004,1./3-.008,.492),n=X,flip=True)
def poster(scene,k):
    fa,en,date,x,sign,lean=pictures[k]
    m=Mesh('Negativ%d'%k)
    for a in (-1.,1.):
        p=Y*(a*.518)
        m.bevel('Granite',p+Z*.171,(.416,.375,.384),.041,'d9c7ae')
        m.box('Metal',p+Z*.39,(.231,.222,.071),'373c3e')
        for h in [-.078,.078]:
            m.tube('Metal',p+Z*.391+Y*h,p+Z*2.617+Y*h,.023,'393e3b',n=7)
        m.tube('Metal',p+Z*.293,p+Z*2.664,.049,black,n=10)
        for h in [.455,.511,2.687]:
            m.tube('Lustre',p+Z*h,p+Z*(h+.049),.061,gold,n=9)
        m.ball('Lustre',p+Z*2.737,(.063,.063,.066),gold,n=10)
    m.bevel('Metal',Z*1.639,(.184,1.324,2.063),.041,black)
    m.bevel('Lustre',Z*1.641,(.21,1.222,1.966),.016,'c2985d')
    m.bevel('EnamelPaint',Z*1.641,(.219,1.187,1.931),.013,green)
    for dx in [-1.,1.]:
        with m.at(O,180 if dx<0 else 0):
            q=vec(.124,.0,1.801)
            m.box('Solid',q-X*.007,(.011,1.046,1.538),white)
            print_panel(m,q,1.022,1.515,k)
            script(m,fa,vec(.114,.0,.876),1.02,.211,white,-Y,Z,'White',depth=.0,weight=735,detail=5)
            for off in [-1.,1.]:
                m.box('Metal',vec(.116,off*.356,.74),(.009,.32,.006),gold)
                m.tube('Metal',vec(.104,off*.263,2.638),vec(.218,off*.263,2.771),.016,'383735',n=6)
            script(m,date,vec(.118,.0,.74),.191,.063,'efba72',-Y,Z,'White',style='Vazirmatn',detail=5)
            m.bevel('Metal',vec(.241,.0,2.747),(.172,.808,.091),.031,'323530')
            m.box('Light',vec(.26,.0,2.699),(.087,.684,.016),'ffeac6')
    scene.tris+=m.save()
    y=5.494*sign;yaw=-sign*lean
    move(scene,m.name,x,y,.073,yaw,maxD=112.)
    physical(scene,x,y,.209,.685,yaw)
    scene.light(pt(x,y-sign*.172,2.711),'ffd8a7',16.,1.814)
    return [k,*pt(x,y,1.811),yaw+yaw0]
def reel(m,p,r,color='#e2bb76'):
    with m.at(p,0,r):
        m.disc('Lustre',O,.973,color,normal=-X,n=45)
        m.hoop('Metal',-.023*X,.914,.034,'915122',axis=X,n=34,sides=7)
        m.hoop('Metal',-.024*X,.211,.042,'9b7547',axis=X,n=33,sides=7)
        for a in samples(5)[:-1]+.37:
            p=vec(-.026,.53*cos(a),.53*sin(a))
            m.disc('Solid',p,.248,black,-X,24)
            m.hoop('Metal',p-X*.021,.235,.018,'9a6734',axis=X,n=26,sides=5)
        m.tube('Metal',vec(-.188,0,0),vec(.118,0,0),.095,'91683c',n=10)
def emblems(m,p,r):
    with m.at(p,0.,r):
        m.bevel('Metal',O,(.146,1.392,.951),.073,'ad813b')
        m.box('Solid',vec(-.087,0.,0.),(.063,1.247,.756),black)
        for j in range(3):
            m.box('Metal',vec(-.122,-.149,.154-.134*j),(.018,.772,.045),gold)
        for s in [-1.,1.]:reel(m,vec(.0,s*.451,.815),.464)
        m.tube('Lustre',(0,.737,0.),(0,1.054,0.),.176,gold,n=15,r2=.349)
        m.tube('Metal',(0,1.06,.0),(0,1.073,0),.341,black,n=17)
        m.hoop('Metal',(0,1.076,.0),.338,.047,'d9b16a',Y,n=18)
        m.disc('Light',vec(.0,1.075,.0),.284,'ffd887',normal=Y,n=18)
def gateway(scene):
    # A fictional festival entrance. The pavilion is freestanding in front of
    # the garden. The framing glass is low enough that the museum remains visible.
    m=Mesh('Celluloid',scene)
    with m.at(P0,yaw0):
        x=22.46
        z=float(elev(x,0))
        for s in [-1.,1.]:
            p=local(x,5.32*s)
            h=z+4.883-p[2]
            with m.at(p):
                m.bevel('Stone',Z*.389,(1.214,1.197,.859),.046,'cdc5af')
                m.bevel('Granite',Z*.806,(1.343,1.297,.208),.031,'dbd1c3')
                m.box('Brick',Z*(h*.5+.32),(.956,.986,h-.67),'e9bb8c')
                for a in [-1.,1.]:
                    for b in [-1.,1.]:
                        m.tube('Metal',vec(a*.49,b*.46,.606),vec(a*.49,b*.46,h+.37),.072,'26443f',n=10)
                for zz in [1.022,h-.19]:
                    m.bevel('Stone',Z*zz,(1.123,1.166,.145),.026,'f0d8ad')
                m.box('EnamelPaint',vec(-.488,0.,2.589),(.097,.785,2.118),green)
                m.bevel('Lustre',vec(-.547,0.,2.589),(.033,.719,2.048),.018,gold)
                m.box('Solid',vec(-.563,.0,2.589),(.018,.671,1.993),green)
                emblems(m,vec(-.599,.0,2.805),.241)
                script(m,'سینما' if s>0 else 'فردوس',vec(-.587,.0,2.296),.571,.464,white,Y,Z,'White',detail=4)
                m.bevel('Metal',Z*(h+.31),(1.181,1.18,.596),.037,green)
                m.bevel('Lustre',Z*(h+.642),(1.342,1.34,.082),.023,gold)
                m.bevel('Metal',Z*(h+.741),(1.456,1.437,.139),.023,'1a3028')
                m.ball('Fire',Z*(h+1.015),(.24,.24,.263),'ffda89',n=16)
            physical(scene,x,5.32*s,.623,.619)
        with m.at((x,.0,z+4.819)):
            m.bevel('Metal',O,(.778,10.27,.213),.034,black)
            m.bevel('EnamelPaint',vec(.0,.0,.448),(.548,10.043,.879),.061,green)
            for h in (.031,.891):
                m.box('Lustre',Z*h,(.664,10.064,.064),gold)
            m.box('Metal',Z*.931,(.766,10.126,.094),'233e35')
            for side in [0,180]:
                with m.at(O,side):
                    script(m,'باغ فردوس',vec(-.331,.0,.468),3.598,.729,white,Y,Z,'White',depth=.039,detail=6,weight=748)
                    script(m,'موزهٔ سینمای ایران',vec(-.321,3.123,.459),2.431,.434,'f5d694',Y,Z,'White',depth=.01,style='Vazirmatn',weight=616,detail=4)
                    for j,t in enumerate(['BAGH-E FERDOWS','CINEMA MUSEUM']):
                        script(m,t,vec(-.312,-3.151,.641-j*.34),2.292,.224,'ffdc98',Y,Z,'White',depth=.0,style='Vazirmatn',weight=634,detail=3)
                    for s in [-1.,1.]:
                        m.box('Lustre',vec(-.333,1.704*s,.453),(.036,.031,.668),gold)
                        for y in np.linspace(.083,4.623,24):
                            m.ball('Light',vec(-.401,y*s,-.018),.042,'ffcb81',n=7,v=4)
            # A film reel above the arch, angled along the path.
            with m.at((0.,0.,1.469)):
                m.tube('Metal',vec(-.017,-.395,-.437),vec(-.017,.395,-.437),.087,'214239',n=8)
                emblems(m,O,.704)
        for s in (-1.,1.):
            scene.light(pt(x-.692,4.66*s,4.61),'ffe2a9',112.,4.07)
    m.bake(flags=2,maxD=167.)
def tickets(scene):
    # The bright late-Qajar palace face remains visible through a thin garden fence.
    m=Mesh('Portillon',scene)
    with m.at(P0,yaw0):
        x=122.503
        for s in [-1.,1.]:
            for y in [3.311,6.96,10.535,14.09]:
                with m.at(local(x,s*y)):
                    m.bevel('Brick',Z*1.084,(.577,.557,2.402),.013,'c69261')
                    m.bevel('Granite',Z*.246,(.701,.691,.568),.017,'c5beb3')
                    m.bevel('Granite',Z*2.301,(.72,.711,.172),.017,'e4c39b')
                    m.box('Metal',Z*2.421,(.691,.679,.073),black)
                    m.ball('Light',Z*2.621,(.173,.173,.176),'ffdfa7',n=12)
                physical(scene,x,s*y,.342,.346)
            with m.at(local(x,s*8.739)):
                m.box('Brick',Z*.271,(.439,10.685,.617),'be855d')
                m.box('Granite',Z*.541,(.484,10.651,.146),white)
                for y in np.arange(-5.114,5.249,.148):
                    m.tube('Metal',(0,y,.614),(0,y,2.073),.016,green,n=6)
                    m.ball('Metal',(0,y,2.12),(.036,.036,.078),gold,n=7,v=4)
                for z in [.824,1.883]:
                    m.box('Metal',Z*z,(.061,10.549,.038),black)
            physical(scene,x,8.739*s,.236,5.449)
            scene.light(pt(x-.33,3.311*s,2.61),'ffce92',46.,3.215)
        m.box('Metal',local(x,.0,3.289),(.197,6.711,.161),black)
        for s in (-1.,1.):
            p=local(x,3.311*s,2.34)
            m.tube('Metal',p,p+Z*1.043,.055,black,n=8)
            m.tube('Metal',p,p+Z*.954-Y*1.219*s,.043,black,n=8)
        p=local(x-.013,0.,3.656)
        m.bevel('EnamelPaint',p,(.166,4.696,.645),.068,'152e32')
        m.bevel('Lustre',p-X*.078,(.043,4.591,.583),.022,gold)
        m.bevel('EnamelPaint',p-X*.103,(.052,4.563,.525),.022,'152e32')
        script(m,'موزهٔ سینمای ایران',p-X*.149,3.903,.472,white,Y,Z,'White',depth=.019,detail=4,weight=769)
    m.bake(flags=2,maxD=128.)
def build():
    scene=Layout('Screen')
    indexes=[poster(scene,k) for k in range(6)]
    (data/'FilmStage.tsv').write_text(fmt([*P0[:2],siteZ,yaw0])+'\n')
    (data/'SixFilms.tsv').write_text('\n'.join(fmt(row)for row in indexes)+'\n')
    gateway(scene);tickets(scene)
    scene.save()
    shots=[]
    for _,_,_,x,s,lean in pictures:
        yaw=-s*lean
        r=rot(yaw)[:,0]
        shots.append((x+2.682*r[0],5.494*s+2.682*r[1],1.58,180.+yaw,3.,54.21))
    shots.extend([(14.131,.0,1.691,.0,16.4,84.),(107.922,1.738,1.71,-5.7,5.,59.),(119.421,-1.623,1.711,22.,21.,81.)])
    writecams('Cinema',shots)
if __name__=='__main__':build()
