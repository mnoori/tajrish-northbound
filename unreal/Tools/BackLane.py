"""Accessible service side of the market, also used behind the taxi arcades."""
from Souk import *
from Frontage import ac
def panel(m,j,paint,detail,kind,h,rng):
    # Inside the booth frame, +X now looks towards the park.
    with m.at((-2.156,0,0),180):
        tint0=tone(paint,.75)
        for y in [-1.968,1.952]:
            m.box('Timber',(.01,y,1.521),(.173,.089,2.993),'a98152')
            m.box('Metal',(.077,y,.42),(.068,.109,.829),zinc)
        for z in [.144,.259,2.541,h-.24]:
            m.box('Timber',(.074,0,z),(.075,4.015,.113),tone('9b7349',rng.uniform(.73,1.08)))
        for y in np.arange(-1.9,1.94,.18):
            m.box('Timber',(.038,y,1.37),(.074,.168,2.376),tone('926948',rng.uniform(.71,1.04)))
        door=1.14 if j%2 else -1.176
        s=np.sign(door)
        with m.at((.075,door,0)):
            m.box('EnamelPaint',(.044,0,1.213),(.136,1.077,2.348),tint0)
            m.box('EnamelPaint',(.093,0,1.205),(.089,.942,2.261),paint)
            m.box('Metal',(.133,0,1.715),(.056,.742,.997),zinc)
            m.rect('Stall',(.1645,0.,1.726),.684,.939,opacity(W,.151),window(kind),right=-Y)
            m.rect('ShowWindow',(.174,0,1.726),.688,.94,'91918165',right=-Y)
            for y in [-.253,-.13,0.,.13,.253]:
                m.tube('EnamelPaint',(.19,y,1.248),(.19,y,2.202),.011,tint0,6)
            for z in np.arange(.306,.68,.051):
                m.box('Metal',(.139,0.,z),(.043,.754,.031),tone(detail,.86),(0,-17,0))
            m.bevel('Metal',(.171,s*.37,1.041),(.091,.054,.157),.024,zinc)
            m.tube('Chrome',(.235,s*.369,1.08),(.235,s*.249,1.08),.014,'9a9892',8)
            m.box('Metal',(.147,0,.087),(.013,.942,.056),zinc)
            if j%3==0:lamp(m,(.243,0.,2.732),.157,amber,True)
        y=-.504*s
        with m.at((.084,y,1.625)):
            m.box('Timber',(.015,0.,0.),(.118,1.813,1.239),'513b2a')
            if j%4!=1:
                m.box('Shutter',(.087,0.,0.),(.037,1.698,1.091),rng.choice(['a7b4a9','a19184','b8ced3','758e95']))
                for z in np.linspace(-.49,.532,16):m.box('Metal',(.109,0,z),(.021,1.683,.011),'7a817b')
                m.box('Metal',(.146,0,-.473),(.04,.19,.071),'5e5d4e')
            else:
                m.rect('Stall',(.085,0.,0.),1.673,1.117,opacity('ddddeb',.46),window(kind),right=-Y)
                m.rect('ShowWindow',(.122,.0,.0),1.674,1.117,'fcdfbb35',right=-Y)
                for i in range(7):
                    jug(m,(.207,-.537+i*.166,-.562),rng.choice(['883a21','561a23','92885d']),rng.uniform(.73,1.24))
            m.box('Timber',(.123,0.,-.612),(.342,1.946,.109),'b88f52')
            if j%3==2:
                highbox(m,(.281,.476,-1.57),.584,.441,.338,'ac8552')
                highbox(m,(.292,.453,-1.209),.604,.466,.279,'d3a967')
        t=-1.716*s
        m.tube('Metal',(.135,t,.156),(.135,t,2.997),.037,'778577',9)
        m.box('Metal',(.137,t,1.772),(.166,.254,.456),'6d8385')
        m.bevel('Solid',(.225,t,1.836),(.033,.163,.148),.009,'a2a699')
        m.box('DarkGlass',(.238,t,1.849),(.018,.112,.041),'142329')
        m.pipe('Rubber',[(.144,t,.181),(.14,t+s*.185,.21),(.11,-s*1.012,.21),(.129,-s*.896,.311),(.148,-s*.895,.967)],.014,'353b3f',6)
        for y in [-1.82,1.82]:
            m.tube('Metal',(.043,y,2.478),(.404,y,2.952),.022,'918f86',8)
        m.box('Timber',(.176,0.,2.941),(.516,3.961,.092),'c18b53')
        if j%3!=0:
            with m.at((.086,.0,0.),90):
                ac(m,-s*.242,2.643,.568,rng)
        m.rect('Shadow',(.038,0,.022),2.135,5.64,'170e0bce',right=X,up=Y)
