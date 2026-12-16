"""A lower reach of Tajrish River. Survey trace, walking grades and terraces.
s runs upstream (higher head) to match the shader of the Darband reach.
"""
from District import *
from functools import lru_cache
from scipy.interpolate import PchipInterpolator
from shapely.ops import unary_union
from shapely.affinity import affine_transform
channel=np.vstack([ways[707084990][0][::-1],ways[36362215][0][-2::-1]])
metric=cumulative(channel)
reach=metric[-1]
riverCurve=PchipInterpolator(metric,channel,axis=0)
def ribbon(t,d=.0):
    tang=unit(riverCurve(t,1))
    return riverCurve(t)+arr(d)[...,None]*np.stack([-tang[...,1],tang[...,0]],axis=-1)
def width(t):
    return 2.365+.54*smooth((reach-arr(t)-3.)/12.)+.243*smooth((reach-arr(t)-54.)/17.)
def deck(t,d=.0):
    return atgrade(ribbon(t,d),.119)
def depth(t):
    t=arr(t)
    fall=np.array([.142,.173,.226,.173,.201,.141,.2,.174,.196,.171,.176,.19,.14,.181])
    steps=np.array([.047,.129,.174,.21,.28,.31,.368,.422,.5,.579,.638,.711,.813,.877])
    start=deck(0.)[2]-2.812
    end=deck(reach)[2]-1.973
    extra=sum(a*smooth((t-reach*s)/.889) for a,s in zip(fall,steps))
    return start+(end-start-sum(fall))*(t/reach)+extra
def boulder_grade(t,d):return np.r_[ribbon(t,d),depth(t)]
@lru_cache
def channel_area(extra=0.):
    s=np.linspace(0.,reach,233)
    d=width(s)+extra
    return Polygon(np.concatenate([ribbon(s,d),ribbon(s,-d)[::-1]])).buffer(.0)
# A shallow descent to the garden. Assign the whole elevation change to ten
# equal risers, with three landings. A separate level path follows the river.
top,base=ways[752324076][0][[0,-1]]
axis0=unit(base-top)
lateral=vec(-axis0[1],axis0[0])
total=dist(base-top)
def at(u,v=.0):
    return top+axis0*arr(u)[...,None]+lateral*arr(v)[...,None]
start=4.487;stop=total+.39
e1,e2=map(lambda u:atgrade(at(u),.119)[2],[start,stop])
jump=(e1-e2)/10
steps=arr([10.,10.38,10.76,21.19,21.57,21.95,22.33,33.196,33.576,33.956])
bounds=np.r_[start,steps,stop]
def tread(u):return e1-np.searchsorted(steps,u)*jump
def land(u,v=.0,z=.0):
    p=at(u,v);return np.concatenate([p,np.broadcast_to((arr(tread(u))+z)[...,None],(*p.shape[:-1],1))],axis=-1)
def shape(u,v,w,r):
    x=at(u,v)
    q=axis0*(w*.5);a=lateral*(r*.5)
    return Polygon([x+a+q,x+a-q,x-a-q,x-a+q])
stair=shape(.5*(start+stop),.0,stop-start,4.267)
def update_height(q,z):
    s=(q-top)@axis0
    d=(q-top)@lateral
    sel=(s>=start)&(s<=stop)&(abs(d)<2.174)
    z[sel]=tread(s[sel])
    return z
park=Polygon(ways[1086510324][0]).buffer(0.)
wood=Polygon(ways[1247128302][0]).buffer(0.)
lot=Polygon(ways[1247128301][0]).buffer(0.)
access=LineString([(-70.9,58.5),(-74.,49.),(-78.,42.),(-94.,14.),(-101.,-6.),(-105.,-16.8)])
# A shaded way from the terminal stairs to the Persian garden and the market,
# plus short cross-connections to the bank on either side of the culvert.
paths=[
    [tuple(base),(-116.6,38.99),(-125.,37.),(-145.,31.),(-172.,25.)],
    [(-78.,56.),(-79.,54.),(-88.,46.),(-99.,25.),(-109.,7.),(-117.,-6.)],
    [(-96.4,51.57),(-92.8,46.2),(-85.,40.)],
    [(-105.,43.),(-104.,52.),(-97.7,62.),(-90.,70.6),(-85.6,74.9)],
    [(-118.62,18.84),(-111.,30.),(-116.6,38.99),(-132.,62.),(-133.8,69.),(-128.,75.)],
    [(-115.,-6.),(-133.,7.),(-154.,9.),(-173.,19.),(-172.,38.),(-158.,49.),(-133.8,69.)],
    [(-88.,31.),(-81.,28.),(-72.,32.),(-65.,33.)]]
def beds():
    return [LineString(a).buffer(1.883) for a in paths]
@lru_cache
def landscaping():
    import MarketPlan
    preserve=unary_union([*beds(),lot.buffer(.439),channel_area(2.911),stair.buffer(.378),access.buffer(1.859),MarketPlan.fill().buffer(1.4)])
    green=park.buffer(-.353).union(wood.buffer(-.392))
    # Tree lawns along both banks and terraces.
    envelope=Polygon([(-73.,48.),(-76.,66.),(-94.,73.),(-117.,71.),(-143.,45.),(-133.,2.),(-113.,-12.),
        (-106.,-9.),(-87.,27.),(-67.2,36.)])
    green=green.union(envelope).difference(masks().buffer(.593)).difference(preserve)
    site=green.buffer(-.711).buffer(.711)
    plots=[a for a in shapely.get_parts(site) if a.area>3.]
    return unary_union(plots)
@lru_cache
def parking():
    p=lot.buffer(-.23).union(box2(-72.,-4.,-61.,5.5)).union(box2(-70.,19.,-59.,24.))
    return p.difference(masks().buffer(.14))
@lru_cache
def outside():
    return Polygon([(-55.,-26.),(-92.,-32.),(-133.,-28.),(-151.,-16.),(-158.,-6.),(-173.,0.),(-188.,23.),(-195.,47.),
                    (-165.,64.),(-134.,79.),(-104.,85.),(-82.,73.),(-72.,82.),(-52.,80.),(-44.,27.)])
@lru_cache
def river_walking():
    foot=unary_union([channel_area(4.91),stair.buffer(3.11),access.buffer(2.72),*beds()])
    # No travel inside the mouth of the underground reach.
    paths0=foot.difference(channel_area(.24))
    lot0=lot.buffer(.221)
    # limit the public park to the paths or their planted margins.
    p=unary_union([paths0,lot0,LineString([(-99.,-20.),(-93.,-23.),(-76.,-29.)]).buffer(3.4),
       Polygon([(-54.,-23.),(-88.,-25.),(-106.,-13.),(-95.,12.),(-83.,37.),(-82.,53.),(-92.,74.),(-77.,81.),(-42.,56.)])])
    return p.difference(channel_area(.311)).intersection(outside().buffer(-1.15)).intersection(box2(-181.,-50.,-42.,91.))
if __name__=='__main__':
    t=np.linspace(.0,reach,1001)
    for d in [-1,0,1]:
        dz=deck(t,d*width(t))[:,2]-depth(t)
        print('Bank',d,round(dz.min(),3),round(dz.max(),3))
    print('Reach',reach,'slope',np.gradient(depth(t),t).min(),np.gradient(depth(t),t).max(),'river type',ways[160464554][1])
    print('Flight',total,'rise',jump,top,base)
    print('Access',river_walking().area,'park',park.area,'forest',wood.area,'lot',lot.area)
