"""Typeset Persian with HarfBuzz and convert the shaped outlines into segments for metal or enamel signmaking."""
from Form import *
from functools import lru_cache
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
import uharfbuzz as hb
import re
import shapely as geo
import mapbox_earcut as tess
class Engraving(BasePen):
    def __init__(self,glyphs,origin,detail):
        super().__init__(glyphs)
        self.origin=origin
        self.areas=[]
        self.path=[]
        self.t=np.linspace(0.,1.,detail+1)[1:,None]
    def _moveTo(self,p):
        self._closePath()
        self.path=[arr(p)]
    def _lineTo(self,p):self.path.append(arr(p))
    def _qCurveToOne(self,p,q):
        t=self.t
        self.path.extend((1.-t)**2*self.path[-1]+2.*t*(1.-t)*p+t*t*q)
    def _curveToOne(self,p,q,r):
        t=self.t
        self.path.extend((1.-t)**3*self.path[-1]+3.*t*(1.-t)**2*p+3.*t*t*(1.-t)*q+t**3*r)
    def _closePath(self):
        if len(self.path)>=3:
            poly=geo.Polygon(arr(self.path)+self.origin).buffer(0.)
            if not poly.is_empty:self.areas.append(poly)
        self.path=[]
    def _endPath(self):self._closePath()
@lru_cache(12)
def face(tag,weight):
    path=next((art/'Fonts').glob(tag+'*.ttf'))
    tt=TTFont(path)
    glyphs=tt.getGlyphSet(location={'wght':weight})
    f=hb.Font(hb.Face(path.read_bytes()))
    f.set_variations({'wght':weight})
    return tt,glyphs,f
@lru_cache(399)
def stencil(line,style='NotoNastaliqUrdu',weight=571,detail=5,dilate=.0):
    tt,fonts,f=face(style,weight)
    buf=hb.Buffer()
    latin=line.isascii() and any(c.isalpha() for c in line)
    # HarfBuzz shapes a directional run. Keep embedded decimal runs in
    # reading order when this single-style stencil is laid out right to left.
    if not line.isascii() and not line.replace(':','').isdigit():
        line=re.sub(r'\d+(?:[٫٬:/]\d+)*',lambda match: match.group(0)[::-1],line)
    buf.add_str(line)
    buf.direction='ltr' if line.replace(':','').isdigit() or latin else 'rtl'
    buf.script='Latn' if latin else 'Arab'
    buf.language='en' if latin else 'fa'
    hb.shape(f,buf)
    origin=np.zeros(2)
    shapes=[]
    for info,off in zip(buf.glyph_infos,buf.glyph_positions):
        if info.codepoint==0:raise ValueError('Missing glyph '+line)
        pen=Engraving(fonts,origin+vec(off.x_offset,off.y_offset),detail)
        key=tt.getGlyphName(info.codepoint)
        fonts[key].draw(pen)
        pen._closePath()
        if pen.areas:
            poly=geo.symmetric_difference_all(pen.areas)
            if not poly.is_empty:shapes.append(poly)
        origin+=vec(off.x_advance,off.y_advance)
    glyph=geo.unary_union(shapes).simplify(1.08)
    if dilate:glyph=glyph.buffer(dilate,quad_segs=3).simplify(1.47)
    low=np.array(glyph.bounds[:2]);high=np.array(glyph.bounds[2:])
    dim=np.maximum(1.,high-low)
    def norm(x):return (x-(high+low)*.5)/dim[0]
    geometry=[]
    for poly in geo.get_parts(glyph):
        if poly.geom_type!='Polygon' or poly.area<6.:continue
        rings=[norm(arr(j.coords)[:-1,:]) for j in [poly.exterior,*poly.interiors] if len(j.coords)>3]
        if not rings:continue
        q=np.vstack(rings)
        f0=tess.triangulate_float64(q,np.cumsum([len(i) for i in rings],dtype='uint32')).reshape(-1,3)
        if len(f0):geometry.append((q,f0,rings))
    return dim[1]/dim[0],geometry
def script(m,line,p,width,height,col='e9cf84',right=-Y,up=Z,mat='Metal',depth=.0,style='NotoNastaliqUrdu',weight=571,detail=5,stroke=.0,wall='745c3c'):
    aspect,polys=stencil(line,style,weight,detail,stroke)
    p=arr(p);right=arr(right);up=arr(up)
    normal=unit(np.cross(up,right))
    w=min(width,height/aspect)
    u=right*w;v=up*w
    def point(q):return p+q[:,0,None]*u+q[:,1,None]*v
    for q,f,rings in polys:
        positions=point(q)
        face=f[:,::-1]
        m.raw(mat,positions,face,col,n=normal,uv=q)
        if depth>0.:
            for loop in rings:
                edge=point(np.vstack([loop,loop[0]]))
                m.grid('Metal',[edge-depth*normal,edge],wall)
if __name__=='__main__':
    for item in ['به عشق مادرم','شمیرون','تجریش','یا علی']:
        ratio,letters=stencil(item)
        print(item,round(ratio,3),len(letters),sum(len(f) for _,f,_ in letters))
