"""Line Seven / Khat-e Haft. Original compact EV for an imagined museum loop.
Four pivoted door leaves, two steered wheels, two driven wheels, and passenger seats.
X increases towards the windscreen, +Y is the boarding side. All positions in metres.
"""
from Form import *
from Bus import wheel
from Signsmith import script
from Letters import label
ink='142332';petrol='046875';lake='17656a';line='f4a91c';night='102e43';milk='fff6e2';metal='cec9be';blue='254973';dark='16212c';coal='1d1b1b'
front,rear=2.793,-2.748
span=5.354
width=1.224
sidepanes=(-5.156,-3.431,-1.173,.172,2.139,3.598,5.029)
doorX=(4.3135,-.5005)
def lettering(m,txt,p,w,h,right=-Y,colour=milk,material='White',weight=683,detail=4):
    script(m,txt,p,w,h,colour,right,Z,material,style='Vazirmatn',weight=weight,detail=detail)
def sign(m,p,w,h,text,side=-Y):
    m.rect('DarkGlass',p,w,h,'12161a',right=side)
    lettering(m,text,arr(p)+.004*unit(np.cross(Z,side)),w*.94,h*.87,side,'ffd586','Light',793)
def arrow(m,p,sign=1):
    for dir in (-1.,1.):
        m.tube('Light',p+X*(sign*.055),p-X*sign*.055+Z*.061*dir,.0125,'ffefbb',n=7)
def grab(m,base,top,thick=.018,colour=line):
    m.tube('Metal',base,top,thick,colour,n=10)
    for edge,other in [(base,top),(top,base)]:
        m.tube('Metal',edge,edge+unit(arr(other)-edge)*.046,thick+.009,dark,n=9)
def wheels():
    m=Mesh('HaftWheel')
    wheel(m)
    print('HaftWheel',m.save())
def doors():
    for dir in [-1,1]:
        m=Mesh('LeafA' if dir>0 else 'LeafB')
        # The leaves first move 85 mm clear of the outside finish and then slide.
        w=.677
        for z,h in [(.37,.206),(2.4,.146)]:
            m.bevel('Car',(0.,.0,z),(w,.073,h),.016,petrol)
        for d in (-1.,1.):m.bevel('Rubber',(d*.312,.0,1.37),(.057,.086,2.209),.016,ink)
        m.box('Rubber',(.0,.0,2.304),(.647,.077,.048),ink)
        m.box('Rubber',(.0,.0,.472),(.647,.077,.061),ink)
        m.box('Metal',(.0,.0,1.148),(.645,.081,.06),metal)
        m.rect('HaftGlass',(.0,.019,1.386),.602,1.823,'fffdfc',right=X)
        m.box('Car',(.0,.036,.657),(.61,.033,.31),petrol)
        m.box('Lustre',(.0,.054,.638),(.632,.017,.029),line)
        m.box('Light',(.0,.058,.304),(.552,.012,.014),'ffca64')
        m.box('EnamelPaint',(.0,.044,1.642),(.203,.016,.224),ink)
        arrow(m,vec(.0,.054,1.642),dir)
        grab(m,(-dir*.17,-.064,.915),(-dir*.17,-.064,1.454),.013)
        for z in [.925,1.444]:m.tube('Rubber',(-dir*.17,-.072,z),(-dir*.17,.033,z),.022,dark,n=9)
        print(m.name,m.save())
def lower(m,d):
    # Each individual skirt below the beltline is cut to the door tracks.
    spans=[(-5.22,rear-.607),(rear+.607,front-.607),(front+.607,5.206)] if d<0 else [(-5.22,rear-.607),(rear+.607,-1.172),(.172,front-.607),(front+.607,3.642),(4.981,5.196)]
    for l,r in spans:
        x=(l+r)*.5;w=r-l
        m.box('Car',(x,1.18,.737),(w,.107,.915),petrol)
        m.box('Rubber',(x,1.241,.295),(w,.038,.049),ink)
        m.box('Car',(x,1.235,.395),(w,.026,.159),night)
        m.box('Metal',(x,1.24,.487),(w,.032,.028),line)
        m.box('Solid',(x,1.101,.805),(w,.069,.704),'9ba2a3')
        for i in range(max(1,int(w/1.4))):
            a=l+i*1.4+.132
            if a<r-.092:m.bevel('Light',(a,1.25,.372),(.109,.024,.034),.009,'ff9928')
    # Rounded wheel arches have real clearance for tyre deflection.
    for a in (rear,front):
        with m.at([a,0,0]):
            s=samples(32,pi,0)
            edge=np.c_[.607*np.cos(s),np.full_like(s,1.233),.481+.593*np.sin(s)]
            top=edge.copy();top[:,2]=1.222
            m.grid('Car',[edge,top],petrol,flip=True)
            m.pipe('Rubber',edge,.039,ink,n=7)
            for sign0 in (-1.,1.):m.box('Rubber',(sign0*.597,1.229,.395),(.077,.065,.199),ink)
            m.bevel('Rubber',(.0,.781,.952),(1.328,.852,.367),.163,'253140',steps=2)
            m.bevel('Solid',(.0,.449,.807),(1.382,.136,.679),.055,'676e78',steps=2)
    for i,(l,r) in enumerate(zip(sidepanes,sidepanes[1:])):
        door=d>0 and i in [2,5]
        W=r-l;x=.5*(l+r)
        m.box('Rubber',(l,1.191,1.827),(.081,.114,1.407),coal)
        m.box('Metal',(l,1.114,1.853),(.056,.112,1.403),metal)
        if door:
            m.box('EnamelPaint',(x,1.143,2.487),(W,.199,.187),dark)
            m.bevel('Light',(x,1.24,2.525),(W*.86,.037,.028),.009,'ffedc1')
            m.box('Rubber',(x,1.174,.362),(W,.139,.056),ink)
            for b in [-1.,1.]:m.box('Rubber',(x+b*(W*.5-.024),1.164,.767),(.087,.159,.866),dark)
            continue
        m.box('Rubber',(x,1.203,1.196),(W,.116,.079),ink)
        m.box('Rubber',(x,1.202,2.499),(W,.143,.094),ink)
        m.rect('HaftGlass',(x,1.224,1.851),W-.038,1.271,'f5f6f8',right=-X)
        if i in (0,1,3):
            m.box('Rubber',(x,1.239,2.243),(W,.037,.025),ink)
            m.box('Rubber',(x+.173,1.241,2.362),(.022,.027,.231),ink)
            m.box('Metal',(x,1.186,2.235),(W,.028,.017),'a1a3a0')
        if i==3 and d>0:sign(m,(x,1.251,2.36),W-.11,.207,'۷   تجریش   •   فردوس',X)
        m.box('Car',(x,1.21,1.155),(W,.071,.108),milk)
        m.box('Metal',(x,1.228,1.14),(W,.07,.027),line)
    m.box('Car',(0,1.193,2.614),(10.417,.101,.256),milk)
    m.box('Metal',(0,1.236,2.586),(10.414,.029,.029),line)
    if d<0:
        # A full-bleed, original lithograph. The two end panels carry a contrast stripe.
        m.rect('BusPrint',(0,1.253,.807),4.225,.655,'ffedd7',right=-X)
        for z in (.492,1.121):m.box('Metal',(0,1.259,z),(4.24,.009,.019),line)
        for x in (-4.286,4.275):
            m.box('Car',(x,1.24,.813),(1.331,.041,.454),night)
            lettering(m,'آفتاب',(x,1.266,.817),1.081,.36,-X,milk,'White')
    else:
        m.rect('BusPrint',(1.167,1.251,.809),1.946,.614,'ffffff',right=X)
        m.box('Car',(-4.295,1.24,.802),(1.557,.035,.482),night)
        lettering(m,'آفتاب',(-4.295,1.266,.827),1.26,.347,X,milk,'White')
        for d0 in (1.,-1.):
            m.box('Light',(.212,1.207+.024*d0,.359),(.041,.013,.168),'ffd262')
    for x in [-5.143,5.104]:m.bevel('Car',(x,1.151,1.632),(.135,.144,2.232),.039,petrol,steps=2)
def ends(m):
    # At eye level the glass is explicitly transparent on both sides. A narrow
    # black ceramic border hides the A-pillar clips, as on a bonded windshield.
    for d in [-1.,1.]:
        with m.at(O,0 if d==1 else 180):
            m.bevel('Car',(5.127,0.,.785),(.434,2.415,.993),.137,petrol,steps=3)
            m.bevel('Car',(5.217,0.,.352),(.342,2.442,.253),.087,night,steps=3)
            m.bevel('Car',(5.29,.0,1.128),(.141,2.382,.24),.057,milk,steps=2)
            m.bevel('Metal',(5.313,.0,1.039),(.136,2.344,.024),.017,line,steps=2)
            for z in (.578,.62,.668,.713,.761):
                m.bevel('Rubber',(5.349,.0,z),(.019,1.287,.022),.009,ink)
            for i in [-1.,1.]:
                m.bevel('Rubber',(5.293,i*.917,.747),(.156,.484,.37),.074,dark,steps=2)
                for j in range(2):
                    p=vec(5.362,(.831+j*.174)*i,.771)
                    m.tube('Lustre',p,p+X*.017,.078,'d8d6c8',24)
                    m.disc('Light' if d>0 else 'Varnish',p+.019*X,.059,'ffeed7' if d>0 else 'ff231172',X,n=22)
                m.bevel('Varnish',(5.372,i*.911,.642),(.015,.356,.027),.007,'ffa01caa' if d*i<0. else 'ffa01cec')
                m.bevel('Rubber',(5.082,i*1.134,1.909),(.169,.147,1.487),.045,ink)
            m.disc('Chrome',(5.369,.0,1.128),.089,metal,X,24)
            m.disc('EnamelPaint',(5.372,.0,1.128),.073,blue,X,24)
            lettering(m,'۷',(5.375,.0,1.126),.095,.109,-Y,milk,'White',801)
            # A forward-sloping run of glazing and a separate illuminated destination.
            pane=lambda h:np.array([[5.376-.127*(h-1.21)-.209*t**4,1.212*t,h] for t in np.linspace(-1.,1.,22)])
            low,high=pane(1.196),pane(2.419)
            m.grid('HaftGlass',[low,high],'f9f4ea')
            for side in (-1,0):m.pipe('Rubber',[low[side],high[side]],.051,ink,n=9)
            for rim in [low,high]:m.pipe('Rubber',rim,.047,ink,n=8)
            for y in [-.527,.436]:
                m.pipe('Rubber',[(5.411,y-.188,1.146),(5.438,y-.159,1.291),(5.384,y+.175,1.594)],.016,dark,n=7)
                m.tube('Rubber',(5.401,y+.034,1.381),(5.309,y+.348,1.883),.025,dark,n=7)
            m.bevel('Car',(5.062,0,2.585),(.406,2.399,.46),.093,milk,steps=3)
            m.bevel('Rubber',(5.196,0,2.561),(.239,2.31,.383),.065,ink,steps=3)
            sign(m,(5.319,0,2.562),2.185,.321,'۷    تجریش   •   باغ فردوس')
            label(m,48,(5.391,0,.393),.532,.142,-Y,c='fee6ac',backlit=False)
    for sig in [-1.,1.]:
        m.pipe('Rubber',[(4.941,1.196*sig,2.555),(5.309,1.343*sig,2.529),(5.522,1.36*sig,2.442),(5.527,1.36*sig,2.212)],.032,ink,n=9)
        m.bevel('Rubber',(5.502,1.36*sig,2.084),(.132,.216,.461),.066,night,steps=2)
        m.bevel('Chrome',(5.436,1.36*sig,2.084),(.027,.178,.413),.013,metal)
def roof(m):
    m.bevel('Car',(0.,0.,2.777),(10.477,2.437,.309),.127,milk,steps=3)
    for loc in [-3.186,.0,3.186]:
        with m.at(X*loc):
            m.bevel('Metal',Z*3.043,(2.873,1.894,.305),.105,'cdc8bc',steps=2)
            for x in [-.679,.644]:
                m.disc('Rubber',(x,0,3.196),.47,'223035',Z,25)
                m.disc('DarkGlass',(x,0,3.199),.425,'18232b',Z,25)
                m.hoop('Metal',(x,0,3.201),.442,.017,metal,n=30)
                for t in np.arange(-.42,.441,.076):
                    m.box('Metal',(x,t,3.206),(2.*sqrt(.448**2-t*t),.026,.018),metal)
            for d in [-1,1]:
                for ix in range(22):
                    m.box('Rubber',(-1.239+ix*.114,d*.945,3.04),(.051,.011,.099),'404a52')
    for x in [-3.261,0.,3.261]:
        m.rect('Shadow',(x,0.,.014),6.463,3.336,'130e14df',right=X,up=Y)
        m.rect('Shadow',(x,0.,.021),6.577,2.78,'130e14ef',right=X,up=Y)
def seat(m,x,y,base=.399,style=0,driver=False):
    with m.at([x,y,base]):
        shell=ink if driver else 'd1d0c4'
        # A lightly dished insert, wraparound bolster and rounded lower frame.
        m.tube('Metal',Z*.049,Z*.327,.047,ink if driver else metal,n=12)
        m.disc('Rubber',Z*.026,.107,ink,Z,n=11)
        m.bevel('Metal',(0.,0.,.317),(.322,.294,.097),.028,ink)
        m.bevel('EnamelPaint',(.041,.0,.36),(.501,.414,.069),.026,shell,steps=2)
        m.bevel('EnamelPaint',(-.194,.0,.659),(.077,.423,.632),.053,shell,(0.,7.,.0),steps=2)
        m.bevel('Solid',(-.258,0,.957),(.049,.291,.067),.022,ink)
        dye=['326483','30606f','676a62','26858a'][style%4]
        m.bevel('Moquette',(.047,.0,.402),(.47,.394,.091),.04,dye,(0.,3.,.0),steps=2)
        m.bevel('Moquette',(-.144,.0,.681),(.085,.382,.507),.039,dye,(.0,7.,.0),steps=2)
        if driver:
            m.bevel('Canvas',(-.207,0,1.058),(.094,.273,.219),.034,ink)
        else:
            m.pipe('Metal',[(-.227,-.14,.949),(-.237,-.14,1.024),(-.245,-.08,1.057),(-.245,.093,1.057),(-.237,.14,1.024),(-.227,.14,.949)],.0133,line,n=7)
def passenger(m):
    m.box('Rubber',(-.024,0,.314),(10.371,2.307,.177),ink)
    m.box('CoachFloor',(-.055,0,.396),(10.291,2.303,.023),'555c61')
    m.box('Solid',Z*2.567,(9.887,2.237,.182),'cbc9be')
    for d in [1.,-1.]:
        m.bevel('White',(-.149,d*.69,2.467),(9.51,.146,.034),.013,'ffe7c7c8')
        m.box('Metal',(-.16,d*.806,2.447),(9.453,.035,.035),metal)
        m.box('Solid',(-.23,d*1.024,2.464),(9.503,.276,.167),'b3b6b0')
        for j in range(44):m.box('Rubber',(-4.531+j*.201,d*.965,2.376),(.085,.051,.009),ink)
        grab(m,(-4.893,d*.418,2.297),(3.832,d*.418,2.297),.021)
        for k in [-4.66,-3.505,-1.457,.26,1.981,3.517]:
            grab(m,(k,d*.417,.407),(k,d*.417,2.468))
        for k in (-4.13,-2.925,-2.28,-1.79,-.998,-.413,.88,1.535,2.78,3.16):
            h=2.103+.03*sin(k*13.277)
            m.box('Rubber',(k,d*.416,.5*(h+2.297)),(.038,.019,2.3-h),night)
            m.hoop('EnamelPaint',(k,d*.415,h-.066),.071,.015,line,axis=Y,n=14,sides=5)
        for ix,x in enumerate([-4.825,-4.011,-1.751,-.899,-.042,.816,1.656]):
            if d>0 and ix in (3,4):continue
            if d<0 and ix==2:continue
            for j,y in enumerate(([.567,.988] if d<0 else [.786])):
                seat(m,x,d*y,.402,ix%2)
        for a in [2.802,-2.745]:
            with m.at([a,d*.782,.936]):
                m.bevel('Solid',Z*.162,(1.358,.716,.139),.069,'777b74')
                grab(m,[-.611,.0,.23],[.596,.0,.23],.017,metal)
        for x in [4.376,-.493]:
            if d<0:continue
            for sign0 in [1,-1]:
                xx=x+.492*sign0
                grab(m,(xx,1.083,.41),(xx,1.083,2.403))
                m.bevel('Rubber',(xx,1.079,1.229),(.12,.096,.169),.044,dark)
                m.disc('Light',(xx,1.029,1.246),.041,'ff5533',-Y,14)
            m.box('Metal',(x,1.053,.419),(1.131,.218,.029),line)
    for j in range(8):
        m.box('Metal',(-4.3+j*1.093,.0,.415),(.015,2.133,.009),'6f777d')
    for x in [3.57,-1.96]:
        m.bevel('Rubber',(x,.0,2.302),(.099,.945,.241),.046,dark)
        sign(m,(x-.054,0.,2.303),.843,.164,'خط ۷   •   ولیعصر',Y)
    m.box('Metal',(4.122,-.723,2.478),(.811,.373,.044),metal)
def steering():
    m=Mesh('HaftWheelhouse')
    N=unit(vec(-.608,0,.794))
    e=unit(np.cross(N,Y))
    def rim(a):return Y*cos(a)+e*sin(a)
    m.hoop('Rubber',O,.214,.018,ink,axis=N,n=80,sides=10)
    for k in range(116):
        a=tau*k/116.
        m.tube('Metal',rim(a)*.202+.012*N,rim(a+.032)*.202+.012*N,.00093,'776452',n=5)
    for a in [.0,pi,pi*.5]:
        dir=rim(a)
        m.tube('Rubber',dir*.021,dir*.21,.027,dark,n=10,r2=.014)
        m.tube('Metal',dir*.047+N*.021,dir*.178+N*.017,.0069,'8e8d8f',n=7)
        for j in range(3):m.disc('Rubber',dir*(.093+j*.021)+N*.028,.0095,ink,N,n=8)
    m.tube('Rubber',-N*.03,N*.026,.071,dark,n=24)
    m.disc('Lustre',N*.028,.037,'a5b3bf',N,n=32)
    m.disc('EnamelPaint',N*.029,.032,night,N,n=32)
    m.hoop('Metal',N*.031,.026,.0014,metal,axis=N,n=24,sides=5)
    m.disc('EnamelPaint',N*.032,.012,line,N,n=16)
    m.save()
def instrument(m):
    # Two concentric scales for electric power and pressure, rocker switches,
    # a bank of four round vents, two hazard toggles and the trip computer.
    for d in [-1,1]:
        p=vec(4.634,-.604+d*.143,1.207)
        m.tube('Rubber',p+X*.087,p,.092,'181b23',n=30)
        m.hoop('Lustre',p,.081,.005,'c6bcab',axis=X,n=33,sides=5)
        m.disc('DarkGlass',p-X*.003,.078,ink,-X,32)
        for j,t in enumerate(np.linspace(pi*1.22,-.22*pi,31)):
            v=Y*cos(t)+Z*sin(t)
            m.tube('White',p+v*.067-X*.005,p+v*(.057 if j%5 else .05)-X*.005,.0016,'eaa341' if j>24 else 'ceffce',n=4)
        m.disc('Light',p-X*.009,.007,'f96432',-X,n=8)
        m.tube('Light',p-X*.009,p-X*.009+Y*.021+Z*.051*d,.0021,'ff6453',n=4)
    for a in range(4):
        p=vec(4.765,-1.003+a*.246,1.185)
        m.tube('Metal',p,p+X*.026,.051,'777b85',10)
        m.disc('Rubber',p-X*.002,.046,ink,-X,16)
        for k in range(-2,3):m.box('Metal',p+Z*(.013*k)-X*.005,(.009,.061,.004),'666666')
    m.bevel('Rubber',(4.957,-.115,1.277),(.104,.268,.178),.029,ink)
    m.rect('DarkGlass',(4.901,-.115,1.277),.226,.134,'0e1e29',right=Y)
    lettering(m,'آفتاب',(4.895,-.115,1.303),.135,.057,Y,'ffedc5','Light',694,3)
    for j in range(4):m.box('Light',(4.894,-.183+.046*j,1.247),(.004,.036,.005),'47dccc' if j<3 else 'ff8759')
    for i in range(9):
        with m.at([4.768,-.317+i*.045,1.099]):
            m.bevel('Rubber',O,(.063,.042,.037),.009,'2d3541')
            m.box('White',(-.034,0,.006),(.007,.019,.006),'a8f5cc' if i%4 else 'f1ac68')
def suitcases(m):
    # Rear wheel housings double as low luggage shelves with edge rails.
    for d in [-1,1]:
        with m.at([-2.743,.793*d,1.184]):
            for i in range(6):m.box('Metal',(0.,(i-2.5)*.101,0.),(1.217,.041,.02),'a59788')
            for a in [-1,1]:
                grab(m,(.591*a,-.336,.0),(.591*a,.336,.0),.023)
            grab(m,(-.594,-.283*d,.076),(.594,-.283*d,.076),.019)
            if d>0:
                for k,c0 in enumerate(['a16733','206b63']):
                    with m.at([.161,.0,.156+k*.264],k*7.):
                        m.bevel('Canvas',O,(.659,.465,.259),.063,c0,steps=2)
                        for j in [-1,1]:
                            m.bevel('Rubber',(.182*j,.0,0.),(.038,.483,.27),.015,'52362c')
                            m.box('Metal',(.182*j,-.246,.02),(.048,.011,.07),'bc8e5d')
                        m.pipe('Rubber',[(-.07,-.225,0.),(-.063,-.267,.0),(.063,-.267,.0),(.07,-.225,.0)],.011,night,n=8)
            else:
                m.bevel('Metal',(-.193,.0,.16),(.684,.439,.291),.048,'43667a')
                for j in [-1,1]:
                    m.pipe('Metal',[(-.392,.237,j*.114),(-.392,.29,j*.114),(-.102,.29,j*.114),(-.102,.237,j*.114)],.011,metal,n=8)
                m.box('Solid',(-.193,.225,.157),(.16,.018,.158),milk)
def cockpit(m):
    m.bevel('Solid',(4.384,-.584,.427),(1.771,1.106,.134),.044,night)
    seat(m,4.029,-.64,.488,2,True)
    m.bevel('Rubber',(4.997,-.636,1.109),(.484,.935,.38),.052,'343c41')
    m.bevel('Rubber',(4.77,-.607,1.18),(.19,.579,.234),.031,dark,(0.,-19.,.0))
    m.tube('Rubber',(4.94,-.645,.879),(4.517,-.644,1.192),.045,dark,n=13)
    steering()
    instrument(m)
    # Fare reader with a sloping glass face. A low partition and return mirror.
    grab(m,(4.14,.197,.414),(4.14,.197,2.467),.021)
    m.bevel('Rubber',(4.122,.197,1.263),(.244,.228,.276),.052,ink)
    m.bevel('EnamelPaint',(4.122,.303,1.263),(.212,.095,.201),.03,line)
    m.box('Light',(4.123,.348,1.307),(.144,.011,.064),'ceffdb')
    m.hoop('Rubber',(4.122,.361,1.221),.045,.0032,ink,axis=Y,n=14,sides=5)
    m.box('EnamelPaint',(3.641,-.502,.956),(.058,1.144,1.142),'2c444d')
    m.rect('HaftGlass',(3.648,-.602,1.956),1.07,.953,'eff8fb',right=Y)
    m.bevel('Rubber',(4.892,.0,2.183),(.061,.438,.161),.033,ink)
    m.box('Chrome',(4.852,.0,2.182),(.027,.403,.124),metal)
    grab(m,(4.891,.0,2.19),(4.891,.0,2.535),.013,metal)
    # Brushed handrails and inset yellow aisle marking.
    for d in [-1.,1.]:
        m.box('Metal',(-.14,d*.293,.419),(9.422,.023,.007),line)
    # Backrest advertising panel belongs to the coach.
    m.bevel('EnamelPaint',(3.603,-.678,1.227),(.019,.821,.303),.008,night)
    m.rect('BusPrint',(3.588,-.678,1.227),.792,.264,'eeeedd',right=Y)
def motor():
    m=Mesh('AftabHaft')
    for d in [-1.,1.]:
        with m.at(O,0,(1,d,1)):lower(m,d)
    ends(m)
    roof(m)
    passenger(m)
    cockpit(m)
    suitcases(m)
    print('coach',m.save())
if __name__=='__main__':
    wheels();doors();motor()
