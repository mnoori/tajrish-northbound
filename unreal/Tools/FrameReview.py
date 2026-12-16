"""Compare the same trip on installed builds without modifying the driver's saves.

python Tools/FrameReview.py path/to/Tajrish.exe stopcode
python Tools/FrameReview.py --read lane0 lane1 lane2
In a development install the working folder defaults to %LOCALAPPDATA%/Tajrish/Work.
"""
import argparse, os, csv, statistics, subprocess
from pathlib import Path

def summary(path, shots=(), start=91, end=100000, beat=None):
    with open(path,encoding='utf-8-sig') as f:
        src=list(csv.DictReader(f,delimiter='\t'))
    used=[r for r in src if start<=int(r['frame'])<=end and
          (beat is None or int(r['beat'])==beat) and
          not any(-1<=int(r['frame'])-s<=5 for s in shots)]
    if not used: raise ValueError('too short '+str(path))
    col=lambda k:[float(r[k]) for r in used]
    avg=statistics.mean
    mid=statistics.median
    pct=lambda v,p:statistics.quantiles(v,n=100,method='inclusive')[p-1]
    dt=col('wall_ms')
    return dict(samples=len(used),start_m=round(col('station')[0],1),end_m=round(col('station')[-1],1),
                median=round(mid(dt),1),p95=round(pct(dt,95),1),p99=round(pct(dt,99),1),
                avgFPS=round(1000./avg(dt),1),slow_frames=sum(x>50 for x in dt),
                **{k:round(mid(col(k)),1) for k in ['game_ms','render_ms','rhi_ms','gpu_ms']},
                calls=int(mid(col('draws'))),Mtri=round(mid(col('triangles'))/1.e6,2),peakMiB=int(max(col('resident_MiB'))))

def take(exe,name,folder,quality,width,height,extra):
    assert exe.is_file() and name.isalnum() and width>0 and height>0
    command=[str(exe),'-RenderOffscreen','-WINDOWED','-ForceRes','-ResX='+str(width),'-ResY='+str(height),
             '-unattended','-nop4','-nosplash','-NoAnalytics','-nosound','-TJShot='+name,'-TJOut='+str(folder),
             '-TJDemo=open','-TJStart=3','-TJCruise','-TJTiming','-TJHUD','-TJFrames=771','-TJFrom=212',
             '-TJEvery=287','-FPS=30','-UseFixedTimeStep','-TJDt=0.033333333333','-TJQuality='+str(quality)]
    subprocess.run(command+extra,cwd=exe.parent,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),check=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('items',nargs='+')
    p.add_argument('--read',action='store_true')
    p.add_argument('--dir',type=Path,default=Path(os.environ['LOCALAPPDATA'])/'Tajrish'/'Work')
    p.add_argument('--size',type=int,nargs=2,default=[1920,1080])
    p.add_argument('--options',default='')
    p.add_argument('--range',type=int,nargs=2,default=[91,771])
    p.add_argument('--shots',type=int,nargs='*',default=[212,499])
    p.add_argument('--levels',type=int,nargs='+',default=[2,1,0])
    p.add_argument('--beat',type=int,default=None)
    args=p.parse_args()
    folder=args.dir.resolve()
    head=True
    if args.read:names=args.items
    else:
        file,prefix=args.items
        folder.mkdir(parents=True,exist_ok=True)
        names=[prefix+str(i) for i in args.levels]
    for j,k in enumerate(names):
        if not args.read:take(Path(file).resolve(),k,folder,args.levels[j],*args.size,args.options.split())
        row=summary(folder/(k+'.timing.tsv'),args.shots,*args.range,args.beat)
        if head:print('case',*row.keys(),sep='\t');head=False
        print(k,*row.values(),sep='\t',flush=True)
