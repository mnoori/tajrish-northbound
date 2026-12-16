"""Geometry of the local loop. Geographic anchors are observations, not berths.
The design offset at each stop fits the two doors between real rendered obstacles.
Generate non-holonomic steering for a 5.541 m wheelbase, local metric and maximum
comfort speed. Only the centre path may be interpolated, never a screen animation.
"""
from FerdowsRoute import *
from LineSeven import lettering,ink,lake,night,milk,line,metal
from scipy.ndimage import gaussian_filter1d
anchors=np.array([437.04,1027.80,1188.31,1560.97,1781.18,2041.08,2524.09,2804.4,3335.70])
stops=np.array([435.04,1030.03,1191.31,1558.09,1781.22,2029.51,2517.81,2806.66,3336.0])
labels=[('کاظمی','Kazemi'),('باغ فردوس','Bagh-e Ferdows'),('پسیان','Pesyan'),('همایونی','Homayouni'),('پایانهٔ تجریش','Tajrish Terminal')]
index=[0,1,2,3,3,2,1,0,4]
def offset0(s,passage=.52):
    sep=np.min(abs(s[...,None]-stops),axis=-1)
    x=np.clip((57.-sep)/54.,0.,1.)
    turn=1.19*smooth((s-(Ustart-30.))/23.)*smooth((Uend+33.-s)/26.)
    plaza=.95*smooth((s-(L-82.))/27.)+.95*smooth((42.-s)/35.)
    # Move out before the turn, let the tail clear the inside traffic, then
    # return before the first parking bay. Zero tangent and curvature at both joins.
    offset=(s+L*.5)%L-L*.5
    blend=np.clip(np.minimum((offset+36.)/28.,(offset-24.)/-17.),.0,1.)
    extra=passage*(blend**3)*(10.+blend*(6.*blend-15.))
    return .128+turn+plaza+extra+3.14*x*x*x*(10.+x*(-15.+6.*x))
def solve(passage=.52,preview=False):
    n=round(L/.3125)
    step=L/n
    s=np.arange(n)*step
    d=offset0(s,passage)
    p=pos(s,d)
    def filt(a,sigma):return gaussian_filter1d(a,sigma/step,mode='wrap')
    seg=np.roll(p,-1,axis=0)-p
    q=seg+np.roll(seg,1,axis=0)
    length=dist(seg)
    k=dist(q)/step*.5
    pathT=unit(q[:,:2])
    pathA=np.arctan2(pathT[:,1],pathT[:,0])
    da=np.arctan2(np.sin(np.roll(pathA,-1)-pathA),np.cos(np.roll(pathA,-1)-pathA))
    # The rear axle rolls without lateral slip. d(body yaw)/dl = sin(beta)/b,
    # beta = path tangent minus body yaw. A periodic warmup across the plaza
    # makes all tracks continuous, including wheel velocities at the join.
    b=2.748
    beta=np.zeros(n)
    slip=0.
    for i in range(-round(58./step),n):
        beta[i]=slip
        slip+=da[i]-length[i]*sin(slip+.5*(da[i]-length[i]*sin(slip)/b))/b
    curv=filt(np.sin(beta)/b,.65)
    rearCurv=np.tan(beta)/b
    yaw=np.rad2deg(pathA-beta)-az(s)
    yaw=(yaw+180.)%360.-180.
    ay=np.abs(filt(da/length,1.85))
    speed=np.minimum(11.667,np.sqrt(1.437/np.maximum(.0001,ay)))
    # Forward and rearward reachability sweeps keep bends and the approach to
    # the U turn feasible, even when a car delays the departure. Braking to
    # each berth is solved from measured remaining distance by the UE driver.
    for cycle in range(2):
        for i in range(-1,n-1):speed[i+1]=min(speed[i+1],np.sqrt(speed[i]**2+2.*1.023*length[i]))
        for i in range(n-2,-2,-1):speed[i]=min(speed[i],np.sqrt(speed[i+1]**2+2.*1.378*length[i]))
    table=np.column_stack([d,k,yaw,curv,rearCurv,speed])
    assert np.isfinite(table).all()
    if preview:return table
    def profile():
        st=np.arange(n)*step
        v=speed.copy()
        for centre in stops:
            v=np.minimum(v,np.sqrt(2.*1.482*((centre-s)%L)))
            v=np.minimum(v,np.sqrt(2.*1.201*((s-centre)%L)))
        a0=pathA-beta
        right0=np.stack([-np.sin(a0),np.cos(a0)],axis=-1)
        forward0=np.stack([np.cos(a0),np.sin(a0)],axis=-1)
        # Signed corner distances are re-projected locally. Avoid swapping lanes
        # near the loop end, where the nearest-point search is ambiguous.
        lo,hi,nearCenter=-99.,-99.,-99.
        for x in [-5.34,0.,5.34]:
            for y in [-1.263,1.263]:
                corner=p[:,:2]+forward0*x+right0*y
                js=s+x
                for _ in range(4):js+=np.sum((corner-center(js))*tangent(js),axis=-1)
                lat=np.sum((corner-center(js))*right(js),axis=-1)
                lo=max(lo,np.max(-lat-inner(js)))
                hi=max(hi,np.max(lat-width(js)))
                nearCenter=max(nearCenter,np.max(-lat-1.86))
        print('path',round(sum(length),2),'swept clearance',-round(lo,3),-round(hi,3),'median buffer',-round(nearCenter,3),
              'steer',round(np.rad2deg(np.arctan(5.541*abs(rearCurv))).max(),3),'peak load',round(np.max(v*v*ay),2),
              'time',round(sum(length/np.maximum(.51,v))+7.8*9))
        assert hi<0. and lo<0.
    profile()
    (data/'Shuttle.tsv').write_text(''.join(fmt(row)+'\n' for row in table))
    (data/'Line7.tsv').write_text(''.join(fmt([i,s0,index[i],anchors[i]])+'\n' for i,s0 in enumerate(stops)))
def platform():
    m=Mesh('HaftShelter')
    # The canal is kept clear below the waiting deck. Textured edge blocks and
    # transverse seams are geometry so shadows remain stable when walking up.
    m.box('Solid',(0.,1.049,-.069),(6.341,2.229,.14),'ada594')
    for j in range(17):
        x=(j-8)*.366
        m.box('Pavers',(x,1.118,.004),(.362,2.096,.022),'e8dfce')
        m.box('EnamelPaint',(x,.094,.017),(.357,.181,.011),line)
        for h in range(4):
            for v in [.073,.128]:
                m.disc('Lustre',(x+(h-1.5)*.079,v,.024),.014,'edb04b',Z,n=7)
    for d in [-1.,1.]:
        x=3.149*d
        for j in range(7):
            m.box('Metal',(x-d*.013,1.26+j*.087,.016),(.055,.036,.01),'454035')
        m.box('Metal',(x,.65,.015),(.038,1.2,.019),'9f9b91')
    # One mast between the entrances keeps the view north open.
    m.tube('EnamelPaint',(0,.466,-.06),(0,.466,3.137),.074,lake,n=16)
    for z in [.023,.11,.842,1.71,2.136,2.483,2.937]:
        m.tube('Metal',(0,.466,z),(0,.466,z+.062),.099,metal,n=15)
    m.bevel('Metal',(0,.466,.167),(.281,.281,.286),.039,night)
    m.bevel('EnamelPaint',(0.,.466,1.374),(.624,.221,1.019),.053,night,steps=2)
    for z in [.773,1.91]:
        m.tube('Metal',(0,.291,z),(0,.619,z),.031,metal)
        m.box('Metal',(0.,.615,z),(.171,.072,.088),metal)
    # Cantilever of the shelter with rounded slats and a rain gutter.
    for t in (-1.,1.):
        m.pipe('Metal',[(0.,.463,2.21),(.04*t,.632,2.397),(.741*t,1.382,2.698),(1.658*t,1.894,2.729)],.049,lake,n=9)
        m.box('EnamelPaint',(2.171*t,1.191,2.715),(.091,2.149,.141),night)
        m.box('White',(1.097*t,.403,2.672),(1.961,.063,.024),'fff5d7cd')
    for k in range(14):
        y=.182+k*.1565
        m.bevel('EnamelPaint',(0.,y,2.733),(4.418,.164,.087),.02,lake if k%2 else '067989',(0.,0.,9.))
    m.box('EnamelPaint',(0.,2.261,2.737),(4.466,.115,.147),night)
    m.box('Lustre',(0.,2.314,2.739),(4.437,.024,.029),line)
    m.bevel('EnamelPaint',(0.,.23,2.436),(3.382,.169,.607),.065,night,steps=2)
    for s in [-1.,1.]:
        m.disc('EnamelPaint',(-s*1.317,.23+s*.089,2.436),.239,line,Y*s,30)
        lettering(m,'۷',(-s*1.317,.23+s*.094,2.436),.296,.272,X*s,night,'Solid',872)
        m.box('White',(s*1.485,.23+s*.087,2.436),(.026,.029,.462),'ffeea7bb')
    # Route diagram inside the timetable case. Opposite face carries the brand.
    m.box('Solid',(0.,.584,1.373),(.552,.021,.924),milk)
    m.box('EnamelPaint',(0.,.603,1.723),(.546,.018,.216),lake)
    lettering(m,'خط ۷  •  ولیعصر',(0.,.615,1.723),.473,.155,X,milk)
    m.box('EnamelPaint',(-.201,.602,1.272),(.015,.014,.538),lake)
    for j,(farsi,latin) in enumerate(labels[-1:]+labels[:4]):
        z=1.532-.129*j
        m.disc('Lustre',(-.201,.613,z),.032,night,Y,n=18)
        m.disc('EnamelPaint',(-.201,.616,z),.02,line,Y,n=12)
        lettering(m,farsi,(.052,.617,z),.337,.087,X,night,'Solid',759,3)
    lettering(m,'آفتاب',(0.,.348,1.373),.5,.239,-X,milk)
    m.save()
def fascias():
    for k,(fa,en) in enumerate(labels):
        m=Mesh('HaftLabel%d'%k)
        for d in [-1.,1.]:
            t=.23+d*.093
            lettering(m,fa,(.23*d,t,2.543),2.105,.268,X*d,'fff5e0','White',759)
            lettering(m,en.upper(),(.23*d,t,2.293),2.07,.115,X*d,'9ae8eb','White',625)
        m.save()
def stations():
    lay=Layout('Seven')
    platform();fascias()
    for j,s0 in enumerate(stops):
        st=s0+1.896
        p=walk(st,4.891,.007)
        rotation=angle(st,5.7)
        lay.place('HaftShelter',p,rotation,maxD=192.)
        lay.place('HaftLabel%d'%index[j],p,rotation,maxD=92.)
        lay.block(walk(st,5.363),(.282,.157),az(st))
        lay.light(walk(st+.63,6.759,2.537),'ffeac2',72.,4.117)
    lay.save()
if __name__=='__main__':solve();stations()
