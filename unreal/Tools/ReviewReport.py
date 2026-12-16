"""Keep the long test run separate from the targeted rechecks of the patched executable."""
import os,sys,hashlib,zipfile,csv
from datetime import datetime,timezone
from pathlib import Path
from Edition import digest
from Audit import rows
work=Path(os.environ['LOCALAPPDATA'])/'Tajrish'/'Work'
dest=Path(os.environ['TAJRISH_PLAN'])/'Builds'
release=Path(sys.argv[1]).resolve()
manifest=release/'Credits'/'Inventory.sha256'
browser=release.parent/'Browser'/'Inventory.sha256'
def listed(file):
    return {v:k for k,v in (line.split('  ',1) for line in file.read_text(encoding='utf-8-sig').splitlines())}
table=listed(manifest)
before=listed(release.parent/'Review'/'Credits'/'Inventory.sha256')
assert table.keys()==before.keys()
changed=[k for k in table if table[k]!=before[k]]
mapfile='Credits/Tajrish map data.zip'
assert set(changed)=={mapfile,'Tajrish/Binaries/Win64/Tajrish-Win64-Shipping.exe'},changed
with zipfile.ZipFile(release/mapfile) as a,zipfile.ZipFile(release.parent/'Review'/mapfile) as b:
    assert sorted(a.namelist())==sorted(b.namelist())
    assert all(a.read(k)==b.read(k) for k in a.namelist())
for key,sha in table.items():
    assert digest(release/key)==sha,key
for key,sha in listed(browser).items():
    assert digest(browser.parent/key)==sha,key
old=work/'AftabTrial.zip'
with zipfile.ZipFile(old)as z:
    assert z.read('Inventory.sha256')==(release.parent/'Review'/'Credits'/'Inventory.sha256').read_bytes()
assert (work/'CrossHome.result').read_text(encoding='utf8').strip()=='CrossHome 0'
timing=rows(work/'CrossHome.timing.tsv',True)
assert len(timing)>=450
waits=[];count=0
for tag in ['RouzA','RouzB','RouzC']:
    w=rows(work/(tag+'Rivers.agents.tsv'),True)
    idle=max(float(p['maxIdle']) for p in w)
    assert 0<idle<15 and len(w)==16
    assert sum(int(p[k])for p in w for k in ['missing','inside','npcHit'])==0
    assert min(float(p['metres'])for p in w)>.35*max(float(p['metres'])for p in w)
    count+=sum(int(p['count'])for p in w)
    waits.append(f'{idle:.2f}')
files=['CrossHome.result','CrossHome.timing.tsv']+[s+'Rivers.agents.tsv' for s in ['RainA','RainB','RainC','RouzA','RouzB','RouzC']]
extra=''
if '--final' in sys.argv:
    import ScaleAudit,math
    runfiles=['RouzGreengrocer.market.tsv','RouzAll.tsv','RouzStamp.wheels.tsv','RouzTreads.scooter.tsv']
    market,cases,tires,bike=[rows(work/f,True) for f in runfiles]
    assert ScaleAudit.replay(market)==3
    assert len(cases)==26 and all(x['status']=='pass' for x in cases)
    tires=[p for p in tires if (p.get('missing') or '').isdigit()]
    totals=[]
    for fleet in (tires,bike):
        assert not sum(int(p[k]) for p in fleet for k in ['missing','air','deep'])
        totals.append(sum(int(p['patches'])for p in fleet))
    assert totals[0]>400000 and totals[1]>95000
    assert [r['scenario']for r in bike]==['autoDry','autoWet','powerDry','powerWet','brake50Dry','brake50Wet']
    for test in bike:
        stop=test['scenario'].startswith('brake')
        assert all(math.isfinite(float(v))for k,v in test.items()if k!='scenario')
        assert 5.<float(test['metres'])<30. if stop else float(test['metres'])>3530.
        assert not int(test['flash'])
        assert float(test['clearance'])>.35 and float(test['residual'])<.015 and float(test['bank_deg'])<24.
    assert float(bike[4]['metres'])<float(bike[5]['metres'])
    files+=runfiles
    extra=f"**Story, market and vehicle retests passed.** All 26 scripted story cases and all three fruit orders passed on the revised executable. No missing road or tire gap flags appeared in {totals[0]:,} car and {totals[1]:,} scooter contact samples.\n\n"
with zipfile.ZipFile(dest/'Verification.zip','w',compression=zipfile.ZIP_DEFLATED)as z:
    z.write(manifest,'Inventory.sha256')
    z.write(browser,'Browser/Inventory.sha256')
    z.write(old,'First candidate/Full run.zip')
    for f in files:z.write(work/f,('First candidate/' if f.startswith('Rain') else 'Recheck/')+f)
    z.writestr('About.txt','First candidate holds the extended suite and three extra crowd repetitions before the executable change. Recheck holds targeted tests after it. File inventories in the root and Browser apply to the new edition. See Verification.md for limits.')
with zipfile.ZipFile(dest/'Verification.zip')as z:assert not z.testzip()
body=(work/'AftabTrial.md').read_text(encoding='utf8')
body=body[body.index('| Check |'):]
body=body.replace('Inventory fingerprint','First candidate inventory fingerprint')
lead=f"""# Second Sun · Review checkpoint

[Play guide](../Start.html) · [Compare the two views](../Compare.html) · [Test records and both inventories](Verification.zip)

## Playable build

**Windows** · {len(table)} files checked. **Local browser player** · {len(listed(browser))} files checked. This computer renders both options. The video link stays on this machine.

The first candidate had a crash when returning to the title from Free drive. The affected traffic models now have a persistent reference while the game is running. A follow-up run requested four garbage collections, returned to the title twice, then reached Laleh’s opening and exited normally. [First return](FieldNotes/FirstReturn.png) · [Second return](FieldNotes/SecondReturn.png) · [Back in the story](FieldNotes/BackInStory.png)

**Crowd retest passed.** Walkers now try a small step at different times when both are yielding, subject to the existing collision and walkable surface checks. In three new 4,370-second trials the longest pauses were {waits[0]}, {waits[1]} and {waits[2]} seconds. The threshold is 15 seconds. Across {count:,} samples there were no recorded overlaps, missing surfaces or obstacle incursions. Timing varies between runs. These checks do not cover every possible crowd or route.

{extra}The Windows game binary changed. The regenerated map ZIP also has a new checksum. Its individual file names and contents matched the earlier archive. The browser automatically retried when the first video offer didn’t arrive. In Chromium the game then connected, ran Free drive, returned to the menu and entered Laleh’s story. The comparison of Laleh uses the revised player. This is a local review build. It has not had independent hardware or distribution testing.

Current Windows inventory fingerprint  
`{digest(manifest)}`

## Extended checks on the first candidate

The long test suite below ran before the two code fixes. It **failed the crowd pause check**. Six of 16 walkers waited too long. The worst case was 268.70 seconds. The checks above were repeated after the fixes. The entire suite has not been repeated. Gameplay footage and the paired images of the market and avenue come from this earlier build.

"""
(dest/'Verification.md').write_text(lead+body,encoding='utf8')
print('Checked',len(table),len(listed(browser)),waits,count)
