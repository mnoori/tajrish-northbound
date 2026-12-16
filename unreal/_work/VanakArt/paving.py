"""Grade-matched paving, return kerbs and the western street vista."""
from plaza import *
from scipy.interpolate import CubicSpline

def repair(w):
    m=Mesh('CornerVanakRim')
    r=w.r
    # Independent angular tessellations meet at r+6.20 and r+6.38.
    # Bridge the complete seam below the kerb, including the through road.
    theta=np.linspace(0.,math.tau,321)
    v=np.stack([np.cos(theta),np.sin(theta)],axis=1)
    radii=RAD+np.array([5.91,6.24,6.43,6.89])
    q=CENTER+radii[:,None,None]*v
    m.grid('Stone',ground(r,q,arr([-.316,-.252,-.259,-.342])[:,None]),'5c5851',flip=True)
    # Hand-painted stone blocks. The exposed surface stays away from all
    # playable approaches and passes under the raised west apron.
    rim=RAD+np.array([6.166,6.207,6.246,6.308,6.388,6.557,6.743])
    u=arr([-.247,-.179,.074,.142,.159,.152,.095])
    edge=LineString(w.v_roi.exterior)
    protected=w.v_roi.buffer(.326)
    count=0
    for i,a in enumerate(theta[:-1]):
        t=arr([a+.00003,theta[i+1]-.00003])
        pts=CENTER+rim[:,None,None]*np.c_[np.cos(t),np.sin(t)][None]
        if shp.contains_xy(protected,*pts.reshape(-1,2).T).any():continue
        if np.mean(pts[:,:,1])-CENTER[1]<-50.5 and -1.1<np.mean(pts[:,:,0])-CENTER[0]<8.54:continue
        c='268277' if (i//2)%2 else 'e1dbca'
        co=color_field([tone(c,.48),tone(c,.68),c,tone(c,1.02),tone(c,1.06),c,tone(c,.77)],pts.shape[:2])
        m.grid('Cement',ground(r,pts,u[:,None]),co,flip=True)
        count+=1
    w.report['ringKerbBlocks']=count
    w.bake(m,211.,False,'edge')

def bed(w,m,p,yaw,width,depth=.94,cap=.343):
    with m.at(p,ramp(w.r,p[:2],yaw)):
        m.box('Stone',(0,0,.137),(width,depth,.384),'b38b67')
        m.box('Brick',(0,0,.193),(width+.043,depth+.054,.193),'ce9659')
        m.box('Stone',(0,0,cap),(width+.091,depth+.123,.097),'efca97')
        m.box('Stone',(0,0,cap+.044),(width-.17,depth-.167,.061),'795235')
        for j,x in enumerate(np.linspace(-width*.5+.361,width*.5-.361,round(width/.749))):
            w.place('CornerAgave' if j%4==2 else 'CornerBloom%d'%(j%3),
                    m.point(vec(x,0,cap+.073)),(j+4)*72.378,.718+.081*math.sin(1.46*j),78.)

def footway(w):
    r=w.r;m=Mesh('CornerVanakWalk')
    # Continue behind both shop returns to the set-back infill blocks. The
    # old terrain falls almost a metre here. Leave no free vertical edge
    # between the busy frontage and back street.
    apron=polygon0((41,-4),(62,-4),(84,-18),(94,-30),(91,-61),(72,-81),
                   (51,-75),(33,-48)).difference(w.safe.buffer(.449,quad_segs=3))
    flatmesh(m,r,'Walk',apron,.156,
             lambda q:mix('dec29d','baa885',.48+.26*np.cos(q[:,0]*.635)+.16*np.sin(q[:,1]*.327)),2.16)
    # Saffron and basalt inlays lead back to the tea stall. Chamfered outer
    # bands replace the former cross-faded triangular meeting of the walks.
    fore=polygon0((48.78,-30.92),(55.62,-15.41),(63.14,-12.48),(74.98,-20.57),
                  (79.91,-30.29),(71.16,-37.68),(60.11,-38.35)).intersection(apron)
    for i,(a,b,c) in enumerate([(0,.22,'976c4d'),(.27,.41,'efcb87'),(.419,.56,'467369')]):
        p=fore.buffer(-a,join_style='mitre').difference(fore.buffer(-b,join_style='mitre'))
        flatmesh(m,r,'Stone',p,.169+.002*i,c,2.577)
    # Near the bollards, a narrow planting bed and two shaded areas interrupt
    # the long bare pavement yet preserve the view into the market.
    for x,y,a,width,d in [(56.56,-14.93,70.,4.02,1.11),(68.95,-17.36,-35.,5.17,.99),
                           (73.83,-27.31,-78.,3.12,1.1),(47.34,-32.48,53.,3.1,.908)]:
        q=ph(w,x,y,.157)
        bed(w,m,q,a,width,d)
    # Original eight-point rosette set flush into the paving below the cart.
    p=xy0(62.25,-25.02)
    def rose(ds,h,c,count=32):
        a=np.linspace(0.,math.tau,count+1)
        u=np.c_[np.cos(a),np.sin(a)]
        q=p+arr(ds)[:,None,None]*u
        m.grid('Stone',ground(r,q,h),c,flip=True)
    rose([4.63,4.82],.177,'426d65')
    rose([4.44,4.57],.179,'bc8c4a')
    rose([.01,1.4],.179,'9d5241')
    for j in range(16):
        a=math.tau*j/16.;u=vec(math.cos(a),math.sin(a));v=rotate(u)
        q=p+np.stack([u*.911,u*2.35-v*.43,u*(4.292 if j%2 else 3.65),u*2.35+v*.43])
        m.quad('Stone',ground(r,q,.183),'327a70' if j%2 else 'bc8746')
    w.report['northApronM2']=round(apron.area,2)
    w.bake(m,236.,False,'ground')

def west(w):
    r=w.r;m=Mesh('CornerVanakWest')
    # Georeference the sightline from the existing OSM extract. Way 4299862
    # leaves Vanak westward. Only its backdrop, never another player road.
    src,ways=load_source()
    q=xy(ways[4299862]['ll'])-CENTER
    assert dist(q[0]-[6.4,-46.5])<.25
    assert dist(q[1]-[-7.5,-75.6])<.25
    del src,ways
    nominal=q[:3]
    # Follow the registered intersection tangent, then let the backdrop turn
    # behind the street wall beyond the visible segment.
    local=np.vstack([nominal,[-13.28,-117.24],[-21.74,-124.58]])
    t=cumulative(local)
    curve=CubicSpline(t,local,bc_type='natural')
    s=stations(4.36,t[-1],1.063)
    p=CENTER+curve(s);v=unit(curve(s,1));right=rotate(v)
    route=LineString(p)
    road=route.buffer(3.771,cap_style='flat',join_style='round')
    lot=polygon0((-17.7,-49.57),(12.2,-51.),(24.5,-63.),(24.,-101.),(5.28,-128.14),
                 (-34.9,-132.),(-42.8,-97.),(-31.42,-68.91)).difference(w.safe.buffer(.055))
    pavement=lot.difference(road)
    flatmesh(m,r,'Pavers',pavement,.248,
             lambda g:mix('b39878','dbc69e',.5+.38*np.cos(g[:,0]*.43)*np.sin(g[:,1]*.122)),2.881)
    # Blend the road down over the narrow kerb cut. Road lights and
    # westbound taxis are visual context, positioned behind the square.
    drivableBackdrop=road.difference(w.safe.buffer(.016))
    def rz(q):
        return -.239+.413*smooth((dist(q-CENTER)-RAD-6.201)/.346)
    flatmesh(m,r,'Tar',drivableBackdrop,rz,'bcbab1',1.854)
    for sign in [-1.,1.]:
        stripe=LineString(p+right*sign*3.383).buffer(.052,cap_style='flat')
        edge=LineString(p+right*sign*3.758).buffer(.134,cap_style='flat')
        flatmesh(m,r,'Stripe',stripe.intersection(lot).difference(w.safe.buffer(.439)),.189,'efead8',2.492)
        flatmesh(m,r,'Cement',edge.intersection(lot).difference(w.safe.buffer(.419)),.293,'cdc6aa',2.814)
    for i,a in enumerate(np.arange(13.99,t[-1]-2.8,7.25)):
        f=route.interpolate(a);g=route.interpolate(a+2.67)
        q=LineString([f,g]).buffer(.052,cap_style='flat')
        flatmesh(m,r,'Stripe',q,.188,'dedacb',1.562)
    for d in np.arange(-3.061,3.182,.821):
        a=10.916
        u=unit(curve(a,1));n=rotate(u)
        q=CENTER+curve(a)+d*n
        deck=np.stack([q-u-n*.185,q+u-n*.185,q+u+n*.185,q-u+n*.185])
        m.quad('Stripe',ground(r,deck,.191),'ece9dc')
    # The arc opening and curbs are outside the camera player's carriageway.
    for j,(a,d,tag) in enumerate([(16.28,-1.768,'Aftab'),(23.15,1.764,'Pearl'),
                 (33.8,-1.65,'SkyBlue'),(46.91,1.658,'Zard'),(55.321,-1.71,'Pearl')]):
        u=unit(curve(a,1));n=rotate(u)
        q=CENTER+curve(a)+d*n
        w.place(tag,ground(r,q,.177),ramp(r,q,angle(u)),.967,167.)
    for i,a in enumerate(np.arange(12.486,60.24,7.422)):
        u=unit(curve(a,1));n=rotate(u)
        for sign in [-1.,1.]:
            q=CENTER+curve(a)+sign*n*(4.676+.397*(i%3))
            if i%3==0:
                w.place('RingLamp',ground(r,q,.24),angle(u)+(180. if sign<0 else 0.),.895,184.)
            else:
                w.place('Chenar%02d'%((i+int(3*sign))%8),ground(r,q,.247),
                         63.51*i+sign*68.,.821+.133*math.cos(i*1.883),223.)
                w.place('Shrub%d'%(i%3),ground(r,q-u*1.31,.253),i*43.,.824,129.)
    w.report['westBackdropWay']=4299862
    w.report['westApronM2']=round(lot.area,2)
    w.report['westCenterlineXY']=np.round(p-CENTER,3).tolist()
    w.bake(m,284.,False,'ground')

def create(w):
    repair(w);footway(w);west(w)
