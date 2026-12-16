"""Sampling the same analytic street geometry as the rendered scene for the playable pavement.
Height in millimetres, 12.5 cm pitch in XY. Exclusions outside the playable boundary.
The central road keeps its continuous camber, curbs and station coordinates.
"""
from District import *
import MarketPlan, JoubPlan
from Civil import side_base,bridges
from shapely.geometry import MultiPolygon
from shapely.ops import unary_union
Pitch=8
X0=-185;Y0=-73;X1=118;Y1=162
def boundary():
    outdoor=[
        # Temporary market, Darband crossing and mapped park.
        Polygon([(-23,-30),(-43,-28),(-59.,-18.),(-61.,6.),(-64.2,37.),(-69.,53.),(-81.,76.),(-83.,83.),(-79.,89.),(-65.,97.),(-50.,98.),(-28.,97.),(-8.,83.),(-9.,-17.)]),
        # West footway past the corner letterboxes to the arts centre. Polygon
        # extends into both foundations so their surveyed walls cut the boundary.
        Polygon([(-18.,-19.),(-20.,-52.),(-41.,-51.),(-44.,-43.),(-60.,-43.),
                 (-79.,-48.),(-91.8,-46.),(-92.4,-29.),(-66.,-17.),(-53.,-13.),(-39.,-7.)]),
        # East connection, Jafari split, upper garden.
        Polygon([(-27.,96.),(-7.,118.),(12.,111.),(28.,109.),(51.,84.),(49.,63.),(31.,51.),(-29.,59.)]),
        # Taxi court, covered stops, arc toward Maleki and Valiasr.
        Polygon([(15.,5.),(34.,-7.),(41.,-7.),(62.,-8.),(75.,8.),(79.,40.),(62.,54.),(49.,68.),(19.,65.)])]
    from RiverPlan import river_walking
    outdoor.append(river_walking())
    outdoor.append(JoubPlan.river_walking())
    outdoor.append(MarketPlan.getarea())
    outdoor.append(Polygon([(-13.,83.),(-4.,102.),(12.,111.),(22.,119.),(21.,126.),(-7.,128.),(-11.,141.),
                           (-29.,150.),(-59.,143.),(-61.,126.),(-69.,114.),(-78.,95.),(-77.,87.),(-47.,88.)]))
    homes=unary_union([Polygon(v).buffer(.26) for i,(v,tags) in ways.items() if len(v)>=4 and 'building' in tags
                         and np.min(v[:,0])<X1 and np.max(v[:,0])>X0 and np.min(v[:,1])<Y1 and np.max(v[:,1])>Y0 and i not in (595218152,595218157,595218185)])
    import ShopPlan as shop
    area=unary_union(outdoor).difference(homes).union(shop.walkable).buffer(0)
    return area.difference(JoubPlan.landscaping().buffer(.274)).difference(JoubPlan.channel_area(.322))
def build():
    import ShopPlan as shop
    area=boundary();roads=masks()
    shapely.prepare(area);shapely.prepare(roads)
    W=(X1-X0)*Pitch;H=(Y1-Y0)*Pitch
    ground=np.full((H,W),-32768,dtype='<i2')
    for i in range(0,H,96):
        p=texgrid(np.arange(W)/Pitch+X0,np.arange(i,min(i+96,H))/Pitch+Y0)
        x,y=np.moveaxis(p,-1,0)
        sel=shapely.contains_xy(area,x,y)
        q=p[sel]
        if not len(q):continue
        d=near.query(q)[0]
        crop=shapely.contains_xy(roads.buffer(.19),q[:,0],q[:,1])
        z=altitude(q[:,0],q[:,1])
        # Side roads are lowered across the primary paving. Beyond the paving they sit 42mm under the kerb.
        off=np.where(crop,.128*smooth((d-4.74)/1.72)-.051,lerp(side_base,.119,smooth((d-12.5)/1.2)))
        result=MarketPlan.update_height(q,z+off)
        if y.max()>=-19. and y.min()<=32.:
            apron=shapely.contains_xy(JoubPlan.parking(),q[:,0],q[:,1])
            result[apron]=z[apron]+.137
        if y.max()>=36. and y.min()<=67.:result=JoubPlan.update_height(q,result)
        if y.max()>=-23. and y.min()<=-6.:
            result=shop.heights(q,result)
        ground[i:min(i+96,H),:][sel]=np.rint(result*1000.).astype(np.int16)
    target=data/'pavement.bin'
    target.write_bytes(struct.pack('<IiiIII',0x35574a54,X0,Y0,Pitch,W,H)+ground.tobytes())
    print('Outdoor',round(area.area),'m2. Footing',W,H,round(target.stat().st_size/1048576,2),'MiB')
if __name__=='__main__':build()
