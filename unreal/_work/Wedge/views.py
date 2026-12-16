"""Ray sampling in decoded mobile geometry. Chase poses assume 12 m/s on centerline."""
from wedge import *
import visibility as vis
import inspect

def trace(r,data,s,yaw=0.):
    near=r.pos(s-1.,0.,0.)
    far=r.pos(s+1.,0.,0.)
    grade0=(far[2]-near[2])*.5
    speed=12.;dist0=6.84+speed*.032
    h=2.93*(dist0/6.84)**.46
    pitch=math.atan2(.74-h,dist0+1.72)+math.atan(grade0)+.005
    c=r.pos(s,0.,h-dist0*grade0)
    c[:2]-=r.tangent(s)*dist0
    A=rot(r.az(s)+yaw,math.degrees(pitch))
    tangent=.57*19./9.
    xx,yy=np.meshgrid(np.linspace(-.996,.996,152),np.linspace(-.472,.472,72))
    rays=np.c_[np.ones(xx.size),xx.ravel()*tangent,yy.ravel()*tangent]@A.T
    labels=hits(c,A,tangent,rays,data)
    lower=(rays[:,2]<-.052)
    left=xx.ravel()<-.12
    return dict(total=len(labels),ground=int(sum(np.char.startswith(labels,'BacklotGround'))),
                lowSky=int(sum((labels=='Sky')&lower)),pergola=int(sum(labels=='JoubCross')),
                mural=int(sum(np.char.startswith(labels,'CornerMountain'))),
                kiosk=int(sum(labels=='CornerKiosk1')),storefront=int(sum(np.char.startswith(labels,'Dokan')&left)),
                wall=int(sum((labels=='Imarat06')&left)),left=Counter(labels[left].tolist()).most_common(7))

# Use the same conservative culling and omit translucent foliage in all comparisons.
src=inspect.getsource(vis.check)
body=src[src.index('    names=[]'):src.index('    low=rays')].replace('tangent*.5625','tangent*(9./19.)')
env=vars(vis).copy()
exec('def hits(c,A,tangent,rays,data):\n'+body+'    return labels\n',env)
hits=env['hits']
if __name__=='__main__':
    r=Survey();result={}
    for label,path in [('base',BASE_PACKET),('new',PHONE)]:
        data=vis.scene(path)
        for s,y in [(6831,0),(6853,0),(6866,0),(6879,0),(6881,0),(6892,0),(6905,0),(6914,0),
                    (6879,-22.),(6892,-27.),(6905,-17.),(6914,153.),(6905,165.),(6886,177.)]:
            sample=trace(r,data,s,y)
            result.setdefault('%d-%d'%(s,y),{})[label]=sample
            print(label,s,y,'substrate/holes',sample['ground'],sample['lowSky'],'rail, mural, kiosk, shops, wall',
                  sample['pergola'],sample['mural'],sample['kiosk'],sample['storefront'],sample['wall'],flush=True)
        del data
    write(HERE/'views.json',encoded(result,True))
