"""Check screen-right on a physical sign without an OCR dependency.

For an upright reading face in Unreal coordinates, U cross -V points
into the backing. A reversed UV-mapped quad on a solid sign has a close
obstruction in the opposite direction. Probe at the centre and four
offsets. Report ambiguous thin cards separately from backed signs.
"""
from Form import *
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh
import Levels
from collections import Counter
PRINT=set('Signs Ink RangeLight Timepiece ScreenPrint Lithograph ArtPrint BusPrint Inspection'.split())
ignore=PRINT|set('Shadow Vapour ShopGlass Glass'.split())
def audit(tag):
    parts=Levels.read(tag)[0]
    signs=[];walls=[];tri=[];pos=0
    for name,data,_,ix in parts:
        if name in PRINT:
            # Quad recognition by topology: roundels are triangulated fans.
            for k in range(0,len(ix)-5,3):
                idx=ix[k:k+6]
                j=idx[0]
                if idx.max()-j!=3 or idx.min()!=j or idx[3]!=j:continue
                if len(set(idx.tolist()))!=4:continue
                a=data[j:j+4]['p'].astype('d')
                uv=data[j:j+4]['uv'].astype('d')
                if dist(a[0]+a[2]-a[1]-a[3])>1.e-4:continue
                u=(a[1]-a[0])*np.sign(uv[1,0]-uv[0,0])
                v=(a[3]-a[0])*np.sign(uv[0,1]-uv[3,1])
                n=unit(np.cross(u,v))
                if dist(n)<.9:continue
                signs.append((name,a.mean(0),u,v,n))
        if name in ignore:continue
        walls.append(data['p']);tri.append(ix.reshape(-1,3)+pos);pos+=len(data)
    if not signs or not tri:return []
    scene=rtc.EmbreeScene()
    geo=TriangleMesh(scene,np.vstack(walls).astype('f4'),np.vstack(tri).astype('i4'))
    out=[]
    for name,p,u,v,n in signs:
        c=np.vstack([p,p+.23*u+.16*v,p-.23*u+.11*v,p+.21*u-.15*v,p-.21*u-.17*v])
        dirs=np.vstack([np.tile(n,(5,1)),np.tile(-n,(5,1))])
        ray=scene.run(np.tile(c,(2,1)).astype('f4'),dirs.astype('f4'),output=1)
        behind,front=np.where(ray['geomID']>=0,np.abs(ray['tfar']),9999.).reshape(2,-1)
        b,f=np.median(behind),np.median(front)
        status='review' if f<.062 and f+.0001<b*.68 else 'ok' if b<.08 and f>b else 'free'
        out.append([tag,name,*p,*n,dist(u),b,f,status])
    return out
def scan():
    rows=[]
    files=[]
    for file in cache.glob('*.tj'):
        # Search material labels without loading the full vertex/index arrays.
        with file.open('rb') as f:
            def val(n):return struct.unpack('<'+'I'*n,f.read(4*n))
            magic,num=val(2)
            if magic not in (0x34314a54,0x34324a54):continue
            for i in range(num):
                size,n,m=val(3)
                if f.read(size).decode('ascii') in PRINT:
                    files.append(file.stem);break
                f.seek(n*(36+56*(magic==0x34324a54))+4*m,1)
    for tag in sorted(files):rows.extend(audit(tag))
    def fmt0(x):return str(x) if isinstance(x,str) else ('%.4f'%x)
    lines=['model\tmaterial\tx\ty\tz\tnx\tny\tnz\twidth\tback\tfront\tstatus']+['\t'.join(map(fmt0,row)) for row in rows]
    (root/'_work'/'SignFaces.tsv').write_text('\n'.join(lines)+'\n')
    print(len(files),'files',Counter(a[-1] for a in rows))
    print(Counter(a[0] for a in rows if a[-1]=='review').most_common(20))
if __name__=='__main__':scan()
