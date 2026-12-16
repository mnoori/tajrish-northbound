"""Tehran basin and Tochal from Copernicus GLO-30. The road is an independent authored surface."""
from Route import *
import urllib.request
from scipy.ndimage import map_coordinates
from PIL import Image
tile='Copernicus_DSM_COG_10_N35_00_E051_00_DEM'
file=art/'Map'/(tile+'.tif')
url='https://copernicus-dem-30m.s3.amazonaws.com/'+tile+'/'+tile+'.tif'
if not file.exists():
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'TajrishStudio/1.0 (OfflineGameDevelopment)'})) as r:
        file.write_bytes(r.read())
dem=np.asarray(Image.open(file));assert dem.shape==(3600,3600)
# Ellipsoidal offsets on the tangent plane, followed by curvature correction. Mesh registration is approximate.
mE=(basis@(ecef(lat0,lon0+1/3600)-origin))[1]
mN=(basis@(ecef(lat0+1/3600,lon0)-origin))[0]
def sample_terrain(x,y):
    j=(36-lat0)*3600-x/mN
    i=(lon0-51)*3600+y/mE
    return map_coordinates(dem,np.stack([j,i]),order=1,mode='nearest')
ref=float(sample_terrain(arr([0]),arr([0]))[0])
def snow_pack(x,y,h):
    # Slope and curvature in m/m and inverse metres. A normal computed in polar
    # grid coordinates collapses into the centre. Sample the measured raster
    # orthogonally instead, preserving cross-slope channels near the skyline.
    D=32.
    e=sample_terrain(x,y+D);w=sample_terrain(x,y-D)
    n=sample_terrain(x+D,y);s=sample_terrain(x-D,y)
    normal=unit(np.stack([(s-n)/(2*D),(w-e)/(2*D),np.ones_like(h)],axis=-1))
    steep=np.sqrt(np.clip(1.-normal[...,2]**2,0.,1.))
    bowl=np.clip((n+s+e+w-4.*h)/17.,-1.2,1.2)
    # Project the same sun used by City.cpp across the actual height field.
    # At these ranges the cascaded shadow map has already terminated.
    az=radians(-76.5);elev=tan(radians(17.8))
    max_delta=np.full(h.shape,-2.)
    for d in np.geomspace(45.,6490.,34):
        occluder=sample_terrain(x+d*cos(az),y+d*sin(az))
        max_delta=np.maximum(max_delta,(occluder-h-2.5)/d-elev)
    shadow=smooth((.054-max_delta)/.115)
    # Sheltered gullies hold snow where warm southern faces have lost it.
    wind=normal[...,0]*.78+normal[...,1]*.34
    snowline=3078.-214.*wind+431.*(steep-.41)-281.*bowl
    snowline+=38.*np.sin(.005*x-.0049*y)+23.*np.cos(.029*y+.013*x)
    coverage=np.clip(.55+(h-snowline)/435.,.0,1.)
    coverage*=1.-smooth((steep-.55)/.335)
    # Pack three slow terrain terms; fine snow breakup is evaluated per pixel.
    ochre=np.clip(.548+np.sin(.011*x+.007*y+.027*h)*.098-.22*steep+.093*bowl,.0,1.)
    sky=np.clip(.806-.24*bowl-.18*steep,.425,1.)
    pack=np.stack([coverage,shadow,sky],axis=-1)
    linear=np.where(pack<.0031308,12.92*pack,1.055*np.power(pack,1./2.4)-.055)
    shade=np.concatenate([linear,ochre[...,None]],axis=-1)
    return normal,shade*255.
def mountains(scene):
    for sector in range(6):
        m=Mesh('Alborz%d'%sector,scene)
        # Preserve the crest every ~18 m at Tochal, at ~8 km. Recede in
        # progressively longer steps beyond the mountains that occlude the far terrain.
        density=517 if sector==0 else 353 if sector in [1,5] else 145
        angle=np.linspace((sector-.5)*tau/6,(sector+.5)*tau/6,density)
        if sector in [0,1,5]:
            r=np.r_[np.linspace(580.,2500.,68,endpoint=False),np.linspace(2500.,9200.,309,endpoint=False),np.linspace(9200.,19500.,81)]
        else:r=np.linspace(580.,19500.,122)
        axis,theta=np.meshgrid(r,angle,indexing='ij')
        x,y=np.cos(theta)*axis,np.sin(theta)*axis-167.
        h=sample_terrain(x,y)
        z=h-ref-(x*x+y*y)/(2*6371000)
        z=np.minimum(z,2500)
        # The inner apron overlaps the fitted city tile. Keep a buried lip,
        # then meet its outer elevation and the distant block datum.
        edge=np.minimum(np.minimum(x+815.,948.-x),np.minimum(y+1162.,893.-y))
        z-=10.6*(1.-smooth((axis-2670.)/1360.))+36.*smooth((edge-74.)/240.)
        from FerdowsRegion import buried
        z=buried(np.stack([x,y],axis=-1),z,8.2)
        z[0]-=240
        p=np.stack([x,y,z],axis=-1)
        normal,shade=snow_pack(x,y,h)
        # Correct normals at the far side of the inner skirt.
        blend=smooth((axis-625.)/380.)[...,None]
        normal=unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1))*(1.-blend)+normal*blend)
        m.grid('Mountain',p,shade,uv=np.stack([y+x*.204,x-z*.618],axis=-1)/463.,n=normal,flip=True)
        m.bake(flags=3)
    print('DEM datum at origin',ref,'m')
def hillsides(scene):
    from Above import build_above
    build_above(scene)
def build():
    scene=Layout('Horizon')
    mountains(scene);hillsides(scene);scene.save()
    (art/'Map'/'Dem.json').write_text(json.dumps(dict(source=url,md5=hashlib.md5(file.read_bytes()).hexdigest(),datum=ref,spacing=[mN,mE],credit='produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.'),ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':build()
