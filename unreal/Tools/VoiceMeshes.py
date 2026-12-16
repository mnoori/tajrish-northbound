"""Offline face animation bake. Runs only in CharacterLab with RigLogic.
The stock editor solver makes its controls. The exact character and the nonlinear
joint and shape correctives are then evaluated at every frame by PortraitMaps.
Skips occupied output areas. Use a new version for a changed set of takes.
"""
import os,sys,shutil,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from DialogueData import *
import unreal as u
def bake(actor):
    who=roles[actor]
    to=source/who
    to.mkdir(parents=True,exist_ok=True)
    known=(rig/who/'channels.txt').read_text().splitlines()
    commands=[];info=[]
    for key,num,t in rows():
        if num!=actor:continue
        item=load(key)
        assert item['rate']==30 and abs(len(item['values'])/item['rate']-t)<.075,(key,t)
        keys=[a.replace('expressions_','expressions.') for a in item['names']]
        active=[i for i,name in enumerate(keys)
                if name in known and name.split('.')[-1].startswith(('mouth','jaw','tongue','nose'))]
        assert len(active)>58
        names=[]
        for j,frame in enumerate(item['values']):
            path='Line%05d'%len(commands)
            cues=[keys[i]+'='+str(round(max(0.,min(frame[i],1.)),6)) for i in active if abs(frame[i])>.00005]
            names.append(path)
            commands.append(' '.join([path]+cues))
        info.append(dict(key=key,sample=item['rate'],wave=item['wave'],duration=t,names=names))
    u.log('TJ face takes '+who+' '+str(len(info))+' '+str(len(commands)))
    index=to/'TakeList.json'
    if index.exists():
        if clips(who)!=info:raise RuntimeError('Voice sources changed for '+who)
        if all((to/(line.split(' ')[0]+'.pose')).is_file() for line in commands):return
    (to/'actions.txt').write_text('\n'.join(commands)+'\n',encoding='utf-8')
    filename=who+'_Head.dna'
    if not (to/filename).exists():shutil.copyfile(rig/who/filename,to/filename)
    n=u.PortraitMaps.bake_expressions(str(to),who)
    u.log('TJ face baked '+who+' '+str(n))
    assert n==len(commands)+1,(who,n,len(commands))
    assert (to/'bind.pose').read_bytes()==(rig/who/'bind.pose').read_bytes(),who+' identity mismatch'
    index.write_text(json.dumps(info,ensure_ascii=False,indent=1),encoding='utf-8')
for i in select_tracks(os.environ.get('TAJRISH_SPEAKERS','all')):bake(i)
u.log('TJ face finished')
