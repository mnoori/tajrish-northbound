"""Map the foot controller onto the paired stair and walks around the water.
Use precisely the same height source as the meshes, keeping stair walls solid.
"""
from OrchardSpace import *
sections=[(124.97,146.812),(152.04,169.067),(177.331,184.321)]
opening_profile=[(24.,7.99),(109.,7.99),(121.,11.561),(189.9,11.56),(190.663,10.21)]
def promenade_outline():
    y=np.linspace(-7.99,7.99,28)
    x=lane_edge(y,8.892)
    sides=arr(opening_profile)
    outline=Polygon(np.vstack([np.c_[x,y],sides,sides[::-1]*[1.,-1.]]))
    assert outline.is_valid
    return outline
def grounds():
    ax=promenade_outline()
    holes=[rect(u-.313,-v-.329,w+.313,v+.329) for u,w,v in garden_low]
    holes.extend([Point(basin_center,0).buffer(basin_radius+.313)])
    for sign in [-1.,1.]:
        for u,w in sections:
            holes.append(rect(u-.124,sign*2.756,w+.124,sign*10.368))
        holes.append(rect(facade+stair_start-.274,sign*(cross_start-.275),facade+landing,sign*(half+.293)))
    stairs=stairs_area().union(unary_union([rect(184.878,sign*(cross_start+.316),facade+landing+.53,sign*(half-.318))for sign in (-1.,1.)]))
    return (ax.difference(unary_union(holes)).union(stairs)).buffer(.0)
def routes(area):
    p=facade+(landing+second)/2.
    side=(cross_start+half)*.5
    def stairs(s):return [(186.,side*s),(p,side*s),(p,4.26*s),(p,.0)]
    axial=[(float(lane_edge(.0,8.432)),.0),(14.18,.16),(21.46,1.579),(28.24,2.124),(90.33,2.112),
           (118.433,2.42),(124.37,1.675),(166.51,1.659),(170.15,1.672),(171.525,2.5),(173.96,3.129),
           (177.18,1.617),(183.746,1.551),(186.58,2.327),(186.285,5.34)]
    trial=axial+stairs(1)+[(facade+4.193,.0)]+stairs(-1)[::-1]+[(186.25,-4.692),(184.331,-1.648),(178.51,-1.487)]
    path=writewalk('Ferdows',trial,2.05)
    q=np.array([v for v in path[2:] if not area.contains(Point(v))]);assert not len(q),q
    # A second loop is used by visitors and never traverses the mansion steps.
    half1=[(21.367,.0),(21.829,1.87),(23.751,3.619),(27.911,4.202),(61.452,4.11),(103.36,4.141),
           (115.73,3.317),(120.34,2.1),(123.7,1.711),(168.53,1.504),(170.881,1.836),(172.204,2.762),
           (174.,3.174),(175.607,2.967),(179.763,1.427),(182.812,1.338),(184.085,.0)]
    route=half1+[(x,-y) for x,y in half1[-2::-1]]
    writewalk('FerdowsTour',route,2.16)
    assert area.contains(LineString(route).buffer(.333))
    # A walk from the door to the lamp run with frequent review angles.
    writecams('Approach',[(11.3,.0,1.722,.0,1.3,77.),(22.61,-2.228,1.691,3.,.3,63.),(32.31,1.979,1.619,-2.,2.,59.),
              (49.68,-2.632,1.677,28.,1.,68.),(63.,.0,1.513,.0,2.,56.),(80.967,3.515,1.572,-3.,1.,62.),
              (101.84,2.431,1.7,-1.,2.,57.),(120.21,.0,1.703,.0,3.,57.),(130.292,-1.332,1.31,2.4,3.,49.),
              (152.41,1.449,1.719,-2.2,5.3,54.),(163.1,-1.841,1.695,4.3,9.,66.),(174.92,-4.156,1.562,16.,15.36,78.),
              (184.874,.035,1.626,-.4,10.,76.),(186.36,5.668,1.567,15.,8.,76.),(192.07,8.03,3.934,-89.,4.,73.),
              (195.41,.074,5.979,180.,-2.,65.)])
def build():
    land=grounds()
    assert land.is_valid
    routes(land)
    area=to_scene(land)
    shapely.prepare(area)
    x0,y0,x1,y1=area.bounds
    x0=floor(x0)-2;y0=floor(y0)-2
    pitch=12
    w=(ceil(x1)-x0+2)*pitch;h=(ceil(y1)-y0+2)*pitch
    dest=np.full((h,w),-32768,dtype='<i2')
    for i in range(0,h,64):
        p=texgrid(np.arange(w)/pitch+x0,np.arange(i,min(i+64,h))/pitch+y0)
        sel=shapely.contains_xy(area,*np.moveaxis(p,-1,0))
        q=p[sel]
        if len(q):
            x,y=xy_local(q).T
            dest[i:i+64][sel]=np.rint((grade(q)+extra_height(x,y))*1000.).astype('<i2')
    (data/'ferdows.bin').write_bytes(struct.pack('<IiiIII',0x35574a54,x0,y0,pitch,w,h)+dest.tobytes())
    print('Area',round(area.area,2),'m², pitch',1000./pitch,'mm',w,h)
if __name__=='__main__':build()
