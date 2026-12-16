"""The festival pool.  All lengths in metres, flow computed in seconds.
Each set of facing spouts is aimed in world space, with epicyclic projections excluded.
The new fountain is a fictional addition, not an assertion about current public works.
"""
from Form import *
G=9.80665
H=.478
def flight(start,end,above):
    # apex measured above the higher end
    top=max(start[2],end[2])+above
    t_up=sqrt(2*(top-start[2])/G); t_down=sqrt(2*(top-end[2])/G)
    T=t_up+t_down
    v=(end-start)/T+Z*(G*T/2)
    assert abs(v[2]-G*t_up)<1.e-6
    return T,v
def jet(m,a,b,above,r,rng,seednum=0):
    T,v=flight(a,b,above)
    t=np.linspace(0,T,34)
    path=a+t[:,None]*v-(.5*G*t*t)[:,None]*Z
    radius=r*np.minimum(1.55,np.sqrt(dist(v)/dist(v-t[:,None]*G*Z)))
    m.pipe('Spray',path,radius,'c8f1ffeb',n=7)
    if seednum>=0:
        # Bronze nozzle with gasket and a locking screw ring.
        n=unit(v)
        m.tube('Lustre',a-.29*n,a-.067*n,.078,'705c35',14,r2=.058)
        m.tube('Metal',a-.089*n,a-.046*n,.071,'403832',12)
        m.tube('Lustre',a-.052*n,a,.056,'d6b36c',14,r2=.039)
        m.disc('Rubber',a+n*.001,.033,'37404a',n,14)
    # Slightly scattered falling filaments break the outer envelope.
    for j in range(3):
        end=b+polar(rng.random()*tau,rng.uniform(.014,.17))
        ta,w=flight(a,end,above*rng.uniform(.96,1.025))
        tt=t*ta/T
        m.pipe('Spray',a+tt[:,None]*w-(.5*G*tt*tt)[:,None]*Z,radius*rng.uniform(.19,.42),'e6ffff94',n=4)
    for k in range(3):
        rr=.052+k*.079
        m.hoop('Spray',b+.016*Z,rr,.024-k*.006,'d5ffffa9',n=15,sides=4)
    # GPU drips with true time of flight. Parameters occupy a single prepared UV and color.
    for i in range(21 if r>.022 else 12):
        dt=rng.uniform(.23,.594)
        rad=rng.uniform(.0068,.016)
        end=polar(rng.random()*tau,rng.uniform(.075,.386)*min(1.,dt/.395))
        center=b+polar(rng.random()*tau,rng.uniform(.015,.14))
        c=vec(255*(.5+end[0]/4.10),255*(.5+end[1]/4.10),255,rng.randrange(105,230))
        co=vec(dt,rng.random())
        p=center+(arr([X,-X,Y,-Y,1.69*Z,-1.69*Z]))*rad
        f=[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]
        m.raw('Pearls',p,f,c,unit(p-center),co)
def coping(m,r0,r1,z,dz,count,material,colors,rng):
    for i,(a,b) in enumerate(zip(samples(count)[:-1],samples(count)[1:])):
        dr=.0031/r1
        end=ring(5,a+dr,b-dr)
        c=rng.choice(colors)
        pts=arr([end*rr+Z*h for rr,h in ((r1,z-dz),(r1,z-.023),(r1-.022,z),(r0+.022,z),(r0,z-.023),(r0,z-dz))])
        m.grid(material,pts,c,uv=texgrid(np.linspace(0,(b-a)*r1,6),[dz,.023,0,-r1+r0,-r1+r0-.023,-r1+r0-dz])/tiles.get(material,1.))
        for idx in (0,-1):
            m.quad(material,[pts[0,idx],pts[2,idx],pts[3,idx],pts[-1,idx]],c,flip=idx==0)
def artwork(m):
    # Inlaid eight-spoke sun dial with brass ticks below the jets.
    m.tube('Stone',Z*.26,Z*.866,1.59,'f6ecd6',n=72,r2=1.49)
    m.lathe('Glaze',O,[(.457,1.63),(.87,1.63)],W,n=160,tex=2.14)
    m.tube('Stone',Z*.847,Z*.985,1.73,'f3d6ac',n=112)
    m.hoop('Light',Z*.856,1.657,.022,'ffcf87',n=84,sides=5)
    m.disc('Hoz',Z*.991,1.66,'98c2cf',n=108,uv=ring(108)[:-1,:2]*1.66)
    m.lathe('Lustre',O,[(.91,.41),(1.11,.38),(1.19,.28),(1.44,.2),(1.52,.21),(1.565,.23)],'d3a153',n=42)
    # Gilded curved petals like a half-open lotus, each supporting a pattern.
    for j in range(16):
        with m.at(Z*1.06,j*22.5):
            theta=np.linspace(-.22,.22,9)
            tt=np.linspace(0,1,11)
            u,v=np.meshgrid(theta,tt)
            r=.155+.784*v
            dy=u*(1.8-1.23*v**2)
            p=np.stack([r*np.cos(dy),r*np.sin(dy),.24+.413*v**2+.18*v*(1-((u/.22)**2))],axis=2)
            m.grid('Glaze',p,'fdffff',texgrid(np.linspace(.27,.75,9),tt))
            m.pipe('Lustre',np.vstack([p[:,0],p[-1,1:],p[-2::-1,-1]]),.018,'efa846',6)
    m.tube('Lustre',Z*1.479,Z*1.716,.24,'faba5d',n=28,r2=.152)
    m.ball('Chrome',Z*1.778,.18,'ffdd77',n=32,v=20)
def pool():
    m=Mesh('Howz')
    rng=seed('sunstone')
    m.rect('Shadow',Z*.009,19.4,19.4,'21160bc6',right=X,up=Y)
    m.tube('Cement',Z*(-.107),Z*.129,6.29,'cbc8b9',n=154)
    m.lathe('Stone',O,[(-.02,6.35),(.11,6.35),(.152,6.305),(.152,6.14)],'fff0de',n=160)
    m.tube('Cement',Z*.122,Z*.491,6.175,'9aa59c',n=160)
    m.lathe('Glaze',O,[(.138,6.19),(.489,6.19)],W,n=192,tex=1.013)
    m.hoop('Lustre',Z*.145,6.204,.016,'d6a452',n=148,sides=5)
    m.hoop('Light',Z*.456,6.216,.014,'ffd789bd',n=160,sides=5)
    coping(m,5.77,6.266,.593,.118,64,'Stone',['f4deb8','fff5e0','f1e4c6','f4e8cf','f1dfc4'],rng)
    # Tile liner, 4 cm below the coping.
    m.disc('Hoz',Z*(H+.017),5.82,W,n=160,uv=ring(160)[:-1,:2]*5.82)
    m.hoop('Lustre',Z*.594,6.033,.014,'d0a75e',n=144,sides=5)
    for i,a in enumerate(samples(64)[:-1]):
        with m.at(polar(a+pi/64,6.039,.595),degrees(a+pi/64)):
            m.box('Lustre',O,(.21 if i%8==0 else .087,.032,.011),'cca674')
            if i%8==0:
                m.box('Wet',O,(.121,.121,.018),'175d75',45.)
                m.box('Lustre',.008*Z,(.074,.074,.017),'ffc879',45.)
    artwork(m)
    spray=Mesh('Cascade')
    for i,a in enumerate(samples(16)[:-1]):
        # Fine inner rain curtain and larger opposing arches.
        A=polar(a,5.29,.641)
        B=polar(a+.14,2.862,H+.014)
        jet(spray,A,B,1.19 if i%2 else 1.796,.022,rng,i)
        A=polar(a+.21,1.34,1.125)
        B=polar(a+.345,4.188,H+.01)
        jet(spray,A,B,.653 if i%2 else .844,.025,rng,i)
        A=polar(a-.101,1.96,.559)
        B=polar(a-.15,2.026,H+.014)
        jet(spray,A,B,2.74 if not i%4 else 3.47,.018,rng,i)
        A=polar(a+.09,.702,1.863)
        B=polar(a+.432,1.33,.986)
        jet(spray,A,B,1.32,.017,rng,-1)
        for u in (0,.21):
            m.disc('Light',polar(a+u,4.851,H+.024),.068,'e4ffdd',n=12)
    for j in range(7):
        a=tau*j/7.
        A=polar(a,.088,1.884)
        B=polar(a+.249,.478,1.47)
        jet(spray,A,B,4.37-.16*(j%3),.020,rng,-1)
    return m,spray
