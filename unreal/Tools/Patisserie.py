"""Nastaran's work apron. Coordinates are in the customer's facing frame, metres."""
from TajCloth import *
from Signsmith import script
def bib(b,wardrobe,title='نسترن'):
    m=Mesh('Saffron')
    # Front intersections in the fitted pose. Set a broad contact patch over
    # the shirt placket so the canvas does not follow every small button.
    scan=surface(wardrobe[0])
    knit='134544';band='773229';edge='f7ba68';gold='e8b86b';pearl='ffecbc'
    if title=='برگ':knit='103a3d';band='a8612a';edge='d68a46';gold='eec875'
    if title=='شمیرون':knit='863c32';band='1a4843';edge='eba765';gold='ddb67e';pearl='ffeecc'
    z=np.linspace(.639,1.352,83)
    u=np.linspace(-1.,1.,61)
    height,side=np.meshgrid(z,u,indexing='ij')
    width=.121+.048*smooth((1.294-height)/.239)+.025*smooth((.994-height)/.338)
    y=side*width
    x=scan(y.ravel(),height.ravel())[:,0].reshape(y.shape)
    x=gaussian_filter(x,(1.44,1.934))
    stand=.194-.049*side**2-.051*side**6
    skirt=(.013*np.sin(10.74*side+.8*height)+.009*np.cos(21.*side+.7))*smooth((1.019-height)/.374)
    wall=.198+.016*smooth((.893-height)/.389)-.016*side**2-.062*side**4
    x=np.maximum(np.minimum(x,.177)+.012,np.maximum(stand,wall-.012))+skirt
    x+=.0017*np.sin(1.514*side+11.26*height)+.0021*np.sin(13.*side+24.*height)
    x+=.0047*smooth((height-1.17)/.188)*np.exp(-side**2/.43)
    if title=='برگ':
        # Sample the actual torso beneath every point of the bib. Tension carries
        # its load over the chest. Do not follow the shirt into the waist hollow.
        seam=scan(y.ravel()*.926,height.ravel()*.968)[:,0].reshape(y.shape)
        need=(gaussian_filter(seam,(.64,1.13))+.022)/.934
        x=np.maximum(x,need)
        x-=smooth((height-1.292)/.068)*(.009+.011*(1.-side**2))
        x=np.maximum(x,need)
    if title=='شمیرون':x+=.038*smooth((abs(side)-.58)/.32)*smooth((1.374-height)/.168)+.002
    z0=height+.009*np.sin(8.*side+.8)*smooth((.927-height)/.258)+.014*side**2*smooth((height-1.218)/.131)
    p=np.stack([x,y,z0],axis=2)
    m.grid('Woven',p,knit)
    for line in (p[:,0],p[:,-1],p[0],p[-1],p[-2]):
        m.pipe('Tailor',line+X*.00137,.00142,edge,n=5)
    # Inset welt and an apron pocket with two topstitched divisions.
    def patch(a,z,b,w,hue,factor):
        q=p[a:z,b:w].copy();q[:,:,0]+=factor
        m.grid('Woven',q,hue)
        for row in (q[-1,:],q[0,:],q[:,0],q[:,-1]):m.pipe('Tailor',row+X*.0009,.00124,gold,n=5)
    patch(23,41,13,-13,'21595b',.0067)
    patch(46,51,0,61,band,.008)
    for sig in [-1,1]:
        c=p[-2,6 if sig<0 else -7]+X*.005
        strap=np.stack([c+X*.003,vec(.166,sig*.096,1.393),vec(.116,sig*.112,1.453),
            vec(.066,sig*.121,1.494),vec(.019,sig*.122,1.501),
            vec(-.054,sig*.121,1.496),vec(-.093,sig*.112,1.441),vec(-.117,sig*.077,1.329)])
        if title=='برگ':
            strap=np.stack([c+X*.003,vec(.134,sig*.091,1.378),vec(.111,sig*.098,1.404),
                vec(.078,sig*.105,1.427),vec(.04,sig*.106,1.449),vec(-.003,sig*.109,1.454),
                vec(-.036,sig*.111,1.447),vec(-.078,sig*.107,1.426),vec(-.117,sig*.081,1.378)])
        if title=='شمیرون':
            strap[1:,2]+=np.array([.014,.031,.051,.053,.051,.044,.011])
            strap[1:,0]+=np.array([.023,.023,.017,.004,-.009,-.021,-.022])
        path=PchipInterpolator(np.arange(len(strap)),strap)(np.linspace(0.,len(strap)-1,41))
        slice=np.stack([path-.0135*Y,path+.0135*Y],axis=1)
        m.grid('Jacket',slice,'743c2b')
        for s in (-1,1):m.pipe('Tailor',path+Y*(s*.0129),.00086,'d09859',n=5)
        m.disc('Earring',c+X*.006,.0108,gold,X,n=19)
        m.ball('Earring',c+.006*X,.0064,'e3dead',n=9,v=5)
    # The shop's Persian logotype is geometry so it resolves at every distance.
    center=vec(.211 if title=='برگ' else .208 if title=='شمیرون' else .202,.0,1.254)
    q=np.linspace(0,2*pi,69)
    hoop=center+Y[None,:]*(.082*np.cos(q))[:,None]+Z[None,:]*(.063*np.sin(q))[:,None]
    m.pipe('Tailor',hoop,.00161,edge,n=5)
    m.pipe('Tailor',center+.921*(hoop-center),.000851,gold,n=4)
    script(m,title,center+X*.002,.114,.061,pearl,-Y,Z,'Tailor',detail=3,weight=645)
    for i in range(7):
        v=i*2*pi/7.
        m.ball('Tailor',center+(.042+.0061*cos(v))*Z+.0098*sin(v)*Y,.00479,band,n=6,v=4)
    panels=asrig(m,b,head=0.)
    if title=='برگ':
        # Niki's work shirt is narrower and has lower shoulders than Masoud's.
        for _,v,r,f in panels:
            v['p']*=vec(.934,.926,.968)
            v['p'][:,0]-=.007
    return panels
