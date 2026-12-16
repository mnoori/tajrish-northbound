"""Original 4.69 m blue market pickup, using an older 2.865 m wheelbase.
See _work/ReferenceVehicles.md. Cab, load, lamp and spring details are constructed in SI units.
"""
from Coachwork import *
from Glasshouse import cabin_detail
from Signsmith import script
blue='0955ba'
marine='0a3b80'
steel='888780'
black='161920'
bright='fbc439'
silver='c3c1bc'
front=1.585
rear=front-2.865
radius=.371
track=.704
def workwheel(m,near=True):
    N=44 if near else 26
    rim=frame(Y)
    m.lathe('Sidewalls',O,[(-.093,.185),(-.112,.227),(-.117,.281),(-.109,.321),(-.107,.35),(-.086,.365),(-.075,.371),(.075,.371),(.085,.367),(.098,.357),(.109,.314),(.114,.266),(.109,.229),(.101,.192),(.095,.186)],'39383a',n=N,r=rim)
    m.tube('Rubber',-Y*.107,Y*.063,.203,'171719',n=N)
    m.lathe('Metal',O,[(.059,.01),(.122,.068),(.118,.094),(.078,.119),(.07,.146),(.102,.163),(.119,.193),(.12,.205),(.107,.208),(.082,.188)],'a7a298',r=rim,n=N)
    m.tube('Metal',Y*.093,Y*.148,.059,'65645b',n=14)
    m.tube('Metal',Y*.142,Y*.154,.044,'595953',n=12)
    for i in range(6):
        a=i*tau/6.
        p=vec(.083*cos(a),.114,.083*sin(a))
        m.tube('Chrome',p,p+Y*.019,.014,'6a6a62',n=6)
        b=a+pi/6.
        m.ball('Rubber',(.137*cos(b),.083,.137*sin(b)),(.013,.009,.036),'151715',(0.,degrees(b),0.),n=7,v=4)
    for rr in (.245,.294,.301):m.hoop('Rubber',(.0,.112,.0),rr,.0022,'373536',Y,N,4)
    if not near:return
    for y in (-.056,-.017,.017,.056):m.hoop('Rubber',(.0,y,.0),radius,.0027,'101014',Y,N,4)
    for i in range(54):
        t=i*tau/54.
        for sign in [-1.,1.]:
            m.box('Rubber',(radius*cos(t),.042*sign,radius*sin(t)),(.004,.082,.011),'101011',(0.,degrees(t),16.*sign))
def chassis(m):
    m.box('Metal',(.0,.0,.541),(3.987,1.171,.149),'27292b')
    for side in [-1.,1.]:
        m.box('Metal',(-.144,side*.481,.383),(4.106,.116,.175),'2a2b2e')
        m.bevel('Rubber',(.603,side*.747,.391),(1.106,.12,.059),.011,'242628')
        m.box('Chrome',(.571,side*.809,.402),(.989,.011,.015),steel)
    for x in (rear,front):
        m.tube('Metal',(x,-.728,.391),(x,.728,.391),.067,'282931',n=9)
        m.ball('Metal',(x,0.,.38),(.162,.163,.154),'292929',n=10,v=6,e=.84)
        for s in [-1.,1.]:
            m.box('Rubber',(x-.424,.705*s,.297),(.037,.212,.341),'202020',(0,7.,0))
            m.box('Solid',(x-.465,.705*s,.199),(.01,.153,.026),'8b8276',(0,7.,0))
            xx=np.linspace(-.511,.511,11)
            for q in range(3):
                path=np.stack([x+xx*(1.-.141*q),np.full(len(xx),s*.489),.461+.437*xx**2-.016*q],axis=1)
                m.pipe('Metal',path,.014,'4d4a45',5)
    m.tube('Metal',(-1.49,-.366,.286),(-2.343,-.366,.234),.041,'71665b',n=11)
    m.disc('Rubber',(-2.344,-.366,.234),.035,'1c191a',-X,11)
def bucket(m):
    # Corrugated bed floor on a dark frame, three fold-down steel sides.
    m.bevel('Car',(-1.177,0,.801),(2.296,1.687,.092),.022,marine)
    m.box('Rubber',(-1.183,0.,.852),(2.235,1.624,.017),'3b3e42')
    for j in range(19):
        m.box('Metal',(-1.183,-.762+.0846*j,.866),(2.221,.032,.015),'5f6060')
    for s in [-1.,1.]:
        with m.at([-1.167,.821*s,0.],s=(1,s,1)):
            # Rolled rim, pressed ribs, tie-down points, hinges and two retroreflectors.
            m.bevel('Car',(0,0,1.083),(2.276,.054,.486),.019,blue)
            m.bevel('Car',(0,.002,1.322),(2.307,.082,.054),.013,'1464c7')
            m.box('Metal',(0,.01,1.351),(2.272,.051,.005),'4a6088')
            m.box('Car',(0,.023,.846),(2.299,.049,.064),marine)
            for x in np.linspace(-.978,.978,8):
                for h in [1.023,1.208]:
                    m.bevel('Car',(x,.033,h),(.222,.025,.125),.012,'0a53b3',steps=1)
                    m.box('Car',(x,.046,h-.052),(.191,.002,.004),marine)
                m.bevel('Car',(x-.127,.042,1.071),(.028,.029,.433),.007,'115fbe')
                top=vec(x,.044,.899)
                m.hoop('Metal',top,.028,.006,'5b5e61',Y,n=9,sides=4)
                m.tube('Metal',top-Z*.04,top+Z*.002,.012,steel,n=6)
            for j in [-1,1]:
                m.box('Car',(j*1.118,.029,1.078),(.06,.059,.49),'1c5fb4')
                m.box('Metal',(j*1.06,.044,1.252),(.114,.04,.063),steel)
                m.tube('Chrome',(j*1.047,.055,1.288),(j*1.071,.069,1.159),.012,chrome,n=6)
                m.bevel('Rubber',(j*.954,.052,.908),(.188,.018,.066),.008,'171b20')
                m.box('Car',(j*.954,.068,.906),(.149,.012,.041),'e4861e')
                for h in [.937,1.288]:m.tube('Chrome',(j*1.118,.055,h),(j*1.118,.07,h),.011,steel,6)
            for x in [-.76,-.296,.34,.793]:
                m.tube('Metal',(x-.094,.049,.839),(x+.094,.049,.839),.022,steel,n=7)
            m.box('Solid',(.0,.062,1.137),(2.19,.004,.02),'e0dbbe')
            for x in [-.893,.0,.893]:m.box('Solid',(x,.064,1.137),(.241,.003,.02),'aa322d')
            m.tube('Car',(-1.09,.017,1.38),(1.085,.017,1.38),.017,blue,n=7)
            for x in [-1.082,-.55,.0,.55,1.082]:
                m.tube('Car',(x,.017,1.283),(x,.017,1.388),.014,'0951b6',n=7)
    m.bevel('Car',(-2.292,0.,1.088),(.052,1.644,.458),.013,blue)
    for s in [-1.,1.]:
        m.box('Car',(-2.32,.437*s,1.089),(.027,.731,.332),marine)
        m.bevel('Car',(-2.328,.437*s,1.089),(.021,.709,.309),.007,blue)
        for y in [.353,.689]:
            m.tube('Metal',(-2.318,s*(y-.064),.850),(-2.318,s*(y+.064),.85),.019,steel,n=6)
        p=vec(-2.341,.437*s,1.089)
        # One continuous sign painter's ribbon, split by the tailgate latch.
        line='به عشق' if s>0 else 'مادرم'
        script(m,line,p,.545,.224,'0b2456',right=Y,mat='Solid',weight=608,stroke=17.)
        script(m,line,p+Z*.003-X*.002,.541,.219,'fff3b7',right=Y,mat='White',weight=608)
        for v in [-1.,1.]:
            m.tube('Metal',p+Y*(.297*v)-Z*.096,p+Y*(.297*v)+Z*.096,.0036,'dfbc6c',n=5)
            for dz in [.103,-.103]:m.box('Solid',p+vec(-.002,.299*v,dz),(.003,.039,.039),'ecbe60',(0.,0.,45.))
        for u in (-.286,.286):
            for dz in (-.133,.133):
                a=p+vec(.0,u,dz)
                m.tube('Metal',a+X*.006,a-X*.005,.008,'ada389',n=7)
    for z in [.881,1.303]:m.box('Car',(-2.311,0.,z),(.052,1.691,.055),'1462bf')
    m.bevel('Car',(-2.209,0.,.677),(.166,1.579,.229),.032,marine)
    m.bevel('Metal',(-2.278,0.,.531),(.134,1.623,.069),.022,'555655')
    m.box('Rubber',(-2.306,0.,.689),(.06,.591,.161),black)
    label(m,50,(-2.341,0.,.695),.546,.138,Y,backlit=False)
    for s in [-1.,1.]:
        m.bevel('Rubber',(-2.295,s*.553,.695),(.082,.439,.154),.015,'211f20')
        m.box('Car',(-2.333,.376*s,.69),(.015,.072,.107),'d9d1bb')
        m.bevel('StopStrip',(-2.334,s*.514,.691),(.021,.197,.113),.008,'c41311')
        m.bevel('TurnStrip',(-2.334,s*.678,.691),(.021,.104,.113),.008,'ed7f1eff' if s>0 else 'ed7f1e00')
        for j in range(6):m.box('Car',(-2.345,s*(.437+.03*j),.69),(.002,.003,.103),'a32822')
        m.box('Solid',(-2.346,.54*s,.527),(.003,.347,.039),'e6dbc0')
    # Open steel headboard behind the cab.
    m.bevel('Car',(-.052,0.,1.031),(.051,1.678,.375),.018,marine)
    for y in np.linspace(-.808,.808,11):
        m.tube('Car',(-.056,y,1.19),(-.056,y,1.811),.027 if abs(y)>.8 else .012,marine,n=6)
    for z in [1.374,1.627,1.819]:m.tube('Car',(-.053,-.828,z),(-.053,.828,z),.021,blue,n=7)
def cab(m):
    # A very short nose and steep windscreen distinguish the older delivery fleet.
    m.bevel('Car',(.561,0,.735),(1.041,1.544,.544),.062,blue,steps=2)
    m.box('Rubber',(1.602,0,.937),(1.143,1.487,.204),black)
    m.bevel('Car',(.631,0,1.006),(1.206,1.604,.242),.084,blue,steps=3)
    m.bevel('Car',(.059,0,1.088),(.089,1.604,.446),.043,blue)
    # Rear window recess. Four structural profiles enclose real glass.
    m.bevel('Car',(.069,.0,1.587),(.075,1.507,.096),.034,blue)
    for y in [-.681,.681]:m.bevel('Car',(.072,y,1.419),(.096,.203,.362),.039,blue)
    m.rect('Windscreen',(.072,0.,1.429),1.25,.312,'5d808e65',right=-Y,up=Z)
    m.bevel('Car',(.522,0.,1.659),(.928,1.487,.096),.047,blue,steps=3)
    m.bevel('Rubber',(.532,0.,1.619),(.947,1.491,.016),.007,marine)
    cabin_detail(m,truck=True)
    hood=profile([[1.037,1.14,.801],[1.18,1.135,.819],[1.27,1.132,.821],[1.819,1.105,.821],[2.154,1.084,.822],[2.23,1.057,.794],[2.265,.996,.774]])
    def cowl(x,t):
        x,t=np.broadcast_arrays(x,t)
        z,w=hood(x)[...,0],hood(x)[...,1]
        return np.stack([x,t*w,z+.017*(1.-t**2)-.016*smooth((abs(t)-.79)/.19)],axis=-1)
    xx=np.linspace(1.038,2.265,29)
    bend(m,'Car',cowl(*np.meshgrid(xx,np.linspace(-1.,1.,25))),blue,Z)
    for s in [-1.,1.]:
        m.pipe('Car',cowl(xx,.747*s)+Z*.005,.009,'1257b5',n=6)
        m.pipe('Rubber',cowl(xx,.839*s)+Z*.003,.0046,'161728',n=5)
        m.box('Rubber',(1.196,.364*s,1.155),(.106,.453,.008),'142344')
        for q in np.linspace(-.214,.214,11):m.box('Car',(1.194,.364*s+q,1.161),(.102,.015,.009),blue)
        # Wheel cut in the quarter panel. Continue to the full sill and tie the metal back.
        x=np.sort(np.unique(np.r_[np.linspace(.054,2.247,43),front+.417*np.cos(samples(22,0.,pi))]))
        k=np.abs(x-front)
        bottom=np.where(k<.417,.377+np.sqrt(np.maximum(.0,.417**2-k*k)),.433)
        z1=np.where(x<1.055,1.116,cowl(np.maximum(1.041,x),1.)[:,2])
        row=np.array([.0,.05,.16,.35,.57,.64,.72,.93,1.])[:,None]
        width=.797+.023*np.sin(row*pi)+np.where(k<.442,.029*(1.-row),.0)
        side=np.stack([np.broadcast_to(x,width.shape),s*width,bottom+(z1-bottom)*row],axis=-1)
        bend(m,'Car',side,blue,s*Y)
        m.pipe('Car',side[0],.021,blue,n=6)
        bend(m,'Rubber',[side[0],side[0]-Y*.29*s],Tyre,-Z)
        m.disc('Rubber',(front,.5*s,.346),.382,Tyre,Y*s,21)
        # The door return and vent glass are slightly curved, not one solid plane.
        with m.at(O,0,(1.,s,1.)):
            seam=arr([(.134,.805,1.105),(.119,.813,.971),(.137,.822,.521),(.977,.819,.525),(1.078,.818,.688),(1.144,.806,1.101)])
            m.pipe('Rubber',seam,.006,'0e2138',4)
            m.box('Car',(.689,.825,.868),(1.247,.021,.036),'135fc6')
            m.box('Metal',(.661,.843,.87),(1.165,.012,.008),'94aac0')
            m.bevel('Rubber',(.324,.822,.99),(.185,.026,.052),.012,'1e1d21')
            m.bevel('Chrome',(.324,.848,.998),(.174,.029,.027),.012,chrome)
            m.tube('Metal',(.31,.81,.94),(.31,.842,.94),.014,steel,n=8)
            # Door and windshield posts.
            p=vec(.12,.781,1.103);a=vec(.152,.729,1.609)
            b=vec(.959,.703,1.609);w=vec(1.213,.789,1.114)
            T=arr([[p,w],[a,b]])
            bend(m,'Windscreen',T,'58757e48',Y,texgrid([0.,1.],[0.,1.]))
            for j,k,h in [(a,b,.042),(p,a,.063),(p,w,.037),(b,w,.044)]:
                m.tube('Car',j,k,h,blue,n=9)
            mid=vec(.835,.779,1.11)
            top=vec(.841,.717,1.604)
            m.tube('Rubber',mid,top,.018,'19242e',n=7)
            m.tube('Metal',mid+Y*.013,top+Y*.013,.009,'958c83',n=6)
            m.pipe('Rubber',[a+vec(.04,.012,-.031),b+vec(-.026,.014,-.037),w+vec(-.067,.014,.028)],.013,'191c22',6)
            m.pipe('Metal',[(1.026,.803,1.122),(1.015,.97,1.164),(.981,1.012,1.35)],.019,'292b2b',n=7)
            m.bevel('Rubber',(.963,1.018,1.335),(.094,.187,.242),.046,black,r=-8.,steps=2)
            m.bevel('Chrome',(.918,1.022,1.335),(.018,.171,.208),.009,'88989e',r=-8.)
            for x0 in [1.404,1.455,1.506,1.557,1.608]:
                m.box('Rubber',(x0,.829,1.007),(.013,.007,.048),'121818',(0.,-15.,0.))
            m.bevel('Chrome',(2.128,.815,.919),(.161,.059,.091),.023,silver)
            m.bevel('TurnStrip',(2.128,.844,.919),(.148,.024,.069),.009,'ff8a1cff' if s>0 else 'ff8a1c00')
    def screen(v,t):
        x=1.206-.244*v+.047*(1.-t*t)+.013*np.sin(pi*v)
        return np.stack([x,(.779-.076*v)*t,1.132+v*.47],axis=-1)
    grid=screen(*np.meshgrid(np.linspace(.0,1.,9),np.linspace(-1.,1.,21)))
    bend(m,'Windscreen',grid,'6f8f9342',X,texgrid(np.linspace(.0,1.,9),np.linspace(.0,1.,21)))
    for v in [.015,.99]:
        t=np.linspace(-1.,1.,15)
        m.pipe('Rubber',screen(np.full_like(t,v),t),.0225,black,7)
    for s in [-.459,.422]:
        u=np.linspace(.0,1.,11)
        wipers=screen(.058+.083*u,s-.428+u*.762)
        m.pipe('Rubber',wipers+X*.015,.0093,'141821',5)
        m.tube('Metal',wipers[8]-Z*.051,wipers[4]+X*.023,.0086,steel,n=6)
    nose(m)
def nose(m):
    m.bevel('Car',(2.203,.0,.78),(.114,1.604,.47),.051,blue,steps=2)
    m.bevel('Metal',(2.216,0.,.867),(.137,1.532,.276),.039,chrome,steps=2)
    m.bevel('Rubber',(2.259,.0,.861),(.073,1.493,.241),.031,'1c1f26')
    for y in np.linspace(-.392,.392,19):
        m.box('Metal',(2.295,y,.851),(.022,.011,.194),'63615b')
    for i in range(3):
        m.bevel('Chrome',(2.303,0.,.796+.061*i),(.034,.854,.019),.009,silver)
    for s in [-1.,1.]:
        for j,dy in enumerate([.506,.66]):
            v=vec(2.302,s*dy,.864)
            r=.074 if j==0 else .083
            m.tube('Chrome',v-.023*X,v+.008*X,r+.0075,'b5b4ac',n=20)
            m.disc('Rubber',v+.009*X,r,'353638',X,20)
            m.ball('White',v+.011*X,(.026,r-.009,r-.009),'d3c6aa',n=14)
            m.hoop('Chrome',v+.021*X,r-.006,.0042,'ece8d7',X,n=18,sides=4)
            m.ball('Light',v+.019*X,(.021,r*.485,r*.485),'ffedbe94',n=12)
        m.bevel('Rubber',(2.283,s*.591,.637),(.053,.236,.101),.011,black)
        m.box('TurnStrip',(2.312,s*.629,.637),(.018,.132,.071),'fa761cff' if s>0 else 'fa761c00')
        m.box('Car',(2.311,s*.522,.637),(.021,.072,.071),'dacbb1')
        m.bevel('Rubber',(2.272,s*.763,.531),(.133,.173,.104),.034,'26282b')
    m.bevel('Chrome',(2.27,.0,.526),(.144,1.512,.124),.041,'908e87',steps=2)
    m.box('Rubber',(2.326,0.,.52),(.029,.591,.172),black)
    label(m,50,(2.344,.0,.525),.548,.129,-Y,backlit=False)
    m.bevel('Car',(2.326,0.,.859),(.021,.234,.093),.01,marine)
    for k in [-1,1]:m.box('Chrome',(2.338,k*.033,.866),(.009,.034,.065),silver,(0.,0.,k*45.))
def marketload(m):
    rng=np.random.default_rng(215)
    for row in range(3):
        for col in range(3):
            p=vec(-.444-.687*row,(col-1)*.506,.87)
            k=[2,2,1,3,2,1,0,1,3][row*3+col]
            paint=['323b44','af3e26','c19765','28665c'][k]
            tiers=[3,3,3,2,2,2,2,1,2][row*3+col]
            for layer in range(tiers):
                with m.at(p+vec(.0,.0,.216*layer),rng.uniform(-1.3,1.3)):
                    m.box('Solid',(0.,0,.084),(.606,.449,.157),tone(paint,.587))
                    for s in [-1.,1.]:
                        m.box('Solid',(.0,s*.229,.103),(.604,.017,.07),paint)
                        m.box('Solid',(s*.305,.0,.103),(.016,.462,.067),paint)
                        for z in [.028,.164,.197]:
                            m.box('Solid',(.0,s*.232,z),(.623,.017,.029),tone(paint,1.149))
                            m.box('Solid',(s*.311,0.,z),(.014,.469,.029),tone(paint,1.128))
                        for w in [-1.,1.]:
                            m.box('Solid',(w*.303,s*.226,.103),(.023,.026,.208),paint)
                            m.box('Solid',(w*.122,s*.236,.108),(.026,.014,.177),paint)
                        m.box('Solid',(s*.315,0.,.108),(.009,.096,.057),'d3c39c')
                        m.box('Solid',(s*.321,.0,.112),(.006,.082,.023),'347877')
            with m.at(p+Z*(tiers-1)*.216):
                if k==3:
                    for u in [-1.,1.]:
                        m.ball('Melon',(u*.129,.0,.227),(.126,.199,.119),'477438',n=22,v=12)
                    continue
                for i in range(5):
                    for j in range(4):
                        q=vec((i-2.)*.111,(j-1.5)*.103,.193+rng.uniform(-.019,.026)+.032*sin(j*1.17)*sin(i*.757))
                        m.ball('Solid',q,(.056,.056,.06),tone(['ac1614','ed8029','d9c457'][k],rng.uniform(.78,1.2)),n=10,v=7)
                        if rng.uniform()<.61:
                            m.tube('Solid',q+Z*.051,q+Z*.069,.004,'44351d',5)
                            m.ball('Solid',q+Z*.061+Y*.017,(.015,.034,.004),'4a7328',r=rng.uniform(-50.,50.),n=6,v=3)
    for r in range(3):
        x=-.51-.673*r
        z=1.652 if r==0 else 1.448
        rope=arr([[x+.088,-.893,.844],[x,-.816,1.387],[x-.025,-.727,z],[x+.016,.0,z-.026],[x+.053,.724,z],[x,.839,1.397],[x-.048,.887,.839]])
        m.pipe('Solid',rope,.0096,'c2a372',n=6)
    # A coiled tarpaulin behind the cargo.
    m.tube('Solid',(-2.134,-.741,1.189),(-2.134,.743,1.189),.07,'324333',n=16)
    for y in np.linspace(-.711,.711,6):m.hoop('Solid',(-2.134,y,1.189),.069,.009,'d2bb93',Y,n=14,sides=4)
def build():
    m=Mesh('Barbar')
    chassis(m);bucket(m);cab(m);marketload(m)
    # Bake a separate clear varnish and weathering response for this vehicle.
    m.sections['HaulerEnamel']=m.sections.pop('Car')
    print('moving',m.save('BarbarBody'))
    for x in [rear,front]:
        for s in [-1.,1.]:
            with m.at([x,track*s,radius],0. if s>0 else 180.):workwheel(m,False)
    softshadow(m,1.425,track)
    print('parked',m.save())
    m=Mesh('HaulerTyre')
    workwheel(m)
    print('tire',m.save())
    m=Mesh('HaulerBase')
    softshadow(m,1.425,track)
    m.save()
if __name__=='__main__':build()
