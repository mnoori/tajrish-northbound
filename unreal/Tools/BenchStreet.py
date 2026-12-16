"""Analyse wall-clock frame pacing, preserving long frames after the warmup."""
from argparse import ArgumentParser
from pathlib import Path
from statistics import median,mean
from math import ceil
import json,csv
def bench(path,warm=90):
    with path.open(encoding='utf8') as f:rows=list(csv.DictReader(f,delimiter='\t'))
    if len(rows)<warm+10:raise ValueError('Short recording')
    # The capture helper renders beyond the last playable sample to flush
    # the PNG. The raw file retains those rows and all warmup samples.
    street=path.with_name(path.name.replace('.timing.tsv','.street.tsv'))
    final=len(rows)
    if street.is_file() and street!=path:
        with street.open(encoding='utf8') as src:final=int(list(csv.DictReader(src,delimiter='\t'))[-1]['frame'])
    frames=[r for r in rows[warm:] if int(r['frame'])<=final]
    def q(f,p):return sorted(f)[max(0,ceil(len(f)*p)-1)]
    dt=[float(r['wall_ms']) for r in frames]
    summary=dict(warmup=warm,frames=len(dt),duration_s=round(sum(dt)*.001,4),fps=round(1000./mean(dt),2),median_ms=median(dt),p95_ms=q(dt,.95),p99_ms=q(dt,.99),worst_ms=max(dt),over_33ms=sum(d>1e3/30 for d in dt),over_50ms=sum(d>50. for d in dt),over_100ms=sum(d>100. for d in dt),seconds_to_first=float(rows[0]['elapsed_ms'])/1000)
    for k in ('game_ms','render_ms','gpu_ms','draws','triangles','commit_MiB','resident_MiB'):
        v=[float(r[k]) for r in frames]
        summary[k]={'median':median(v),'max':max(v)}
    summary['post_capture_frames']=len(rows)-len(frames)-warm
    return summary
if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('file',type=Path,nargs='+')
    parser.add_argument('--warmup',default=90,type=int)
    args=parser.parse_args()
    for src in args.file:
        obj=bench(src,args.warmup)
        src.with_suffix('.json').write_text(json.dumps(obj,indent=2))
        print(src.name,json.dumps(obj))

