"""Individual sweets, tin lithography and the shop's set of trays.
SI metres. The four original prints and four top views are sampled directly
on the curved pastry meshes. No capture of a store interior is required.
"""
from Form import *
copper='bc7850';gilt='c5924d';aged='83613c';tea='184949';warm='eee0be';wood='573526'
dyes=['1e513b','93293b','1c3047','ead6b2']
labels=['نان خامه‌ای','باقلوا','شیرینی مربایی','نخودچی']
# Measured boundaries of individual pastries and printed panels on the texture sheet.
cut=[
    ([0,111,211,309,412,518,628],[0,118,225,346,460,608]),
    ([628,748,874,997,1121,1254],[0,130,244,364,477,619]),
    ([0,112,212,317,412,521,628],[608,723,836,942,1058,1177]),
    ([628,737,836,943,1045,1145,1254],[622,725,832,941,1054,1177])]
def linen(i):
    x=(5,635)[i%2];y=(4,605)[i//2]
    return (x/1254.,y/1254.,.492 if i%2==0 else .489,.471 if i<2 else .514)

def gift(m,p,angle,k,s=.31,h=.093,wrapped=True):
    with m.at(p,angle):
        side=dyes[k]
        m.bevel('EnamelPaint',Z*h*.5,(s,s,h),.003,side)
        m.box('Lustre',Z*(h-.026),(s+.001,s+.001,.004),gilt)
        m.bevel('Metal',Z*(h-.009),(s+.005,s+.005,.02),.002,side)
        m.rect('Lithograph',Z*(h+.00131),s,s,W,linen(k),-Y,-X)
        if not wrapped:return
        rb='e5c491' if k<3 else 'b46053'
        for r in (0,90):
            with m.at(O,r):
                m.box('Canvas',Z*(h+.0022+.0005*(r/90)),(s+.006,.014,.0013),rb)
                for neg in (-1,1):
                    m.box('Canvas',(neg*(.5*s+.003),.0,.5*h),(.00144,.014,h+.004),rb)
                    m.box('Lustre',(.0,neg*.0053,h+.0038+.0004*(r/90)),(s+.007,.0007,.0004),warm)
        # Two curved loops, each cut from the same narrow silk tape.
        for d in (-1,1):
            t=np.linspace(0.,pi,11)
            axis=np.stack((d*.057*np.sin(t),.011*np.cos(t)*np.sin(t)+.013*d*np.sin(t),h+.007+.034*np.sin(t)*(.7-.69*np.cos(t))),axis=1)
            width=unit(np.cross(np.gradient(axis,axis=0),Z))
            width[4:7]=Y*d
            edge=axis[:,None,:]+width[:,None,:]*np.array([-.008,.008])[None,:,None]
            m.grid('Canvas',edge,rb);m.grid('Canvas',edge,'bd995e',flip=True)
        m.ball('Canvas',Z*(h+.012),(.011,.012,.009),rb,n=9,v=4)

def sweet(m,k,ix,iy,p,scale,rng):
    xs,ys=cut[k]
    cx=.5*(xs[ix]+xs[ix+1]);cy=.5*(ys[iy]+ys[iy+1])
    w=xs[ix+1]-xs[ix];h=ys[iy+1]-ys[iy]
    # Profile height (metres), fraction of outside radius and the UV contact radius.
    profiles=[
        [(0.,.67,.33),(.009,.93,.44),(.024,.88,.48),(.029,.765,.465),
         (.038,.90,.43),(.050,1.,.398),(.063,.76,.321),(.069,.38,.18),(.071,.002,.0)],
        [(.0,.962,.436),(.031,.98,.481),(.04,1.,.486),(.046,.924,.417),(.05,.61,.305),(.052,.003,.0)],
        [(.0,.885,.341),(.011,.965,.453),(.013,.896,.432),(.016,.951,.437),
         (.023,.951,.412),(.025,.781,.364),(.024,.417,.177),(.021,.292,.117),(.021,.0,.0)],
        [(.0,.94,.417),(.016,1.,.446),(.025,.922,.424),(.028,.673,.322),(.029,.002,.0)]]
    z,rad,mapr=arr(profiles[k]).T
    a=np.linspace(0.,tau,[12,12,20,20][k]+1)
    wave=1.
    if k==0:wave=1.+.071*np.cos(a*6.+rng.random())+.033*np.sin(a*3.02)
    if k==2:wave=.932+.063*np.sin(a*9.)
    if k==3:wave=.876+.18*np.cos(4*a)
    base=spow(np.stack([np.cos(a),np.sin(a)],axis=1),.25 if k==1 else 1.)
    xy=base*arr(wave).reshape(-1,1)
    uv=(arr([cx,cy])+base[None,:,:]*mapr[:,None,None]*arr([w,-h]))/1254.
    points=(rad[:,None,None]*xy[None,:,:])*scale*.46
    heights=np.broadcast_to(z[:,None,None]*rng.uniform(.922,1.04),points.shape[:2]+(1,))
    pts=np.concatenate([points,heights],axis=2)
    dp=np.gradient(pts,axis=1)
    dp[:,0]=dp[:,-1]=pts[:,1]-pts[:,-2]
    norm=unit(np.cross(dp,np.gradient(pts,axis=0)))
    dye=arr([255.,250.,246.,255.])
    glow=np.clip(.59+.51*z[:,None]/(.625*z[-1]),.58,.995)
    colour=np.broadcast_to((dye[None,:]*glow)[:,None,:],pts.shape[:2]+(4,))
    rot0=rng.uniform(-4.,4.) if k!=1 else rng.uniform(-2.,2.)
    with m.at(p,rot0):m.grid('Pastry',pts,colour,uv,norm)
    if k==0:
        # Cream piped between the halves of each choux.
        m.lathe('Canvas',p,[(.019,.022),(.023,.032),(.031,.034),(.042,.029)],'fff1cb',n=12)
    elif k==1:
        m.ball('Canvas',p+[.002,-.001,.052],(.008,.008,.008),rng.choice(['cf4364','ed8b9c','b43555']),n=6,v=3)
        m.ball('Canvas',p+[.006,-.004,.055],(.004,.006,.008),'772040',n=6,v=3)
    elif k==3:m.ball('Canvas',p+[.0,.0,.028],(.0028,.008,.0024),rng.choice(['77722c','829132']),n=6,v=3)
def tray(k):
    m=Mesh('Shirini%d'%k)
    rng=seed('pastry tray'+str(k))
    m.bevel('Metal',O,(.474,.411,.016),.004,'b89c73')
    m.rect('Canvas',Z*.00822,.463,.398,'ead2a0',right=X,up=Y)
    for j in [-1,1]:
        m.box('Lustre',X*.234*j+Z*.009,(.005,.408,.019),gilt)
        m.box('Lustre',Y*.203*j+Z*.009,(.468,.005,.019),gilt)
    for a,x in enumerate(np.linspace(-.188,.188,6)):
        for b,y in enumerate(np.linspace(-.155,.155,5)):
            p=vec(x+rng.uniform(-.002,.002),y+rng.uniform(-.001,.001),.0083)
            if k==1:
                i=(a+1)%5
                sweet(m,k,i,b,p,rng.uniform(.073,.077),rng)
            else:sweet(m,k,a,b,p,rng.uniform(.072,.076),rng)
    return m

def body():
    for k in range(4):
        m=tray(k)
        print(m.name,m.save())
        m=Mesh('Tin%d'%k)
        gift(m,O,0.,k)
        print(m.name,m.save())
if __name__=='__main__':body()
