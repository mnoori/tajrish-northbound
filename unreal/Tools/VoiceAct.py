"""Offline audio-driven controls for the local, fictional cast.
Run in CharacterLab with the MetaHumanAnimator editor plugin. Nothing runs in the game.
The Unreal python helper lives in the installed engine's MetaHumanAnimator plugin.
"""
from pathlib import Path
import os,json,hashlib,sys,wave,traceback
import unreal as u
repo=Path(__file__).resolve().parents[1]
out=repo/'_work'/'DialoguePoses'
out.mkdir(parents=True,exist_ok=True)
plugin=Path(os.environ['TAJRISH_ENGINE'])/'Engine'/'Plugins'/'MetaHuman'/'MetaHumanAnimator'
sys.path.insert(0,str(plugin/'Content'/'Python'))
import process_audio_performance as epic
def say(*a): u.log('TJ lips '+' '.join(map(str,a)))
def take(key):
    assert key.isalnum(),key
    path=repo/'Art'/'Audio'/('VO_'+key+'.wav')
    with wave.open(str(path),'rb') as f:duration=f.getnframes()/f.getframerate()
    src=hashlib.sha256(path.read_bytes()).hexdigest()
    root='/Game/AudioStage'
    lod='VO_'+key
    library=u.EditorAssetLibrary
    sound=root+'/'+lod
    task=u.AssetImportTask()
    for opt,val in dict(filename=str(path),destination_path=root,destination_name=lod,replace_existing=True,automated=True,save=False).items():
        task.set_editor_property(opt,val)
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    assert u.load_asset(sound),sound
    mood,amount=('Neutral',.5)
    opts=os.environ.get('TAJRISH_DELIVERY','Neutral,0.5,FullFace,Disabled').split(',')
    mood,amount,mask,head=opts
    performance=epic.create_performance_asset(sound,root,asset_name='Take_'+key,mood=mood,mood_intensity=float(amount),process_mask=mask,head_movement_mode=head)
    say('new',key,duration,performance.get_name(),opts)
    performance.set_blocking_processing(True)
    code=performance.start_pipeline()
    n=performance.get_number_of_processed_frames()
    say('done',key,code,n)
    assert n>0
    try:
        fps=performance.get_editor_property('frame_rate')
        freq=fps.numerator/fps.denominator
    except Exception:
        freq=min([24.,25.,30.,48.,50.,60.],key=lambda x:abs(n/duration-x))
        say('fps',n/duration,freq,[k for k in dir(performance) if 'rate' in k])
    frames=performance.get_animation_data()
    f=frames[n//2]
    keys=sorted(f.animation_data.keys())
    say('channels',key,len(frames),len(keys),keys[:4])
    table=[]
    for snap in frames:
        data=dict(snap.animation_data)
        table.append([round(float(data.get(k,0)),6) for k in keys])
    assert len(keys)>20
    doc=dict(wave=src,clip=key,rate=freq,duration=duration,options=opts,names=keys,values=table)
    (out/(key+'.json')).write_text(json.dumps(doc,separators=(',',':')),encoding='utf8')
    return len(frames)
def run():
    keys=os.environ.get('TAJRISH_VOICE','brother').split(',')
    say('editor',u.SystemLibrary.get_engine_version(),len(keys))
    for key in keys:take(key)
    say('pass',len(keys))
run()
