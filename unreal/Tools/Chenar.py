"""Folded metal 'plane tree'. An original interpretation of the orange street ornament.
A truncated, cruciform trunk, tapering welded boughs and hundreds of pressed leaves.
"""
from Form import *
orange='f37822'
def folded_leaf(m,base,orient,sz,rng):
    with m.at(base,orient,sz):
        p=arr([(0.,.00,-.04),(-.53,-.18,.07),(-.47,-.03,.016),(-.74,.02,.06),(-.60,.15,.08),
          (-.82,.4,.044),(-.55,.399,.11),(-.56,.65,.076),(-.26,.448,.08),(-.34,.913,.053),(-.183,.82,.091),(.0,1.32,.106)])
        pts=np.vstack([p,(p[-2:0:-1]*vec(-1,1,1)),vec(.0,.388,.207)])
        n=len(pts)-1
        f=np.array([(i,(i+1)%n,n) for i in range(n)])
        col=rng.choice(['f9af31','f38016','ef6931','db4022','ff8224','e55523','ffd881','ee9839','eb5a18','e24d1a'])
        c=tone(col,np.r_[rng.choices([1.14,.91,.938,.95],k=n),.87])
        m.raw('Lustre',pts,f,c,flip=True)
        if rng.random()<.23:
            m.pipe('Metal',[(0.,-.016,.003),(.0,.388,.232),(.0,1.3,.119)],[.027,.02,.005],'ffaa64',4)
        if rng.random()<.035:m.ball('Light',(.0,.34,.256),.069,'ffbc64',n=6,v=3)
def cubic(p,a,b,q,t):
    t=arr(t)[...,None]
    return (1-t)**3*p+3*t*(1-t)**2*a+3*t**2*(1-t)*b+t**3*q
def ironwood():
    m=Mesh('AtashTree')
    rng=seed('Gilded sycamore');un=rng.uniform
    # Four tapered plates around a vertical mandrel.
    m.tube('Cement',Z*(-.10),Z*.244,.773,'cab597',n=22,r2=.761)
    m.tube('Lustre',Z*.247,Z*.322,.681,'963518',n=16)
    m.tube('Lustre',Z*.315,Z*5.73,.217,'ed6e18',n=12,r2=.046)
    for a in samples(4)[:-1]:
        with m.at(O,degrees(a)):
            prof=arr([(.034,.27),(.585,.29),(.606,.434),(.425,1.285),(.355,1.988),(.302,2.59),(.313,2.759),(.25,3.207),(.142,4.32),(.06,5.47),(.012,5.47)])
            for sign in (-1,1):
                p=np.c_[prof[:,0],np.ones(len(prof))*sign*.04,prof[:,1]]
                m.raw('Lustre',p,[(0,i,i+1) for i in range(1,len(p)-1)],orange,sign*Y,flip=sign>0)
            edge=arr([[r,0,h] for r,h in prof])
            m.grid('Lustre',arr([edge-.04*Y,edge+.04*Y]),'ff8528',flip=True)
            m.pipe('Lustre',edge[1:-1],.016,'ffad4b',n=5)
            m.box('Metal',(.42,0,.34),(.375,.263,.05),'a84615')
            for sign in (-1,1):
                m.tube('Chrome',(.543,.091*sign,.353),(.543,.091*sign,.422),.032,'d0a778',n=6)
    for j in range(22):
        a=j*pi*(3.-sqrt(5))+.11
        k=j/21
        base=polar(a,.107,2.14+k*3.185)
        reach=(1.-k**2.56)*1.65+.16
        d=polar(a);l=polar(a+pi/2)
        p=base+Z*.55+d*.186
        q=base+Z*un(.375,.81)+d*(reach*.74)+l*un(-.18,.19)
        r=base+Z*un(.814,1.286)+d*reach+l*un(-.13,.24)
        path=cubic(base,p,q,r,np.linspace(0,1,14))
        widths=np.linspace(.112*(1.-k*.62),.018,len(path))
        m.pipe('Lustre',path,widths,orange,6,True)
        m.pipe('Lustre',path+Z*widths[:,None]*.722,widths*.32,'ffa847',5)
        for idx in (3,5,6,8,9,10,11,12):
            side=(-1)**(idx+j)
            start=path[idx]
            off=(l*un(.154,.53)*side+Z*un(.248,.647)+d*un(.08,.31))*(1.19-.53*k)
            end=start+off
            twig=cubic(start,start+d*.17+Z*.13,end-Z*.25,end,np.linspace(0,1,6))
            m.pipe('Lustre',twig,np.linspace(widths[idx]*.553,.009,6),rng.choice(['de631d','ffa23d',orange]),5)
            for h in (1,2,3,4,5):
                o=-(-1)**h
                tip=twig[h]+(l*o*un(.047,.181)+d*un(.024,.187)+Z*un(-.103,.174))
                m.tube('Lustre',twig[h],tip,.011,orange,n=4,r2=.006,caps=False)
                r0=(degrees(a)+o*un(41,117),un(-53,52),un(-172,-13))
                folded_leaf(m,tip,r0,un(.074,.143)*(1.-k*.16),rng)
    return m
def wire():
    m=Mesh('MeydanRail')
    a='285655'; trim='486649'
    m.tube('Lustre',(-.784,0,.004),(-.784,0,.677),.034,a,n=8)
    m.tube('Lustre',(-.784,0,.004),(-.784,0,.111),.056,a,n=10)
    m.ball('Lustre',(-.784,0,.713),(.056,.056,.078),'eeb75b',n=8)
    for h in (.125,.596):
        m.tube('Lustre',(-.79,0,h),(.79,0,h),.028,a,7)
    # Continuous paired arcs in each panel. A small horizontal lens shape.
    for sign in (-1,1):
        t=np.linspace(-.683,.683,13)
        path=np.c_[t,np.zeros(len(t)),.36+sign*.224*(1-(t/.683)**2)]
        m.pipe('Lustre',path,.017,trim,5)
        m.box('Lustre',(sign*.672,0,.36),(.037,.03,.466),a)
    m.hoop('Lustre',Z*.36,.121,.015,'c39e58',Y,n=20,sides=5)
    return m
def chair():
    m=Mesh('SeatMahalle')
    for v in (-.848,.848):
        pts=arr([(v,-.216,.001),(v,-.145,.327),(v,-.16,.39),(v,.116,.382),(v,.261,.361),(v,.325,.008)])
        m.pipe('Lustre',pts,.042,'28555b',8,True)
        m.tube('Lustre',pts[1],(v,-.325,.89),.037,'2a575a',8)
        m.tube('Lustre',(v,-.214,.59),(v,.211,.59),.037,'174e4d',8)
        m.tube('Lustre',(v,.211,.59),(v,.198,.38),.031,'174e4d',7)
        for y in (-.218,.32):
            m.box('Metal',(v,y,.024),(.165,.16,.045),'265652')
    for j in range(5):
        m.bevel('Wood',(0,-.166+j*.099,.434),(1.992,.091,.05),.011,'e0a779')
    for j in range(4):
        m.bevel('Wood',(0,-.18-j*.027,.538+j*.103),(1.997,.054,.091),.011,'e0a779',(0,0,-14.))
        for v in (-.847,.847):
            m.ball('Metal',(v,-.148-j*.027,.541+j*.103),.0099,'616356',n=6,v=4)
    m.rect('Shadow',.006*Z,2.84,1.22,'160d03af',right=X,up=Y)
    return m
