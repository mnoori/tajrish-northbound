"""Roham's overshirt, collar, card pocket and little hot-enamel compass.
Pattern points use millimetres with the performer standing in the fitting pose.
"""
from Wardrobe import *
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh
from scipy.ndimage import gaussian_filter1d
def hem(b):
    m=Mesh('Yoke')
    # A folded undershirt collar, with the back and yoke tucked into the existing shirt.
    u,v=np.meshgrid(np.linspace(-1.,1.,57),np.linspace(0.,1.,22))
    y=u*(77.+v*9.3)
    z0=524.+u*u*15.
    z1=602.+42.1*abs(u)**2.53
    z=z0*(1.-v)+z1*v
    x=108.-(z-571.)*.24-41.*u*u+6.3*v+1.08*np.sin(19.*u)
    liner=np.stack([x,y,z],axis=-1)
    m.grid('Woven',liner,'decfb0')
    trim(m,'Woven',liner[-1],2.94,'ebddca')
    trim(m,'Woven',liner[-1]+X*3.1-Z*1.9,.47,'ac987c',2.64)
    # Roll the outer lapel at each point and anchor beneath with a thread bar.
    sc=rtc.EmbreeScene()
    _,p,wt,uv,f,col=next(row for row in b.parts if row[0]=='male_casualsuit01')
    dataset=TriangleMesh(sc,np.float32(p*1000.),np.int32(f[:,:,0]))
    def press(q,a=1.6):
        src=q.copy();src[:,0]=209.
        hits=sc.run(np.float32(src),np.float32(np.tile(-X,[len(src),1])),output=1)
        d=209.-hits['tfar']
        r=q.copy()
        r[:,0]=gaussian_filter1d(np.where((d>42.)&(d<180.),d,q[:,0]),.69)+a
        return r
    for sg in [-1,1]:
        lap=curve([[111.,sg*7.,555.],[107.,sg*21.,585.],[93.,sg*38.,607.],
                   [94.,sg*61.,623.],[105.,sg*74.,631.],[108.,sg*89.,633.],[96.,sg*105.,649.],[75.,sg*95.,675.],[59.,sg*81.,687.]],42)
        # Thickness at a turned edge. Backstitch across the hem.
        edge=press(lap,1.12)
        trim(m,'Woven',edge,.98,'1d4a59')
        seam=press(lap+Y*sg*2.74-Z*1.91,1.38)
        trim(m,'Woven',seam,.36,'69939e',3.9)
        line=curve([[150.,sg*12.,96.],[154.,sg*12.,208.],[151.,sg*11.,386.],[147.,sg*11.,486.],[113.,sg*13.,553.]],124)
        trim(m,'Woven',press(line,1.22),.37,'80a1a2',3.6)
        trim(m,'Woven',press(line+Y*sg*2.03,1.1),.52,'1d4a55')
    # Small polished shell buttons and a dark thread cross in the centre.
    for j,z in enumerate([153.,228.,303.,379.,456.,539.]):
        pt=press(arr([[144.,.4,z]]),2.31)[0]
        with m.at(pt):
            m.hoop('Woven',(0,0,0),5.26,.84,'132d39',X,n=17)
            m.tube('Pearl',O,X*2.31,5.02,'879999',n=20)
            m.hoop('Pearl',X*2.23,4.39,.58,'c1cbc2',X,n=21)
            m.tube('Woven',(2.5,-1.4,-1.4),(2.5,1.4,1.4),.52,'20444e',n=6)
            m.tube('Woven',(2.5,1.4,-1.4),(2.5,-1.4,1.4),.52,'20444e',n=6)
    # Toplit pen pocket and a hand-enamelled, eight-pointed compass rose pin.
    rows=[]
    for v in np.linspace(0.,1.,20):
        y=np.linspace(-136.,-39.,24)
        z=367.+v*116.+11.*((y+87.)/51.)**2*(1.-v)
        z+=.047*(y+78.)
        r=press(np.stack([np.full(len(y),133.),y,z],1),.71+2.61*v)
        r[:,0]+=2.44*np.sin(np.linspace(.0,pi,len(r)))*np.sin(pi*v)
        rows.append(r)
    front=np.array(rows)
    m.grid('Woven',front,'2d6171')
    trim(m,'Woven',front[-1]+X,1.04,'254f62')
    for path in (front[-2],front[-3],front[:,1],front[:,-2],front[1]):
        trim(m,'Woven',path+X*.86,.36,'7ca9ac',3.86)
    center=press(arr([[137.,-67.,501.]]),2.49)[0]
    with m.at(center):
        m.tube('Pearl',O,X*3.25,10.7,'09454a',n=32)
        m.hoop('Earring',X*3.27,10.5,.75,'dea053',X,n=32)
        for j,t in enumerate(samples(8)[:-1]):
            tip=vec(3.5,cos(t),sin(t))
            unitdir=tip-X*3.5
            side=np.cross(X,unitdir)
            m.quad('Earring',[X*4.,X*3.89+unitdir*2.+side*1.74,X*3.71+unitdir*(9.04 if j%2==0 else 6.89),X*3.89+unitdir*2.-side*1.74],'ffde94')
        m.ball('Pearl',(4.8,0.,0.),(1.3,2.,2.),'b2f4e1',n=12)
    fit(b,m)
