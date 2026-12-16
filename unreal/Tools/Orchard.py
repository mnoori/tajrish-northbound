"""Plane tree walk and Persian parterres. Grow the streets, channel, tiled
lanterns, historic-house garden and open-air film fair in separate passes.
"""
from OrchardSpace import *
from OrchardWalk import sections
from Parterre import bunch
def first_fan(m,rng):
    # Terminal handoff. The road meets the path diagonally.
    t=np.linspace(.0,1.,46)
    y=np.linspace(-15.6,15.6,48)
    u=lane_edge(y,10.179)
    x=u[:,None]+(25.-u[:,None])*t[None,:]
    x=x.T;y=np.broadcast_to(y,x.shape)
    p=local(x,y,.004)
    uv=np.stack([x*.527,-y*.527],axis=-1)
    c=tone('fbf2db',.841+.108*np.cos(.391*x)+.062*np.cos(.94*y))
    m.grid('Pavers',p,c,uv,n=Z,flip=True)
    # Fine bands inset around the entry, following the angle of the avenue.
    for d,w,key,col in [(10.981,.237,'Granite','d6d6c9'),(11.326,.107,'Stone','635a55'),(11.55,.288,'Granite','cdc5b7')]:
        y=np.linspace(-12.612,12.613,38)
        v=arr([local(lane_edge(y,s),y,.012)for s in (d,d+w)])
        m.grid(key,v,col,uv=v[:,:,:2]*.62,flip=True)
def ledge(m,x0,x1,y,z,w,d,mat,color):
    line=np.linspace(x0,x1,ceil((x1-x0)*.75)+1)
    p=arr([local(line,y-w*.5,z-d),local(line,y-w*.5,z-.012),local(line,y-w*.5+.012,z),
           local(line,y+w*.5-.012,z),local(line,y+w*.5,z-.012),local(line,y+w*.5,z-d)])
    m.grid(mat,p,color)
def square(m,u,v,l,r,z,material='Pavers',c='e8e1d1',uv=.51):
    x=np.linspace(u,v,ceil((v-u)*1.14)+1)
    y=np.linspace(l,r,ceil((r-l)*.56)+1)
    p=local(x[None,:],y[:,None],z)
    m.grid(material,p,c,texgrid(x,-y)*uv,n=Z)
def plaza(scene,rng):
    first=Mesh('GalleryApron',scene)
    with first.at(P0,yaw0):
        first_fan(first,rng)
        for s in (-1.,1.):
            for y,w in [(3.077,.154),(3.691,.087),(7.918,.313)]:
                ledge(first,22.,122.,s*y,.016,w,.132,'Stone',rng.choice(['d3bfb1','dcc8ac','cca383']))
            ledge(first,22.,122.,3.424*s,.014,.422,.131,'Granite','948777')
            ledge(first,122.,171.817,2.62*s,.023,.207,.124,'Granite','e2d4b8')
            ledge(first,122.,171.817,2.405*s,.021,.209,.132,'Stone','c29163')
        # A short flight of broad flamed stone slabs interrupts the repeating joints.
        for k in [26.419,29.931,58.88,90.877,121.833,148.813,150.22,186.233]:
            for dx,w,col in [(-.314,.139,'b6a99e'),(0.,.472,'ddc7ad'),(.314,.139,'b6a99e')]:
                square(first,k+dx-w*.49,k+dx+w*.49,-7.88,7.88,.013,'Stone',col)
        for s in [-1.,1.]:
            square(first,25.,122.3,8.23*s-1.96,8.23*s+1.96,-.003,'Walk','eddcc9',.458)
        # Cut explicit holes beneath the five channels. The pool rim bridges the open cut.
        x=25.
        for lo,hi,w in garden_low:
            square(first,x,lo-.033,-8.77,8.77,.002)
            for s in (-1,1):
                a,b=sorted((w*s,8.77*s))
                square(first,lo-.033,hi+.033,a,b,.002)
            x=hi+.033
        square(first,x,172.22,-8.77,8.77,.002)
        for s in (-1,1):
            a,b=sorted((1.61*s,8.77*s))
            square(first,172.22,175.54,a,b,.002)
        square(first,175.54,186.12,-8.77,8.77,.002)
        square(first,186.12,200.,-16.77,16.77,.002,'Walk','e8d6bf',.473)
        # Backstop courtyard under the perimeter planting and arcade.
        for s in (-1,1):
            a,b=sorted((8.56*s,17.86*s));square(first,25.,186.16,a,b,-.069,'Soil','ba9d69')
            a,b=sorted((10.19*s,11.79*s));square(first,118.,186.16,a,b,.009,'Pavers','dcd6c8')
            a,b=sorted((17.63*s,38.54*s));square(first,84.,229.,a,b,-.281,'Soil','a78c63')
            a,b=sorted((11.67*s,17.7*s));square(first,186.15,229.,a,b,-.164,'Soil','866b52')
            a,b=sorted((17.52*s,27.54*s));square(first,26.,84.3,a,b,-.33,'Soil','8b6942')
        square(first,194.,231.81,-16.94,16.94,-.151,'Soil','a48862')
        square(first,20.,193.,-12.,12.,-.355,'Cement','a0855b')
    first.bake(flags=3,maxD=289.)
def hedgemodule():
    # Rounded multi-plane leaf groups, randomised by scale, colour and UV quadrant.
    for num in range(3):
        m=Mesh('Boxwood%d'%num)
        rng=seed('Shemshad'+str(num));un=rng.uniform
        def card(p,axis,up,tex,shade,n):
            uv=quv*(.485,.433 if tex<2 else .492)+arr([.5*(tex%2)+.008,.009 if tex<2 else .456])
            v=arr([p-axis-up,p+axis-up,p+axis+up,p-axis+up])
            light=vec(.55,.59,.953,1.)*un(.847,1.139)
            m.raw('Boxwood',v,qq,tone(shade,light,vec(0,0,104,113)),n,uv)
        for ax in np.arange(-.812,.974,.239):
            for s in [-1.,1.]:
                p=vec(ax+un(-.049,.049),s*un(.131,.201),un(.254,.311))
                v=polar(un(-.497,.497),.361)
                u=vec(.0,un(-.06,.06),un(.241,.339))
                card(p,v,u,rng.randrange(2),rng.choice(['edebdb','dcceaf','bfbfab']),unit(s*Y+Z*.477))
            r=un(-.53,.53)
            card(vec(ax+un(-.073,.073),un(-.066,.066),un(.464,.538)),polar(r,.331),polar(r+pi/2,.367),rng.randrange(2,4),rng.choice(['f4edc7','faecd7','eeecc7']),Z)
        for t in (-1.,-.52,-.117,.412,.795,1.):
            card(vec(t,.0,.25),Y*.299,Z*.285,rng.randrange(2),'c4b980',unit(vec(t,.0,.49)))
        m.save()
def border(scene,x,y,x1,y1,rng):
    length=hypot(x-x1,y-y1);yaw=degrees(atan2(y1-y,x1-x));n=ceil(length/1.937)
    for i in range(n):
        k=(i+.5)/n
        move(scene,'Boxwood%d'%rng.randrange(3),lerp(x,x1,k),lerp(y,y1,k),.022,yaw,(length/(n*2.008),rng.uniform(.941,1.084),rng.uniform(.903,1.176)),maxD=146.)
def lawn(scene,m,rng):
    clumps=Mesh('FlowerBanks',scene)
    with clumps.at(P0,yaw0):
        for sign in [-1.,1.]:
            for index,(u,v) in enumerate(sections):
                lo=2.829;hi=10.304
                a,b=sorted([lo*sign,hi*sign])
                square(m,u,v,a,b,.103,'Turf','eff4dd',.446)
                for y in [lo,hi]:
                    border(scene,u,y*sign,v,y*sign,rng)
                    ledge(m,u,v,y*sign,.127,.141,.21,'Granite','897e6f')
                for x in [u,v]:
                    border(scene,x,lo*sign,x,hi*sign,rng)
                    with m.at(local(x,(a+b)*.5),ground_frame(x,(a+b)*.5)):
                        m.box('Granite',Z*.063,(.181,b-a,.12),'b6b2a7')
                ys=[lo+.741,hi-.737]
                for j,y in enumerate(ys):
                    for i,x in enumerate(np.arange(u+.48,v-.51,.298)):
                        k=(index+2*j+int(i/9))%4
                        bunch(clumps,local(x,(y+rng.uniform(-.141,.137))*sign,.122),k,rng.uniform(.5,1.008),rng)
                for x in np.arange(u+.76,v-.97,1.276):
                    for y in np.arange(lo+1.43,hi-.92,1.09):
                        # Keep the deterministic stream stable across versions.
                        tx=x+rng.uniform(-.234,.236);ty=sign*(y+rng.uniform(-.197,.231))
                        rotation=rng.uniform(0,360);scale=rng.uniform(.653,1.016)
                        if int(tx*8)%6==1:move(scene,'MistGrass',tx,ty,.097,rotation,scale,maxD=22.,flags=1)
                for x in np.linspace(u+1.65,v-1.65,3 if index<2 else 2):
                    move(scene,'Agave',x,sign*rng.uniform(5.401,7.044),.119,rng.uniform(.0,180.),rng.uniform(.572,.963),maxD=61.)
            for lo,hi in [(26.214,56.9),(61.58,88.919),(94.11,119.202)]:
                y=5.963*sign
                width=1.222
                square(m,lo,hi,y-width*.5,y+width*.5,.091,'Soil','c8ae86')
                for side in [-1.,1.]:
                    ledge(m,lo,hi,y+side*width*.51,.138,.145,.179,'Granite','bcad97')
                for t in [lo,hi]:
                    m.box('Granite',local(t,y,.053),(.137,width+.171,.168),'c6b69c',r=ground_frame(t,y))
                for j,x in enumerate(np.arange(lo+.278,hi-.206,.302)):
                    for s in (-1.,1.):
                        bunch(clumps,local(x,y+s*rng.uniform(.139,.374),.097),(1+int(j/23)+int(sign))%4,rng.uniform(.599,1.033),rng)
                physical(scene,(lo+hi)*.5,y,(hi-lo)*.5,.615)
    clumps.bake(flags=3,maxD=104.)
def plane(scene,x,y,rng,scale=1.,channel=False,openwalk=False):
    yaw=rng.uniform(-180,180);h=rng.uniform(.913,1.179)
    move(scene,'Chenar%02d'%rng.randrange(8),x,y,.045 if channel else -.08,yaw,(scale,scale,h*scale),maxD=255.)
    physical(scene,x,y,.373*scale,.379*scale)
    if openwalk:
        for j in range(2):
            move(scene,'SycamoreLitter',x+rng.uniform(-1.71,1.71),y-copysign(rng.uniform(.743,2.63),y),.017,rng.uniform(-180,180),rng.uniform(.691,1.024),maxD=33.,flags=1)
def grove(scene,m,rng):
    u=rng.uniform
    for s in (-1.,1.):
        for j,x in enumerate((26.966,34.891,42.664,49.211,55.287,63.279,71.845,80.023,87.666,96.381,103.208,110.932,117.962)):
            c=x+u(-.61,.49)
            plane(scene,c,s*u(5.844,6.116),rng,u(1.004,1.264),True,True)
        for x in (125.89,132.71,140.26,146.2,153.79,161.66,167.21,178.75,183.701):
            plane(scene,x+u(-.37,.37),s*u(8.66,9.916),rng,u(.918,1.19),True)
        for x in np.arange(123.,218.83,6.13):
            plane(scene,x+u(-1.73,1.61),s*u(12.41,15.682) if x<188 else s*u(17.39,21.18),rng,u(1.13,1.607))
        for x in np.arange(39.,222.,6.677):
            for j in range(2 if x>133 else 1):
                y=s*(u(17.26,21.51)+j*9.123+(2.61 if x>188 else .0))
                q=x+u(-1.76,2.11)
                move(scene,'CourtyardTree%d'%rng.randrange(5),q,y,-.761,u(.0,360.),u(1.2,2.162),maxD=275.)
        for x in np.arange(121.,208.3,1.247):
            y=s*u(12.137,13.409) if x<186 else s*u(15.468,18.547)
            move(scene,'Shrub%d'%rng.randrange(3),x,y,u(-.106,-.041),u(0.,360.),u(1.163,2.058),maxD=96.)
    # The canopy behind the museum closes views of the outer block.
    for y in np.arange(-34.,35.,3.77):
        move(scene,'CourtyardTree%d'%rng.randrange(5),222.+u(-1.,6.523),y,-.896,u(0.,360.),u(1.2,2.216),maxD=296.)
def lampshade(m,base):
    with m.at(base):
        m.lathe('Metal',O,[(-.038,.033),(.025,.049),(.041,.036),(.271,.082),(.281,.103),(.315,.108),(.335,.129),(.369,.091),(.39,.076),(.431,.039),(.451,.012)],'262a2c',n=9)
        m.lathe('Light',O,[(.038,.041),(.237,.094),(.308,.093)],'ffd687',n=9)
        for a in samples(6)[:-1]:
            p=polar(a,.042,.043);q=polar(a,.097,.302)
            m.tube('Metal',p,q,.009,'222325',n=5)
            m.pipe('Metal',[polar(a-pi/3,.096,.304),polar(a-pi/6,.099,.198),q],.005,'403933',n=4)
        for z,r in [(.05,.044),(.243,.093),(.297,.108)]:m.hoop('Metal',Z*z,r,.008,'222128',n=12,sides=5)
def lanterns(scene):
    m=Mesh('KioskLamp')
    m.lathe('Metal',O,[(-.116,.081),(.025,.081),(.039,.067),(.115,.049),(.187,.049),(.222,.031),(.734,.027),(.787,.045),(.822,.029),(.909,.023)],'343439',n=11)
    for s in [-1.,1.]:
        a=samples(25,pi,.0-1.48*pi)
        r=np.linspace(.185,.044,len(a))
        p=arr([vec(s*(.18+rr*cos(phase)),.0,.906+rr*sin(phase))for rr,phase in zip(r,a)])
        m.pipe('Metal',np.vstack([vec(.0,.0,.821),p]),.017,'36383c',n=6)
        lampshade(m,vec(s*.285,.0,.422))
    m.save()
    for s in (-1.,1.):
        for lo,hi in sections:
            for x in np.arange(lo+.651,hi-.36,4.462):
                move(scene,'KioskLamp',x,2.769*s,.097,.0,1.,maxD=87.)
                if int(x)%2:scene.light(pt(x,2.771*s,.87),'ffbd76',11.74,1.94)
            for x in [lo+1.981,hi-1.981]:move(scene,'KioskLamp',x,10.11*s,.065,.0,1.,maxD=88.)
def people(scene):
    points=[(24.33,4.982,45),(24.51,-4.84,145),(33.728,7.03,-128),(34.17,7.98,-82),(40.44,-7.21,105),
            (48.3,1.249,115.),(54.4,-2.434,-76),(59.121,3.048,-4),(60.253,3.073,187),(66.46,-1.511,6.),
            (75.61,7.18,-99.),(76.63,6.831,148.),(84.7,-7.109,105.),(86.111,-7.312,166.),
            (93.08,-3.215,121.),(105.07,-7.1,180.),(109.44,7.311,-26.),(115.26,-1.493,-19.),
            (120.98,4.11,146.),(123.775,4.25,210.),(123.48,-4.167,-69.),(148.31,6.762,91.),(149.76,-4.092,147.),
            (150.941,-6.29,69.),(176.39,4.283,-177.),(176.947,-4.251,151.),(185.237,-1.364,62.),(186.432,-1.159,-154.),
            (188.774,2.811,6.),(189.353,3.504,-73.)]
    for x,y,heading in points:scene.resident(pt(x,y,.0),yaw0+heading)
def build():
    rng=seed('Along the watercourse')
    scene=Layout('Orchard')
    plaza(scene,rng);hedgemodule()
    grass=Mesh('MistGrass')
    gr=seed('Lawn')
    for j in range(178):
        phi=gr.random()*tau;v=polar(phi,1.061*sqrt(gr.random()),-.007)
        side=polar(gr.random()*tau,gr.uniform(.007,.016))
        tip=polar(gr.random()*tau,gr.uniform(.008,.046),gr.uniform(.021,.057))
        col=gr.choice(['668349','5f7643','728f4a','96aa63'])
        face=tri if np.cross(side,tip)[2]>=0. else np.asarray(tri).reshape(-1,3)[:,::-1]
        grass.raw('TurfBlade',[v-side,v+side,v+tip],face,[tint('39512e'),tint('445132'),tint(col)],unit(Z+tip))
    grass.save()
    m=Mesh('Allees',scene)
    with m.at(P0,yaw0):
        lawn(scene,m,rng);grove(scene,m,rng)
    m.bake(flags=3,maxD=232.)
    lanterns(scene);people(scene)
    scene.save()
if __name__=='__main__':build()
