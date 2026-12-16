"""یلدا  ·  a two-wheeler built for the player.
The two auxiliary views, pivot points and kinematics are shared with Yalda.cpp.
+X is ahead, +Y right. All geometry is in metres and rotations in degrees.
"""
from Peyk import *
import Courier, Gardaneh
claret='ba1f26';ruby='d32526';cream='ffedbf';teal='13575d';blue='103139'
pin='ecad62';color='da8d39';cold='8bd9d0'
hub=vec(.61,.0,.233)
dial=vec(.406,0.,1.145)
tilt=44.
mirror=vec(.335,.365,1.246)
def pennant(m,y):
    with m.at((-.549,.244,.564),(90,0,9)):
        sign(m,'یلدا',O,.117,.046,cream,mat='Sign',depth=.00068)
        m.pipe('Lustre',[(-.0004,.074,.012),(.0008,.090,0),(.0007,.071,-.012)],.00165,pin,n=5)
def instruments(m):
    # The primary dial is a world object with a needle driven by road speed.
    # The glass, numbers and marker tops sit on separate physical planes.
    with m.at(dial,(0,tilt,0)):
        m.lathe('Car',O,[(-.095,.057),(-.063,.078),(-.033,.089),(-.024,.091),(-.011,.091),(-.003,.087),(.0,.081)],ruby,n=68)
        m.lathe('Chrome',O,[(-.006,.086),(.000,.088),(.005,.085),(.006,.082),(.005,.079),(.0,.078)],AL,n=72)
        m.hoop('Rubber',Z*-.009,.090,.0037,SOOT,n=68,sides=8)
        m.tube('Solid',-.006*Z,.001*Z,.0804,'0f272c',n=72)
        m.tube('EnamelPaint',.001*Z,.0012*Z,.0715,'173239',n=72)
        for r,z,w,c in [(.0677,.0015,.00062,cream),(.039,.00142,.00044,pin),(.078,.0016,.00165,GILT),(.089,-.017,.002,AL)]:
            m.hoop('Lustre',Z*z,r,w,c,n=76,sides=6,arc=(-2.32,2.32) if r<.068 else (0,tau))
        for j in range(41):
            a=radians(128.*(j/20.-1.));L=polar(a)
            b=polar(a+pi*.5)
            large=(j%5==0)
            col=cream if j<32 else 'ff9551'
            p=L*(.0612 if large else .0631)
            m.box('White',p+Z*.00184,(.0094 if large else .0047,.0025 if large else .0011,.0008),col,degrees(a))
            if large:
                s=str(2*j)
                sign(m,s,L*.0492+Z*.0023,.015 if j>0 else .0083,.0104,col,mat='White',right=Y,up=X)
        sign(m,'یلدا',X*.0275+Z*.00233,.035,.0163,cream,mat='White',up=X,right=Y)
        sign(m,'km/h',X*.013+Z*.00239,.024,.0062,'9adecf',mat='White',up=X,right=Y)
        # Battery status window and charge symbol.
        m.bevel('Rubber',-.036*X+.0016*Z,(.022,.058,.003),.00134,INK)
        for j in range(7):
            m.bevel('White',vec(-.036,(j-3)*.00664,.003),(.011,.0045,.0012),.0006,cold if j!=6 else '184e55')
        m.bevel('Lustre',(-.036,.029,.00286),(.007,.004,.002),.00082,GILT)
        for s in [-1,1]:
            m.disc('Metal',vec(-.052,s*.047,.002),.00367,AL,Z,12)
            m.box('Rubber',(-.052,s*.047,.00245),(.0044,.00114,.0009),DARK,s*16)
        m.disc('White',vec(-.061,0,.00196),.0038,cold,Z,16)
        m.disc('White',vec(-.061,-.015,.00196),.0015,cream,Z,16)
        m.disc('White',vec(-.061,.015,.00196),.0015,cream,Z,16)
        m.tube('Glass',Z*.010,Z*.011,.0785,'9cccd90a',n=72)
        m.hoop('Rubber',.009*Z,.0792,.0017,SOOT,n=76,sides=6)
    m=Mesh('YaldaNeedle')
    m.bevel('Sign',(.023,0,.0),(.075,.0036,.002),.0007,'ff391d')
    m.bevel('Light',(.043,0,.00113),(.037,.00136,.0004),.00014,'f9632c')
    m.tube('Chrome',-Z*.0015,Z*.002,.009,'d3bb91',n=24)
    m.disc('EnamelPaint',Z*.0023,.0063,claret,Z,20)
    print('Needle',m.save())
def wing(m):
    for s in pair(m):
        stalk=curve([(.302,.217,1.036),(.307,.235,1.095),(.338,.242,1.161),(.366,.279,1.213),(.374,.328,1.235),(.365,.365,1.244)],23)
        m.pipe('Chrome',stalk,.0076,AL,11)
        m.pipe('Rubber',stalk[:5],.012,BLACK,9)
        m.tube('Lustre',stalk[4],stalk[5],.0107,GILT,n=10)
        with m.at(mirror,(15.3,-14.6,0)):
            # Front end of the joint is captive inside the casing. The shell
            # and stem must stop short of the glass at every point.
            m.ball('Metal',.016*X,(.018,.022,.018),SILVER,n=12,v=8)
            m.ball('Car',.021*X,(.024,.086,.069),claret,n=42,e=.797)
            a=samples(60)
            u=spow(np.cos(a),.867)*.082
            v=spow(np.sin(a),.867)*.065
            edge=np.stack([u*0.,u,v],axis=-1)
            m.pipe('Chrome',edge,.0048,AL,n=8)
            m.pipe('Rubber',edge*.958-.002*X,.0047,SOOT,n=7)
            # Neutral glass remains visible with reflections disabled.
            neutral=edge*.923-.008*X
            m.grid('Chrome',arr([neutral,neutral*.01-.008*X]),'8997a1',flip=True)
    glass=Mesh('YaldaGlass')
    # Slight convexity and image reversal at the glass. The reflected objects
    # always come from the live city, at the same time of day and weather.
    face=np.vstack([-.0102*X,edge*.923-.009*X])
    n=unit(np.column_stack([-np.ones(len(face)),face[:,1],face[:,2]]))
    f=arr([(0,i+1,i) for i in range(1,len(edge))])
    uv=.5-face[:,1:3]/arr([.154,.122])
    glass.raw('Mirror',face,f,W,n,uv)
    print('Silver',glass.save())
def build():
    m=Mesh('YaldaBody')
    buildBody(m,True,ruby,'۱۴۰۵۷۲۳','')
    for s in pair(m):
        pennant(m,s)
        # Painted shoulder pinstripe, chrome luggage rail, low voltage charging cover.
        m.pipe('Lustre',curve([(-.743,.151,.565),(-.668,.193,.613),(-.491,.222,.612),(-.253,.213,.572),(-.19,.165,.494)],28),.00234,pin,n=6)
        m.bevel('Rubber',(.327,.111,.687),(.021,.12,.14),.011,SOOT,(-19,8,0))
        m.bevel('Car',(.317,.114,.69),(.018,.114,.132),.011,claret,(-19,8,0))
        m.bevel('Metal',(.305,.124,.74),(.016,.051,.009),.003,SILVER,(-19,8,0))
    print('Body',m.save())
    m=Mesh('YaldaFork')
    with m.at(-hub):
        head(m,True,ruby,False,custom=True)
        wing(m)
        instruments(m)
    print('Housing',m.save())
    m=Mesh('YaldaStand')
    # Contact is defined in the stationary, banked plane. Invert that frame
    # before welding the kickstand into the chassis.
    pivot=Z*.041
    bank=rot(.0,.0,-9.75)
    def local(p):return pivot+bank.T@(arr(p)-pivot+Z*.0027)
    heel=local((-.346,-.296,.011))
    end(m,(-.253,-.119,.214),heel,.0119,BLACK,10)
    with m.at(local((-.346,-.296,.0062)),bank.T):
        m.bevel('Metal',O,(.081,.048,.012),.005,'454748',10)
        m.bevel('Rubber',-.0059*Z,(.061,.034,.0014),.00061,'161513',10)
    end(m,(-.291,-.19,.141),(-.297,-.273,.133),.0076,AL,7)
    print('Stand',m.save())
    m=Mesh('YaldaRider')
    with m.at((0.,0.,.022)):
        Courier.leggings(m,True,'1e3343','463121')
        Courier.shoulders(m,True,'164957','103436','e5af76',3,player=True)
    Gardaneh.passwork(m)
    Courier.tuck(m,True)
    print('Rider',m.save())
    m=Mesh('YaldaHelmet')
    Courier.helm(m,True,'f4e3bc','cf3125')
    Gardaneh.brow(m)
    print('Helm',m.save())
if __name__=='__main__':build()
