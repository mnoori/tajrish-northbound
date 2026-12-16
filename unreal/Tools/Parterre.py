"""Garden bedding. Hand-designed planting bands clipped to the actual walks."""
from Form import *
import shapely
from shapely.geometry import Point
def bunch(m,p,k,s,rng):
    # Three bent petunia fans, with up-biased normals and a low rosette in the core.
    # All upper corners sway together because the shader evaluates the common world wind.
    uv0=np.array([.5*(k%2)+.004,.5*(k//2)+.004])
    q=quv*.492+uv0
    alpha=arr([0.,0.,197.,197.])
    offset=rng.random()*tau;f=rng.uniform(.84,1.07)
    c=tone('fdf6ea',arr([.53,.52,1.,1.])*f,alpha)
    for j in range(3):
        d=polar(offset+j*2.094)
        o=vec(-d[1],d[0],0)
        a=o*.405*s
        b=d*.284*s
        h=s*(.505+rng.uniform(-.063,.059))
        N=unit(d*.42+Z)
        v=arr([p-a*.7-.13*b-Z*.057,p+a*.7-.13*b-Z*.057,p+a+b+Z*h,p-a+b+Z*h])
        m.raw('Blossoms',v,qq,c,N,q)
    r=.266*s
    m.raw('Blossoms',p+Z*.29*s+arr([-d-o,d-o,d+o,-d+o])*r,qq,opacity(tone(W,f),.56),Z,q)
def clumps(scene):
    for i in range(4):
        rng=seed('fleur'+str(i))
        m=Mesh('Bahari%d'%i)
        for a in samples(5)[:-1]:
            p=polar(a,.239,.03)
            bunch(m,p,i,rng.uniform(.58,.867),rng)
        bunch(m,.153*Z,i,.871,rng)
        m.rect('Shadow',.009*Z,1.4,1.4,'180e04bc',right=X,up=Y)
        scene.tris+=m.save()
def agave(scene):
    m=Mesh('Agave')
    rng=seed('agave')
    for j in range(37):
        k=(j+.5)/37
        a=pi*(3.-sqrt(5))*j
        d=polar(a)
        l=polar(a+pi*.5)
        reach=(1.-k)*rng.uniform(.62,1.25)
        t=np.linspace(0.,1.,8)
        p=np.outer((t**1.82)*reach+.124*(1.-k),d)+np.outer(t*rng.uniform(.842,1.15)*(.95+.31*k)-t**2*reach*.73,Z)
        w=(.136+.073*sin(pi*k))*(1.-t)**.69+.002
        pts=np.stack([p-np.outer(w,l),p-np.outer(w*.43,Z),p+np.outer(w,l)],axis=1)
        colors=np.broadcast_to(tone(rng.choice(['739151','769674','87a068','637e48']),np.linspace(.26,1.17,8))[:,None,:],(8,3,4)).copy()
        colors[:,1]=tone(colors[:,1],.872)
        m.grid('Silk',pts,colors)
        m.pipe('Solid',pts[:,0],.0053,'bbbc73',n=3)
        m.pipe('Solid',pts[:,-1],.0048,'d4b366',n=3)
    m.rect('Shadow',.019*Z,2.1,2.1,'170c03d8',right=X,up=Y)
    scene.tris+=m.save()
def blades():
    m=Mesh('Lawn')
    rng=seed('lawn')
    for j in range(108):
        a=rng.random()*tau
        p=polar(a,1.04*sqrt(rng.random()),-.013)
        side=polar(rng.random()*tau,rng.uniform(.015,.032))
        tip=polar(a,rng.uniform(.028,.054),rng.uniform(.061,.133))
        m.raw('Solid',[p-side,p+side,p+tip],tri,[tint('28341b'),tint('354626'),tint(rng.choice(['a7b865','829240','a3ac51','8ca355','73913c']))],unit(Z+tip))
    return m
def plant(scene,turf,C):
    clumps(scene);agave(scene)
    scene.tris+=blades().save()
    rng=seed('Mehr garden')
    un=rng.uniform
    # A continuous short lawn is filled in beneath the separated planting rows.
    m=Mesh('GardenRosettes',scene)
    m2=Mesh('Dapple',scene)
    count=0;plants=0
    for piece in shapely.get_parts(turf):
        if piece.area<.18:continue
        x1,y1,x2,y2=piece.bounds
        # The granite path is edged by hand-sized stones.
        d=piece.exterior.length
        ring=shapely.line_interpolate_point(piece.exterior,np.linspace(0.,d,max(5,round(d/.622))))
        contour=shapely.get_coordinates(ring)
        for a,b in zip(contour[:-1],contour[1:]):
            x,y=(a+b)/2
            az=degrees(atan2(*(b-a)[::-1]))
            if dist(b-a)<.05:continue
            m2.box('Cement',(x,y,.155),(dist(b-a)-.006,.139,.118),rng.choice(['dfd4bc','ecd8b6','eee8d9','cdc3a8']),az)
        i0=0
        for x in np.arange(x1,x2,.393):
            i0+=1
            for y in np.arange(y1+(i0%2)*.199,y2,.398):
                p=vec(x+un(-.079,.079),y+un(-.066,.065),.132)
                p0=Point(*p[:2])
                if not piece.contains(p0):continue
                sep=piece.boundary.distance(p0)
                q=p-C
                R=dist(q)
                phi=atan2(q[1],q[0])
                if sep<.143:continue
                if sep<.622 or (11.9<R<14.9 and sep>.9) or (R>15.8 and sep>1.18 and 0.<sin(.85*R+2.8*sin(6*phi))<.79):
                    k=(int((phi+pi)*4/pi)+1)%4
                    if sep>.65:k=3 if R<13.2 else (k+1+int(R*.14))%4
                    if rng.random()<.104:k=rng.choice([k,1,3])
                    bunch(m,p,k,un(.624,.943),rng)
                    count+=1
                    if rng.random()<.41:m2.rect('Shadow',p+Z*.005,1.07,1.07,'0f2100bb',right=X,up=Y)
                elif rng.random()<.17:
                    scene.place('Lawn',p,un(0,360),un(.75,1.21),maxD=39.,flags=1)
        if piece.area<21:continue
        patch=piece.buffer(-1.07)
        pts=[]
        for i in range(round(piece.area*.26)):
            x=un(x1,x2);y=un(y1,y2)
            if not patch.contains(Point(x,y)):continue
            if any(hypot(x-t[0],y-t[1])<2.36 for t in pts):continue
            p=vec(x,y,.117)
            pts.append(p);plants+=1
            j=plants%8
            if j==0 or j==4:
                scene.place('Agave',p,un(0,360),un(.64,1.09),maxD=108.)
            elif j in (1,2,6):
                scene.place('Shrub%d'%rng.randrange(3),p,rng.random()*362.,un(.52,1.21),maxD=132.)
            elif j in (3,7) and dist(C-p)>16.5:
                scene.place('Cypress%d'%rng.randrange(3),p,un(0,360),un(.37,.86),maxD=207.)
                scene.block(p,(.266,.266),0.)
            else:
                h=un(.74,1.29)
                m2.tube('Bark',p,p+Z*h,.054,'9f8661',7,r2=.023)
                scene.place('Shrub%d'%rng.randrange(3),p+Z*(h-.236),un(0,360),s=(.734,.734,.874),maxD=118.)
            m2.rect('Shadow',p+Z*.009,2.65,2.65,'180e04ba',right=X,up=Y)
    print(count,'flower clumps',plants,'shrubs')
    m.bake(flags=2,maxD=149)
    m2.bake(flags=3,maxD=176)
