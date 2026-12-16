"""A shared analytic surface for both the steelwork and the first person controller."""
from West import *
rise=6.113; baseZ=.079; heightZ=rise+baseZ
center=vec(-43.291,138.715,.0); yaw=103.881; R=rot(yaw)
half=12.859; width=.885; length=1.251; gap=1.408
steps=18; T=.286; H=.5*rise/steps; x0=-length-gap-2*T*steps
steel='9a9b97'; rail='e6e1d4'; dark='404844'; glass='77909c'
def pos(x,y,z=.0):return center+R@vec(x,y,z)
def elevation(x):
    a=min(T*steps,max(0.,x-x0))
    b=min(T*steps,max(0.,x-x0-T*steps-gap))
    return baseZ+(a+b)*H/T
def stair(m,S,rng):
    y=half*S
    # Stamped nosings and extrusion channels. The treads and handrail use the same pitch.
    profile=[x0,x0+steps*T,x0+steps*T+gap,-length]
    for origin in (profile[0],profile[2]):
        for j in range(steps):
            x=origin+(j+.5)*T
            z=elevation(x+T*.5)
            m.box('Metal',(x,y,z-.109),(T+.017,1.77,.218),'8a8a80')
            m.box('Cement',(x+.011,y,z-.021),(T-.041,1.71,.042),'c2bbac')
            m.box('EnamelPaint',(x-T*.474,y,z-.022),(.037,1.714,.051),'ddac36' if j in (0,steps-1) else 'c6b890')
        for d in [-1,0,1]:
            p=vec(origin,y+d*.798,elevation(origin)-.144)
            q=p+vec(T*steps,0,H*steps)
            m.box('Metal',(p+q)*.5-Z*.091,(dist(q-p)+.176,.138,.292),'a6a59d',(0.,degrees(atan2(H,T)),0.))
    mid=.5*(profile[1]+profile[2])
    m.box('Metal',(mid,y,elevation(mid)-.162),(gap+.267,1.771,.323),'c6c7c0')
    # Tall fins rise to a bright, gently curved translucent cover.
    xlist=np.unique(np.r_[np.linspace(*profile[:2],6),np.linspace(*profile[2:],6)])
    centerline=arr([[x,y,elevation(x)] for x in xlist])
    for j,side in enumerate([-1.,1.]):
        points=centerline+Y*width*side
        for z,r,c in [(0.12,.071,'cbc6b8'),(.937,.041,steel),(1.121,.028,dark),(2.071,.076,rail)]:
            m.pipe('Metal',points+Z*z,r,c,n=8)
        for t,q in enumerate(points):
            m.box('EnamelPaint',q+Z*1.038,(.071,.075,2.365),rail)
            if t!=0:
                p=points[t-1]
                m.quad('ShowWindow',[p+.148*Z,q+.148*Z,q+Z*1.031,p+Z*1.031],'92acaeaa',flip=j==0)
                if t%2==0:m.tube('Metal',p+1.98*Z,q+.996*Z,.026,'8f958f',n=6)
                for g in range(1,5):
                    b=lerp(p,q,g/5)
                    m.tube('EnamelPaint',b+.13*Z,b+.903*Z,.018,'b4b9b5',n=5)
            if t%3==0:
                m.box('Metal',q+Z*2.001,(.647,.139,.114),dark)
                m.box('Light',q+Z*1.931,(.582,.124,.066),'fff9c9a5')
    a=np.linspace(-pi/2.,pi/2.,23)
    hoop=Y*np.sin(a[:,None])*.927+Z*(2.018+np.cos(a[:,None])*.684)
    deck=centerline[:,None,:]+hoop
    m.grid('EnamelPaint',deck,'d4d8d3',flip=True)
    m.grid('Metal',deck-Z*.036,'9a9f9d')
    for x in deck:m.pipe('Metal',x,.035,'acb5b7',n=6)
    for x in [deck[0],deck[-1]]:m.pipe('EnamelPaint',x,.081,rail,n=9)
    for j in range(4):
        m.pipe('Metal',deck[:,j*6+2],.014,'767f87',n=5)
    for j in [-1,1]:
        a=vec(mid,y+j*.58,-.621)
        b=vec(mid,y+j*.58,elevation(mid)-.212)
        m.tube('Metal',a,b,.103,'989794',n=7)
        m.tube('Metal',b-Z*1.14,b+X*1.272+Z*.583,.089,'737570',n=6)
        m.box('Cement',a+Z*.33,(.42,.39,1.09),'999280')
def overpass(scene,rng,display):
    m=Mesh('HafezCrossing',scene)
    with m.at(center,yaw):
        # 5.6 m underside over the carriageway. Steel columns sit on the two sidewalks.
        m.box('Cement',(0.,0.,heightZ-.185),(length*2,2*(half+width+.052),.363),'aba99c')
        m.box('Metal',(0.,0.,heightZ-.437),(2.313,2*(half+width),.169),'67635c')
        N=14;W=half+width
        points=np.linspace(-W,W,N+1)
        for d in [-1,1]:
            x=length*d
            for z,h in [(-.459,.137),(-.012,.111),(1.098,.086)]:
                span=W if d>0. or z<.0 else half-width
                m.box('EnamelPaint',(x,0.,heightZ+z),(.148,2.*span,h),rail)
            if d>0:pts=points
            else:pts=np.linspace(-half+width,half-width,N+1)
            for j,y in enumerate(pts):
                q=vec(x,y,heightZ)
                m.box('Metal',q+Z*.384,(.096,.122,1.439),steel)
                if j==N:continue
                b=vec(x,pts[j+1],heightZ)
                m.tube('EnamelPaint',q-Z*.378,b+Z*1.052,.059,rail,n=6)
                for k in range(1,10):
                    p=lerp(q,b,k*.1)
                    m.tube('Metal',p,p+1.106*Z,.018,'97a3a3',n=4)
            for s in [-1.,1.]:
                if d<0:
                    m.box('Metal',(x,s*(half+width*.82),heightZ+.523),(.12,.275,1.214),rail)
                y=half*s
                m.box('Metal',(x*.612,y,heightZ*.5-.61),(.42,.504,heightZ+.397),'adaba4')
                m.box('Cement',(x*.619,y,-.15),(.737,.843,1.152),'90897a')
                m.tube('Metal',vec(x*.606,y,heightZ-2.62),vec(x*.802,y*.817,heightZ-.411),.172,'9d9b92',n=6)
        # Keep both landings open as view decks with clear sight over the square.
        for d in [-1,1]:
            y=d*(half+width)
            for x in np.linspace(-length,length,11):
                m.tube('Metal',vec(x,y,heightZ),vec(x,y,heightZ+1.106),.033,steel,n=6)
            m.box('Metal',(.0,y,heightZ+1.142),(length*2,.116,.108),rail)
            stair(m,d,rng)
        with m.at((-length-.389,.0,heightZ+1.494),180.):
            display(m,14.976,3.776,0,7)
            for y in np.linspace(-7.412,7.412,9):
                m.box('Metal',(-.324,y,-.044),(.172,.112,3.867),'5d6663')
                m.tube('Metal',vec(-.269,y,1.711),vec(-1.003,y,-1.378),.061,'a8a69e',n=6)
        for x in [-.982,.982]:
            for y in np.arange(-11.,11.5,3.5):
                m.box('Metal',(x,y,heightZ-.575),(.227,1.617,.112),dark)
                m.box('Light',(x,y,heightZ-.642),(.198,1.411,.033),'fff5cd8c')
        for j in [-1.,1.]:
            m.box('EnamelPaint',(.0,half*j,heightZ+.006),(1.957,.333,.012),'e1b641')
            scene.light(pos(-4.045,half*j,6.29),'ffedd4',49.,3.12)
            scene.light(pos(0.,half*j*.53,4.66),'ffecdd',71.,6.77)
    m.bake(flags=2,maxD=331.)
    vals=[center,vec(yaw,half,width),vec(length,gap,T*steps),vec(baseZ,rise/2,x0)]
    np.savetxt(data/'Shahrdari.walk',vals,fmt='%.7f')
    run=[pos(x0-1.64,-half,baseZ),pos(-.133,-half,heightZ),pos(-.132,half,heightZ),pos(x0-1.62,half,baseZ)]
    np.savetxt(data/'CrossBridge.walk',run+run[-2::-1],fmt='%.6f')
