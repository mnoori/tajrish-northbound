"""Sun-touched drops from the fountain. The geometry is an octahedron in local space.
Two paths share one material. Free drops scatter, shard-like swallows form the upper halo.
"""
from Form import *
def light():
    r=seed('1405.20.17')
    m=Mesh('RisingDew')
    f=arr([(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)]).astype(int)
    for j in range(1493):
        phase=r.random()
        u=r.random()
        ray=r.random()
        case=0 if j<1125 else 1
        V=vec(r.uniform(.0,.996),r.uniform(.0,.999))
        size=.007+.027*(r.random()**2)
        tall=size*r.uniform(1.16,2.71)
        if case==1:size*=1.324
        P=arr([size*X,size*Y,-size*X,-size*Y,tall*Z,-tall*Z])
        orientation=rot(r.uniform(-180,180),r.uniform(-51,51),r.uniform(-46,46))
        P=P@orientation.T
        # Encoding stores initial formation, hue and carrier phase.
        m.raw('Firefly',P,f,vec(round(255*phase),round(255*u),round(255*ray),case*255),unit(P),np.tile(V,(6,1)))
    print(m.name,m.save())
if __name__=='__main__':light()
