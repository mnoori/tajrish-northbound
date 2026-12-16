"""A skyline model, not a surveyed monument interior.
Three OSM footprints set the dome and tower axes. A meridian in metres controls
the ceramic repeats. Archive references informed the color, silhouette and drum.
"""
from West import *
gold='f5b941';cobalt='1a4377';white='f6e6c5'
def center_of(oid):
    center=Polygon(ways[oid][0]).centroid
    return vec(center.x,center.y)
def enamel(m,meridian,repeats,segments=120,hue='fffaff',material='Mosaic'):
    profile=arr(meridian)
    l=cumulative(profile)
    strip=CubicSpline(l,profile,bc_type='natural')
    s=np.linspace(.0,l[-1],len(l)*4)
    z,r=strip(s).T
    a=ring(segments)
    nR,nZ=unit(strip(s,1)).T
    p=a[None,:,:]*r[:,None,None]+z[:,None,None]*Z
    normal=a[None,:,:]*nR[:,None,None]-Z*nZ[:,None,None]
    uv=texgrid(np.linspace(0.,repeats,segments+1),.999-s/l[-1]*.998)
    m.grid(material,p,hue,uv,unit(normal))
def circ(m,z,r,h,mat,c,n=64):
    m.tube(mat,Z*z,Z*(z+h),r,c,n,caps=True)
def finial(m,p,h):
    with m.at(p,0,h):
        m.tube('Metal',-Z*.05,Z*1.061,.027,gold,10,r2=.018)
        for t,r in [(.019,.183),(.215,.147),(.472,.103),(.641,.079),(.762,.049),(.894,.046)]:
            m.ball('Metal',Z*t,(r,r,r*.993),gold,n=16,v=9)
            m.hoop('Metal',Z*t,r,.013,'ffe095',Z,n=18)
        m.ball('White',Z*.967,.029,'ffdb85',n=7)
def dome(m,p):
    with m.at(p):
        # The widest ring is 8.02m. Sixteen arched windows, a recessed frieze and a glazed return.
        circ(m,18.73,8.621,1.726,'PaleStone','d1c7b7')
        circ(m,20.21,7.70,.53,'Metal','b4884e')
        circ(m,20.67,7.217,4.87,'Glaze','8ed6d8')
        for i in range(16):
            with m.at(O,i*22.5+9.34):
                arch(m,vec(7.223,0.,20.933),1.792,3.69,'efe5be',True)
                m.box('Metal',(7.326,0.,21.111),(.094,1.81,.134),'c49354')
                for b in [0,1]:
                    t=21.84+b*1.35
                    for rot0 in [0,45]:
                        m.box('Metal',(7.341,0.,t),(.096,.811,.811),'ebcb8f',(0.,0.,rot0))
                        m.box('DarkGlass',(7.376,0.,t),(.046,.643,.643),cobalt,(0.,0.,rot0))
                    m.hoop('Metal',(7.395,0.,t),.495,.045,'ffe0ac',X,n=8,sides=4)
        circ(m,24.844,7.435,.931,'Glaze','ffe6a7')
        for z in [24.795,25.758]:
            m.hoop('Metal',Z*z,7.414,.074,'e2ba76',n=92)
        enamel(m,[(25.77,7.336),(26.42,7.608),(27.551,7.916),(28.401,8.009),(29.2,8.013),
                  (30.231,7.854),(31.214,7.547),(32.04,7.141),(33.112,6.413),(34.106,5.612),
                  (35.113,4.539),(35.918,3.496),(36.813,2.055),(37.307,.94),(37.427,.19)],10,140)
        circ(m,37.331,.72,.217,'Metal',gold,n=34)
        finial(m,Z*37.491,2.361)
        for a in [3,95,174,269]:
            with m.at(O,a):
                m.pipe('Metal',[(7.355,0,25.735),(7.749,0,26.59),(7.961,0,27.7),(8.139,0,28.474),(8.099,0,29.61),(7.666,0,31.),(7.157,0,32.16),(5.903,0,33.861),(4.521,0,35.232),(2.85,0,36.444),(1.207,0,37.26),(.174,0,37.544)],.024,'ba9c5f',n=5)
def minaret(m,p):
    with m.at(p):
        circ(m,-.274,2.759,15.681,'Ochre','e0cbac',n=16)
        circ(m,15.225,2.682,1.04,'Glaze',white)
        enamel(m,[(16.17,2.275),(16.84,2.06),(20.761,1.983),(26.149,1.821)],7,77,hue='b6effe')
        circ(m,25.991,1.916,.389,'Glaze','ffd9a6')
        for i in range(4):
            z=26.34+.42*i;r=1.93+.29*i
            m.tube('Glaze',Z*z,Z*(z+.446),r,'92c1dd',n=24,r2=r+.334)
            m.hoop('Metal',Z*(z+.428),r+.29,.055,'c49e65',n=36)
        circ(m,27.984,3.211,.548,'Glaze','d2e4ea')
        circ(m,28.486,3.275,.11,'PaleStone','ddc798')
        for i in range(10):
            with m.at(O,i*36):
                m.box('PaleStone',(2.206,0,30.282),(.416,.37,3.703),white)
                m.box('Glaze',(2.451,0,30.182),(.144,.293,3.312),'bbd3d5')
                m.box('Metal',(2.171,0,31.784),(.694,.713,.346),'af8540')
                m.tube('Metal',(3.019,0,28.537),(3.019,0,29.629),.068,'bc995d',7)
                for yy in [-.15,.15]:m.box('PaleStone',(2.199,yy,28.810),(.53,.334,.491),white)
        m.hoop('Metal',Z*29.577,3.027,.074,'f6db9d',n=32)
        m.hoop('Metal',Z*29.126,3.027,.048,'dfb85c',n=32)
        for a in np.arange(0.,tau,.125):
            m.tube('Metal',polar(a,3.023,28.55),polar(a,3.023,29.612),.031,'9b7c46',n=5)
        circ(m,28.454,1.279,3.93,'Stucco','42555c')
        for z,r,c in [(31.962,3.096,'246678'),(32.136,3.426,'2a617a'),(32.31,3.199,'ffcf7c')]:
            circ(m,z,r,.23,'Metal',c,n=24)
        m.lathe('Metal',O,[(32.479,3.112),(32.821,2.731),(33.049,1.437),(33.28,1.243),(37.095,.826),(37.38,.466),(38.6,.116)],gold,n=32)
        for k in range(16):
            with m.at(O,22.5*k):
                m.pipe('Metal',[(2.888,0,32.686),(1.234,0,33.198),(.839,0,37.168),(.193,0,38.589)],.045,'fff2ac',n=6)
        finial(m,38.312*Z,1.593)
def calc(scene,rng):
    base=outline(704355333)
    center=center_of(467797859)
    h=float(altitude(*center))
    m=Mesh('Saleh',scene)
    wallRim(m,base,17.918+h,h-3.,'Ochre','e5d3ba',.49)
    stoneband(m,base,17.981+h,.46,.551,'c2b39d')
    stoneband(m,base,18.619+h,.34,1.24,'e1ebee','Glaze')
    stoneband(m,base,19.436+h,.671,.192,'d0b599')
    pts=arr(base.exterior.coords)
    for a,b in zip(pts,pts[1:]):
        w,r=facing(a,b)
        if w<5:continue
        n=max(1,int(w/5.92))
        with m.at(np.r_[.5*(a+b),h],r):
            for k in range(n):
                y=w*((k+.5)/n-.5)
                arch(m,vec(.041,y,.261),.77*w/n,8.413,'dbd4ba')
                arch(m,vec(.041,y,10.),.601*w/n,5.731,'e2c68c')
                m.box('Glaze',(.144,y+w/(2*n),8.29),(.465,.731,17.69),white)
    towers=[center_of(i) for i in (704355332,704355335)]
    dome(m,np.r_[center,h])
    for p in towers:
        minaret(m,np.r_[p,h])
    for a,b in [(towers[0],towers[1])]:
        for high in [29.81,28.4]:
            x=np.r_[a,h+high];y=np.r_[b,h+high]
            festoon(m,x,y,4.511,rng,False)
    aa,bb=towers
    w,angle=facing(aa,bb)
    v=unit(bb-aa)
    for d in [-1,1]:
        with m.at(np.r_[.5*(aa+bb)+v*5.21*d,h],angle+180.):
            m.box('Glaze',(-.651,0.,11.089),(3.112,2.811,22.482),white)
            m.box('Metal',(-.452,0.,22.418),(3.427,3.017,.267),gold)
            m.tube('Metal',Z*22.523,Z*25.471,.054,gold,n=7)
        stoneband(m,base,h+8.971,.351,.512,'a9bfd2','Glaze') if d>0 else None
    m.bake(flags=2,maxD=557.)

def build():
    scene=Layout('Saleh');rng=seed('Saleh')
    calc(scene,rng)
    precinct(scene,'WardGhaem',outline(438493679),3,rng,edges=[0,2,7,11,12,13],clad=1,key=17)
    poly=outline(438492071)
    z=float(altitude(-210,65))
    m=Mesh('WardHemmat',scene)
    wallRim(m,poly,z+13.71,z-6.,'Ochre','d6b289',.317)
    stoneband(m,poly,z+13.725,.491,.312,'d6bd9d')
    stoneband(m,poly,z+12.91,.231,.79,'d8eddf','Glaze')
    pts=arr(poly.exterior.coords)
    for k,(a,b) in enumerate(zip(pts,pts[1:])):
        w,r=facing(a,b)
        with m.at(np.r_[.5*(a+b),z],r):
            n=max(1,round(w/5.217))
            for j in range(n):
                y=w*((j+.5)/n-.5)
                arch(m,(.042,y,1.351),.67*w/n,9.841,'b0ada4')
    roof_set(m,poly,z+13.92,rng)
    m.bake(flags=2,maxD=382.)
    scene.save()
if __name__=='__main__':build()
