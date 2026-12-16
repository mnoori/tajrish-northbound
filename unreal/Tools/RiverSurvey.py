"""Working drawings in metric east/north to compare Tajrish park with the December 1405 publication."""
from District import *
from shapely.affinity import rotate
from PIL import Image,ImageDraw
def limits():
    return Polygon(ways[204884540][0])
def paths(distance):
    return shapely.unary_union([LineString(ways[k][0]).buffer(distance) for k in (208990226,595218156,595218158,595218159,595218160,595218162)])
def block(row,clear=.0):
    x,y,w,d,r=map(float,row.split());return rotate(box2(x-w-clear,y-d-clear,x+w+clear,y+d+clear),r)
def parts(rad=1.497,lip=.493):
    park=limits().buffer(-lip)
    area=park.difference(paths(rad)).difference(masks().buffer(.6))
    for row in (data/'Terminal.obstacles').read_text().splitlines()[:29]:
        area=area.difference(block(row,.71))
    return area.buffer(-.71).buffer(.71)
def info(area):
    print('Total',round(area.area,1),'m2, patches')
    for k,item in enumerate(shapely.get_parts(area)):
        if item.area>2:print(k,round(item.area,2),tuple(round(x,2) for x in item.bounds))
def draw(area,plot=None,name='SouthSurvey'):
    N=6; W=182;H=157;x0=-185;y0=-60
    im=Image.new('RGB',(W*N,H*N),'#37373a');d=ImageDraw.Draw(im)
    def pos(x,y):return (round((y-y0)*N),round((H-x+x0)*N))
    patch=box2(x0,y0,x0+H,y0+W)
    def shape(poly,col,out=None):
        for part in shapely.get_parts(poly.intersection(patch)):
            if part.geom_type=='Polygon' and not part.is_empty:d.polygon([pos(x,y) for x,y in part.exterior.coords],col,out)
    grid=np.fromfile(data/'pavement.bin','<i2',offset=24).reshape(235*8,303*8)
    north,east=np.nonzero(grid[(y0+73)*8:(y0+W+73)*8,(x0+185)*8:(x0+H+185)*8]>-32768)
    d.point(list(zip(north.tolist(),(H*N-east).tolist())),'#bdb8ac')
    shape(masks(),'#566472')
    shape(limits(),None,'#ffffff')
    shape(paths(.23),'#5582c9')
    shape(area,'#647e3e','#b9c881')
    for tag in ('Shared','DriveSouth'):
        for row in (data/(tag+'.obstacles')).read_text().splitlines():
            if not row.strip():continue
            x,y,a,b,r=map(float,row.split())
            s=a+b
            if x<x0-s or x>x0+H+s or y<y0-s or y>y0+W+s:continue
            shape(block(row),'#632d21','#bb5c44')
    if plot:
        for col,o in plot:shape(o,col,'white')
    for x in range(-180,-20,10):
        for y in range(-50,120,10):
            a,b=pos(x,y)
            if x==-30 or y==-50:d.text((a-7,b),str(y if x==-30 else x),'white')
            d.line((a-4,b,a+4,b),'#eeeadd');d.line((a,b-4,a,b+4),'#eeeadd')
    im.save(root/'_work'/(name+'.png'))
def scope():
    import MarketPlan
    series=[('cyan',LineString(ways[k][0]).buffer(3.2)) for k in (36362215,707084990)]+[('#538c55',Polygon(ways[k][0]).buffer(-.41)) for k in [1086510324,1247128302]]+[('#788998',Polygon(ways[1247128301][0])),('orange',LineString(ways[752324076][0]).buffer(1.33)),('purple',MarketPlan.getarea().buffer(-.3))]
    draw(parts(),series,'JoubScope')
if __name__=='__main__':scope()
if False:
    for a in [.94,1.1,1.25,1.4,1.497]:print('R',a,parts(a).area)
    area=parts();info(area);draw(area)
