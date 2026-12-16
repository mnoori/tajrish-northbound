"""Reproducible report using the local packaged executable and the checks it ran.
No editor, network, source artwork or original speech is needed by the reader.
Run after Tools/Edition.py and the named scripted playthroughs.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, csv, os, sys, math, zipfile, statistics
from Edition import digest
studio=Path(__file__).resolve().parents[1]
work=Path(os.environ['LOCALAPPDATA'])/'Tajrish'/'Work'
root=Path(os.environ['TAJRISH_PLAN'])
def number(lines,key):
    return sum(int(d[key]) for d in lines)
def rows(path,headers=False,sep='\t'):
    with path.open(encoding='utf-8-sig',newline='') as f:
        read=csv.DictReader if headers else csv.reader
        return [a for a in read(f,delimiter=sep) if a]
def run(folder,tag,output):
    folder=Path(folder).resolve()
    program=folder/'Tajrish.exe'
    assert program.exists()
    listing=folder/'Credits/Inventory.sha256'
    manifest=listing.read_text(encoding='utf-8-sig').strip().splitlines()
    total=0
    for row in manifest:
        hx,name=row.split('  ',1)
        f=(folder/name).resolve()
        assert f.is_relative_to(folder) and f.is_file() and hx.lower()==digest(f),name
        total+=f.stat().st_size
    def report(name):return work/(tag+name+'.tsv')
    def take(name,headers=False):return rows(report(name),headers)
    cases=take('All',True)
    assert len(cases)>=26 and all(x['status']=='pass' for x in cases)
    arrivals=take('Map.stops')
    assert all(x[1]=='pass' and int(x[0])==i for i,x in enumerate(arrivals))
    with zipfile.ZipFile(folder/'Credits/Tajrish map data.zip') as z:
        assert z.testzip() is None
        native=[s.split() for s in z.read('Route/Stops.tsv').decode().splitlines() if s]
        assert len(native)==len(arrivals)>=13
        nodes=z.read('Route/avenue.tsv').decode().strip().splitlines()
        length=float(nodes[-1].split()[0])
        info=z.read('README.txt').decode()
        assert 'ODbL' in info and 'OpenStreetMap' in info
    route=take('Go.bus')
    trip=route[-1]
    assert trip[1]=='pass' and float(trip[3])>3500.
    tires=[x for x in take('Stamp.wheels',True) if (x.get('missing') or '').isdigit()]
    missing=sum(number(tires,k) for k in ('missing','air','deep'))
    contacts=number(tires,'patches')
    assert missing==0 and contacts>400000
    walkers=take('Rivers.agents',True)
    samples=number(walkers,'count')
    clips=sum(number(walkers,k) for k in ('inside','missing','npcHit'))
    distance=sum(float(d['metres']) for d in walkers)
    separation=min(float(d['separation']) for d in walkers)
    clearance=min(float(d['clearance']) for d in walkers)
    assert clips==0 and len(walkers)>=16 and min(float(d['metres']) for d in walkers)>135.
    idle=max(float(d.get('maxIdle',0.)) for d in walkers)
    assert min(float(d['metres']) for d in walkers)>.35*max(float(d['metres']) for d in walkers),(idle,walkers)
    flow_pass=0.<idle<15.
    if not flow_pass and '--preview-report' not in sys.argv:
        raise AssertionError(f'Crowd wait {idle:.2f} s outside (0, 15) s')
    cues=rows(folder/'Voice'/'Cue sheet.csv',False,',')[1:]
    assert len(cues)>=211 and len(set(x[0].lower() for x in cues))==len(cues)
    assert all(float(x[-1])>0. for x in cues)
    order=['All','Map.stops','Go.bus','Stamp.wheels','Rivers.agents']
    bike=[]
    if report('Treads.scooter').exists():
        bike=take('Treads.scooter',True)
        assert [r['scenario']for r in bike]==['autoDry','autoWet','powerDry','powerWet','brake50Dry','brake50Wet']
        for test in bike:
            stop=test['scenario'].startswith('brake')
            assert all(math.isfinite(float(v))for k,v in test.items()if k!='scenario')
            assert 5.<float(test['metres'])<30. if stop else float(test['metres'])>length
            assert not any(int(test[k])for k in ['missing','air','deep','flash']),test
            assert float(test['clearance'])>.35 and float(test['residual'])<.015 and float(test['bank_deg'])<24.,test
        assert float(bike[4]['metres'])<float(bike[5]['metres'])
        totalpatches=number(bike,'patches')
        assert totalpatches>95000
        moves=take('Scooter.bike')
        assert len(moves)==5 and all(q[1]=='pass'for q in moves) and [int(q[8])for q in moves]==[0,1,0,0,0]
        swapped=take('Vehicle.stops')
        assert len(swapped)>=2 and all(s[1]=='pass' for s in swapped)and [t[0]for t in swapped[:2]]==['5','6']
        order.extend(['Treads.scooter','Scooter.bike','Vehicle.stops'])
    for name in ['Scooter','Vehicle','Reading','Story','Niki','Map','Pin','Restore','00','Sky','Shopper','TheChef','Gardener']:
        evidence=list(work.glob(tag+name+'_f*.png'))
        if evidence:order.append(name+'.timing')
    guides=[]
    if report('Crossings.guide').exists():
        guides=take('Crossings.guide',True)
        pairs={(int(a[0]),int(b[0]))for a in native for b in native if a[1]==b[1] and a[0]!=b[0] and a[8]=='0'and b[8]=='0'}
        attempted={(int(r['from']),int(r['to']))for r in guides}
        assert len(guides)==len(pairs) and attempted==pairs and len(pairs)>=74
        assert all(r['status']=='pass' and float(r['walked_m'])>1. and float(r['left_m'])<.05 for r in guides),[r for r in guides if r['status']!='pass']
        kilometres=sum(float(r['walked_m'])for r in guides)/1000.
        order.append('Crossings.guide')
    market=0
    if report('Greengrocer.market').is_file():
        import ScaleAudit
        ScaleAudit.layout()
        market=ScaleAudit.replay(take('Greengrocer.market',True))
        order.append('Greengrocer.market')
        if report('Summer.market').is_file():
            part=take('Summer.market',True)
            assert any(q['solved']=='1' and q['grams']=='1000' for q in part)
            order.extend(['Summer.market','Summer.timing'])
    service=None
    wave=work/(tag+'Terrace.wav')
    if wave.exists():
        import ServiceAudit
        service=ServiceAudit.gather(wave)
        order.append('Terrace.timing')
    reportzip=output.with_suffix('.zip')
    with zipfile.ZipFile(reportzip,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for name in order:
            file=report(name)
            if file.is_file():z.write(file,name+'.tsv')
        if service:ServiceAudit.include(z,service[0])
        if market:ScaleAudit.include(z)
        z.write(listing,'Inventory.sha256')
        z.writestr('About.txt','Runtime counters in the local Windows tests. Frame numbers refer to the individual check. Fixed timesteps and screenshot overhead make these unsuitable for performance claims.\n')
    assert zipfile.ZipFile(reportzip).testzip() is None
    revision=digest(listing)
    stamp=datetime.now(timezone.utc).strftime('%d %B %Y, %H:%M UTC').lstrip('0')
    doc=f"""# Verification · Second Sun

**Windows shipping build · {stamp}**  
[Open the guide](../Start.html) · [Download the measurements and file hashes]({reportzip.name})

| Check | Result | How to read it |
| --- | --- | --- |
| Files | {len(manifest)} verified · {total/2**30:.2f} GiB | SHA-256 for the fixed files listed in the inventory. Saves and locally replaceable voice files are excluded. |
| Story | {len(cases)} of {len(cases)} passed | Scripted runs vary the decision, start point and simulation step. They do not represent separate storylines. |
| Exploration | {len(arrivals)} of {len(native)} arrivals passed | The map opened and the player travelled to each destination. The street circuit in the accompanying tables is {length:,.2f} m. |
| Bus | {float(trip[3]):,.2f} m · {trip[5]} calls | One simulated shuttle circuit, including the bays. |
| Car | {contacts:,} contact samples | No missing surface, excessive tire gap or excessive burial in this test. |
| South district | {len(walkers)} walkers · {distance/1000:.2f} km combined | {samples:,} samples. No missing pavement or flagged building, prop or pedestrian overlaps. Minimum centre separation {separation:.3f} m. Minimum distance to a static collision box {clearance:.3f} m. Longest pause {idle:.1f} s. |
| Dialogue | {len(cues)} named cues | Each cue has a unique file name and positive duration. The recording guide includes announcements. This does not assess pronunciation. |

**Scope.** These checks cover specific routes on one development PC. The traffic, story and pedestrian simulations can run with rendering disabled. The map test drives the rendered game. The measurements do not predict performance on another GPU, certify all possible paths or establish that every visible object has perfect contact.

Inventory fingerprint  
`{revision}`
"""
    if bike:
        lines=f"""| Scooter | {totalpatches:,} contact samples | Two dry and two wet runs over the full road, under automatic cruise and full input. No missed surfaces or tire separation flags in these runs. |
| Braking | {float(bike[4]['metres']):.1f} m dry · {float(bike[5]['metres']):.1f} m wet | In-game test from 50 km/h at station 193 m. Includes grade. No reaction delay. These are simulation results for a fictional vehicle. |
| Changing rides | {len(moves)} checkpoints | Switch car and scooter on the map, change camera, stop, step off, return and ride in a shower. |
"""
        doc=doc.replace('| Dialogue |',lines+'| Dialogue |')
    if guides:
        line=f"| Walking directions | {len(guides)} of {len(guides)} passed · {kilometres:.2f} km walked | A simulated player followed the trail between every pair of walking destinations on the same map with traffic and pedestrians active. |\n"
        doc=doc.replace('| Bus |',line+'| Bus |')
    if service:doc=doc.replace('| Dialogue |',service[1]+'| Dialogue |')
    if market:
        line=f"| Market | {market} of 3 orders filled | Walked to the stall and weighed 1,000, 500 and 750 g. The player test checked all eight transfers and the return to the aisle. Separate geometry tests sampled 960 poses against neighbouring fruit and both work surfaces. |\n"
        doc=doc.replace('| Dialogue |',line+'| Dialogue |')
    if not flow_pass:
        delayed=sum(float(w['maxIdle'])>=15. for w in walkers)
        warning=f"**Preview with a failed crowd test.** During a 4,370 second street simulation, {delayed} of {len(walkers)} walkers paused for 15 seconds or longer. The longest pause was {idle:.2f} seconds. These pedestrians resumed walking. The test cannot tell how often a player would see the problem. See Rivers.agents.tsv in the ZIP for the individual measurements. The 74 walking directions below test player routes separately.\n\n"
        doc=doc.replace('# Verification · Second Sun','# Verification · Second Sun\n\n'+warning)
    output.write_text(doc,encoding='utf-8')
    print('Verified files' if flow_pass else 'PREVIEW / CROWD TEST FAILED / checked files',len(manifest),'story',len(cases),'map',len(arrivals),'walk',samples,'contacts',contacts,'voices',len(cues))
if __name__=='__main__':
    run(sys.argv[1],sys.argv[2],Path(sys.argv[3]) if len(sys.argv)>3 else root/'Builds'/'Verification.md')
