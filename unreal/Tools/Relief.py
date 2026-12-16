"""Channeled enamel Persian and Latin lettering. All contours converted to 3D, including counters."""
from Form import *
from Letters import shape,Vazi,Man
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles,get_parts,get_coordinates,orient_polygons
class Curve(BasePen):
    def __init__(self,gs):
        super().__init__(gs)
        self.stroke=[]
        self.pieces=[]
    def _moveTo(self,p):self.stroke=[p]
    def _lineTo(self,p):self.stroke.append(p)
    def _qCurveToOne(self,p1,p2):
        t=np.array([.2,.4,.6,.8,1.])[:,None]
        p0=arr(self.stroke[-1])
        self.stroke.extend((1.-t)**2*p0+2.*(1.-t)*t*p1+t*t*p2)
    def _curveToOne(self,p1,p2,p3):
        t=np.linspace(.125,1.,8)[:,None]
        p0=arr(self.stroke[-1])
        self.stroke.extend((1.-t)**3*p0+3*(1.-t)**2*t*p1+3*(1.-t)*t*t*p2+t**3*p3)
    def _closePath(self):
        if len(self.stroke)>2:self.pieces.append(arr(self.stroke))
        self.stroke=[]
    def _endPath(self):self._closePath()
@lru_cache(None)
def family(fa,w):
    f=TTFont(Vazi if fa else Man)
    gs=f.getGlyphSet(location={'wght':w})
    return gs,f.getBestCmap()
@lru_cache(512)
def glyph(ch,fa,w):
    gs,cmap=family(fa,w)
    name=cmap.get(ord(ch))
    if name is None:
        if ch in ('\u200c','\u200d'):return None,0.
        raise ValueError((ch,hex(ord(ch))))
    g=gs[name]
    p=Curve(gs)
    g.draw(p)
    obj=Polygon()
    for v in p.pieces:
        path=Polygon(v).buffer(0)
        if not path.is_empty:obj=obj.symmetric_difference(path)
    return obj,g.width
@lru_cache(512)
def vectors(text,fa=True,w=830,gap=0):
    from shapely.affinity import translate
    pieces=[]
    adv=0.
    for i,ch in enumerate(shape(text) if fa else text):
        p,width=glyph(ch,fa,w)
        if p is not None and not p.is_empty:
            pieces.append(translate(p,xoff=adv))
        adv+=width+gap
    return orient_polygons(unary_union(pieces).simplify(2.8,preserve_topology=True))
def channel(m,text,p,width,height,face='fff6dd',wall='c2a36e',depth=.065,light='Light',fa=True,w=820,spacing=0):
    """Local front toward +X. Glyphs advance to viewer's right along -Y."""
    v=vectors(text,fa,w,spacing)
    x1,y1,x2,y2=v.bounds
    k=min(width/(x2-x1),height/(y2-y1))
    center=vec(.5*(x1+x2),.5*(y1+y2))
    def convert(t,h):
        r=(t-center)*k
        return p+np.c_[np.full(len(t),h),-r[:,0],r[:,1]]
    tris=get_coordinates(get_parts(constrained_delaunay_triangles(v)))
    pos=convert(tris.reshape(-1,4,2)[:,:3,:].reshape(-1,2),depth)
    f=np.arange(len(pos)).reshape(-1,3)
    neg=np.cross(pos[f[:,1]]-pos[f[:,0]],pos[f[:,2]]-pos[f[:,0]])[:,0]<0.
    f[neg]=f[neg][:,::-1]
    m.raw(light,pos,f,face,X,uv=pos[:,1:]*.8)
    if depth<=0.:return
    for poly in get_parts(v):
        for ring in [poly.exterior,*poly.interiors]:
            pos=convert(arr(ring.coords),0.)
            edge=pos+depth*X
            n=unit(np.cross(X,np.diff(pos,axis=0)))
            pts=np.stack([pos[:-1],edge[:-1],edge[1:],pos[1:]],axis=1)
            f=qq[None,:,:]+np.arange(len(pts))[:,None,None]*4
            m.raw('Metal',pts,f,wall,np.repeat(n,4,axis=0))
if __name__=='__main__':
    for word in ['گل و گیاه','بازار تجریش','تهران','تاکسی','بهار','زعفران','امامزاده صالح','آفتاب دوم']:
        m=Mesh()
        channel(m,word,vec(.01,0,1.5),4.12,.54)
        print(word,sum(len(f) for k,v,f in m.flat()))
