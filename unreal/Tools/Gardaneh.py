"""The pass on the back of the player's jacket. Personal colour, nested sun and road.
The embroidery is evaluated in the local two-dimensional pattern of the original
52x49 jacket. Reproject onto the exact two triangles of each cloth cell.
"""
from Courier import *
ink='0e2633';deep='123f48';gold='e3ac5f';oat='f3e4be';cherry='c63738'
def passwork(m):
    p=m.sections[JACKET][0][0].reshape(52,49,3)
    assert np.allclose(p[0,0,2],.908)
    # View of the back. Pattern coordinates run rightward and up in millimetres.
    # Around centre back cos/sin warp the grain under the badge. Preserve
    # coherence with the jacket's actual warp instead of a flat decal.
    height=p[:,0,2]
    grain=np.mean(-p[11:23,15:34,1],axis=0)
    def fit(u,v,r):
        u,v=np.broadcast_arrays(u,v)
        a=np.interp(u*.001,grain,np.arange(15,34))
        b=np.interp(v*.001+1.073,height,np.arange(52))
        i=a.astype(int);j=b.astype(int)
        da=(a-i)[...,None];db=(b-j)[...,None]
        p0=p[j,i]
        q=p0+np.minimum(da,db)*(p[j+1,i+1]-p0)+np.maximum(0,da-db)*(p[j,i+1]-p0)+np.maximum(0,db-da)*(p[j+1,i]-p0)
        return q-.001*r*X
    def thread(a,b,width,r,c,sides=6):
        m.pipe(TRIM,fit(a,b,r),.001*width,tag(c,0.),sides)
    def field(u,v,r,c):
        # UVs in metres for the weave on the cloth. WPO weight zero at the trunk.
        u,v=np.broadcast_arrays(u,v)
        a=fit(u,v,r)
        m.grid(JACKET,a,tag(c,0),np.stack([u,-v],axis=2)*.001)
    def disc(u0,v0,R,r,c):
        theta,rho=np.meshgrid(samples(56),np.linspace(.024,R,max(4,round(R/5.))))
        field(u0+rho*np.cos(theta),v0-rho*np.sin(theta),r,c)
    def hoop(u,v,R,w,r,c):
        a=samples(93)
        thread(u+R*np.cos(a),v+R*np.sin(a),w,r,c,7)
    def region(u,a,b,r,c,n=7):
        t=np.linspace(0.,1.,n)[:,None]
        field(u,(1.-t)*a+t*b,r,c)
    # Sun at the pass. The two mountain bands nest into one another.
    disc(0,0,92,1.1,ink)
    hoop(0,0,92,2.1,1.35,gold)
    hoop(0,0,88,1.1,1.58,oat)
    disc(0,0,84,1.65,cherry)
    disc(8,26,39,2.22,'f1ac49')
    disc(8,26,30,2.73,'ffe2a7')
    for h in [63.,53.,45.]:
        z=np.arange(32.,np.sqrt(83**2-h**2)-1,3.)
        if len(z)>1:thread(z,0.*z+h,1.35,2.92,gold,5)
    u=np.linspace(-83.,83.,77)
    h=np.sqrt(83.**2-u*u)
    mtn=np.clip(np.interp(u,[-83,-74,-54,-38,-17,0,19,26,47,80,83],[0,8,31,15,47,26,3,11,28,-5,0]),-h,h)
    region(u,-h,mtn,3.07,'38797a',28)
    snow=np.interp(u,[-83,-54,-38,-17,-11,-2,19,47,83],[0,6,0,18,12,4,0,9,0])
    region(u,mtn-snow,mtn,3.45,oat,5)
    hills=np.clip(np.interp(u,[-83,-64,-22,-6,22,39,61,83],[0,9,-11,-7,7,0,12,0]),-h,h)
    region(u,-h,hills,3.92,deep,18)
    # Perspective along the avenue. The S terminates at a saddle in the hills.
    v=np.linspace(-78.,-9.,30)
    mid=np.interp(v,[-78,-67,-53,-45,-37,-30,-23,-18,-14,-9],[-11,5,24,25,14,-17,-24,-24,-11,-5])
    radius=2.+.256*(-v-9.)
    sweep=np.linspace(-1.,1.,9)
    field(mid[:,None]+radius[:,None]*sweep,v[:,None],4.36,oat)
    field(mid[:,None]+radius[:,None]*sweep*.77,v[:,None],4.75,gold)
    for x in (-142.,142.):
        zs=np.linspace(-114,198,89)
        ys=x*(1.-.076*np.sin(zs*.014))
        thread(ys,zs,1.77,1.,ink)
        thread(ys-3.*np.sign(x),zs,.71,1.,'699b94',5)
    # Piping from the waist through to the shoulder yoke.
    u=np.linspace(-150.,150.,91)
    v=117.+.135*abs(u)
    thread(u,v,4.7,1.15,ink)
    thread(u,v,2.24,4.34,oat)
    thread(u,v-6.7,1.8,1.53,gold)
    thread(u,-130.+.117*abs(u),2.3,1.7,'4f8683')
def brow(m):
    # Vent grille, matching trim, inset channels, and a small reflective pip.
    for s in pair(m):
        near=curve([(-.1735,.001,.162),(-.171,.043,.162),(-.150,.089,.163),(-.113,.120,.166)],18)
        m.pipe('Rubber',near,.0052,ink,9)
        m.pipe('Car',near+.004*Z,.0027,gold,6)
        m.bevel('Rubber',(-.168,.037,.168),(.007,.038,.018),.003,INK,(-13,-20,0))
        for j in range(2):
            m.bevel('Metal',(-.172,.037,.164+.007*j),(.004,.035,.002),.00072,'858580',(-13,-20,0))
    m.bevel('White',(-.175,0,.147),(.003,.031,.008),.001,'ffe9b9')
