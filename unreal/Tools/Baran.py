"""Geometry and mechanical acceptance test for the sedan's laminated glass.
Slope frame (u, v) = across to passenger, up towards roof. Millimetre clearances.
"""
from Form import *
slope=unit(vec(-.606,0.,.521))
normal=np.cross(Y,slope)
heel=vec(.946,0,.872)
hinges=[-.061,.657]
def pos(u,v,w=0.):return heel+u*Y+v*slope+w*normal

def windscreen():
    m=Mesh('Parabris')
    dims=arr([[-.787,0],[.787,0],[.644,.799],[-.644,.799]])
    m.raw('Shabnam',[pos(*v) for v in dims],[[0,1,2],[0,2,3]],'ffffff',
          n=np.broadcast_to(-normal,(4,3)),uv=dims,flip=True)
    return m.save()
def arm(m):
    # Coordinates run outwards along the arm. All bearings share the same normal.
    def point(du,dv=0.,dn=0.):return -du*Y+dv*slope+dn*normal
    def cylinder(a,b,r,t,n=10,mat='Rubber',cap=True):
        m.tube(mat,point(*a),point(*b),r,t,n,caps=cap)
    def slab(t,p,s,c,r=.0):
        with m.at(point(*p),np.column_stack((-Y,slope,-normal))):
            if r:m.bevel(t,O,s,r,c)
            else:m.box(t,O,s,c)
    jet='171918';line='262926'
    cylinder((0.,0.,-.019),(0.,0.,.031),.015,jet,18)
    cylinder((0.,0.,.028),(0.,0.,.034),.0083,'585854',6,'Metal')
    slab('Rubber',(.044,0.,.023),(.112,.022,.018),line,.0056)
    slab('Metal',(.202,.0,.023),(.267,.011,.006),line,.002)
    slab('Rubber',(.367,0,.023),(.089,.0171,.014),jet,.0057)
    cylinder((.372,-.009,.017),(.372,.009,.017),.0041,'676963',9,'Metal')
    # Spring steel spine presses a replaceable lip against the sloping pane.
    slab('Rubber',(.379,0,.0033),(.546,.0038,.0062),'141515')
    slab('Rubber',(.379,0,.0087),(.548,.0109,.005),line,.0021)
    for side in (-1,1):
        cylinder((.379,.0,.019),(.379+.228*side,0.,.011),.0043,line,8,'Metal')
        slab('Metal',(.379+.232*side,.0,.011),(.024,.0117,.0064),'383832')
        slab('Rubber',(.379+.269*side,0.,.009),(.015,.012,.009),jet,.0027)
    return m.save()

def brush_test():
    # Every point stays between the rails. The sweep reaches the driver's
    # eye line, parks above the heater sill, and leaves the A pillars intact.
    angles=np.deg2rad(np.linspace(4.,84.5,481))
    rs=np.linspace(.106,.652,351)
    u=-np.cos(angles[:,None])*rs
    v=np.sin(angles[:,None])*rs
    margin=min(np.min(.787-(.787-.644)*v/.799-abs(u+d)) for d in hinges)
    assert margin>.023 and v.min()>.006 and v.max()<.75
    target=(1.151-.872)/slope[2]
    miss=np.min(np.hypot(u+hinges[0]+.364,v-target))
    assert miss<.002
    # Bound the arm envelopes at all angles, including the extra pivot cap.
    gap=hinges[1]-hinges[0]-.654-.015
    assert gap>.042
    print('Brush gap >= %.1f mm, clear of pillars by %.1f mm, centre sightline within %.1f mm'%(gap*1000,margin*1000,miss*1000))

def field(name,label,count,radius,below,above):
    # Each particle is one tiny unlit quad. Its four corners have the same
    # rest centre via their UV offset. The shader wraps in world coordinates.
    prng=np.random.default_rng(1542+count)
    seed=prng.uniform([0.,0.,0.],[1.,1.,1.],(count,3))
    centres=seed*arr([2*radius,2*radius,above+below])-arr([radius,radius,below])
    uv=arr([[0.,0.],[1.,0.],[1.,1.],[0.,1.]])
    pad=np.column_stack(((uv-.5)*.012,np.zeros(4)))
    v=centres[:,None,:]+pad
    f=(np.arange(count)*4)[:,None]+arr([0,1,2,0,2,3])
    t=prng.integers(1,255,(count,1,4),dtype='u1')
    c=np.broadcast_to(t,(count,4,4)).copy()
    m=Mesh(name)
    m.raw(label,v.reshape(-1,3),f.ravel(),c.reshape(-1,4),n=np.broadcast_to(Z,(count*4,3)),
          uv=np.broadcast_to(uv,(count,4,2)).reshape(-1,2))
    return m.save()
def build():
    brush_test()
    print('Baran',windscreen(),arm(Mesh('Rafteh')),field('Baran','Baarish',12652,17.,6.,10.),
          field('Katreh','Chak',2860,9.5,1.,1.))
if __name__=='__main__':build()
