"""View checks using the exact NorthCards poses and the current phone decoder."""
from plaza import *
import subprocess
from grade import streets
from checks import check
from mobile import CARS
import visibility as vis

def contacts(w):
    sample=streets(w,True)
    checks=[]
    for row in w.scene.lines:
        f=row.split();n=f[0];p=arr(f[1:4])
        if n.startswith(('CornerVanakGuest','CornerVanakChai','QueueBench','Chenar','CourtyardTree','Cypress','RingLamp','CornerKiosk','CornerPost')) or n in CARS:
            checks.append((n,p))
    q=arr([p for n,p in checks]);xy=q[:,:2]-CENTER
    z,tag=sample(*xy.T)
    height=q[:,2]-w.r.grade(q[:,:2])-z
    summaries=[]
    for (n,p),a,d,lab in zip(checks,xy,height,tag):
        if abs(d)>.044 or n.startswith('CornerVanak'):
            print('Support',n,np.round(a,2),round(d,3),lab)
            summaries.append([n,np.round(a,2).tolist(),float(round(d,3)),str(lab)])
    write(HERE/'contacts.json',encoded(summaries,True))

def decoder():
    # Use the existing local verifier code. The copy has its own output files.
    src=(PREV/'verify.mjs').read_text('utf8')
    src=src.replace("['ParkwaySlow'","['CornerVanakChai','BacklotCornerVanakRim','ParkwaySlow'")
    src=src.replace("const keyviews=[2299", "const keyviews=[6910,6940,6950,6969,6993,6998,7030,7053,2299")
    write(HERE/'verify.mjs',src)
    subprocess.run(['node',str(HERE/'verify.mjs')],check=True,cwd=HERE)

def cameras(w):
    # The local tracer never renders a picture or writes to the first phase.
    # Use its ray-hit table to count visible new facades and the tea cart.
    import inspect
    src=inspect.getsource(vis.check).replace('def check(r,data,i):','def inspect_pose(r,data,i):')
    src=src.replace('nearSignalPixels=',"""teaCartHits=int(sum(labels=='CornerVanakChai')),
                streetLifeHits=int(sum(np.char.startswith(labels,'CornerVanakGuest'))),
                totalSamples=len(labels),
                merchants=int(sum(np.char.startswith(labels,'Dokan'))),
                nearSignalPixels=""")
    env=vars(vis).copy()
    env['CAMERAS_DATA']=np.loadtxt(DRIVE/'NorthCards.cameras')
    exec(src,env)
    result={}
    for label,path in [('first',BASE_PACKET),('both',PHONE)]:
        data=vis.scene(path)
        for i in [11,12,13,14,15,16,17,18,19,20]:
            sample=env['inspect_pose'](w.r,data,i)
            result.setdefault(i,{})[label]=sample
            if label=='both':
                print('Card',i,'bare %',result[i]['first']['barePercent'],'to',
                      sample['barePercent'],'tea',sample['teaCartHits'],'visitors',sample['streetLifeHits'],
                      'merchants',sample['merchants'],flush=True)
    write(HERE/'views.json',encoded(result,True))
if __name__=='__main__':
    w=Vanak()
    doc=json.loads((HERE/'manifest.json').read_text('utf8'))
    w.report=doc['notes'];w.meshes=doc['meshes']
    w.scene.lines=(HERE/'Vanak.plan').read_text('utf8').splitlines()
    check(w,True);contacts(w);decoder();cameras(w)
