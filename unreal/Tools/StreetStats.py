"""Inspect frame-by-frame samples from StreetSuite.ps1. No dependency on the engine."""
import argparse,math,csv
from pathlib import Path
def get(path):
    with path.open('r',encoding='utf-8-sig') as f:yield from csv.DictReader(f,delimiter='\t')
def read(path):return [{k:float(v) for k,v in row.items()} for row in get(path)]
def write(dst,tag):
    report=[]
    for path in sorted(dst.glob(f'{tag}*.street.tsv')):
        test=path.name[len(tag):-len('.street.tsv')]
        a=read(path)
        if not a:raise ValueError(path)
        b=a[-1]
        def peak(key):return max(row[key] for row in a)
        def low(key):return min(row[key] for row in a)
        fail=[]
        if not all(math.isfinite(x) for f in a for x in f.values()):fail.append('invalid physics')
        if peak('WAE')>0:fail.append('lost wheel probe')
        if test in {'Turn','Turn60','Turn120','F2'} or test.startswith('Practice'):
            if b['crossed']!=1 or b['station']<(12250 if 'Survey' in test else 2570):fail.append('no crossover')
            if abs(b['psi'])>8 or abs(b['lane'])>3.85:fail.append('exit angle')
            if b['impacts'] or low('wallGap')<-.04:fail.append('hit in turn')
            if test.startswith('Practice') and (abs(b['v'])>.05 or peak('damage')>0):fail.append('assisted stop')
            if 'Wet' in test:
                dry=dst/(tag+test.replace('Wet','')+'.street.tsv')
                if dry.exists() and dry.read_bytes()==path.read_bytes():fail.append('no wet response')
                if not any(dst.glob(tag+test+'_f*.png')):fail.append('wetness not rendered')
        if test=='Impact':
            if peak('damage')<.1 or peak('others')<1 or peak('otherSpeed')<1:fail.append('missing collision response')
            if b['damage']>0:fail.append('repair')
        if test=='Reverse' and (low('v')>-.5 or peak('v')<.35):fail.append('reverse transition')
        if test=='Stopped' and b['trip']>.055:fail.append('hill hold')
        if test in ('Loop','Survey','Vanak','Parkway'):
            if b['trip']<{'Loop':3530,'Survey':13227}.get(test,620):fail.append('route blocked')
            if b['impacts']:fail.append('cruise collision')
        if test=='City' and not peak('foot'):fail.append('walk')
        report.append(dict(trial=test,frames=len(a),seconds=b['time'],station=b['station'],lane=b['lane'],heading=b['psi'],max_kmh=round(peak('v')*3.6,2),min_kmh=round(low('v')*3.6,2),trip_m=b['trip'],min_wall_m=low('wallGap'),min_car_m=low('carGap'),collisions=int(peak('impacts')),other_cars=int(peak('others')),max_damage=peak('damage'),missed_probes=int(peak('WAE')),turns=int(peak('crossed')),result=', '.join(fail) or 'pass'))
    failed=[]
    cedar=dst/(tag+'Dynamics.cedar.tsv')
    if cedar.exists():
        tests=list(get(cedar))
        failed=[x for x in tests if x['status']!='pass']
        print(f'Vehicle dynamics {len(tests)-len(failed)} of {len(tests)}. {tests[0]["powertrain"]}')
        for line in failed:print(line)
    if report:
        with (dst/(tag+'-report.csv')).open('w',newline='',encoding='utf8') as fp:
            w=csv.DictWriter(fp,fieldnames=report[0].keys())
            w.writeheader()
            for r in report:
                w.writerow(r)
                print(f'{r["trial"]:10s} {r["trip_m"]:9.2f} m, station {r["station"]:9.2f}, clear {r["min_wall_m"]:5.2f}/{r["min_car_m"]:5.2f}, hits {r["collisions"]}, max damage {r["max_damage"]:.3f}   {r["result"]}')
                if r['result']!='pass':failed.append(r)
    return bool(failed)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('dst',type=Path)
    parser.add_argument('tag')
    args=parser.parse_args()
    raise SystemExit(write(args.dst,args.tag))

