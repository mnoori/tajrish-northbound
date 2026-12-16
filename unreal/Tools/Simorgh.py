"""The Simorgh of Second Sun.
An original festival automaton built from overlapping, articulated enamel wings.
The gilded vane and sapphire breast recall the mosaic at the end of the avenue.
X points toward the beak. All mesh dimensions are in metres, centred on the sternum.
"""
from Plumage import *
indigo='2439a9'
lapis='2251bd'
blue='1982c7'
turq='12b7bf'
aqua='69eee1'
ivory='fff5ce'
onyx='111839'
gold='ffba2a'
saffron='ff8b1f'
coral='d93224'
def shell(m,points,palette,mat='Gilded',n=44):
    # Tangent-continuous cross sections with an eccentric centre line in the sagittal plane.
    from scipy.interpolate import PchipInterpolator
    x,y,z,d=arr(points).T
    L=np.linspace(x[0],x[-1],len(x)*3)
    t=np.linspace(0,tau,n+1)
    v,w,s=(PchipInterpolator(x,f)(L)[:,None] for f in [y,z,d])
    P=np.stack([np.broadcast_to(L[:,None],(len(L),n+1)),v*np.cos(t),s+w*np.sin(t)],-1)
    D=np.gradient(P,axis=1);D[:,0]=D[:,-1]=P[:,1]-P[:,-2]
    N=unit(np.cross(D,np.gradient(P,axis=0)))
    C=mix(*palette,(np.sin(t)*.5+.5)**.81)
    m.grid(mat,P,np.tile(C[None],(len(L),1,1)),n=N)
def bright(m,path,r=.009,color=amber,taper=.13,mat='Light'):
    m.pipe(mat,path,np.linspace(r,r*taper,len(path)),color,n=6)
def flame(m,a,b,c,r=.027,col=amber):
    path=quarter(a,b,c,32)
    bright(m,path,r,col,.10,'Gilded')
    bright(m,path,r*.710,lemon,.03,'Fire')
    m.ball('Light',c,vec(.86,1.,1.)*r*1.36,lemon,n=9)
def pearl(m,p,R=1.):
    m.ball('Gilded',p,(.17*R,.125*R,.17*R),gold,n=18)
    m.ball('Light',arr(p)+vec(.0,.048*R,0.),(.119*R,.112*R,.121*R),turq,n=18)
    m.ball('Fire',arr(p)+vec(.048*R,.136*R,.045*R),(.032*R,.032*R,.028*R),ivory,n=12)
def body():
    m=Mesh('Simorgh')
    shell(m,[(-2.51,.064,.074,-.195),(-1.972,.443,.365,-.132),(-1.343,.605,.612,-.086),(-.36,.805,.837,-.054),(.452,.844,.981,-.038),
            (.95,.692,.89,.031),(1.43,.422,.537,.177),(1.697,.06,.088,.266)],[ivory,turq])
    # Down on the belly. Each scale has a curved stem and a gilded rim.
    for k in range(7):
        X0=1.246-.351*k
        height=np.interp(X0,[-1.31,-.36,.45,.95,1.25],[.69,.884,1.022,.925,.641])
        width=np.interp(X0,[-1.31,-.36,.45,.95,1.25],[.640,.817,.861,.723,.557])
        center=.17*max(.0,X0-.642)-.023
        for j in range(17):
            t=(j-8+(.27 if k%2 else 0))*.185
            q=vec(.0,sin(t),-cos(t))
            d=vec(0.,cos(t),sin(t))
            p=vec(X0,width*q[1],center+height*q[2])
            end=p+vec(-.878-.104*cos(t),0.,-.159)+q*(.198-.079*k)
            feather(m,p-.089*q,end,q*.123,.153-.005*k,d,[ivory,snow,ivory,snow,aqua,aqua,turq][k],shade='b48f56',slant=.105*sin(t),n=10,sections=4,flare=.86)
    # A full neck meets the head at (1.606,0,1.71).
    rings=[(-.51,.403,.551,.844),(-.227,.588,.723,.815),(.095,.661,.749,.852),(.467,.683,.692,.933),
           (.787,.579,.543,1.084),(1.07,.478,.431,1.217),(1.33,.419,.37,1.306),(1.61,.364,.335,1.459),(1.85,.277,.312,1.56)]
    m.lathe('Gilded',O,rings,arr([tint(k) for k in [aqua,blue,lapis,indigo,lapis,indigo,blue,turq,ivory]]),n=42)
    A=arr(rings)
    def throat(z,a):
        r,w,x=[np.interp(z,A[:,0],v) for v in A[:,1:].T]
        return vec(x+r*cos(a),w*sin(a),z)
    # Graduated blue lappets around the throat.
    for k in range(7):
        z=1.73-k*.255
        end=z-.716
        for j in range(18):
            t=(j+.432*(k%2))*tau/18
            out=polar(t);side=polar(t+pi/2.)
            p=throat(z,t)+out*.028
            q=throat(end,t+.103)+out*(.123+.036*k)
            h=throat((z+end)*.5,t+.06)+out*(.111+.021*k)
            col=[ivory,aqua,blue,lapis,indigo,blue,aqua][k]
            if j%3==1 and k>1:col=[indigo,blue,turq][k%3]
            feather(m,p,q,h-(p+q)*.5,.132+.023*k,side,col,shade=shadow,cup=.14,shoulder=.557,flare=.866)
    # Two tucked legs with flexed toes. Talons point back in flight.
    for side in [-1.,1.]:
        with m.at(s=(1,side,1)):
            m.ball('Gilded',(-.537,.459,-.597),(.511,.317,.331),ivory,r=(0,-18,0),n=28)
            m.pipe('Gilded',[(-.566,.428,-.643),(-.517,.511,-.927),(-.767,.537,-1.101),(-1.004,.586,-1.176)],[.144,.12,.081,.067],amber,n=14)
            for j in range(-1,2):
                q=quarter((-1.004,.586,-1.176),(-1.34,.566+.126*j,-1.339),(-1.37,.561+.106*j,-1.173),11)
                m.pipe('Gilded',q,np.linspace(.051,.009,11),gold,n=8)
            for j in range(5):
                t=j*.055
                feather(m,(-.75,.496+t,-.32),(-2.679+j*.161,.461+t,-.637+.18*j),vec(.0,.137,-.12),.187,Z,[turq,ivory,amber,turq,lapis][j],metal=True)
    print(m.name,m.save())
def crown():
    m=Mesh('SimorghBrow')
    shell(m,[(-.823,.012,.026,.051),(-.556,.358,.327,.02),(-.113,.492,.517,.055),(.19,.476,.467,.088),(.441,.317,.295,.097),(.591,.098,.075,.017)],[ivory,'fff2c3'])
    # Curved upper bill, lower plate, raised light behind both nostrils.
    shell(m,[(.279,.239,.104,-.094),(.552,.216,.091,-.081),(.876,.121,.037,-.033),(1.044,.032,.019,-.073)],['b04b12','f39d18'])
    shell(m,[(.273,.217,.156,.122),(.503,.246,.128,.143),(.779,.163,.094,.118),(.982,.097,.073,.046),(1.093,.041,.067,-.028),(1.127,.008,.011,-.164)],[saffron,amber])
    for d in [-1.,1.]:
        with m.at(s=(1,d,1)):
            dark=quarter((.404,.235,-.001),(.837,.187,.094),(1.071,.054,-.061),16)
            bright(m,dark,.019,onyx,.16,'Solid')
            m.ball('Metal',(.575,.222,.16),(.087,.024,.025),onyx,n=12)
            # Emerald and navy swept eye stripe. Black pupil under a gilt rim.
            feather(m,(.342,.331,.213),(-.927,.471,.193),vec(.0,.147,-.094),.16,Z,'122877',shade=shadow,metal=True,n=20)
            N=unit(vec(.42,.883,.118))
            eye=vec(.248,.421,.144)
            m.ball('Gilded',eye,(.175,.117,.143),gold,r=(-24,1,0),n=26)
            m.ball('Metal',eye+.039*N,(.137,.109,.121),onyx,n=26)
            m.hoop('Light',eye+.132*N,.079,.015,'ffac36',N,n=41,sides=6)
            m.ball('DarkGlass',eye+.151*N,(.064,.051,.072),onyx,n=24)
            m.ball('Fire',eye+.195*N+vec(.013,0,.036),(.023,.014,.021),ivory,n=12)
            m.ball('Light',eye+.199*N-vec(.026,0,.016),(.009,.008,.009),aqua,n=10)
            bright(m,quarter((.468,.325,.207),(.165,.717,.436),(-.614,.427,.397)),.062,lapis,.04,'Gilded')
            bright(m,quarter((.445,.331,.278),(.159,.652,.451),(-.798,.403,.472)),.033,amber,.12,'Light')
            # Streamlined cheek and long crest. Alternate blue and pearl vanes.
            for j in range(7):
                u=j/6
                a=vec(.26-.19*u,.349+.136*sin(u*pi),-.073+.34*u)
                b=vec(-1.003-1.22*u,.623-.153*u,-.643+1.373*u)
                feather(m,a,b,vec(.0,.11+u*.257,-.125),.161,Z,[ivory,snow,aqua,lapis,ivory,blue,amber][j],shade=shadow,metal=j%3==1,n=24)
            for j in range(3):
                x=-1.923-.175*j
                a=(.006,.205-.05*j,.417)
                b=(x,.471-.121*j,.873+.32*j)
                feather(m,a,b,vec(-.131,.224,-.242-.093*j),.124,Z,[indigo,amber,ivory][j],metal=True,detail=True,n=27)
                flame(m,(-.13,.097*j,.39),(-1.73,.692-.18*j,.341),(x-.26,.53-.102*j,1.+.291*j),.026,amber)
                pearl(m,b,.413)
    feather(m,(.359,0.,.415),(-1.847,0.,1.176),vec(.0,.0,-.071),.229,Y,lapis,metal=True,n=25)
    flame(m,(.4,.0,.382),(-1.19,.0,.902),(-1.68,0.,1.811),.043)
    print(m.name,m.save())
def wing(m,sg):
    # The forearm folds at the elbow. Keep arm, flight feathers and coverts attached
    # on the broad face of each pivot to avoid exposed hinge gaps at full extension.
    with m.at(s=(1,sg,1)):
        # Elbow and wrist protected by overlapping scutes.
        m.pipe('Gilded',[[.05,-.247,-.02],[.09,.372,.06],[-.194,1.041,.064],[-.169,1.374,.062],[.262,2.142,.039],[.546,2.683,.0]],[.373,.281,.241,.217,.187,.176],ivory,20)
        bright(m,quarter((.231,.06,.09),(-.718,.989,.363),(.617,2.713,.113)),.052,lemon,.62)
        # Secondary vanes sweep aft, vestigial warm ivory band along the edge.
        for j in range(12):
            u=j/11.
            a=vec(-.093+u*.351,-.13+2.69*u,.099*u)
            b=vec(-2.746-.913*sin(pi*u)-.488*u,.589+4.284*u,.17-.27*u-.39*sin(pi*u))
            h=vec(-.08,-.253-.133*u,.188+.043*u)
            feather(m,a,b,h,.421,Y,[aqua,blue,turq,blue][j%4],shade='103996',metal=True,slant=.22,detail=True)
            q=lerp(a,b,.75)
            feather(m,q+vec(-.016,.032,-.041),b+vec(-.304,.143,.029),vec(.019,.004,-.041),.34,Y,ivory,shade=turq,n=11,slant=.15,flare=.941)
        for face in [-1.,1.]:
            # The lesser and greater coverts alternate in graduated rows on both sides.
            for k,N in enumerate([13,13,12]):
                for j in range(N):
                    u=j/(N-1.)
                    z=face*(.149+.023*k)
                    a=vec(-.038+.618*u-.324*sin(pi*u),.022+u*2.681,z*.89)
                    b=vec(-2.09-.479*sin(pi*u)+.817*k+.159*u,-.166+(3.816-.338*k)*u,z*1.016+.133)
                    h=vec(-.007,-.156,.116+face*.127)
                    shade=[blue,ivory,ivory][k]
                    if j%4==1:shade=[turq,aqua,snow][k]
                    feather(m,a,b,h,.295-k*.038,Y,shade,shade=[indigo,turq,'ce8932'][k],n=12,flare=.829,metal=False)
            for j in range(12):
                u=j/11.
                a=vec(.26-.362*sin(pi*u)+.494*u,2.655*u,.175*face)
                b=a+vec(-.72+j*.006,.32,.164*face)
                feather(m,a,b,vec(.0,.011,.094*face),.192,Y,ivory if j%3 else amber,shade='93591e',n=10,sections=4)
        # Leading edge arcs assembled in two nested sweeps.
        for i in [0,1]:
            a=(.207,.02,.068-i*.057)
            p=(.776,2.671,.056-i*.057)
            bright(m,quarter(a,(-.306,1.932,.394),p),.085-i*.018,[lapis,lemon][i],.58,'Gilded' if not i else 'Light')
        m.ball('Gilded',(.564,2.684,.011),(.368,.311,.311),amber,n=24)
        # The wrist has an inlaid stone on its leading edge.
        for r,c,mx in [(.212,lapis,'Gilded'),(.143,turq,'Light'),(.054,lemon,'Light')]:
            m.disc(mx,(.937-.356*r,2.684,.011),r,c,X,28)
            m.hoop('Gilded',(.939-.356*r,2.684,.011),r,.015,amber,X,28,6)
        for j in range(12):
            phi=j*pi/6.
            m.ball('Light',(.896,2.684+.18*cos(phi),.011+.18*sin(phi)),(.018,.019,.021),amber,n=8)
def hand(m,sg):
    with m.at(s=(1,sg,1)):
        # Independent, fingered primaries. Fan around the root of the carpus.
        for j in range(12):
            u=j/11.
            a=vec(-.074*j,.13+.129*j,.04-.007*j)
            b=vec(.79-5.522*u,5.82-.81*u-3.094*u*u,.529-.864*u+.176*cos(pi*u))
            h=vec(.601-.142*u,.029+.174*u,-.261-.198*u)
            side=vec(1.-.305*u,1.504*u,0.)
            col=[amber,ivory,aqua,turq,blue,turq][min(j//2,5)]
            feather(m,a,b,h,.436,side,col,shade=indigo,metal=True,slant=.23,detail=True,n=24)
            # Pale scalloped tips with dark blue veins.
            q=lerp(a,b,.682)+.868*h
            feather(m,q,b+vec(-.154,.309,.014),h*.113,.334,side,ivory,shade='dc9944' if j<4 else turq,slant=.24,detail=True,n=14)
        for face in (-1.,1.):
            for k,N in enumerate([14,12,11]):
                for j in range(N):
                    u=j/(N-1.)
                    z=face*(.066+.076*k)
                    a=vec(.185-.43*u,.839*u,.853*z)
                    b=vec(1.21-4.777*u+.119*k,4.23-1.02*u-1.541*u*u-.74*k,z-.209-.13*u)
                    h=vec(.133+.024*k,.032,z*.43-.096)
                    feather(m,a,b,h,.38-.03*k,vec(1.-.816*u,1.331*u-.147,.04),[turq,ivory,snow][k] if j%3 else [blue,aqua,amber][k],
                            shade=[indigo,blue,'a96a22'][k],n=15,flare=.839,slant=.22)
        # Alula and two gilded vane spines, visible as the wing turns.
        for j in range(4):
            a=vec(.021,.033*j,.109)
            b=vec(1.44-j*.22,2.762-.146*j,.277-.041*j)
            feather(m,a,b,vec(.322,-.155,-.303),.214,X,[lapis,snow,ivory,amber][j],shade=indigo,n=17,metal=True)
        flame(m,(.126,.074,.011),(2.64,3.263,-.79),(.75,6.156,.779),.045)
        flame(m,(.158,.028,.026),(1.94,3.316,-.481),(.317,5.911,.49),.033)
def train(m,j):
    color=[blue,coral,ivory,turq,saffron][j%5]
    length=[7.816,8.4,6.467,7.974,8.855][j%5]
    # A curving, ribbed train of vanes over a narrower gilt stem. Each tail plume
    # rotates independently in flight. Surface deformation is continuous along length.
    n=66
    u=np.linspace(0.,1.,n+1);v=np.linspace(-1.,1.,9)
    x=-length*u
    phase=.78*j
    bow=.38+.11*j
    y=(bow*np.sin(tau*u+phase)+.53*np.sin(1.4*pi*u))*u
    z=.673*u*np.cos(2.51*pi*u+phase)+.513*u**3-.716*np.sin(1.43*pi*u)
    mid=np.stack([x,y,z],1)
    tangent=unit(np.gradient(mid,axis=0))
    twist=.673*np.sin(8.*u+phase)
    normal=unit(np.cross(tangent,np.stack([u*0.,np.cos(twist),np.sin(twist)],1)))
    right=unit(np.cross(normal,tangent))
    h=sin(phase)*.02
    w=.263*(.91+.37*np.cos(u*2.12*pi))+.242*np.exp(-((u-.78)/.111)**2)
    w*=((np.sin(u*pi))**.47+.004)
    P=mid[:,None]+w[:,None,None]*(right[:,None]*v[None,:,None]+normal[:,None]*(.273*v[None,:,None]**2+h))
    q=texgrid(v,u)
    Co=mix(indigo,color,.95*smooth(u*1.769))
    Co=mix(Co,ivory,smooth((u-.879)/.12))
    m.grid('Plume',P,np.broadcast_to(Co[:,None,:],P.shape[:2]+(4,)),q)
    for i in [0,4,8]:
        bright(m,P[:,i],.031,lemon,.324,'Gilded' if i==4 else 'Light')
    for i in [0,1]:
        d=mid.copy();d[:,1]+=(.062+.291*u)*(-1 if i==0 else 1)
        d[:,2]+=(.33*np.sin(pi*u*3.35+phase))*u
        bright(m,d,.024,amber,.264,'Fire')
def make():
    body();crown()
    for d,label in [(-1,'L'),(1,'R')]:
        m=Mesh('SimorghWing'+label)
        wing(m,d);print(m.name,m.save())
        m=Mesh('SimorghPalm'+label)
        hand(m,d);print(m.name,m.save())
    for j in range(5):
        m=Mesh('SimorghTrain%d'%j)
        train(m,j);print(m.name,m.save())
if __name__=='__main__':make()
