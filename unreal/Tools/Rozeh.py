"""Street joining the shopping arcades to the square."""
from Tekiyeh import *
from Terminal import stalls
from shapely.ops import unary_union
def spot(p,offset=0.):
    return np.r_[p[:2],float(P.grade(arr(p)[:2]))+offset]
def wing(scene,rng):
    m=Mesh('BazaarTowers',scene)
    # Recessed secondary portal on the right. Two smaller arches once echoed these in the plaza.
    with m.at(P.pos(.413,4.521),P.az+180.):
        m.box('Ochre',(-1.732,0.,2.692),(3.921,3.513,6.821),honey,uvs=1.43)
        m.box('Ochre',(-4.275,0.,3.401),(2.431,3.511,8.014),'c7956b',uvs=1.544)
        m.box('PaleStone',(-1.663,0.,6.127),(4.369,3.615,.167),'bfb393')
        arch(m,(.271,0.,-.291),2.336,5.763,'d4b88b')
        m.box('Shutter',(.342,0.,1.323),(.064,2.199,3.384),'967963')
        band(m,(.39,.0,3.228),2.203,.384,0)
        for s in [-1,1]:
            m.box('Ochre',(.268,s*1.444,2.737),(.911,.38,6.581),honey,uvs=1.62)
            for z in [.381,.514,3.336,5.448,5.856]:
                m.box('PaleStone',(.319,s*1.444,z),(.922,.55,.141),'c9ac87')
        m.box('Ochre',(-2.331,-1.883,3.082),(6.033,.291,7.011),honey,uvs=1.55)
        m.box('PaleStone',(-2.36,-1.871,6.521),(6.18,.441,.18),'e2cea8')
        m.box('Metal',(-1.311,-1.813,6.534),(.061,.067,5.06),'3c4642')
        scene.block(m.point([-.237,0.,.0]),(.92,1.762),P.az)
    for j in [140,141,142,143,144,145,146,150,170,171,172,173,174]:
        poly=outline(595218000+j)
        # Carve away behind the inner row of shops and leave the passage open.
        poly=poly.difference(P.plot(box2(.017,-3.126,21.7,2.88)))
        pts=arr(outline(595218000+j).exterior.coords)
        zr=float(np.median(altitude(*pts.T)))
        h=zr+{143:7.837,144:6.106,145:5.686,146:7.121,150:8.011,174:7.241}.get(j,rng.uniform(5.71,7.571))
        c=rng.choice(['f3debf','ceaf86','eaac7a','e8b888','efcea6'])
        for part in shapely.get_parts(poly):
            if part.area<1.4:continue
            wallRim(m,part,h,zr-3.9,'Ochre',c,.719)
            stoneband(m,part,h,.231,.173,'dfc99f')
            wallRim(m,part,h+.635,h,'Ochre',tone(c,1.032),.764)
            stoneband(m,part,h+.666,.133,.087,'d9caba')
            if part.area>67.54 and j not in [146,144]:
                roof_set(m,part,h+.7,rng)
        if j in [140,141,142,173]:continue
        a,b=pts[:2]
        if j==143:b=lerp(a,b,.751)
        if j==174:b=lerp(a,b,.443)
        w,yaw=facing(a,b);count=max(1,round(w/4.521))
        for k in range(count):
            p=spot(lerp(a,b,(k+.5)/count))
            sz=w/count
            with m.at(p,yaw):
                style={143:1,144:12,145:18,146:2,150:19,170:3,171:4,172:9,174:15}[j]+3*k
                merch(m,sz,style,rng)
                scene.block(m.point([.442,0.,0.]),(1.063,sz*.49),yaw)
                scene.light(m.point([1.733,.42,2.381]),'ffd99d',54.,3.512)
                if h-p[2]>5.791:
                    cols=max(1,int(sz/1.301))
                    extent=h-p[2]-4.849
                    for i in range(cols):
                        y=sz*((i+.5)/cols-.5)
                        q=vec(.047,y,4.531+.5*extent)
                        m.box('Timber',q,(.244,.89*sz/cols,extent-.061),'684d39')
                        m.box('DarkGlass',q+X*.118,(.198,.82*sz/cols,extent-.208),rng.choice(['41444b','5c665d','765440']))
                        for z in [-.368,.363]:
                            m.box('Timber',q+X*.213+Z*(z*extent),(.095,.841*sz/cols,.061),'85583d')
                        if (j+i+k)%4==0:
                            with m.at(q+.296*X-.39*Z,90):ac(m,.0,.13,.939,rng)
                else:band(m,(.081,.0,4.744),sz,.603,3)
                for d in [-.481,.481]:
                    m.box('PaleStone',(.207,sz*d,4.893),(.441,.128,1.615),honey)
                # Protective bollards. Canted fluorescent shades and a service run across the sill.
                m.tube('Metal',(.254,-sz*.5,h-p[2]-.19),(.254,sz*.5,h-p[2]-.19),.036,'524634',6)
                if j not in (143,174):
                    scene.resident(spot(m.point([2.131,-.513,.0])),yaw+174.+rng.uniform(-34,41))
                    if (j+k)%3==1:
                        loc=spot(m.point([2.481,0.,.0]))
                        scene.place('Besat%02d'%rng.choice([0,2,3,6]),loc,yaw,maxD=96.)
                        scene.block(loc+rot(yaw)@vec(.171,0.,0.),(.837,1.436),yaw)
                        scene.actors[-1]=fmt([*spot(m.point([1.719,-.244,0.])),yaw+17])
    with m.at(P.pos(-1.584,-6.01),-73.):
        m.box('EnamelPaint',vec(.033,0.,7.316),(.291,5.184,1.003),'245a5e')
        channel(m,'سرای فیروزه',vec(.227,.0,7.29),4.543,.779,'f6dcae',brass,.039,'Sign')
        for s in [-1,1]:
            m.box('Metal',(-.58,s*2.041,7.186),(1.44,.11,.164),'73564c')
    # Narrow service courtyard and upper-level shops fill the return toward Ghaem.
    for j in [131,132,133,134,135,136,137,138,139,147,148,149,184]:
        home=outline(595218000+j)
        lo=float(altitude(*home.centroid.coords[0]))
        h=lo+rng.uniform(5.813,10.244)
        wallRim(m,home,h,lo-2.71,'Ochre',rng.choice(['c8966f','d4c3ab','e5b293','c09774']),.446)
        stoneband(m,home,h,.128,.241,'d1c7ab')
        if home.area>69:roof_set(m,home,h+.132,rng)
    m.bake(flags=2,maxD=296.)
def shade(scene,rng):
    m=Mesh('BazaarParvis',scene)
    poly=outline(595218169)
    precinct(scene,'WardSaye',poly,1,rng,[0,1],hue='f8e3ba',key=9,hero=True)
    for p in [(-89.04,82.61,.631),(-94.117,79.97,.674),(-103.67,78.829,.582),(-109.655,77.672,.912),
               (-119.986,75.153,.874),(-134.113,72.484,.835),(-156.733,69.37,.986),(-162.913,72.638,.711),
               (-106.187,92.994,.545),(-96.34,94.66,.646),(-82.831,98.97,.811),
               (-85.163,75.478,.523),(-82.233,69.952,.738)]:
        v=spot(p)
        s=p[2]
        scene.place('Chenar%02d'%rng.randrange(8),v,rng.uniform(0,360),s,maxD=296.)
        scene.place('TreeBase',v,rng.randrange(4)*90.,s=s*1.31,maxD=137.)
        scene.block(v,(.421,.39))
    for x,y,a,n,t in [(-87.073,82.525,53,7,6),(-99.216,82.318,82,2,2),(-106.442,81.24,79,0,7),(-110.318,79.921,83,7,3),
                          (-114.837,78.783,63,1,6),(-122.311,84.768,-28,2,5),(-130.778,83.96,-53,0,5),
                          (-135.727,83.,-51,4,7),(-141.311,79.003,-58,7,3),(-101.,93.918,-66,4,1),(-94.101,95.733,-66,6,2)]:
        v=spot([x,y])
        scene.place('Besat%02d'%n,v,a,maxD=111.)
        scene.block(v+rot(a)@vec(.224,0,0),(.776,1.44),a)
        scene.place('Saayeh%d'%t,v-rot(a)@vec(.379,0,0),a+rng.uniform(-10,10),rng.uniform(.914,.998),maxD=160.)
        scene.resident(spot(v-rot(a)@vec(1.13,-.26,0.)),a+16)
        if rng.random()>.18:scene.resident(spot(v+rot(a)@vec(1.59,.757,0.)),a+189)
    for x,y,yaw in [(-74.364,95.112,33),(-79.361,91.658,162),(-83.671,88.166,-4),(-84.773,87.636,52),(-94.139,88.079,193),
                      (-99.86,90.641,147),(-103.922,85.379,-13),(-104.138,86.431,-92),(-109.023,89.565,39),(-116.231,84.96,117),
                      (-115.557,87.83,52),(-120.371,88.423,135),(-124.72,83.427,44),(-119.722,80.71,-133),(-133.269,79.749,89),
                      (-138.373,79.124,121),(-145.651,76.734,118),(-151.769,79.67,-119)]:
        scene.resident(spot([x,y]),yaw)
    for index,(x,y,b,d) in enumerate([(-84.182,82.827,-91.51,98.437),(-102.348,81.414,-105.039,97.424),(-118.718,74.93,-113.818,94.11),
                                        (-130.731,75.686,-135.487,89.863),(-147.335,73.781,-148.718,83.293)]):
        p=spot([x,y]);q=spot([b,d])
        m.tube('Metal',p,p+Z*6.448,.075,'424947',n=8)
        m.tube('Metal',p,p+Z*.76,.149,'3e403e',n=10)
        m.tube('Metal',q,q+Z*6.761,.073,'444742',n=8)
        m.tube('Metal',p+Z*6.431,p+Z*6.911,.049,brass,n=8)
        scene.block(p,(.15,.15))
        if index!=2:festoon(m,p+Z*6.313,q+Z*6.568,1.38,rng,index in [1,3])
    # A lower set of flowering hedges flanks the sloping approach.
    for a,b in [((-84.629,78.38),(-94.462,77.261)),((-102.917,77.41),(-116.884,75.343)),((-124.79,73.098),(-133.18,71.452)),((-138.948,73.118),(-160.61,68.629))]:
        curb(m,a,b,scene,.83,.573,False,True)
        for p in np.linspace(a,b,ceil(dist(arr(a)-arr(b))/.919)):
            scene.place('Shrub%d'%rng.randrange(3),spot(p,.519),rng.randrange(360),(.679,.61,.731),maxD=119.)
    m.bake(flags=2,maxD=275.)
def build():
    scene=Layout('Rozeh')
    wing(scene,seed('shops on the way to the hall'))
    shade(scene,seed('archway shade'))
    scene.save()
if __name__=='__main__':build()
