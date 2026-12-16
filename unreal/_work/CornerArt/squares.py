"""Vanak's northeast arcade and a planted foreground to the Mellat terraces."""
from basis import *
from stalls import market_block

def square(w):
    r=w.r;rng=seed('Vanak square from Haghani');un=rng.uniform
    m=Mesh('CornerVanakPaving')
    ring=Point(CENTER).buffer(RAD+6.212,quad_segs=88)
    region=polygon(CENTER+arr([(-13,97),(-12,40),(29,12),(68,-37),(89,-37),
                              (98,18),(71,74),(52,97)]))
    plaza=region.difference(w.v_roi.buffer(.124)).difference(ring.buffer(.013))
    flatmesh(m,r,'Pavers',plaza,.069,
             lambda a:mix('e8caa3','b89574',.5+.44*np.cos(a[:,0]*.32)*np.sin(a[:,1]*.21)),2.42)
    # The pedestrian fan meets the ring in two acute noses. Close the former
    # triangle-shaped exposed earth without paving over either roadway.
    apron=ring.buffer(8.1,quad_segs=8).difference(ring).intersection(region)
    apron=apron.difference(w.v_roi.buffer(.163)).intersection(w.v_roi.buffer(14.26))
    flatmesh(m,r,'Walk',apron,.096,'deccaf',1.46)
    curb=ring.buffer(.94).difference(ring.buffer(.064)).intersection(region)
    flatmesh(m,r,'Cement',curb.difference(w.v_roi.buffer(.392)),.123,'e8d9c2',1.36)
    # Set down a gentle transition on the left side where the context
    # carriageway diverges into the square. Existing curbs stay untouched.
    for a,b in [(6876.1,6928.2),(6983.4,7025.9)]:
        s=stations(a,b,.855)
        sidewalk=ribbon(r,a,b,-9.75,-4.705)
        flatmesh(m,r,'Pavers',sidewalk.difference(ring),.109,'ddcaac',1.086)
        for start in np.arange(a+.37,b,2.63):
            q=r.pos(start,-5.14,.124,True)
            if dist(q[:2]-CENTER)>RAD+6.76:
                w.place('CornerPost',q,r.az(start),.833,63.)
    w.bake(m,224.,False,'ground')
    # New commercial apartments. The open portion of the approach frames
    # the fountain, leaving traffic, distant signs and the garden visible.
    for i,(x,y,a,name,shops) in enumerate([
        (27.28,84.28,-90.,'Imarat03',(18,27)),
        (27.28,71.87,-90.,'AtlasOffice03',(5,25)),
        (38.26,55.38,-46.,'Imarat08',(24,1)),
        (46.77,46.58,-46.,'AtlasOffice05',(7,23)),
        (55.28,37.77,-46.,'Imarat16',(29,11)),
        (63.79,28.96,-46.,'AtlasOffice00',(33,16)),
        (72.31,20.15,-46.,'Imarat17',(31,13))]):
        market_block(w,CENTER+[x,y],a,name,shops,1.007,.129)
    m=Mesh('CornerVanak')
    # Brass lettering on a twin-faced nameplate over the planted corner.
    origin=CENTER+[34.36,47.56]
    p=ground(r,origin,.113)
    with m.at(p,-127.):
        m.box('Stone',(0,0,.107),(8.48,1.89,.729),'ae9071')
        m.box('Granite',(0,0,.513),(8.78,2.17,.169),'dfc59f')
        m.box('Brick',(0,0,1.568),(7.88,.549,2.211),'aa734f')
        m.box('Stone',(0,0,2.683),(8.,.69,.161),'d6bd97')
        for t in [-1.,1.]:
            m.box('Stone',(t*3.62,0,1.712),(.569,.74,2.33),'caad86')
            m.box('Metal',(t*3.62,0,2.954),(.655,.833,.164),'b4884b')
            m.ball('Light',(t*3.62,0,3.201),(.161,.161,.258),'fff1c1',n=8,v=5)
        for yaw in [0.,180.]:
            with m.at(O,yaw):
                m.box('Solid',(0,-.29,1.614),(6.445,.08,1.82),'134f57')
                for z in [.768,2.447]:
                    m.box('Metal',(0,-.355,z),(6.268,.043,.037),'ddad60')
                letters(m,'میدان ونک',(0,-.359,1.921),5.673,.83,'fbd696',weight=819)
                letters(m,'VANAK SQUARE',(0,-.361,1.138),5.343,.392,'fff7e1',weight=663)
        for i in np.arange(-3.95,4.09,.72):
            q=m.point(vec(i,-1.24,.192))
            w.place('CornerBloom%d'%(round(i)%3),q,un(0.,360.),.996,78.)
    # Kiosks and seating on the areas outside both the curve and existing walk.
    for name,x,y,a,scale in [('CornerKiosk2',22.81,71.65,-93.,.934),
                     ('CornerKiosk0',68.02,11.13,-59.,.934),
                     ('QueueBench',25.77,61.81,-90.,.944),
                     ('QueueBench',50.21,33.43,-44.,.963),
                     ('QueueBench',62.42,21.44,-46.,.921)]:
        q=CENTER+[x,y]
        w.place(name,ground(r,q,.123),ramp(r,q,a),scale,99.)
    for j,(s,d) in enumerate([(6881.,6.1),(6894.,6.5),(6909.,6.7),
                              (6922.,6.4),(6935.,6.31),(6951.,6.3),(6966.,6.7),
                              (6981.,6.5),(6996.,6.4),(7010.,6.1)]):
        p=r.pos(s,d,.127,True)
        if j in [0,2,5,7,9]:
            w.place('RingLamp',p,r.az(s),1.,214.)
        else:
            w.place('Chenar%02d'%(j%8),p,un(-170.,170.),un(.779,.913),231.)
        for d0 in [-1.,1.]:
            w.place('Shrub%d'%(j%3),r.pos(s+d0*1.187,d,.124,True),un(0.,360.),.794,104.)
    # Small paved growing beds on the wide outer sweep.
    for s in [6899.,6914.,6944.,6961.,6975.,7005.]:
        p=r.pos(s,9.27,.103,True)
        with m.at(p,ramp(r,p[:2],r.az(s))):
            m.box('Stone',(0,0,.022),(3.68,.921,.415),'9f7c57')
            m.box('Stone',(0,0,.215),(3.81,1.04,.097),'dcb789')
            m.box('Stone',(0,0,.286),(3.47,.803,.076),'635632')
            for j in range(4):
                q=m.point(vec((j-1.5)*.826,0,.332))
                w.place('CornerAgave' if j==1 else 'CornerBloom%d'%(j%3),q,
                        un(0.,360.),un(.625,.888),82.)
    # Four bands of flowers follow the radial garden. Air between beds
    # preserves a full view of the existing gold sculpture and traffic.
    for i in range(10):
        azimuth=math.tau*i/10.
        a=azimuth+np.linspace(-.232,.232,13)
        unit0=np.c_[np.cos(a),np.sin(a)]
        ds=[22.68,22.95,23.31,24.46,24.77,25.12]
        q=CENTER+arr(ds)[:,None,None]*unit0[None]
        h=np.array([.347,.461,.526,.496,.423,.342])[:,None]
        m.grid('Stone',ground(r,q,h),color_field(['704c36','e9bd7b','829242','65833e','b27f5e','68593c'],q.shape[:2]),flip=True)
        if i in [8,9,0,1,2,3]:
            for j,t in enumerate(np.linspace(-.184,.184,8)):
                a=azimuth+t;d=23.84+.217*math.cos(j*math.pi)
                pt=CENTER+d*vec(math.cos(a),math.sin(a))
                w.place('CornerBloom%d'%(i%3),ground(r,pt,.499),math.degrees(a),un(1.11,1.72),97.)
    w.bake(m,277.,True,'normal')

def mellat(w):
    r=w.r;gate=9142.
    m=Mesh('CornerMellat')
    rng=seed('Mellat park bands of blossom');un=rng.uniform
    # Low bands of spring flowers in front of the paired park stone signs.
    for side in [-1.,1.]:
        for i,(ofs,width) in enumerate([(12.18,8.62),(25.81,6.39),(39.8,8.716),(56.7,7.38)]):
            s=gate+side*ofs
            p=r.pos(s,-20.72,.122,True)
            with m.at(p,ramp(r,p[:2],r.az(s))):
                m.box('Stone',(0,0,.086),(width,1.613,.468),'bf9a6d')
                m.box('Granite',(0,0,.282),(width+.124,1.774,.131),'e6cb9c')
                m.box('Stone',(0,0,.34),(width-.185,1.406,.124),'887042')
                for h in [-1.,1.]:
                    m.box('Solid',(0,h*.823,.135),(width-.132,.049,.107),'258476')
                for j,x in enumerate(np.arange(.52-width*.5,width*.5-.24,.825)):
                    q=m.point(vec(x,.177,.393))
                    w.place('CornerBloom%d'%((j//3+i)%3),q,un(0.,360.),un(.67,1.058),84.)
                    if j%3==2:
                        q=m.point(vec(x-.161,-.367,.39))
                        w.place('CornerAgave',q,un(0.,360.),un(.66,.93),86.)
        for d in [5.64,21.04,33.74,47.26]:
            s=gate+side*d
            p=r.pos(s,-25.947,.772,True)
            if d>8.:
                w.place('QueueBench',p,r.az(s)+180.,.968,118.)
            else:
                with m.at(p,r.az(s)):
                    m.lathe('Stone',O,[(-.126,.34),(.121,.414),(.256,.339),(.75,.287),
                                     (.862,.408),(.938,.438)],'cca177',n=12)
                    m.tube('Metal',Z*.937,Z*1.126,.259,'b18d53',n=10)
                    m.ball('Light',Z*1.446,(.349,.349,.436),'ffedab',n=10,v=6)
                    m.tube('Metal',Z*1.798,Z*1.965,.231,'a27c46',n=10,r2=.052)
        # Copper rail follows the rise of the actual entrance stair.
        p=r.pos(gate,-31.7,.782,True)
        with m.at(p,r.az(gate)):
            for j in range(0,12,2):
                h=.158*(j+1)
                m.box('Metal',(side*6.236,3.59-j*.593,h+.441),(.044,.056,.903),'8e7349')
            for h in [.551,.907]:
                m.tube('Metal',(side*6.236,3.757,h+.129),(side*6.236,-3.078,h+1.934),.042,'b49960',n=6)
    # Low fountain arcs make the gate readable on phones that omit Rain.
    p=r.pos(gate,-31.7,.782,True)
    with m.at(p,r.az(gate)):
        for j in range(-3,4):
            u=np.linspace(0.,1.,14)
            q=np.c_[np.full(len(u),j*1.963),-4.394-u*5.318,1.929+4.*u*(1.-u)*(3.072-.182*abs(j))]
            m.pipe('Solid',q,.035,'9ad9d7',n=4)
            m.pipe('Solid',q+vec(-.034,.012,.022),.014,'dbf1ed',n=3)
    w.bake(m,229.,True,'normal')

def create(w):
    square(w);mellat(w)
    print('Vanak arcade and park planting complete',flush=True)
