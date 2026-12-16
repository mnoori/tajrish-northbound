"""Local axes for the museum. Positive x follows the public pedestrian path
382276323 from Valiasr. All inputs are metres. A single grade is shared by
the analytic ground, trees, foot grid, fountains and the actors' walk routes.
"""
from FerdowsRegion import *
from Signsmith import script
from shapely.ops import unary_union
from shapely.affinity import affine_transform
yaw0=degrees(atan2(museum_axis[1],museum_axis[0]))
P0=np.r_[museum_walk[0],.0]
G=rot(yaw0)
facade=191.1
siteZ=float(grade(gardenxy(facade,0)))
def elev(x,y):
    return grade(gardenxy(x,y))
def local(x,y,z=.0):
    xx,yy,zz=np.broadcast_arrays(x,y,z)
    return np.stack([xx,yy,elev(xx,yy)+zz],axis=-1)
def pt(x,y,z=.0):
    return local(x,y,z)@G.T+P0
def surface(x,y,z=.0):return vec(x,y,siteZ+z)
def ground_frame(x,y):
    A=unit(local(x+.02,y)-local(x-.02,y));B=unit(local(x,y+.02)-local(x,y-.02))
    norm=unit(np.cross(A,B))
    return np.column_stack([A,np.cross(norm,A),norm])
def move(scene,name,x,y,z=.0,heading=.0,scale=1.,maxD=148.,flags=0):
    scene.place(name,pt(x,y,z),yaw0+heading,scale,maxD=maxD,flags=flags)
def physical(scene,x,y,hx,hy,heading=0.):
    scene.block(pt(x,y),(hx,hy),yaw0+heading)
def xy_local(p):
    return (np.asarray(p)[...,:2]-P0[:2])@G[:2,:2]
def lane_edge(y,d=10.):
    # Newton update. Axial projection derivative is positive near the threshold.
    v=13.1+.606*arr(y)+(d-10.)/.85
    for _ in range(4):
        s,t=project(gardenxy(v,y))
        v+=(d-t)/(right(s)@museum_axis)
    return v
def geo_to_local(p):
    x,y=P0[:2]
    return affine_transform(p,[*G[:2,0],*G[:2,1],-G[:2,0]@P0[:2],-G[:2,1]@P0[:2]])
def to_scene(p):
    return affine_transform(p,[*G[0,:2],*G[1,:2],*P0[:2]])
# A terrace laid flat from x=146 through the stair foot.
def writewalk(name,coords,step=1.68):
    v=arr(coords)
    pieces=[]
    for p,q in zip(v[:-1],v[1:]):
        u=np.linspace(.0,1.,ceil(dist(p-q)/step),endpoint=False)
        pieces.extend(p+np.outer(u,q-p))
    pieces.append(v[-1])
    samples=arr(pieces)
    P=pt(*samples.T)
    if 'Tour' not in name:P[:,2]+=extra_height(*samples.T)
    (data/(name+'.walk')).write_text('\n'.join(fmt(row) for row in P)+'\n')
    print(name,len(samples),'marks',round(cumulative(P)[-1],3),'m')
    return samples
def writecams(name,places):
    out=[]
    for x,y,h,angle,tilt,lens,*glow in places:
        q=pt(x,y,h)
        out.append(fmt([*q,yaw0+angle,tilt,lens,glow[0] if glow else .0,'XYZ']))
    (data/(name+'.cameras')).write_text('\n'.join(out)+'\n')
# Axial profile for the paired stair, in metres, based on the silhouette.
rise=.1675
tread=.29
return_tread=.314
lower_count=14
turn_count=8
upper_count=4
landing=.07
stair_start=landing-lower_count*tread
cross_start=6.68
cross_stop=cross_start-return_tread*turn_count
upper_start=1.327
second=upper_start+tread*upper_count
half=9.347
landZ=lower_count*rise
porchZ=landZ+turn_count*rise
terraceZ=porchZ+upper_count*rise
garden_low=[(31.5,55.97,.678),(62.04,88.23,.678),(94.4,118.1,.678),(126.7,147.89,.566),(151.45,170.71,.472)]
basin_center=173.873
basin_radius=2.15
def extra_height(x,y):
    x=arr(x)-facade;w=abs(arr(y))
    lower=np.clip((x-stair_start)/tread+.47,.0,lower_count)*rise
    turn=landZ+np.clip((cross_start-w)/return_tread+.47,.0,turn_count)*rise
    final=porchZ+np.clip((x-upper_start)/tread+.47,.0,upper_count)*rise
    up=np.where(x>second-.031,terraceZ,np.where(w<cross_stop,final,turn))
    stair=np.where((x<landing)&(w>=cross_start),lower,up)
    return np.where((x>landing-.002)|((w>=cross_start)&(w<=half)&(x>=stair_start-.12)),stair,.0)
def stairs_area():
    return unary_union([rect(facade+stair_start-.24,y-.5*(half-cross_start)+.284,facade+second-.312,y+.5*(half-cross_start)-.284)for y in [-(cross_start+half)*.5,(cross_start+half)*.5]]+
        [rect(facade+landing+.275,-half+.421,facade+second-.309,half-.421),
         rect(facade+landing+.338,-cross_stop+.296,facade+second+.776,cross_stop-.296),
         rect(facade+second+.311,-8.37,facade+5.161,8.37)])
