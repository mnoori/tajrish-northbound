"""همراه باد • wall of the Tajrish post office and the street letter box.
Stamp illustration and cancellation are fictional. Authoring coordinates in m.
"""
from Pishtaz import *
from District import atgrade
from shapely.geometry import box as rect,Point
from shapely import constrained_delaunay_triangles as cdt
from shapely import get_coordinates,get_parts,unary_union
from Darband import at_slope
PAPER='e8e0c6';INK='172945';RUST='b13b1d'
boxWorld=world((-D-.631,6.096,0.))
boxWorld=atgrade(boxWorld,.119)
theta=yaw+180.

def stamp(m):
    # Perforations follow the paper stock all the way around. The ink is
    # masked in the surfacing graph, separately from the brick courses.
    W,H=6.62,4.41
    with m.at((.054,-.327,8.027),(0.,0.,-3.4)):
        b=rect(-W*.5,-H*.5,W*.5,H*.5)
        holes=[]
        for d in (-1.,1.):
            for j in range(29):holes.append(Point(W*((j+.5)/29.-.5),d*H*.5).buffer(.063,5))
            for j in range(19):holes.append(Point(W*.5*d,H*((j+.5)/19.-.5)).buffer(.063,5))
        outline=b.difference(unary_union(holes))
        v=get_coordinates(get_parts(cdt(outline))).reshape(-1,4,2)[:,:3]
        pts=np.c_[np.zeros(v.size//2),v.reshape(-1,2)]
        ij=np.arange(len(pts)).reshape(-1,3)
        back=np.cross(pts[ij[:,1]]-pts[ij[:,0]],pts[ij[:,2]]-pts[ij[:,0]])[:,0]<0.
        ij[back]=ij[back][:,::-1]
        uv=.5-v.reshape(-1,2)/(W-.38,H-.38)
        m.raw('Namak',pts,ij,'fff7e7',X,uv)
        script(m,'پست ایران',vec(.003,-1.94,1.216),1.937,.858,INK,weight=684,mat='Solid',detail=5)
        tiny(m,'۱۴۰۵',vec(.004,-1.94,.471),.822,.297,INK,k=785)
        for k in [-1.,1.]:
            m.box('Solid',(.004,-1.94+.819*k,.463),(.004,.317,.028),RUST)
    # Hand-struck cancellation, offset down across the print.
    with m.at((.087,2.453,5.919),(0,0,13.2)):
        for radius in (1.191,1.094,.694):
            m.hoop('Solid',O,radius,.018,INK,axis=X,n=100,sides=6)
        tiny(m,'تجریش',vec(.024,.0,.891),1.052,.298,INK,k=696)
        tiny(m,'تهران',vec(.024,.0,-.897),1.012,.262,INK,k=687)
        for d in (-1.,1.):
            m.disc('Solid',(.01,d*.881,.0),.089,INK,X,n=15)
            m.box('Solid',(.008,.0,d*.226),(.014,1.31,.023),INK)
        tiny(m,'۲۰:۱۷',vec(.024,.0,.0),1.16,.296,INK,k=874)
        for k in (-.28,-.07,.14,.35):
            rows=arr([(.0,u,.134*sin((u-1.218)*2.214)+k) for u in np.linspace(1.251,3.842,59)])
            m.pipe('Solid',rows,.018,INK,6)
def sidewall(scene):
    m=Mesh('SouthernPost')
    rng=seed('Telegram')
    with m.at((-D,0.,0.),180.):
        m.box('Ochre',(-.024,0.,6.141),(.124,2*B-.112,12.269),'e0be8c')
        m.box('PaleStone',(.048,0.,1.13),(.142,2*B-.058,2.234),'af9983')
        for j,z in enumerate((2.295,5.073,11.987,12.412)):
            m.box('Cement',(.079,0.,z),(.234,2*B+.039,.149),'d0b89b')
            m.box('Metal',(.176,0.,z+.077),(.108,2*B+.146,.048),'786451')
        stamp(m)
        for y in (-5.95,4.881,6.853):
            for row,z in enumerate((7.392,10.528)):
                pane(m,y,z,1.268 if y>0 else 1.996,1.941,rng.randrange(16),rng)
                if (row+y)<.0 or y<6.:
                    with m.at((.069,0.,0.),90.):
                        ac(m,y,z-1.442,.84,rng)
                    m.pipe('Metal',[(.138,y+.572,z-1.223),(.189,y+.715,z-1.211),(.204,y+.814,z-.927),(.044,y+.866,z-.885)],.028,AL,8)
        for y in (-7.787,-3.915,3.428,7.873):
            h=level(-D,-y)
            t=.32 if y<0 else .336
            m.pipe('Metal',[(.0,y,H+.18),(.26,y,H+.18),(t,y,H-.133),(t,y,h+.366),(t+.132,y,h+.166)],.066 if y<0 else .046,'878079',10)
            for z in np.arange(h+.581,H,1.563):
                detail(m,(t,y,z),(t,y,z+.084),'695848',.077,n=10)
                m.box('Metal',(t*.51,y,z),(.337,.041,.044),'565253')
        for j,z in enumerate((4.492,4.545,4.613,4.683)):
            supports=[-8.229,-5.26,-2.148,1.709,4.336,7.85]
            for y0,y1 in zip(supports,supports[1:]):
                m.box('Metal',(.163,y0,4.573),(.269,.06,.44),BROWN)
                q=arr([(.261+.013*j,lerp(y0,y1,t),z-(.076+j*.016)*sin(pi*t)) for t in np.linspace(0.,1.,21)])
                m.pipe('Rubber',q,.012,IRON,6)
        m.box('PaleStone',(.142,-6.09,2.666),(.291,2.721,2.992),'ccbc9f')
        for i in range(7):
            m.box('Cement',(.294,-6.09,1.372+.404*i),(.007,2.721,.009),'81786a')
        m.bevel('EnamelPaint',(.337,-6.119,3.464),(.083,1.671,.366),.031,NAVY)
        tiny(m,'صندوق پست',vec(.383,-6.119,3.474),1.413,.245,YELLOW,k=823,mat='Sign')
        for y in (-6.93,-5.304):
            m.disc('Metal',(.384,y,3.477),.019,AL,X,12)
        m.box('Metal',(.482,-6.103,4.228),(.923,3.119,.092),'4e4e49')
        m.box('Light',(.732,-6.101,4.162),(.163,2.041,.041),'ffdea8')
    item(m,scene,261.)
    scene.light(world((-D-.971,6.109,3.832)),'ffdeac',43.,4.21)
    scene.light(world((-D-2.04,.916,7.904)),'ffdaab',117.,6.312)
    block(scene,(-D-.106,6.047,0.),(.209,1.868),0.)
def letterbox(scene):
    # Rounded yellow enamel on a steel pedestal, two drops. Box location and
    # slot are also used by interactions, with no duplicate world coordinates.
    m=Mesh('Hava')
    m.bevel('Cement',Z*.021,(.567,.973,.128),.036,'958a7a',steps=2)
    m.bevel('Metal',Z*.113,(.461,.851,.09),.022,NAVY,steps=2)
    m.bevel('EnamelPaint',Z*.369,(.344,.607,.504),.044,'203970',steps=3)
    m.bevel('Rubber',Z*.578,(.502,.849,.09),.026,'303846')
    m.bevel('EnamelPaint',Z*1.092,(.599,1.053,1.024),.097,YELLOW,steps=6)
    m.bevel('Rubber',Z*1.557,(.611,1.076,.047),.013,BROWN,steps=2)
    m.bevel('EnamelPaint',Z*1.595,(.624,1.099,.061),.026,YELLOW,steps=3)
    for y in (-.239,.239):
        # The slot sits at 1.37 metres.
        m.bevel('Metal',(.312,y,1.363),(.038,.433,.106),.014,'826442',steps=2)
        m.box('Solid',(.333,y,1.356),(.007,.398,.061),'1c1713')
        m.bevel('Metal',(.368,y,1.418),(.114,.451,.025),.009,'b4aba0',(0.,-11.,.0))
        label='شهرستان' if y<0 else 'تهران'
        tiny(m,label,vec(.304,y,1.247),.386,.089,INK,k=793,mat='Solid')
    m.bevel('Metal',(.308,0.,.913),(.036,.823,.488),.014,'8d550f')
    m.bevel('EnamelPaint',(.323,0.,.913),(.024,.814,.478),.011,'f9b416')
    for y in (-.409,.409):
        for z in (.771,1.052):
            detail(m,vec(.336,y,z-.038),vec(.336,y,z+.038),AL,.017)
    emblem(m,.338,.927,.168,True)
    m.disc('Metal',(.343,-.335,.91),.027,'61574a',X,n=15)
    m.box('Solid',(.345,-.335,.907),(.006,.004,.027),'241301')
    for k in (-1.,1.):
        with m.at((0.,k*.526,1.014),k*90.):
            m.rect('Namak',(.002,.0,.0),.438,.291,'ffffff',(1.,0.,-1.,1.))
            tiny(m,'تجریش',vec(.006,.0,-.224),.398,.107,INK,k=629)
    scene.tris+=m.save()
    scene.place(m.name,boxWorld,theta,maxD=115.)
    scene.block(boxWorld,(.391,.551),theta)
    scene.light(boxWorld+rot(theta)@vec(.456,.0,1.521),'ffda9f',2.31,1.324)
    (data/'Letter.tsv').write_text(fmt([*boxWorld,theta])+'\n')
def build():
    scene=Layout('Airmail')
    sidewall(scene);letterbox(scene);scene.save()
    path=data/'districts.txt'
    ids=path.read_text(encoding='utf8').split()
    if scene.tag not in ids:path.write_text('\n'.join(ids+[scene.tag])+'\n',encoding='utf8')
if __name__=='__main__':build()
