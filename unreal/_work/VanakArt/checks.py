"""Assembly, pocket, elevation, lateral and signal-data checks for this layer."""
from plaza import *
from grade import streets
from mobile import CARS,unpack
from device_check import unpacked
import gzip

def parcels(w):
    old=[(f[0],p) for f,p in w.sites]
    line=LineString(CENTER+arr(w.report['westCenterlineXY'])).buffer(3.698)
    issues=[]
    for row in w.scene.lines:
        f=row.split();name=f[0];q=arr(f[1:3])
        body=footprint(f)
        if body is None:continue
        for n,other in old:
            if not other.intersects(body):continue
            area=other.intersection(body).area
            if area<.2:continue
            issues.append([name,n,'overlap',round(float(area),3),np.round(q-CENTER,2).tolist()])
        if w.safe.distance(body)<.06:
            issues.append([name,'safety buffer',round(float(w.safe.distance(body)),3),np.round(q-CENTER,2).tolist()])
        if name not in CARS and body.intersects(line):
            issues.append([name,'west lane',round(float(body.intersection(line).area),3),np.round(q-CENTER,2).tolist()])
        old.append((name,body))
    for row in w.scene.lines:
        f=row.split();name=f[0];q=arr(f[1:3]);point=Point(q)
        if not name.startswith(('Chenar','Cypress','Courtyard','RingLamp','CornerBloom','QueueBench','CornerAgave','Shrub')):continue
        if w.safe.distance(point)<.44:
            issues.append([name,'safety buffer',round(float(w.safe.distance(point)),3),np.round(q-CENTER,2).tolist()])
        if line.distance(point)<.244:
            issues.append([name,'west lane',round(float(line.distance(point)),3),np.round(q-CENTER,2).tolist()])
        for n,body in old:
            if n==name:continue
            if body.distance(point)<.223:
                issues.append([name,n,'contact',round(float(body.distance(point)),3),np.round(q-CENTER,2).tolist()])
    return issues

def clearance(w,sets):
    physical=shp.union_all([w.v_roi,ribbon(w.r,7026.,7110.,-12.772,-4.46,.485)])
    # The overlay never enters player travel lanes. Ground sealing below the
    # ring remains allowed, with zero effect on the height or contact query.
    shp.prepare(physical)
    total=0;flags=Counter()
    for name,points,faces,transforms in sets:
        if name.startswith(('Chenar','Cypress','Shrub','CourtyardTree')):continue
        q=np.vstack([points,points[faces].mean(1)])
        for row in transforms:
            p=q@(axisrot(row[3:6])*row[6:9]).T+row[:3]
            total+=len(p)
            inside=shp.contains_xy(physical,*p[:,:2].T)
            if not inside.any():continue
            p=p[inside]
            mask=(p[:,2]-w.r.grade(p[:,:2]))>.01
            if mask.any():
                flags[name]+=int(mask.sum())
    print('Road-contact check',total,'points and centres,',dict(flags),flush=True)
    return {'samples':total,'contacts':dict(flags)}

def windows(w):
    transforms=defaultdict(list)
    for line in w.scene.lines:
        f=line.split();transforms[f[0]].append(arr(f[1:11]))
    for name,poses in transforms.items():
        if name.startswith('Corner'):
            data=packed(name) if name in w.meshes else read_mesh(name)
        else:data=[(k,v,f.reshape(-1,3)) for k,v,_,f in Levels.read(name)[0]]
        for k,v,f in data:yield name,v['p'],f,poses

def phone():
    previous={h[0]:len(p) for h,b,p in unpack(BASE_PACKET)}
    for h,b,p in unpack(PHONE):
        n=h[0];extra=p[previous.get(n,0):]
        if not len(extra):continue
        q,k,rgb,f=unpacked(h,b)
        yield n,q,f,extra

def heights(w):
    probes=[('Vanak',np.arange(59.,76.99,.21),np.arange(-43.,-27.93,.21)),
            ('Mollasadra',np.arange(-16.,9.48,.21),np.arange(-86.,-67.,.21))]
    sections=defaultdict(dict)
    a,b=np.meshgrid(np.linspace(0.,math.tau,883),np.arange(6.215,6.371,.033))
    rim=(RAD+b)[...,None]*np.stack([np.cos(a),np.sin(a)],axis=-1)
    for added in [False,True]:
        test=streets(w,added)
        for name,x,y in probes:
            xx,yy=np.meshgrid(x,y);z,n=test(xx,yy)
            sections[name]['new' if added else 'base']={'count':int(z.size),
                    'lowest':float(np.round(np.nanmin(z),3)),
                    'highest':float(np.round(np.nanmax(z),3)),
                    'exposed':int(np.sum(np.char.startswith(n.astype(str),'AtlasValley'))),
                    'open':int(np.sum(~np.isfinite(z)))}
        z,n=test(rim[...,0],rim[...,1])
        sections['outerKerb']['new' if added else 'base']={'count':int(z.size),
                    'lowest':float(np.round(np.nanmin(z),3)),
                    'exposed':int(np.sum(np.char.startswith(n.astype(str),'AtlasValley'))),
                    'open':int(np.sum(~np.isfinite(z)))}
    print(dict(sections),flush=True)
    return dict(sections)

def check(w,device=True,levels=True):
    conflicts=parcels(w)
    for warn in conflicts:print('Check',warn,flush=True)
    report={'overlaps':conflicts,'desktop':clearance(w,windows(w))}
    if device:report['phone']=clearance(w,phone())
    if levels:report['clearance']=heights(w)
    write(HERE/'checks.json',encoded(report,True))
    baseguard()
    return report

if __name__=='__main__':
    w=Vanak()
    doc=json.loads((HERE/'manifest.json').read_text('utf8'))
    w.report=doc['notes'];w.meshes=doc['meshes']
    w.scene.lines=(HERE/'Vanak.plan').read_text('utf8').splitlines()
    check(w,PHONE.exists())
