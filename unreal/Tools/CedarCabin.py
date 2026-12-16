"""Derive a cockpit hood and laminated-glass fracture surface.

Run in the art venv. Output is confined to _work/CedarCoach. The original
dashboard, dials and mirror attachments are not re-authored.
"""
import struct
import json
import numpy as np
from PanelMeshes import WORK,VERTEX,digest,area,bisect,read_mesh
from Form import Mesh
from Baran import pos,normal

DEST=WORK/'CedarCoach'

def read_single(file):
    pieces={}
    with file.open('rb') as f:
        magic,count=struct.unpack('<II',f.read(8))
        assert magic==0x34314a54 and 1<=count<=128,file
        for _ in range(count):
            size,nv,ni=struct.unpack('<III',f.read(12))
            key=f.read(size).decode('ascii')
            v=np.fromfile(f,VERTEX,nv)
            t=np.fromfile(f,'<u4',ni).reshape(-1,3)
            assert t.max()<nv and len(t)*3==ni and key not in pieces
            pieces[key]=(v,t)
        assert f.read(1)==b''
    return pieces

def panes():
    # Front pane shares the authored rain-wiper rake. Place the printed
    # fracture on the inner laminate, 2.5 mm behind the moving water.
    frame=Mesh()
    def quad(points,tag):
        frame.quad('CedarCabinStar',points,'ffffff'+tag)
    dims=[(-.77,.016),(.77,.016),(.629,.764),(-.629,.764)]
    quad([pos(u,v,-.0025) for u,v in dims],'00')
    for sign in (-1.,1.):
        quad([(-1.18,.744*sign,.914),(.864,.744*sign,.914),
              (.383,.676*sign,1.372),(-.89,.676*sign,1.372)],'55' if sign>0 else 'ff')
    quad([(-1.531,-.625,1.015),(-1.531,.625,1.015),
          (-1.357,.605,1.38),(-1.357,-.605,1.38)],'aa')
    key,v,t=next(frame.flat())
    assert len(v)==16 and len(t)==8
    front=v['p'][v['c'][:,3]==0]
    assert np.allclose((front-pos(0.,0.))@normal,-.0025,atol=1e-6)
    return key,(v,t)

def receiver(file):
    # Top row is standby. The remaining numbered rows match the Chenar
    # receiver presets and the amber fascia of the in-car time display.
    from Letters import Image,ImageDraw,tx
    face=Image.new('RGB',(256,2048),'#141918')
    draw=ImageDraw.Draw(face)
    for index in range(11):
        y=index*128
        tx(draw,'99.4 FM',128,y+39,209,45,'#ffb336','cond',760)
        tx(draw,'OFF' if index==0 else f'TR  {index:02d}',128,y+91,167,36,
           '#b47e39' if index==0 else '#ecac50','cond',740)
    face.save(file)

def hood_tint(shell):
    # The cabin source was shared by several cars. Match its visible hood
    # to the centre of the free-drive exterior, retaining the camera rake.
    panels=read_mesh(shell)[1][0]['CedarCoat'][0]
    x,y,z=panels['p'].T
    sample=(x>1.11)&(x<2.17)&(z>.666)&(z<.90)&(abs(y)<.62)&(panels['n'][:,2]>.78)
    paint=np.unique(panels['c'][sample],axis=0)
    assert len(paint)==1 and sample.sum()>20,'Check the exterior hood paint selection.'
    return paint[0]

def save_cabin(data,dest,original,damaged):
    temp=dest.with_suffix('.tmp')
    with temp.open('wb') as f:
        f.write(struct.pack('<II',0x34314a54,len(data)))
        for key,(v,t) in data.items():
            f.write(struct.pack('<III',len(key),len(v),t.size))
            f.write(key.encode('ascii'))
            v.tofile(f)
            t.astype('<u4',copy=False).tofile(f)
    temp.replace(dest)
    copy=read_single(dest)
    for key,(v,t) in original.items():
        if key=='Car' and damaged:continue
        replacement={'Car':'CedarCoat','Timepiece':'CedarReceiver'}.get(key,key)
        other,faces=copy[replacement]
        if key=='Car':
            assert all(np.array_equal(v[x],other[x]) for x in v.dtype.names if x!='c')
        else:assert np.array_equal(v,other),key
        assert np.array_equal(t,faces),key
    meta={'mesh':digest(dest),'materials':sorted(copy),
          'triangles':sum(len(t) for v,t in copy.values())}
    print(dest.stem,meta['triangles'],'triangles')
    return meta

def run():
    DEST.mkdir(exist_ok=True,parents=True)
    source=WORK/'Objects'/'Cabin.tj'
    original=read_single(source)
    data=original.copy()
    data['CedarReceiver']=data.pop('Timepiece')
    v,t=data.pop('Car')
    assert (v['p'][:,0]>.92).all() and (v['n'][:,2]>.85).all(), 'Cockpit hood has changed.'
    exterior=DEST/'CedarRoadBody.tj'
    v=v.copy()
    v['c']=hood_tint(exterior)
    display=DEST/'CedarReceiver.png'
    receiver(display)
    meta={'input':digest(source),'receiver':digest(display),'exterior':digest(exterior)}
    data['CedarCoat']=(v,t)
    meta['CedarCabin']=save_cabin(data,DEST/'CedarCabin.tj',original,False)
    data.pop('CedarCoat')
    data['CrushCedarCoat']=bisect(v,t,.061)
    assert abs(area(data)-area(original))<.00001
    name,section=panes()
    data[name]=section
    meta['CrushCedarCabin']=save_cabin(data,DEST/'CrushCedarCabin.tj',original,True)
    (DEST/'cabin.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':run()
