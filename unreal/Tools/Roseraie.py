"""Cut garden roses. Overlapping petals wrap in a phyllotactic spiral.
A pinched base, fluted cup and rolled edge come from one continuous surface.
"""
from Form import *
rose=['d5324c','fc8172','de4f56','f3b486','b01d33','eb4564','d74147']
leaf=['1a4e39','41602c','426944','305136']
def floret(m,rng,bud,j,extent,level):
    tone=arr(tint(rose[j%len(rose)])).astype(float)[:3]
    tilt=rng.uniform(-28.,26.)
    with m.at(bud,[degrees(j*2.41),tilt,rng.uniform(12.,46.)],extent):
        m.ball('Canvas',Z*.007,(.016,.016,.013),tone*.72,n=7,v=4)
        for k in range(level):
            # The outside petal opens further and curls back at the margin.
            v=k/(level-1)
            N=7 if level>13 else 5
            u,h=np.meshgrid(np.linspace(-1.,1.,N),np.linspace(.0,1.,N))
            R=(.005+.017*v)+(.012+.021*v)*h**.612
            theta=k*2.399963+v*.193+u*(1.36-.51*v)*(1.32-.271*h)+h*.212
            fall=(1.-h)**2*.003
            lip=.0049*smooth((h-.73)/.27)*v
            R+=.0047*np.cos((h-.67)*pi)+lip-.0054*u*u+fall
            R+=.0017*(np.cos(theta*14.+k)*h**4+.211*np.sin(theta*13.2-1.9*h))
            z=(.0+(.054-.021*v)*h**.78-.013*v*(1.-h))-.016*u*u*h+.00416*np.cos(theta*4.+h*4.)*h**2-lip
            points=np.stack([R*np.cos(theta),R*np.sin(theta),z],axis=2)
            mask=(.53+.28*v+.259*h+.204*h**4+.096*np.cos(theta*2.19))
            col=tone*mask[...,None]+np.array([5.,22.,17.])*h[...,None]**5
            m.grid('Petal',points,np.clip(col,0.,255.))
        for i in range(5):
            a=tau*i/5.
            m.quad('Petal',[polar(a-.49,.009,-.024),polar(a+.54,.009,-.024),polar(a+.24,.018,.0),polar(a,.038,.013)],'34572b')
def leaves(m,rng,start,angle,pitch,length):
    with m.at(start,(degrees(angle),pitch,rng.uniform(-41.,44.)),length):
        x,u=np.meshgrid(np.linspace(.0,1.,11),np.linspace(-1.,1.,7))
        shape=np.maximum(np.sin(x*pi),.001)**.81
        q=np.stack([x,u*.278*shape,-.16*x*x+.125*shape+.081*abs(u)*shape+.011*np.sin(33.*x)*u],2)
        shade=arr(tint(rng.choice(leaf)))[:3]
        m.grid('Petal',q,shade*(.71+.484*x+.09*np.sin(38.*x+u*12.))[...,None])
        m.pipe('Solid',q[3]+.007*Z,.0077,shade*1.51,n=4)
def bouquet(m,p,choice=0):
    rng=seed('fresh tea '+str(choice))
    with m.at(p):
        m.lathe('EnamelPaint',O,[(0,.086),(.018,.081),(.064,.108),(.13,.124),(.179,.119),(.21,.102),(.239,.067),(.253,.051),(.271,.048),(.278,.052),(.288,.052),(.293,.039)],['126565','941f37','22838b'][choice%3],n=34)
        for z,r in [(.056,.105),(.065,.109),(.262,.05),(.286,.054)]:m.hoop('Lustre',Z*z,r,.00284,'eac784',n=35,sides=5)
        for i in range(12):
            a=i*2.39996
            x=polar(a,.032,.269)
            t=(i+.5)/12.
            bud=x+polar(a,.142*np.sqrt(t),.322-.15*t+rng.uniform(-.026,.019))
            m.tube('Solid',x,bud,.0033,'315a39',6,.0028)
            floret(m,rng,bud,i,rng.uniform(.78,1.08),17 if choice==1 else 11)
            for q,b in [(.24,.62),(.489,-.724)]:
                leaves(m,rng,x+(bud-x)*q,a+b,rng.uniform(9.,47.),rng.uniform(.082,.141))
