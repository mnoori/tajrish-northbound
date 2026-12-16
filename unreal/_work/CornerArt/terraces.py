"""Color, relief, planting and service access along the expressway cuts."""
from basis import *

def wallheight(s,side):
    return 1.84+.61*np.sin(s*.017+side)+.37*np.sin(s*.034)

def pattern(w):
    m=Mesh('CornerTile')
    # A small glazed eight-point tile in a brick and travertine surround.
    # Face toward minus Y so either carriageway can reuse it.
    for x in [-.53,.53]:
        m.box('Brick',(x,0,0),(.167,.116,.81),'aa735a')
    m.box('Stone',O,(1.068,.161,.853),'f1daaf')
    m.box('Solid',-Y*.09,(.971,.055,.764),'15445b')
    for i in range(8):
        a=math.pi*i*.25
        u=vec(math.cos(a),0.,math.sin(a));t=vec(-u[2],0.,u[0]);q=-Y*.125
        m.quad('Solid',[q+u*.074,q+u*.206-t*.071,q+u*.352,q+u*.206+t*.071],
               'f6cb72' if i%2 else '31958e')
    m.disc('Solid',-Y*.133,.077,'e9e6b9',-Y,n=12)
    w.bake(m,kind='tiny')

def cut(w,m,a,b,side):
    r=w.r; s=stations(a,b,2.)
    rim=other_edge(s) if side<0 else r.outside(s)
    h=wallheight(s,side)
    rng=seed('Hillside planting from '+str(a)+' '+str(side));un=rng.uniform
    def section(key,ds,zs,c):
        band(r,m,key,s,[rim+side*d for d in ds],zs,c,True,flip=side<0,shift=a)
    # Foreground concrete maintenance walk, drain channel and raised earth.
    section('Stone',[1.593,1.787,3.06,3.21,3.344],[.011,.051,.052,.02,.045],
            ['9c9683','c4b8a2','b9ae99','7b776b','69675b'])
    section('Cement',[3.305,3.316,3.548,3.57],[.039,.185,.193,.132],
            ['615949','d8c9a9','ccbca1','897356'])
    section('Stone',[3.548,4.07,5.1,6.49,7.74],[.152,.218,.297,.229,.102],
            ['7c6e4f','777a47','777d42','767444','77654a'])
    # Chipped plaster, cast-in piers and intermittent blue-glazed inserts.
    section('Brick',[7.735,7.732,7.744],[.032,.366,h-.727],
            ['645745','978568','b7a783'])
    section('Stone',[7.688,7.665,7.641],[h-.777,h-.747,h-.676],
            ['82634a','e7c89b','d1be94'])
    # The direct field views of the grassy cut expose two hydrologic seams.
    # A broken natural-green planting strip sits above the old grade on each.
    jitter=.081*np.cos(s*.42)+.062*np.sin(s*.541)
    section('Stone',[8.64,9.64,10.77,12.33,14.2,17.17,19.,22.03,26.44],
            [h+.119,h+.455,h+.96+jitter,h+1.594,h+1.965,h+2.613+jitter,
             h+2.88,h+2.219,h+.914],
            ['605c39','9a8a56','818142','637338','7d7c42','8e8752','6f7940','767748','9a9662'])
    section('Cement',[12.82,12.821,13.206,13.213],
            [h+1.579,h+1.867,h+1.884,h+1.662],['a18d73','dfcba9','ccb585','6d6650'])
    # Vertical joints, small hydraulic scuppers and pale repairs.
    for j,t in enumerate(np.arange(a+1.1,b,4.76)):
        d=other_edge(t) if side<0 else r.outside(t)
        h0=float(wallheight(t,side))
        p=r.pos(t,d+side*7.689,.0,True)
        yaw=r.az(t)+(180. if side<0 else 0.)
        if j%4==0 and h0>1.43:
            w.place('CornerTile',p+Z*(.5*h0-.233),yaw,min(1.03,.56*h0),91.)
        else:
            with m.at(p,yaw):
                m.box('Cement',(0,0,.5*h0-.387),(.097,.123,h0-.69),'a49376')
                for z in [.448,.555]:
                    if h0>1.3:
                        m.rect('Solid',(0,-.067,z),.145,.06,'494638',right=X)
                for i in range(j%3+1):
                    x=un(-1.78,1.78);z=un(.306,max(.31,h0-.739))
                    u=un(.099,.297);v=un(.038,.107)
                    m.quad('Stone',[(x-u,-.028,z-v),(x+.6*u,-.027,z-v),
                                  (x+u,-.027,z+.7*v),(x-.72*u,-.028,z+v*.8)],
                                  rng.choice(['9f8d6b','ccad82','a7916d','ac9f7f']))
    # Light and shade alternate in clusters; full-size trees stay outside
    # the deck and the terminal footbridge. At the return ramp only low
    # planting may sit underneath the truss and the bridge bearings.
    for j,t in enumerate(np.arange(a+.614,b,2.43)):
        if abs(t-3367.448)<11.:continue
        d=other_edge(t) if side<0 else r.outside(t)
        h0=wallheight(t,side)
        at=lambda d0,h:r.pos(t,d+side*d0,h,True)
        if (math.cos(t*.094)+math.cos(.312*t+.038*side)>.33 or t<2584.) and j%5:
            angle=un(0.,360.)
            tag='CornerAgave' if j%5==2 else 'CornerBloom%d'%(j%3) if j%5==3 else 'Shrub%d'%(j%3)
            p=at(un(4.12,6.33),.247)
            scale=un(.71,1.39)
            if side<0 or t>2452.:w.place(tag,p,angle,scale,99.)
        if j%2 and not(side<0 and t<2663.):
            p=at(10.99+un(-.78,.57),h0+1.038)
            if j%6==1 and t<2825.:
                tag='Cypress%d'%(j%3);sc=un(.598,.95)
            else:
                tag='Shrub%d'%(j%3);sc=un(1.294,2.389)
            w.place(tag,p,un(0.,360.),sc,131.)
        if j%5==2 and (t>2666. or side>0):
            p=at(un(16.12,20.93),h0+2.189)
            tag='CourtyardTree%d'%(j%5) if j%3 else 'Cypress%d'%(j%3)
            w.place(tag,p,un(0.,360.),un(.95,1.563),226.)
    # A low railing and amber delineators along the crest.
    if a<=2682. or 3120.<a<3380.:
        for k in [.26,.55]:
            section('Metal',[8.337,8.337,8.406],[h+k,h+k+.051,h+k+.054],
                    ['5a6a5f','abb8a7','7d917f'])
        for j,t in enumerate(np.arange(a+.4,b,3.41)):
            d=other_edge(t) if side<0 else r.outside(t)
            q=r.pos(t,d+side*8.36,wallheight(t,side)+.306,True)
            m.box('Metal',q,(.071,.067,.623),'72837b',r.az(t))
            if j%5==0:
                m.box('Solid',q+Z*.243,(.087,.09,.069),'eccb71',r.az(t))

def median(w):
    r=w.r;rng=seed('Irrigated median in the bridge shadow');un=rng.uniform
    m=Mesh('CornerRamp')
    s=stations(2431.08,2683.,1.76)
    band(r,m,'Stone',s,[-4.84,-5.3,-6.44,-8.04,-9.03,-9.91],
         [.124,.136,.186,.177,.143,.125],['746345','92834e','748044','5b7238','89814f','776a46'],
         flat=True,flip=True,shift=s[0])
    # Amber markers and a second guard-beam close to the far curb. The
    # opposite carriageway stays visually open and physically unchanged.
    for h in [.341,.729]:
        band(r,m,'Metal',s,[-9.484,-9.419,-9.419,-9.50],
             [h,h+.03,h+.114,h+.128],['6f7778','bbc3be','82948f','e8e1d4'],flat=True,flip=True)
    for j,t in enumerate(np.arange(2431.6,2683.,3.48)):
        q=r.pos(t,-9.514,.459,True)
        m.box('Metal',q,(.082,.081,.766),'61716f',r.az(t))
        if j%3==0:
            m.box('Solid',q+Z*.283,(.127,.104,.13),'efa548',r.az(t))
    for j,t in enumerate(np.arange(2433.,2657.,1.647)):
        if j%9==8:continue
        d=-7.27+un(-.89,.89)
        q=r.pos(t,d,.17,True)
        name='CornerBloom%d'%(j%3) if j%4==3 else 'Shrub%d'%(j%3)
        w.place(name,q,un(-170.,170.),un(.767,1.272),113.)
    for j,t in enumerate(np.arange(2445.,2592.,10.368)):
        q=r.pos(t,-5.713,.144,True)
        w.place('CornerAgave',q,un(0.,360.),un(.76,1.39),99.)
    w.bake(m,215.,True,'terrace')
    m=Mesh('CornerJordan')
    # The ramp shoulder splits toward the end of the cut. A continuous
    # planted terrace fills the otherwise uncovered opposite side.
    s=stations(3444.02,3479.98,1.16)
    band(r,m,'Stone',s,[-4.82,-5.79,-11.8,-15.89,-22.8],
         [.124,.12,.127,.173,-.25],['a38257','737b52','a18d65','84804d','7f704f'],flat=True,flip=True)
    for j,t in enumerate(np.arange(3444.5,3479.,2.236)):
        q=r.pos(t,-6.65,.118,True)
        w.place('Shrub%d'%(j%3),q,un(0.,360.),un(1.1,1.63),112.)
        if j%3==0:
            w.place('CourtyardTree%d'%(j%5),r.pos(t,-10.45,.17,True),un(0.,360.),un(1.08,1.51),207.)
    w.bake(m,205.,True,'terrace')

def create(w):
    pattern(w)
    for i,(a,b) in enumerate([(2434.,2561.),(2561.,2688.),(2688.,2821.),(2821.,2969.),
                              (2969.,3114.),(3114.,3256.),(3256.,3410.)]):
        m=Mesh('CornerBank%02d'%i)
        for side in [-1.,1.]:cut(w,m,a,b,side)
        w.bake(m,246.,True,'terrace')
    median(w)
    print('Retaining walls, median, groundcover and ramps complete',flush=True)
