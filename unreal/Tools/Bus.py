"""Street fleet. Two hand-built short working services at the Tajrish berths.
Local +x along the vehicle, axle midpoint at the road surface.
"""
from Form import *
from Letters import label
from Coachwork import rib
rubber='15191e'; trim='222a2e';steel='9ea49f';cream='e9e6d7';orange='ffb834'
def wheel(m):
    n=44;f=frame(Y)
    m.lathe('Rubber',O,[(-.151,.27),(-.151,.435),(-.147,.459),(-.112,.48),(.104,.48),(.128,.471),(.153,.448),(.16,.412),(.161,.342),(.154,.275)],'1e1d1d',n=n,r=f)
    for z in np.arange(-.092,.104,.045):m.hoop('Rubber',(0,z,0),.478,.0038,'06080a',axis=Y,n=n,sides=5)
    for rad in (.308,.322,.424,.438):m.hoop('Rubber',(0,.16,0),rad,.0049,'373534',axis=Y,n=n,sides=5)
    m.tube('Metal',(0,-.151,0),(0,.112,0),.277,'555454',n)
    m.lathe('Metal',O,[(.11,.253),(.155,.278),(.168,.285),(.177,.273),(.17,.251),(.125,.223),(.122,.197),(.161,.166),(.164,.091)],'ced1ce',n=n,r=f)
    m.tube('Chrome',(0,.124,0),(0,.221,0),.086,'8c9390',22)
    m.disc('Solid',(0,.222,0),.064,'48515a',Y,22)
    for i in range(10):
        with m.at(O,(0,i*36.,0)):
            m.tube('Chrome',(.132,.163,0),(.132,.217,0),.0195,'706e65',6)
            m.disc('Solid',(.208,.142,0),.0305,'252627',Y,12)
def salon(m,side):
    # Low-floor front entrance, raised rear seat bank, grab rails and fluorescent troughs.
    x0=-3.155;x1=3.056
    m.box('Rubber',(0.,0,.433),(11.26,1.2,.24),rubber)
    m.box('Solid',(-.2,0,.756),(11.12,2.28,.09),'53595a')
    for x in (x0,x1):
        m.bevel('Solid',(x,0,.98),(1.01,2.302,.4),.061,trim)
        m.tube('Metal',(x,-1.,.48),(x,1.,.48),.098,trim,10)
    for d in (1.,-1.):
        m.box('Solid',(-.15,d*1.15,1.202),(11.30,.04,.444),'b0ada3')
        m.box('White',(-.03,d*.681,2.657),(10.4,.115,.027),'ffe1a491')
        m.tube('Metal',(-5.42,d*.537,2.531),(4.46,d*.537,2.531),.022,orange,7)
        for x in np.arange(-5.3,4.46,1.63):
            m.tube('Metal',(x,d*.548,.915),(x,d*.548,2.774),.02,orange,7)
            m.tube('Metal',(x+.442,d*.536,2.514),(x+.442,d*.536,2.29),.012,trim,5)
            m.hoop('Solid',(x+.442,d*.536,2.222),.071,.015,orange,Y,10,4)
        for i in range(12):
            x=-5.10+i*.824
            if d==1. and (-1.6<x<.11 or x<-4.34):continue
            for j in (0,1):
                y=d*(.659+.335*j)
                h=1.27+.18*int(abs(x)>2.46)
                m.box('Solid',(x,y,h),(.4,.31,.107),'393b47')
                m.box('Solid',(x-.192,y,h+.245),(.084,.324,.561),'2c4654',(0,7,0))
                m.box('Solid',(x-.191,y,h+.524),(.101,.317,.068),'f9b240')
        m.box('Solid',(4.883,d*1.046,1.203),(.813,.273,.34),trim)
    # Cockpit
    m.box('Rubber',(5.441,-.453,1.208),(.534,1.461,.39),'353635')
    m.bevel('Solid',(4.511,-.61,1.37),(.186,.641,.931),.068,trim)
    m.box('Solid',(4.755,-.61,1.102),(.562,.621,.17),'373439')
    m.tube('Metal',(5.283,-.633,1.126),(5.135,-.633,1.421),.041,trim)
    m.hoop('Rubber',(5.135,-.633,1.421),.261,.023,rubber,unit(vec(-.45,0,1)),26,7)
    for a in range(3):
        b=polar(tau*a/3,.246)
        b[2]=b[0]*.45
        m.tube('Metal',(5.135,-.633,1.421),b+vec(5.135,-.633,1.421),.02,'62696c',6)
def coach(m,shell,band,sash,index):
    # body in sheet sections. Wheel cutouts are geometry rather than dark decals.
    salon(m,index)
    a0,a1=-3.155,3.056
    m.bevel('Car',(0,0,2.821),(11.81,2.484,.27),.12,shell,steps=3)
    m.bevel('Metal',(-.75,0,3.039),(6.38,1.829,.36),.154,'cbc9b9',steps=2)
    for x in (-2.25,-.883,.49):
        m.disc('Rubber',(x,0.,3.227),.473,'303130',Z,22)
        for t in np.arange(-.429,.469,.081):
            m.box('Metal',(x,t,3.238),(2.*sqrt(.473**2-t*t),.024,.012),steel)
    m.bevel('Car',(3.582,0,3.01),(1.21,1.247,.18),.08,cream)
    m.box('Rubber',(.0,.0,.423),(10.92,1.74,.263),trim)
    for d in [-1.,1.]:
        with m.at(O,0,(1,d,1)):
            m.bevel('Car',(-.035,1.151,1.255),(11.729,.165,.33),.047,shell)
            m.bevel('Car',(-.05,1.17,2.687),(11.71,.132,.31),.045,shell)
            m.box('Solid',(.0,1.231,1.352),(11.665,.018,.123),trim)
            m.box('Solid',(.0,1.237,2.614),(11.67,.021,.131),trim)
            for z in [1.154,1.108,2.72]:
                m.box('Metal',(-.038,1.235,z),(11.676,.024,.029),band if z>1.2 else cream)
            m.box('Car',(-.03,1.239,1.219),(11.659,.013,.075),band)
            for xa,xb in [(-5.866,a0-.592),(a0+.592,a1-.592),(a1+.592,5.812)]:
                def panel(z,h,t,c):m.box(t,((xa+xb)*.5,1.18,z),(xb-xa,.106,h),c)
                panel(.717,.886,'Car',shell)
                panel(.408,.16,'Car',band)
                m.box('Rubber',((xa+xb)*.5,1.239,.369),(xb-xa,.012,.037),rubber)
                for x in np.linspace(xa+.046,xb-.056,1+round((xb-xa)/1.542)):
                    m.box('Rubber',(x,1.234,.713),(.012,.008,.801),'683c29')
                for x in np.arange(xa+.33,xb-.12,1.18):
                    m.box('Metal',(x,1.241,.957),(.136,.017,.04),steel)
                    m.box('Rubber',(x,1.251,.955),(.125,.009,.013),trim)
            for start in [a0,a1]:
                with m.at((start,.0,.0)):
                    m.ball('Rubber',(0,.966,.612),(.588,.065,.588),rubber,n=20)
                    with m.at((0,1.032,.48)):wheel(m)
                    a=samples(32,pi,0)
                    lo=np.c_[.592*np.cos(a),np.full_like(a,1.233),.482+.592*np.sin(a)]
                    top=lo.copy();top[:,2]=1.147
                    m.grid('Car',[lo,top],shell,flip=True)
                    m.pipe('Rubber',np.vstack([[-.592,1.235,.288],lo,[.592,1.235,.288]]),.031,trim,n=7)
                    m.pipe('Car',lo+Z*.03,.013,shell,n=6)
                    m.box('Rubber',(-.629,1.06,.33),(.033,.346,.414),rubber)
            # passenger glazing
            panes=(-5.812,-4.224,-2.331,-1.571,-.156,1.33,2.754,4.181,5.701)
            for xa,xb in zip(panes,panes[1:]):
                x=(xa+xb)*.5;w=xb-xa
                isdoor=(xa in (-5.812,-1.571,4.181)) and d>0
                if isdoor:
                    m.bevel('Rubber',(x,1.241,1.447),(w,.061,2.26),.035,trim)
                    for sign in [-1,1]:
                        p=x+sign*w*.25
                        m.box('Car',(p,1.277,1.43),(w*.5-.037,.021,2.084),shell)
                        m.bevel('DarkGlass',(p,1.285,1.634),(w*.5-.141,.032,1.647),.016,'253741')
                        m.box('Metal',(p,1.304,1.077),(w*.5-.15,.021,.038),orange)
                        m.box('White',(p,1.308,1.603),(.079,.016,.111),'fff7c7c4')
                    m.box('Metal',(x,1.257,.297),(w,.133,.052),steel)
                    m.disc('Light',(xa-.108,1.264,1.32),.039,'63f4ac',Y,10)
                    continue
                m.rect('Solid',(xa,1.217,1.977),.098,1.327,rubber,right=-X)
                m.box('Metal',(xa,1.191,1.993),(.059,.104,1.23),trim)
                m.rect('Glass',(x,1.226,1.986),w-.043,1.199,'10232899',right=-X)
                m.rect('ShowWindow',(x,1.23,1.986),w-.042,1.199,'4559632c',right=-X)
                if xa!=4.181:
                    m.box('Rubber',(x,1.231,2.238),(w,.027,.028),trim)
                    m.box('Rubber',(x,1.232,2.41),(.031,.026,.345),trim)
                    if xa==2.754:
                        m.box('Rubber',(x,1.243,2.419),(1.31,.04,.314),rubber)
                        label(m,42,(x,1.27,2.419),1.281,.292,d*X,c='fffac0')
                    if d<0 and xa in (-5.812,-1.571,1.33):
                        m.box('Solid',(x,1.244,.785),(w*.945,.025,.378),sash)
                        label(m,{1.33:59,-5.812:62,-1.571:57}[xa],(x,1.265,.785),w*.945,.377,d*X)
            m.bevel('Car',(-5.789,1.143,1.916),(.257,.186,1.794),.047,band)
            m.bevel('Car',(5.71,1.153,1.889),(.205,.163,1.729),.031,shell)
            for x in [-5.472,-3.96,-2.191,1.596,3.886,5.621]:
                m.box('Sign',(x,1.239,.514),(.144,.071,.054),'ffad39')
            for x in [-5.46,4.47,.24]:
                m.box('Light',(x,1.223,2.815),(.122,.062,.051),'ffb34e93')
            m.pipe('Metal',[(5.521,1.185,2.538),(5.69,1.341,2.613),(6.022,1.447,2.607),(6.173,1.461,2.55),(6.169,1.463,2.262)],.031,rubber,n=9)
            m.bevel('Solid',(6.164,1.456,2.158),(.139,.226,.433),.062,rubber,steps=2)
            m.bevel('Chrome',(6.104,1.448,2.157),(.04,.196,.382),.015,'697575')
    # Curved front windscreen. The outside surface is continuous around the nose.
    v=np.linspace(-1.,1.,37)
    y=1.215*v
    q=5.966-.213*v**6-.033*v**2
    def wind(z,off=0.):return np.c_[q+off-.115*(z-1.346),y,np.full_like(v,z)]
    m.grid('Glass',[wind(1.294),wind(2.575)],'1c353a69')
    m.grid('ShowWindow',[wind(1.294,.008),wind(2.575,.008)],'253b4037')
    for i in [-1,1]:m.pipe('Rubber',[wind(h,.013)[0 if i<0 else -1] for h in (1.294,2.612)],.051,trim,n=8)
    for z in [1.292,2.47]:m.pipe('Rubber',wind(z,.017),.068,trim,n=8)
    for y0 in (-.561,.457):
        m.pipe('Rubber',[(5.991,y0-.155,1.241),(6.013,y0-.153,1.416),(5.977,y0+.206,1.619)],.015,rubber,n=6)
        m.tube('Rubber',(6.026,y0-.021,1.367),(5.925,y0+.409,1.942),.023,rubber,n=6)
    for d in [1,-1]:
        with m.at(O,0 if d>0 else 180):
            if d<0:
                m.bevel('Car',(5.763,0,1.594),(.29,2.47,2.607),.104,shell,steps=2)
                m.bevel('DarkGlass',(5.911,0,1.949),(.05,2.283,1.226),.024,'263543')
                for z in np.arange(.72,1.24,.05):m.box('Rubber',(5.925,.0,z),(.021,1.557,.025),trim)
            else:
                m.bevel('Car',(5.729,0,.802),(.455,2.463,1.041),.124,shell,steps=3)
                m.bevel('Rubber',(5.94,0,.721),(.097,1.4,.336),.045,'232326',steps=2)
                for z in [.573,.642,.716,.792,.853]:m.box('Chrome',(5.99,0,z),(.025,1.223,.015),'666867')
                m.bevel('Car',(5.953,0,1.155),(.067,2.114,.231),.031,band)
                m.disc('Chrome',(5.99,0,1.155),.089,steel,X,28)
                m.disc('Solid',(5.996,0,1.155),.071,trim,X,28)
                m.disc('Metal',(6.002,0,1.155),.058,'fec858',X,8)
            m.bevel('Car',(5.795,0,.416),(.367,2.433,.304),.091,band,steps=2)
            label(m,48+index*4,(5.989,0,.422),.574,.148,-Y,c='ffffeb',backlit=False)
            m.bevel('Solid',(5.802,0,2.665),(.221,2.372,.423),.105,rubber,steps=3)
            label(m,42,(5.922,.0,2.655),1.98,.383,-Y,c='ffdf86')
            for k in [-1.,1.]:
                m.bevel('Rubber',(5.884,k*.927,.721),(.16,.489,.36),.065,trim,steps=2)
                for i in range(2):
                    p=vec(5.965,k*(.815+i*.186),.749)
                    m.tube('Chrome',p,p+X*.016,.081,'bebcb6',20)
                    m.disc('Light' if d>0 else 'Sign',p+X*.019,.062,'ffeed5' if d>0 else 'fa2916',X,20)
                m.bevel('Sign',(5.956,k*.943,.59),(.026,.319,.041),.012,'ffa226' if d>0 else 'fd371d')
    for x in (-3.5,0.,3.5):
        m.rect('Shadow',(x,0,.017),7.52,3.44,'100e10ff',right=X,up=Y)
        m.rect('Shadow',(x,0,.021),7.13,2.62,'1a1618fa',right=X,up=Y)
def fleet():
    for i,params in enumerate([('ShemiBus','e74821','9c2224','1d525c'),('ShahrBus','e86b0c','993130','e7e3be')]):
        name,*colors=params
        m=Mesh(name)
        coach(m,*colors,i)
        print(name,m.save())
if __name__=='__main__':fleet()
