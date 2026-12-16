"""Flight feathers for the city birds. Dimensions and radius are in metres.
The vane bends around a quadratic quill and carries explicit coordinates for gold leaf.
"""
from Form import *
amber='ffbd42'
lemon='ffea91'
azure='1f529b'
verdigris='28c1b3'
shadow='132b52'
snow='fff3d2'
brass='dc8622'
def feather(m,a,b,h,w,d,col,shade=None,cup=.17,n=14,sections=6,
            shoulder=.67,slant=0.,metal=False,flare=1.,sweep=0.,detail=False):
    a=arr(a);b=arr(b);h=arr(h)
    u=np.linspace(0.,1.,n+1)
    v=np.linspace(-1.,1.,sections+1)
    path=a+(b-a)*u[:,None]+(4.*u*(1.-u))[:,None]*h
    spine=unit(np.gradient(path,axis=0))
    ortho=unit(np.cross(spine,d))
    right=unit(np.cross(ortho,spine))
    wave=v[None,:,None]
    z=u[:,None,None]
    shape=(.014+.986*np.sin(np.pi*(z+(.5-shoulder)*3.9*z*(1.-z))).clip(.0,1.)**.555)
    width=shape*w*(1.-slant*wave)
    tilt=cup*wave**2+sweep*z*wave
    pts=path[:,None]+width*(wave*right[:,None]+tilt*ortho[:,None])
    uv=texgrid(v,u)
    c=tone(mix(shade or shadow,col,(.094+.906*smooth(.045+z[...,0]*1.245))),1.-.12*np.abs(v)[None],np.broadcast_to(round(255*flare),uv.shape[:2]))
    # Gentle height variation prevents gold edges on neighbouring coverts fighting for the same pixel.
    m.grid('Plume',pts,c,uv)
    if detail:
        radius=w*.0195*(1.-u*.971)
        m.pipe('Gilded',path,radius,lemon,5)
    if metal:
        for i in [0,-1]:
            m.pipe('Gilded',pts[:,i],min(.014,w*.031),amber,5)
    return path
def quarter(a,b,c,count=19):
    d=np.linspace(0,1,count)[:,None]
    return (1-d)**2*arr(a)+2*d*(1-d)*arr(b)+d**2*arr(c)
def sparrow():
    m=Mesh('Gonjeshk')
    m.lathe('Gilded',O,[(-.238,.018,.021,.004),(-.193,.05,.043,-.004),(-.072,.096,.084,-.013),
                (.031,.116,.099,-.009),(.117,.097,.086,.005),(.165,.046,.052,.01),(.17,.001)],amber,32,(0,90,0))
    m.ball('Gilded',(.059,0,-.039),(.121,.096,.082),snow,r=(0,16,0),n=24)
    m.ball('Gilded',(.122,0,.056),(.099,.096,.094),verdigris,n=32)
    m.ball('Metal',(.141,0,.05),(.099,.097,.074),shadow,n=32)
    # Mechanical brow and compound camera in the cheek, a pointed bill.
    m.tube('Gilded',(.199,0,.047),(.302,0,.015),.039,amber,n=8,r2=.002)
    m.tube('Gilded',(.174,0,.014),(.283,0,.014),.032,brass,n=7,r2=.002)
    m.hoop('Gilded',(-.139,0,-.009),.0727,.008,lemon,X,n=36)
    for d in (-1,1):
        with m.at(s=(1,d,1)):
            normal=unit(vec(.64,.76,.12));p=vec(.195,.064,.061)
            m.tube('Gilded',p,p+normal*.019,.043,amber,n=28,r2=.034)
            m.disc('DarkGlass',p+normal*.0191,.03,shadow,normal,n=22)
            m.hoop('Fire',p+normal*.02,.0206,.0037,'69fffc',normal,n=20)
            m.ball('Fire',p+normal*.023,(.005,.005,.005),lemon,n=8)
            m.tube('Gilded',(.03,.054,.01),(.03,.143,.01),.046,brass,n=20)
            m.tube('Metal',(.03,.094,.01),(.03,.124,.01),.048,'143955',n=16)
            m.hoop('Light',(.03,.115,.01),.047,.003,'29f7ff',Y,n=24)
            # The rotor clears the tail and is carried on two swept spars.
            for k in [-.04,.034]:
                m.tube('Gilded',(k-.111,.057,-.018),(-.162,.146,-.076),.007,brass,8,r2=.0047)
            m.hoop('Metal',(-.162,.146,-.076),.083,.0046,shadow,Z,n=32)
            for j in range(6):
                p=vec(-.149+.026*j,.064+j*.0098,.041+j*.003)
                m.tube('Gilded',p,p+vec(-.036,-.005,-.058),.003,lemon,6)
            m.pipe('Gilded',quarter((.211,.027,.12),(.096,.06,.178),(.002,.053,.172)),np.linspace(.014,.001,19),amber,n=7)
            for j in range(3):
                a=vec(-.163,.016*j,-.006)
                b=vec(-.442+j*.055,.046+.047*j,-.027+j*.024)
                feather(m,a,b,vec(0,.009,-.023),.045,Y,[azure,verdigris,snow][j],metal=True,detail=True)
    # Amber light of the recorder is visible from below.
    m.tube('Gilded',(.034,0,-.098),(.034,0,-.134),.053,brass,n=24,r2=.035)
    m.ball('Fire',(.034,0,-.136),(.031,.031,.021),amber,n=20)
    m.hoop('Light',(.034,0,-.121),.044,.005,snow,n=24)
    print(m.name,m.save())
    for sg,which in [(1,'R'),(-1,'L')]:
        m=Mesh('Carpal'+which)
        with m.at(s=(1,sg,1)):
            m.ball('Gilded',O,(.046,.046,.043),amber,n=12)
            for j in range(2):
                p=vec(.015-.088*j,.0,.016-.043*j)
                m.tube('Gilded',p,(.029-.036*j,.197,0),.014,amber,n=10,r2=.009)
                m.tube('Light',p+.082*Y,(.022-.050*j,.157,0),.0145,lemon,n=9)
            for j in range(5):
                a=vec(.015,.036*j,0.)
                b=vec(-.245-j*.003,.033+j*.051,-.024+j*.007)
                feather(m,a,b,vec(0.,.018,.016),.041,Y,[azure,verdigris][j%2],metal=True)
            m.ball('Gilded',(.016,.197,0),(.032,.029,.032),lemon,n=14)
        print(m.name,m.save())
        m=Mesh('Flight'+which)
        with m.at(s=(1,sg,1)):
            for j in range(9):
                a=vec(-.007*j,.005*j,.005-.003*j)
                b=vec(.04-.044*j,.363-j**1.81*.0063,.021-.004*j)
                feather(m,a,b,vec(.019,.013,-.037),.0378,vec(.92,1.2*j/8,0),[amber,snow,verdigris,azure][min(j//2,3)],metal=True,detail=True,slant=.21)
            for j in range(6):
                m.ball('Light',(.014-.025*j,.081-.003*j,.011-j*.002),(.012,.017,.018),amber,n=8)
        print(m.name,m.save())
    # Two inset rings and three carbon blades recessed in an impeller.
    m=Mesh('Venturi')
    for i in range(3):
        with m.at(r=120*i):
            m.ball('Gilded',(.044,0.,0.),(.032,.009,.003),'ece2b4',r=(8.,0.,23.),n=12)
    m.tube('Gilded',(0.,0.,-.009),(0.,0.,.009),.013,lemon,n=12)
    m.hoop('Gilded',O,.078,.005,brass,Z,n=24)
    m.hoop('Light',O,.079,.0018,lemon,Z,n=32)
    print(m.name,m.save())
if __name__=='__main__':sparrow()
