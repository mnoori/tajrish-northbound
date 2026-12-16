"""'Roya', a slightly worn personal sedan. Gauge faces and a mirror glass slot for the rendered rear view."""
from Coachwork import *
from Letters import Image,ImageDraw,tx,burst
wheel_hub=vec(.285,-.361,.726)
eye=vec(-.196,-.364,1.151)
mirror=vec(.343,-.110,1.304)
line='241f1c'
dash='393332'
foam='2d2826'
metalrim='777d77'
def times():
    display=Image.new('RGB',(1024,1024),'#141918')
    d=ImageDraw.Draw(display)
    for row,numbers in enumerate(['۱۷:۴۳','۲۰:۱۷','۲۰:۱۷','۰۶:۰۴']):
        y=row*256+128
        tx(d,numbers,671,y,606,132,'#ffb336',weight=870)
        tx(d,'FM  102.7',183,y,244,118,'#ffb336','cond',760)
    display.save(art/'Type'/'Timepiece.png')
def gauges():
    times()
    im=Image.new('RGB',(2048,1024),'#0c1619');D=ImageDraw.Draw(im)
    for j in range(2):
        x=512+j*1024;y=512
        D.ellipse((x-500,y-500,x+500,y+500),outline='#192c31',width=17)
        D.ellipse((x-444,y-444,x+444,y+444),outline='#524a38',width=6)
        for i in range(41):
            ang=radians(141+i*258./40.)
            start=356 if (i%4==0) else 392 if i%2==0 else 411
            col='#f0e8ca' if i<31 or j==1 else '#ff672d'
            D.line((x+start*cos(ang),y+start*sin(ang),x+439*cos(ang),y+439*sin(ang)),col,width=11 if i%4==0 else 5)
            if i%4==0:tx(D,str(i*5 if j==1 else i//4),x+285*cos(ang),y+285*sin(ang),130,64,col,'cond',680)
        tx(D,'km/h' if j else 'x1000 / min',x,y+153,264,44,'#f4c56a','lat')
        D.rounded_rectangle((x-192,y+228,x+192,y+321),radius=11,fill='#342311',outline='#95815b',width=3)
        tx(D,'0 2 1 7 1 4' if j else '  1 4 0 5  ',x,y+278,332,57,'#ffb357','cond',700)
        if j==0:
            for w in [-42,24]:D.polygon([(x+w,y-187),(x+w+41,y-187),(x+w+20,y-159)],'#7ad6bf')
        else:tx(D,'آفتاب',x,y-163,166,74,'#f9bb6b')
    im.save(art/'Type'/'Dials.png')
    Image.new('RGB',(64,16),'#1b272b').save(art/'Type'/'Silver.png')
def tilt(x=.544,y=-.361,z=.818):return (x,y,z)
def cluster(m):
    # Shaded double barrel pod on the dashboard.
    m.bevel('Leather',(.688,-.361,.80),(.232,.487,.208),.052,foam,steps=2)
    m.bevel('Rubber',(.584,-.361,.824),(.099,.463,.188),.046,'181719',steps=3)
    for i,p in enumerate([vec(*tilt(.528,-.461)),vec(*tilt(.528,-.261))]):
        with m.at(p,(0,-18,0)):
            m.tube('Rubber',(-.015,0,0),(.013,0,0),.097,'141616',42)
            m.hoop('Chrome',(-.019,0,0),.091,.0058,'787671',X,n=42,sides=8)
            m.hoop('Rubber',(-.018,0,0),.084,.0031,'111620',X,n=40,sides=7)
            m.rect('Dial',(-.019,0,0),.168,.168,'f3eee0',(.5*i+.002,.004,.496,.992),right=Y)
            m.tube('Metal',(-.032,0,0),(-.019,0,0),.011,'544f45',16)
            m.disc('Rubber',(-.033,0,0),.0083,'111417',-X,16)
    # Hood with sewn edge.
    p=np.array([[.488,y,.826+.101*(1.-(abs(y+.361)/.248)**5)] for y in np.linspace(-.599,-.123,36)])
    for a,b in [[p,p+.148*X+.003*Z],[p-.011*Z,p]]:
        bend(m,'Leather',[a,b],dash,Z if a is p else -X)
    m.pipe('Leather',p-.006*Z,.0063,'373636',8)
    for i in range(0,len(p)-1):
        m.tube('Silk',p[i]+Z*.002,lerp(p[i],p[i+1],.60)+Z*.002,.00054,'bab2a3',4,caps=False)
    for y in [-.595,-.126]:
        m.tube('Rubber',(.49,y,.835),(.55,y,.77),.0135,'191b1b',8)
    m.bevel('Leather',(.601,.011,.819),(.149,.218,.129),.033,foam,steps=3)
    m.bevel('Rubber',(.522,.011,.825),(.073,.190,.097),.022,'191c1e',steps=2)
    with m.at([.484,.011,.827],(0,-16,0)):
        m.bevel('Metal',O,(.018,.161,.057),.0076,'524942')
        m.box('Solid',(-.011,0,0),(.009,.155,.051),'121719')
        m.rect('Timepiece',(-.016,0,0),.147,.044,W,(.002,.004,.996,.992),right=Y,up=Z)
    # Centre vents with a rotary wheel on each side.
    for y in [-.037,.082,-.683,.667]:
        with m.at([.471,y,.744],(0,-20,0)):
            m.bevel('Rubber',O,(.067,.107,.061),.013,'1c1b1b')
            for k in range(6):
                m.box('Metal',(-.034,0,.0077*(k-2.5)),(.009,.086,.0031),'505052')
            m.box('Silk',(-.041,0,.001),(.006,.022,.008),'6f6a62')
    for j in range(8):
        m.box('Rubber',(.441,-.079+.028*j,.672),(.054,.023,.031),'1c191a' if j!=4 else '713233')
        m.box('White',(.41,-.079+.028*j,.671),(.005,.006,.004),'d99b68')
    m.bevel('Metal',(.437,.019,.61),(.065,.199,.082),.017,'222529')
    m.box('Solid',(.402,.012,.611),(.008,.114,.028),'111918')
    label(m,59,(.397,.012,.611),.11,.025,Y)
    for y in [-.053,.093]:
        m.tube('Metal',(.384,y,.614),(.411,y,.614),.015,'77756a',14)
        m.disc('Rubber',(.382,y,.614),.012,'16171a',-X,14)
def wheelrim():
    m=Mesh('Steering')
    m.hoop('Leather',O,.178,.0174,'362f2a',X,78,15)
    for a in (-.221,.223):
        m.hoop('Leather',O,.179,.0199,'483627',X,13,10,(a-.176,a+.176))
        m.hoop('Leather',O,.179,.0199,'483627',X,13,10,(pi+a-.176,pi+a+.176))
    m.hoop('Silk',(-.0154,0,0),.171,.0011,'847464',X,78,4)
    for i in range(90):
        a=i*pi/45
        m.tube('Silk',(-.015,.171*cos(a),.171*sin(a)),(-.015,.171*cos(a+.03),.171*sin(a+.03)),.00089,'aa8061',4,caps=False)
    for phi in [0,180,90]:
        with m.at(O,rot(0,0,phi)):
            m.bevel('Rubber',(.0,.12,0),(.042,.112,.035 if phi!=90 else .047),.014,'302d2b',steps=2)
            m.box('Metal',(-.021,.12,-.008),(.0031,.085,.004),'8c8981')
    m.bevel('Leather',(-.005,0,-.01),(.067,.197,.121),.028,'443932',steps=3)
    m.bevel('Rubber',(-.034,0,-.009),(.023,.151,.088),.011,'2d2927')
    m.tube('Chrome',(-.055,0,0),(-.043,0,0),.026,'b4a88a',n=8)
    m.disc('Solid',(-.0558,0,0),.022,'183537',-X,14)
    for a in range(8):
        phi=a*pi*.25
        m.box('Metal',(-.0566,.011*cos(phi),.011*sin(phi)),(.002,.012,.0032),'e9b352',(0,0,-degrees(phi)))
    m.disc('Sign',(-.058,0,0),.0053,'ffcc76',-X,10)
    return m
def dashboard(m):
    # Pebbled material continues around the passenger binnacle.
    m.bevel('Leather',(.716,.00,.68),(.492,1.564,.235),.052,dash,steps=3)
    m.bevel('Leather',(.748,.0,.788),(.382,1.578,.068),.029,'3f3831',steps=3)
    m.box('Wood',(.465,.421,.704),(.039,.482,.031),'70442a')
    m.box('Chrome',(.444,.421,.702),(.012,.48,.003),'b8a88a')
    m.bevel('Rubber',(.46,.394,.604),(.067,.536,.164),.02,'211f1d')
    m.bevel('Leather',(.434,.389,.597),(.032,.501,.143),.015,dash)
    m.bevel('Chrome',(.41,.369,.632),(.016,.08,.014),.005,metalrim)
    for y in [-.487,.438]:
        m.box('Rubber',(.856,y,.824),(.057,.369,.005),'121214')
        for k in range(4):m.box('Solid',(.831+k*.014,y,.828),(.006,.363,.002),'383433')
    for y in [-.632,.641]:
        m.disc('Rubber',(.634,y,.823),.071,'151313',Z,28)
        for k in range(4):m.hoop('Metal',(.636,y,.826),.033+k*.011,.0025,'393536',Z,28,4)
    for side in (-1,1):
        y=.758*side
        # A-pillar, window surround, fabric door insert and sill.
        p=arr([[.964,.805*side,.84],[.787,.765*side,1.012],[.363,.687*side,1.386],[.237,.672*side,1.472]])
        m.pipe('Rubber',p,.052,'1b1c1a',10)
        m.pipe('Leather',p+vec(-.029,-.022*side,.012),.041,'807665',12)
        m.pipe('Rubber',p+vec(-.0,-.058*side,-.03),.014,'101113',8)
        m.bevel('Leather',(.049,y,.632),(1.65,.123,.469),.038,'403932')
        m.box('Wood',(.027,y-side*.069,.713),(1.277,.033,.038),'754f37')
        m.bevel('Rubber',(.041,y,.876),(1.61,.139,.061),.027,'191919')
        m.box('Rubber',(-.546,y*.94,1.15),(.14,.137,.564),'1e1e1c')
        m.bevel('Leather',(-.59,.662*side,1.149),(.132,.048,.572),.019,'726456')
        m.tube('Rubber',(-.653,.633*side,1.339),(-.452,.598*side,.594),.017,'2b2825',6)
        m.bevel('Rubber',(.666,y*1.128,.974),(.143,.218,.134),.051,'1f1f20',r=-9*side,steps=2)
        m.ball('Rubber',(.587,y*1.128,.973),(.008,.101,.054),'262d30',r=-9*side,n=23,e=.48)
        # A stem with a weather seal and the indicator strip on the forward cover.
        m.bevel('Rubber',(.656,y*1.056,.918),(.148,.122,.063),.017,'272423')
        m.bevel('Rubber',(.634,y,.925),(.159,.065,.044),.015,'101611')
        m.bevel('Chrome',(.659,y*1.263,.985),(.103,.007,.008),.003,'b1aa98')
    m.box('Rubber',(.941,0,.853),(.121,1.578,.051),'151614')
    for j in range(2):
        off=-.501+j*.736
        m.pipe('Rubber',[(.931,off+.244,.863),(.965,off-.043,.867),(.969,off-.152,.863)],.007,'0b0f0f',7)
    p0=[(.948,0,.832),(1.063,0,.829),(1.49,0,.808),(2.14,0,.732)]
    q=np.array([[arr(p)+vec(0,y,-.059*(y/.8)**2) for p in p0]for y in np.linspace(-.83,.83,18)])
    m.grid('Car',q,'204046')
    m.tube('Rubber',wheel_hub,tilt(.553,-.361,.694),.053,'181716',14)
    for side in (-1,1):
        p=vec(.409,-.361,.738)
        m.tube('Rubber',p,p+Y*side*.192+Z*.014,.011,'242321',8)
        m.tube('Metal',p+Y*side*.149+Z*.013,p+Y*side*.209+Z*.026,.018,'383938',10)
    cluster(m)
def seat(m,p,head=True):
    with m.at(p):
        m.bevel('Leather',(.027,0,.405),(.562,.506,.164),.076,'594638',steps=3)
        m.bevel('Leather',(-.212,0,.735),(.132,.525,.60),.062,'665040',r=(0,-9,0),steps=3)
        m.bevel('Leather',(-.141,0,.759),(.05,.379,.458),.024,'4c3a2e',r=(0,-9,0),steps=2)
        for y in (-.199,.199):
            m.bevel('Leather',(-.13,y,.748),(.113,.132,.495),.054,'745941',r=(0,-9,0),steps=2)
        if head:
            for offset in [-.089,.089]:
                m.tube('Metal',(-.264,offset,.96),(-.266,offset,1.144),.009,'8c8880',8)
            m.bevel('Leather',(-.262,0,1.133),(.167,.293,.168),.072,'674f3b',steps=3)
def cabin():
    m=Mesh('Cabin')
    m.bevel('Rubber',(-.342,0,.245),(2.506,1.565,.103),.036,'181616')
    # Front bulkhead, glove compartment and two footwells are continuous to the sill.
    m.box('Rubber',(.734,0,.429),(.067,1.606,.427),'141415')
    m.box('Rubber',(.62,0,.555),(.301,1.565,.113),'1a1918')
    m.box('Rubber',(.118,0,.25),(2.189,1.673,.095),'141413')
    for s in [-1,1]:
        m.box('Rubber',(.006,s*.735,.361),(1.49,.047,.194),'161619')
        m.bevel('Leather',(.184,s*.644,.684),(.432,.059,.052),.022,'5c4735')
        m.bevel('Chrome',(.231,s*.613,.694),(.131,.012,.021),.005,'ad9c83')
        # Two bent denim knees. In driving mode only, the exterior has its own seated actor.
        around=-.361+s*.137
        m.ball('Leather',(.208,around,.513),(.102,.085,.084),'212931',n=22,e=.77)
        m.ball('Leather',(.021,around-s*.021,.503),(.243,.093,.088),'232c37',r=(s*7,4.,0.),n=25,e=.758)
        m.tube('Leather',(.206,around,.512),(.453,around-s*.032,.337),.077,'1f2831',n=17,r2=.047)
        m.bevel('Rubber',(.514,around-s*.032,.327),(.233,.095,.074),.026,'281e1a')
        for i in range(7):
            y=around+s*.065
            x=.078+.013*i
            m.tube('Silk',(x,y,.558),(x+.009,y,.558),.00082,'937855',5)
    # Stalks and pod controls carry the same nickel accent as the dashboard.
    for s in [-1,1]:
        m.tube('Rubber',(.405,-.361,.693),(.398,-.361+.212*s,.741),.011,'131415',12)
        m.bevel('Rubber',(.394,-.361+s*.205,.744),(.035,.087,.038),.011,'272829',r=(0.,0.,-s*10.))
        m.box('Silk',(.373,-.361+s*.206,.753),(.0018,.028,.002),'b8aea6')
    m.bevel('Leather',(-.044,0,.453),(1.046,.207,.244),.052,'2e2824')
    m.tube('Chrome',(.229,0,.549),(.178,0,.67),.019,'747067',10)
    m.ball('Leather',(.17,0,.682),(.044,.045,.041),'2c2723',n=13)
    for side in (-1,1):
        seat(m,vec(-.11,side*.368,0))
        m.box('Leather',(-.988,side*.727,.644),(1.06,.15,.46),'392f2b')
        m.pipe('Leather',[(-1.472,side*.761,.883),(-1.24,side*.715,1.164),(-.872,side*.684,1.39)],.106,'76695b',9)
        m.bevel('Leather',(-.162,side*.664,1.471),(1.356,.137,.086),.03,'6c604f')
    m.bevel('Leather',(-.994,0,.424),(.612,1.39,.211),.084,'73543c',steps=2)
    m.bevel('Leather',(-1.271,0,.753),(.205,1.41,.581),.094,'785840',r=(0,-16,0),steps=3)
    m.box('Leather',(-1.41,0,.918),(.396,1.622,.167),'57453b')
    m.box('Leather',(-.435,0,1.508),(1.866,1.445,.092),'675e53')
    m.bevel('Leather',(-1.202,0,1.452),(.371,1.476,.10),.039,'524334',steps=2)
    for side in (-1,1):
        m.bevel('Leather',(-.855,.706*side,1.428),(.89,.104,.122),.04,'65584c',steps=2)
        m.bevel('Rubber',(-1.002,.639*side,1.365),(.78,.018,.025),.009,'322c27')
        m.bevel('Leather',(-1.192,.457*side,1.039),(.129,.244,.151),.042,'594439',steps=3)
        for j in (0,.19):m.tube('Chrome',(-1.19,(.36+j)*side,.942),(-1.19,(.36+j)*side,1.055),.009,'7b7a74')
        for j in (-.082,.082):
            m.bevel('Solid',(-.65+j,.631*side,1.396),(.026,.05,.05),.012,'867560')
        m.tube('Leather',(-.74,.616*side,1.375),(-.56,.616*side,1.375),.012,'b29a7a',10)
        m.pipe('Rubber',[(-1.31,.62*side,.904),(-1.29,.602*side,1.022),(-1.13,.63*side,1.342)],.031,'211914',9)
    for i in range(8):
        z=1.047+i*.042
        m.tube('Metal',(-1.52+.020*i,-.633,z),(-1.52+.020*i,.633,z),.00085,'71423290',5,caps=False)
    m.bevel('Leather',(.39,.0,1.46),(.117,1.369,.082),.036,'6d6357')
    m.box('Rubber',(-1.17,0,1.418),(.362,1.44,.061),'292a2b')
    # Rear-view assembly inboard of the windscreen. The bonding pad sits
    # tangent to the laminate and the mirror can pivot beneath the stem.
    anchor=vec(.348,-.110,1.377)
    axis=unit(vec(.521,0.,.606))
    m.tube('Rubber',anchor-axis*.012,anchor,.018,'1a1c1c',22)
    m.tube('Metal',anchor-axis*.012,mirror+vec(-.006,0,.016),.0094,'343432',15)
    m.ball('Rubber',anchor-axis*.011,.013,'161612',n=14)
    m.bevel('Rubber',mirror,(.036,.226,.067),.016,'181716',steps=4)
    m.box('Metal',mirror+vec(-.005,-.046,-.035),(.026,.04,.007),'302d2b')
    m.box('Light',mirror+vec(-.018,.093,-.0278),(.0027,.003,.00161),'69daca86')
    dashboard(m)
    return m
def extras():
    m=Mesh('Rearview')
    # Camera faces rear. Reverse U for a true mirror.
    m.rect('Mirror',(-.0194,0,0),.21,.0536,W,right=-Y)
    m.save()
    # The convex side glass has its own projection and an edge held inside the rubber.
    m=Mesh('WingGlass')
    a=np.linspace(0.,2.*pi,57)
    def squeeze(k):return np.sign(k)*np.abs(k)**.478
    perimeter=np.stack([-squeeze(np.cos(a)),squeeze(np.sin(a))],axis=-1)
    uv=np.linspace(.0002,1.,9)[:,None,None]*perimeter
    y,z=(uv*[.0927,.0464]).transpose(2,0,1)
    r2=np.sum(uv*uv,axis=-1)
    p=np.stack([-.006+.0031*r2,y,z],axis=-1)
    m.grid('Mirror',p,'fffefa',uv=.5-uv*.5,flip=True)
    m.save()
    m=Mesh('DialNeedle')
    m.box('Light',(0,.030,0),(.0027,.075,.0029),'ff5625d2')
    m.box('Light',(0,.062,0),(.003,.022,.0017),'ffce71')
    m.save()
    m=Mesh('Chime')
    m.tube('Silk',O,(0,0,-.112),.0014,'d8b076',6)
    for i in range(5):
        m.ball('Car',(0,0,-.084-i*.008),.0043,'3d9e97' if i%2==0 else 'ca8f33',n=10)
    for i in range(8):
        a=i*pi*.25
        m.ball('Metal',(0,.014*cos(a),-.132+.014*sin(a)),(.0032,.009,.0037),'e0972d',r=(0,0,-degrees(a)),n=9)
    m.ball('Car',(0,0,-.132),(.008,.013,.013),'1badb6',n=11)
    m.ball('White',(-.0065,0,-.132),(.0035,.0075,.0075),'e8deb5',n=10)
    m.ball('DarkGlass',(-.009,0,-.132),.0045,'142139',n=9)
    for i in range(9):
        d=(i-4)*.0021
        m.tube('Silk',(0,0,-.15),(0,d,-.169+abs(d)*.27),.0015,'d49030',5,caps=False)
    m.save()
def build():
    gauges()
    print('Interior',cabin().save(),wheelrim().save());extras()
if __name__=='__main__':build()
