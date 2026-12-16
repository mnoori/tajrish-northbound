"""A cabin designed to be seen through three glass surfaces and a rear-view mirror."""
from Form import *
from Letters import label
tan='695449'
def cabin_detail(m,hatch=False,taxi=False,lux=False,truck=False):
    rng=np.random.default_rng(sum(ord(k) for k in m.name))
    fabric=rng.choice(['413c37','362e29','373535','555351','393d42','2f3034']) if not taxi else '48332b'
    trim='957653' if taxi or lux else '47484b'
    matte='222329'
    # Keep the roof low in the passenger car and sit higher over the beam axle in the truck.
    with m.at([.394 if truck else .0,0.,.188 if truck else 0.]):
        # Bent dash and the shelf underneath the windscreen.
        m.bevel('Rubber',(.599,.0,.846),(.392,1.521,.113),.044,matte,steps=2)
        m.bevel('Rubber',(.42,-.367,.906),(.301,.464,.152),.061,'252832')
        m.box('Rubber',(.565,.0,.884),(.163,.225,.076),'2f3136')
        for d in [-.629,-.251,.089,.601]:
            m.box('Metal',(.581,d,.906),(.075,.181,.009),'16161a')
        # Dark pillar lining on the underside and the side ledges inside the doors.
        for s in [-1.,1.]:
            m.box('Rubber',(-.196 if not truck else .182,.745*s,.845),(1.784 if not truck else 1.004,.103,.096),'2a2826')
            m.box('Metal',(.241,.728*s,.898),(.153,.043,.012),'525253')
            m.box('Rubber',(-.06,.703*s,.891),(.013,.018,.028),'343536')
            m.bevel('Rubber',(.251,.385*s,1.32+(.034 if hatch or truck else 0.)),(.181,.55,.04),.016,'3d3f3f',(0,-8,0))
            # Seat backs continue below the windowsill. Twin guides, welt and head rests.
            with m.at([0.,s*.357,0.]):
                m.bevel('Solid',(-.29,0,.876),(.139,.514,.391),.059,fabric,(0,-9,0))
                m.bevel('Solid',(-.219,0,.885),(.061,.346,.282),.029,tone(fabric,1.251),(0,-9,0))
                for y in [-.187,.187]:
                    m.bevel('Solid',(-.211,y,.855),(.131,.111,.353),.05,fabric,(0,-12,0))
                for y in [-.071,.071]:
                    m.tube('Chrome',(-.325,y,1.025),(-.329,y,1.179),.0083,'aca296',n=6,caps=False)
                m.bevel('Solid',(-.323,.0,1.179),(.165,.287,.17),.064,fabric,(0,4,0),steps=2)
                m.bevel('Solid',(-.249,0.,1.18),(.031,.221,.117),.014,tone(fabric,1.162),(0,2,0))
                m.tube('Solid',(-.249,-.099,1.133),(-.249,.099,1.133),.0039,trim,6)
                if taxi:
                    m.bevel('Solid',(-.339,.0,1.224),(.173,.287,.106),.05,'dbc8aa',steps=2)
                    m.box('Solid',(-.426,.0,1.189),(.006,.236,.014),'e6ddcd')
                if truck:continue
                # The rear bench is lower. Leave the driver's line of sight clear.
                m.bevel('Solid',(-1.021,0.,.895),(.207,.719,.237),.058,fabric,(0,-12,0))
                m.bevel('Solid',(-1.058,0.,1.059),(.134,.271,.128),.047,fabric)
                m.tube('Rubber',(-1.144,.26*s,1.248),(-.941,.221*s,.784),.024,'191b1a',6)
        # Wheel in the same local frame as the grip solve in Operators.py.
        axis=unit(vec(.976,.0,-.215))
        pivot=vec(.282,-.361,.802)
        m.hoop('Rubber',pivot,.177,.0182,'151618',axis,n=23,sides=6)
        for a in [-.16,pi+.16,-pi/2.]:
            m.tube('Rubber',pivot,pivot+vec(.039*sin(a),.168*cos(a),.172*sin(a)),.022,'242120',5)
        m.tube('Rubber',pivot-X*.028,pivot+X*.024,.079,matte,n=11)
        # Mirror, socket, vanity trim and a short hand-braided tassel.
        m.tube('Rubber',(.382,0,1.316),(.306,0,1.239),.015,matte,n=7)
        m.bevel('Rubber',(.298,0.,1.236),(.048,.226,.071),.022,'14191f',r=4)
        m.box('Chrome',(.272,-.003,1.236),(.004,.203,.056),'687375',r=4)
        if taxi or lux or truck:
            hues=(['70bbb2','e7b438','05696e'] if not truck else ['e64843','61723b','f07c45'])
            m.tube('Solid',(.31,-.012,1.21),(.306,-.01,1.085),.00287,'c19665',5)
            for i in range(5):
                m.ball('Car',(.306,-.01,1.176-.014*i),.0087,hues[i%3],n=6,v=4)
            m.hoop('Chrome',(.306,-.01,1.086),.022,.0032,'c1a56d',X,n=12,sides=4)
            m.ball('Car',(.306,-.01,1.086),(.009,.015,.015),hues[0],n=8,v=4)
            m.tube('Solid',(.306,-.01,1.067),(.301,-.01,1.021),.004,hues[1],7,.013)
        # Personal clutter without repeating the exact same arrangement.
        if taxi or rng.random()>.61:
            m.bevel('Solid',(.609,.35,.943),(.105,.191,.073),.01,'689895' if not taxi else '35666a',r=5.)
            m.ball('Solid',(.608,.357,.983),(.024,.04,.026),'eee8de',n=6,v=5)
            m.box('Solid',(.666,.349,.94),(.004,.14,.021),'d9bd98',r=5.)
        if taxi and not truck:
            m.bevel('Rubber',(-1.283,.0,.952),(.149,.312,.069),.028,'2b2228',r=(0,-23,0))
            m.box('Car',(-1.356,.0,.962),(.017,.258,.028),'b9271c',r=(0,-23,0))
def trim_lights(m,xf,xr,hatch,top,c):
    # Brake and turn signal arrays. Each strip is a separate surface driven by car speed.
    for s in [-1.,1.]:
        if hatch:
            for k in range(2):
                m.ball('StopStrip',(xr-.074,s*.695,.717+.114*k),(.019,.074,.032),'fb220f',n=10,v=5,e=.63)
            m.bevel('TurnStrip',(xr-.072,s*.687,.922),(.013,.123,.036),.004,'f08c2eff' if s>0 else 'f08c2e00')
        else:
            with m.at([xr+.020,s*.576,.678],r=s*4,s=(1.,s,1.)):
                m.bevel('StopStrip',[-.099,.018,.039],(.006,.353,.053),.0026,'da0d17')
                m.bevel('TurnStrip',[-.097,.139,-.042],(.011,.104,.054),.004,'ff7219ff' if s>0 else 'ff721900')
                for u in np.linspace(-.134,.171,14):
                    m.box('Car',(-.103,u,.041),(.005,.0031,.053),'aa1215')
        m.box('Car',(xf-.012,.69*s,.368),(.115,.139,.034),tone(c,.931))
    if not hatch:
        m.bevel('Rubber',(-1.331,0.,1.002),(.132,.392,.061),.02,'1e262b',(0,-19,0))
        m.box('StopStrip',(-1.401,.0,1.011),(.011,.323,.037),'c42721',(0,-19,0))
def fender(m,c,side,width,top,wb,hatch,taxi):
    # Rub strips curve into the body. Recessed tank cover and stamped, two-part handles.
    for x0 in [-.738,.18]:
        base=top(x0)-(.243 if taxi else .161)
        with m.at((x0,side*(width(x0)+.03),base),0,(1.,side,1.)):
            m.bevel('Rubber',O,(.18,.014,.061),.006,'141618')
            m.bevel('Car',(0.,.009,.004),(.166,.024,.048),.011,tone(c,.782))
            m.bevel('Metal',(.002,.026,.007),(.143,.029,.026),.012,'696969')
            m.bevel('Rubber',(.003,.019,-.008),(.121,.012,.005),.002,'111111')
            if x0>0.:
                m.tube('Chrome',(-.11,.0,.0),(-.11,.014,0.),.012,'61656a',n=10)
                m.box('Rubber',(-.11,.015,0.),(.011,.003,.003),'121318')
    if side<0.:
        x=-wb-.068
        pos=vec(x,-(width(x)+.02),top(x)-.155)
        with m.at(pos,0,(1.,-1.,1.)):
            m.tube('Rubber',O,Y*.007,.077,'303333',n=22)
            m.tube('Car',Y*.007,Y*.008,.073,c,n=22)
            m.box('Rubber',(-.058,.009,.0),(.008,.004,.034),'353839')
    # Side repeater, lower edge return, plastic wing restrainers.
    x=wb-.297
    m.bevel('Metal',(x,side*(width(x)+.026),.665),(.133,.018,.059),.008,'5c5a56')
    m.bevel('TurnStrip',(x,side*(width(x)+.039),.665),(.109,.015,.032),.007,'f29a2bff' if side>0. else 'f29a2b00')
