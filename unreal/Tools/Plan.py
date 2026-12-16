"""Orthographic engineering plot of the local X/Y projection. One square = 10 m."""
from Route import *
from collections import Counter
d=json.loads((art/'Map/StreetPlan.json').read_text(encoding='utf8'))
NOD={int(k):basis@(ecef(*v)-origin) for k,v in d['nodes'].items()}
def Way(line):return arr([NOD[v] for v in line])
from PIL import Image,ImageDraw,ImageFont
from shapely.geometry import Polygon
def line_xy(ids):return arr([NOD[int(i)] for i in ids])
def diagram(file,shape=(1484,1100),m=4.55,centerXY=(5.,0.)):
    canvas=Image.new('RGB',shape,'#172831')
    draw=ImageDraw.Draw(canvas)
    def xy_(x,y,*z):return (shape[0]/2+(y-centerXY[1])*m,shape[1]/2-(x-centerXY[0])*m)
    def path(pts):return [xy_(*v) for v in pts]
    def text(p,t,c='#e5f5fb',sz=13):
        draw.text(p,str(t),c,font=ImageFont.truetype('arial.ttf',sz))
    for a in range(-800,500,10):
        color='#568190' if a==0 else '#365865' if a%50==0 else '#253943'
        draw.line([xy_(a,-850),xy_(a,500)],color,1)
        draw.line([xy_(-800,a),xy_(800,a)],color,1)
        if not a%20:
            text((3,xy_(a,0)[1]),a)
            text((xy_(0,a)[0],1),a)
    for key,ids,t in d['ways']:
        q=line_xy(ids)
        if 'building' in t:draw.polygon(path(q),fill='#937c62' if t.get('name') else '#605e58',outline='#c0b8a4')
        elif 'landuse' in t:draw.polygon(path(q),outline='#68cea3',width=2)
    for key,ids,t in d['ways']:
        q=line_xy(ids)
        if 'highway' in t:
            width={'primary':7,'secondary':6,'tertiary':5,'residential':2,'service':1}.get(t['highway'],.5)
            draw.line(path(q),'#95afbc' if width>1 else '#558fa7',int(m*width))
        elif 'waterway' in t:draw.line(path(q),'#1ddae0',3)
    for o,c in [(0,'#ffbc4b'),(4.82,'#f49c47'),(-4.6,'#cc7e46'),(11,'#eb7665')]:
        draw.line(path(xy_at(at,o)),c,2)
    for s in np.arange(0,L,10):
        p=xy_( *xy_at(s));text(p,round(s),sz=14)
    for k,t in d['points']:
        px,py=xy_(*NOD[k])
        if 'shop' in t or 'public_transport' in t:draw.ellipse((px-2,py-2,px+2,py+2),'#f0ea14')
    text((25,shape[1]-26),'X north / Y east  ·  © OpenStreetMap contributors  ·  ODbL  ·  openstreetmap.org/copyright')
    canvas.save(file)
if __name__=='__main__':
    diagram(root/'_work'/'blueprint.png',centerXY=(-4.,19.))
    diagram(root/'_work'/'blueprint2.png',m=2.23,centerXY=(-33.,7.))
