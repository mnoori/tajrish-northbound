"""Parks and civic furniture inside the mapped Tajrish perimeter.
X points north, Y east. Dimensions are artistic placements over the road survey.
"""
from Route import *
from Hoz import pool
from shapely.geometry import Point, box as rectPoly
import shapely
C=vec(3.22,41.80,.121)
treeStation=vec(-11.79,1.76,.112)
perimeter=Polygon(xy_at(at[:-1],-inner(at[:-1])-.207))
land=perimeter.intersection(rectPoly(-28,-15,36,100))
def skin(m,area,z,mat,col,sz=1.,yaw=0):
    # Cut a walk surface into watertight triangles and map continuous paving in metres.
    triangles=shapely.get_parts(shapely.constrained_delaunay_triangles(area))
    if not len(triangles):return
    p=shapely.get_coordinates(triangles).reshape(-1,4,2)[:,:3,:].reshape(-1,2)
    v=np.c_[p,height(p[:,1])+z]
    f=np.arange(len(v)).reshape(-1,3)
    rev=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])[:,2]<0
    f[rev]=f[rev][:,::-1]
    m.raw(mat,v,f,col,Z,(v@rot(yaw))[:,:2]/sz)
def plan(scene):
    m=Mesh('KhorshidGarden',scene)
    center=Point(*C[:2])
    court=center.buffer(11.51,quad_segs=40)
    border=land.buffer(-1.51)
    # Four traditional garden walks and two diagonal routes to the crossings.
    lineA=LineString([(-20,41.96),(-2,41.84),(27.8,41.64)]).buffer(2.98)
    lineB=LineString([(-5.34,4.46),(1.48,18.11),C[:2],(.57,83.8)]).buffer(1.91)
    lineC=LineString([(-20.,14.93),C[:2],(23.42,62.06)]).buffer(1.27)
    lineD=LineString([(21.8,17.76),C[:2],(-19.06,62.52)]).buffer(1.27)
    path=shapely.unary_union([lineA,lineB,lineC,lineD,court]).intersection(land)
    # Cut a slightly sloping deck into the long axis.
    yard=land.difference(path.buffer(.17))
    turf=yard.intersection(border)
    skin(m,land,.099,'Pavers','f5e4d0',2.63)
    skin(m,path.buffer(.171).intersection(land),.107,'Stone','96a3a0',1.45)
    skin(m,path,.116,'Pavers','fff3de',2.2,34.)
    skin(m,turf,.117,'Soil','cdff9a',2.7)
    # Grey granite promenade. Concentric bands have mitred jointing and real circles.
    for r0,r1,mat,col in [(0.,11.49,'Stone','f2e4ca'),(11.15,11.39,'Stone','887971'),(10.87,11.08,'Glaze',W),
                            (10.64,10.81,'Stone','958a7c'),(7.78,7.95,'Stone','736759'),(7.43,7.71,'Glaze',W),(6.3,7.28,'Stone','c6b196')]:
        z=.119 if r0==0 else .122
        if not r0:skin(m,court,z,mat,col,2.07)
        else:
            d=ring(256)
            # U increases with angle, V points inward.
            m.grid(mat,C[:]*vec(1,1,0)+Z*z+np.stack([d*r1,d*r0]),col,
                texgrid(np.linspace(0,round(tau*r1/(.61 if mat=='Glaze' else 1.9)),257),[.57,.18]),n=Z)
    for i in range(64):
        a=tau*i/64
        p=C+polar(a,9.32,.002)
        with m.at(p,degrees(a)):
            m.box('Stone',O,(2.69,.023,.002),'938875')
            if not i%4:
                m.box('Stone',O,(.684,.684,.003),'857963',45.)
                m.rect('Glaze',Z*.002,.632,.632,W,right=unit(X+Y),up=unit(Y-X))
                for j in (-1,1):m.box('Metal',X*j*.63+Z*.003,(.174,.174,.002),'b28f5c',45.)
    m.bake(flags=3)
    return turf,path
def howz(scene):
    m,water=pool()
    m.bake(scene,p=C,flags=2,maxD=220)
    water.bake(scene,p=C,flags=3,maxD=171)
    # Tight circular collision made up of short oriented arcs and an inaccessible core.
    for i in range(32):
        a=i*tau/32
        scene.block(C+polar(a,5.814),(.494,.625),degrees(a))
    scene.block(C,(4.41,4.41))
    for a in samples(6)[:-1]:scene.light(C+polar(a,4.09,1.06),'a7f1ff',89,4.8)
    scene.light(C+2.26*Z,'ffeea1',142.,6.82)
def furniture(scene):
    from Chenar import ironwood,wire,chair
    scene.tris+=ironwood().save()+wire().save()+chair().save()
    scene.place('AtashTree',treeStation,32.,1.042,maxD=243.,flags=2)
    scene.block(treeStation,(.762,.762),32.)
    for a in samples(3)[:-1]:
        scene.light(treeStation+polar(a,1.44,2.41),'ffb76c',32.,4.9)
    # Leave the main approach and the crossing mouths open.
    for start,end in [(1068.,1090.),(1098.,1108.),(1132.,1148.),(1154.,1175.),(1183.,1192.),(1203.,1234.),(1247.,1266.),(1273.,1301.),(0.,8.)]:
        N=round(dist(np.diff(xy_at(np.linspace(start,end,31),-5.27),axis=0)).sum()/1.57)
        d=np.linspace(start,end,N+1)
        for a,b in zip(d,d[1:]):
            u,v=pos(a,-5.268,.119,True),pos(b,-5.268,.119,True)
            p=.5*(u+v)
            h=degrees(atan2(v[1]-u[1],v[0]-u[0]))
            scene.place('MeydanRail',p,h,(dist(v-u)/1.568,1.,1.),maxD=137.)
            scene.block(p,(dist(v-u)/2,.052),h)
    for azimuth in (22.,67.,116.,149.,204.,250.,295.,330.):
        a=radians(azimuth)
        seat=C+polar(a,10.384)
        scene.place('SeatMahalle',seat,azimuth+90.,maxD=116.)
        scene.block(seat,(1.04,.32),azimuth+90.)
def build():
    scene=Layout('Square')
    turf,path=plan(scene)
    howz(scene)
    from Parterre import plant
    plant(scene,turf,C)
    furniture(scene)
    scene.save()
if __name__=='__main__':build()
