"""Rebuild Northbound's phone audio and credits from the studio sources.

The default command stages a complete local package in _work/Chenar/Portable.
--verify DIST compares it to a build without modifying that build.
--publish DIST copies only the 56 named MP3s and the radio credit file.
Neither operation invokes Unreal, a browser or a site deployment.
"""
from pathlib import Path
import argparse,hashlib,json,subprocess,wave,os
import ChenarDriver as driver
from ChenarPhoneCheck import music,tags,loops,effects
from ChenarCheck import provenance

studio=driver.studio
stage=driver.cache/'Portable'
legacy=['Aftab','Chenar','DriveBy0','Low','Raah','Rev']
edition=music+tags+loops+effects+legacy
assert len(edition)==len(set(edition))==56
credits='Radio-Chenar-Credits.txt'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def encode(key,output,encoder,old):
    target=key+'.mp3'
    if target in driver.phones:
        driver.publish(driver.base/target,output)
        return
    source=studio/'Art'/'Audio'/(key+'.wav')
    with wave.open(str(source),'rb') as f:rate=f.getframerate();channels=f.getnchannels()
    # The original 36 kHz browser game supplied 15 already mastered cues.
    # Preserve their exact delivery versions when rebuilding this edition.
    if rate==36000 and old is not None and (old/target).is_file():
        driver.publish(old/target,output)
        return
    if key in music:rate,channels,bitrate=44100,2,128
    elif key in tags:rate,channels,bitrate=32000,1,64
    elif rate==36000:rate,bitrate=44100,(112 if key in ('Aftab','Raah') else 64)
    else:rate,channels,bitrate=44100,2,96
    subprocess.run([encoder,'-v','error','-xerror','-nostdin','-y','-threads','1','-filter_threads','1',
                    '-i',str(source),'-map_metadata','-1','-acodec','libmp3lame','-ar',str(rate),
                    '-ac',str(channels),'-b:a',str(bitrate)+'k','-write_xing','1',str(output)],check=True)

def render(encoder,old):
    provenance()
    driver.render()
    (stage/'audio').mkdir(parents=True,exist_ok=True)
    for name in edition:encode(name,stage/'audio'/(name+'.mp3'),encoder,old)
    driver.publish(studio/'Art/Chenar/PhoneCredits.txt',stage/credits)
    names=['audio/'+name+'.mp3' for name in edition]+[credits]
    results={name:sha(stage/name) for name in names}
    (driver.cache/'Portable.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf8')
    print('Staged',len(edition),'tracks and cues plus credits in',stage,flush=True)
    return results

def verify(dist,results):
    altered=[k for k,h in results.items() if not (dist/k).is_file() or sha(dist/k)!=h]
    if altered:raise SystemExit('Build differs from generated files '+', '.join(altered))
    print('Verified all audio and credit hashes in',dist)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--encoder',default=os.getenv('CHENAR_PHONE_FFMPEG','ffmpeg'),help='FFmpeg for FM, DJ and driving cues')
    parser.add_argument('--legacy',type=Path,help='Optional existing SecondSun/dist/audio directory')
    choices=parser.add_mutually_exclusive_group()
    choices.add_argument('--verify',type=Path)
    choices.add_argument('--publish',type=Path)
    opt=parser.parse_args()
    old=opt.legacy
    dest=opt.verify or opt.publish
    if old is None and dest and dest.resolve().parent.name=='Northbound':
        old=dest.resolve().parents[1]/'SecondSun'/'dist'/'audio'
    results=render(opt.encoder,old)
    if opt.verify:verify(opt.verify,results)
    if opt.publish:
        (opt.publish/'audio').mkdir(parents=True,exist_ok=True)
        for name in results:driver.publish(stage/name,opt.publish/name)
        verify(opt.publish,results)

if __name__=='__main__':main()
