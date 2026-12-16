"""Repaired produce cases, orchard lithographs, brass staples and waxed tape.
The material uses original four-colour artwork in Art/Original/Lithographs.png.
"""
from Form import *
from Signsmith import script

def sticker(m,p,k,tall,tilt,bend=.004,shade=.9):
    # Curl the corner of the label away from the planks. Reverse U so the
    # print reads correctly from the outer aisle.
    with m.at(p,rot(0.,0.,tilt)):
        u,v=np.meshgrid(np.linspace(-.5,.5,11),np.linspace(-.5,.5,10))
        P=vec(1.,1.,1.)*np.stack([bend*smooth((u-v-.41)*2.)**2+.00047*np.sin(14*u+7*v),tall*u,tall*v],2)
        c=tone('fff4da',(shade+.039*np.sin(36*u+16*v))*(1.-.291*smooth((abs(v)-.445)/.055)))
        uv=np.stack([k%2+.5-u*.952,k//2+.5-v*.952],2)*.5
        m.grid('ApricotInk',P,c,uv=uv)
        for s in [-1,1]:
            with m.at((.0011,.09*tall*s,s*(tall*.5-.001)),rot(0.,0.,s*7.)):
                m.box('Canvas',O,(.0016,tall*.255,.024),'baa77c')
                m.box('Metal',(.001,0,0),(.0014,.014,.0015),'7c6e58')

def trestle(m,x,y,index,slot,k,level,hue):
    rng=seed('Apricot case %d %d %d'%(index,slot,level))
    # Filled wood fruit flats form the support, two high at the rear.
    # The usable inner aisle stays inside the original collider dimensions.
    for j in range(level):
        z=.746+j*.319
        with m.at((x-.079,y,z),rot(180.)):
            col=rng.choice(['b28149','bc985d','cca369','a37644','dfb26e','c59057'])
            width=.576
            m.box('Timber',(0.,0.,.151),(.377,.531,.296),tone(col,.61))
            for s in [-1.,1.]:
                for sign in [-1.,1.]:
                    m.box('Timber',(.19*s,.258*sign,.151),(.042,.041,.305),tone(col,.842))
                for b in range(4):
                    u=.039+.077*b
                    g=tone(col,rng.uniform(.861,1.126))
                    m.box('Timber',(0.,.277*s,u),(.419,.019,.066),g,r=rot(0.,rng.uniform(-.68,.68),0.))
                    m.box('Timber',(.21*s,0.,u),(.016,width,.068),g,r=rot(0.,0.,rng.uniform(-.41,.41)))
                    if s<0 or level==1:continue
                    d=rng.uniform(.001,.007)
                    for t in [-1,1]:
                        m.disc('Metal',(.2188,t*.259,u+d),.0051,'64625a',X,7)
                        m.disc('Metal',(.2189,t*.26,u-.013),.0029,'786652',X,6)
                    for r in range(2):
                        Y0=rng.uniform(-.22,.149);Z0=u+rng.uniform(-.022,.023)
                        m.tube('Timber',(.2186,Y0,Z0),(.2187,Y0+rng.uniform(.031,.086),Z0+.002),.0017,tone(col,rng.uniform(.711,.866)),n=4,r2=.0002,caps=False)
                for back in [-1,1]:
                    m.box('Timber',(0.,back*.281,.309),(.426,.021,.018),tone(col,1.136))
            m.box('Canvas',(0.,0.,.305),(.376,.534,.009),'a88449')
            if level==1:continue
            sign=1 if (index+slot+j)%2 else -1
            if (index+slot*2+j)%3==1:
                for i in range(2):
                    y0=(-1 if i else 1)*rng.uniform(.144,.21)
                    m.box('Car',(.22,y0,.15),(.0023,.014,.311),tone(hue,1.337))
                    m.box('Chrome',(.222,y0,.079),(.0028,.018,.018),'757154')
            else:
                sticker(m,vec(.221,.091*sign,.155),[0,1,2,1,2,3,3,0][k],rng.uniform(.182,.245),rng.uniform(-5.7,4.4))
            v=rng.choice(['شمیران','شهریار','محلی','تازه','دماوند','کندوان','لواسان','کرج'])
            if j==1 or slot%2==0:
                n=vec(.2195,-sign*.166,.192)
                script(m,v,n,.139,.057,rng.choice(['63352a','1c333d','592829']),-Y,Z,'Solid',weight=597,detail=3)
                for s in [-1,1]:
                    m.box('Solid',n+Z*(s*.03),(.001,.138,.0017),'753435')
            if rng.random()<.52:
                # Red chalk checks made by the person who tallied this case.
                for a in range(rng.randrange(1,5)):
                    q=vec(.2197,-sign*.16+.013*a,.073)
                    m.tube('Solid',q,q+vec(0.,.008,.037),.0019,'79301f',n=4)
            # An occasional loose polypropylene tie.
            if j and rng.random()<.286:
                start=vec(.203,.234*sign,.307)
                path=[start+vec(*u)for u in [(0.,0.,0.),(.017,.021,.009),(.027,.024,-.008),(.031,.019,-.107),(.028,-.067,-.158),(.023,-.087,-.023),(.015,-.093,.011)]]
                m.pipe('Car',path,.0021,'ba8944',n=5)
    if level==2:
        # Thin dark rim between neighbouring sections.
        m.box('Canvas',(x-.079,y,1.38),(.441,.578,.014),tone(hue,.87))

def crates():
    import Produce
    Produce.build()
if __name__=='__main__':crates()
