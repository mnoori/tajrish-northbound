"""Walkable corner and entry datum. Geometric source for the game, baker and route test."""
from District import *
front=arr([(4.092,-16.315),(6.672,-15.11)])
center=front.mean(axis=0);span=dist(front[1]-front[0])
north=(front[1]-front[0])/span
out=vec(-north[1],north[0])
local_axes=np.stack((out,-north),axis=1)
angle=degrees(atan2(out[1],out[0]))
sill=atgrade(center,.106)
floor=sill[2]+.254
def world(xy):return center+arr(xy)@local_axes.T
def flatten(xy):return (arr(xy)-center)@local_axes
def at(x,y,z=0.):return np.r_[world([x,y]),floor+z]
# Depth is negative. The bay abuts the photography shop and the carpet stall.
J=flatten([3.419,-20.4445]);K=flatten([11.092,-20.067])
bay=arr([(.0,1.42376),J,[-4.21,2.681],[-7.676,2.681],[-7.676,-1.462],[-6.932,-1.462],K,[.0,-1.42376]])
plan=Polygon(bay)
porch=Polygon([(-1.4,-.95),(-1.4,.95),(.92,.95),(1.18,3.69),(3.416,5.07),(6.97,4.529),(7.93,.713),(6.17,-1.483),(2.068,-3.387),(.37,-3.412),(.29,-1.05)])
walkable=Polygon(world(plan.union(porch).exterior.coords))
def exclude_parlour(poly):
    return poly.difference(Polygon(world(bay)).buffer(.17,join_style='mitre'))
def heights(points,surface):
    # The chamber sits completely inside the exterior grid scan. The two low
    # steps have their own measured treads, continuously sampled at runtime.
    q=flatten(points)
    x,y=q.T
    seat=shapely.contains_xy(plan,x,y)|((np.abs(y)<1.29)&(x<.458)&(x>-.35))
    return np.where(seat,np.where(x<.271,floor,sill[2]+.13),surface)
# Door leaves are expressed in the same hinge frame. The rail and stile
# centre spacing is authoritative for both collision and animation.
pivot=.5*span-.5
entrance=at(3.071,-.252,-.277)
inside=at(-3.584,.191)
shopkeeper=at(-6.5,.274)
def export():
    rows=[list(sill)+[angle,span,pivot,floor],list(shopkeeper),list(inside)]
    (data/'Corner.tsv').write_text(''.join(fmt(r)+'\n' for r in rows))
    waypoints=[(5.151,-.648),(4.,-.643),(3.274,-.491),(2.38,0.),(.931,.0),(.333,.0),(.011,.0),(-.931,.0),
         (-1.44,.133),(-2.504,.101),(-3.78,.122),(-4.41,.09),(-4.343,.993),(-3.08,1.041),
         (-2.84,.61),(-1.521,.1),(-.715,0.),(.83,.0),(2.1,.026),(3.001,-.197),(4.083,-.812),(5.151,-.648)]
    route=np.array([at(x,y) for x,y in waypoints])
    route[:,2]=heights(route[:,:2],altitude(*route[:,:2].T)+.119)
    (data/'Nastaran.walk').write_text(''.join(fmt(r)+'\n' for r in route))
    assert plan.is_valid and walkable.is_valid and Polygon(world(bay)).contains(Point(*shopkeeper[:2]))
    print('Shop floor',floor,'area',plan.area,'hinges',2*pivot,'threshold',angle,'arrive',entrance,flush=True)
if __name__=='__main__':export()
