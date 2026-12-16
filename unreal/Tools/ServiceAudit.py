"""Validate the authoring sample set and the audio in the packaged café scene."""
import csv,io,json,hashlib
from pathlib import Path
import numpy as np
from scipy.io.wavfile import read
from scipy.signal import correlate,butter,sosfilt
root=Path(__file__).resolve().parents[1]
source=root/'_work'/'Terrace'
def get(f):
    s,x=read(f)
    assert x.dtype==np.dtype('int16')
    return s,x.astype(float)/32768.
def peaks(file):
    s,x=get(file)
    assert x.shape[1]==2 and len(x)>18*s and np.abs(x).max()<.99998 and s==48000
    filt=butter(4,[990,4500],fs=s,btype='bandpass',output='sos')
    x=sosfilt(filt,x,axis=0)
    out=[]
    for k,l,t in [(0,1,2.2),(2,1,6.633333),(0,0,7.266667),(1,1,11.366667),(2,0,11.70),(1,0,16.433333)]:
        pitch=1.003+k*.018+.009*np.sin(t*.771)
        r,y=get(root/'Art'/'Audio'/('LiftGlass.wav' if l else 'OnPorcelain.wav'))
        ref=sosfilt(filt,np.interp(np.arange(.278*s)*r*pitch/s,np.arange(len(y)),y))
        ref/=np.linalg.norm(ref)
        sel=x[round((t-.21)*s):round((t+.525)*s)]
        score=np.column_stack([correlate(q,ref,mode='valid')for q in sel.T])
        m=np.linalg.norm(score,axis=1)
        ix=m.argmax()
        ratio=float(m[ix]/np.linalg.norm(sel[ix:ix+len(ref)]))
        o=1000*(ix/s-.21)
        lchan,rchan=np.abs(score[ix])
        out.append([k,'lift' if l else 'rest',t,round(o,2),round(ratio,4),round(float(lchan),4),round(float(rchan),4)])
        if k!=2:
            # Only the two people near the camera are required to be audible.
            # The third prop can be masked or attenuated below the noise floor.
            assert ratio>.241 and abs(o)<115.,out
            assert (rchan>lchan if k==0 else lchan>rchan),out
    return out

def gather(file):
    refs=json.loads((source/'ServiceCheck.json').read_text())
    assert len(refs)==10
    for name,h in refs.items():
        p=(root/name).resolve()
        assert p.is_relative_to(root)
        assert hashlib.sha256(p.read_bytes()).hexdigest()==h,('Stale terrace study. Run TrayCheck.py full',name)
    data=[]
    for i in (1,4,10):
        values=np.loadtxt(source/('Check%02d.tsv'%i),skiprows=1)
        assert values.shape==(1040,20) and np.isfinite(values).all()
        assert np.min(values[:,1:18])>=-.028
        data.append(values)
    reach=np.min([a[:,17].min()for a in data])
    touch=max(a[:,8 if i==2 else 5].min()for i,a in enumerate(data))
    tick=peaks(file)
    summary=io.StringIO()
    writer=csv.writer(summary,delimiter='\t',lineterminator='\n')
    writer.writerow(['actor','phase','event_sec','shift_ms','match','left','right'])
    writer.writerows(tick)
    doc=f"""| Tea on the terrace | {sum(len(x)for x in data):,} authoring poses | Sampled at 40 Hz. Closest nominal head to rim distance {reach:.2f} mm. The free hand reaches within {touch:.2f} mm of each guest's table or page. Vertex distances to analytic shapes on the source meshes exclude live facial deformation and interpolation. |
| Table audio | 4 nearby contacts | Detected each lift and set down for the two closest guests in the packaged stereo recording. Each was louder on its own side. The more distant table is excluded from the pass condition. |
"""
    return summary.getvalue(),doc
def include(z,mix):
    z.writestr('Barg/Audio.tsv',mix)
    for s in ('ServiceCheck.json','Check01.tsv','Check04.tsv','Check10.tsv'):
        z.write(source/s,'Barg/'+s)
    z.writestr('Barg/About.txt','Checks of three source clips. The first column is seconds. Columns 2 to 18 are minimum clearances in millimetres. The final two columns are hand elevation and reach in cm. R and L are the two hands. A and B are sleeves. Book distances apply only to reader 10. Audio.tsv reports cross-correlation against pitch-adjusted isolated sounds in the mixed stereo game output. Shift is relative to the simulated contact trigger, including capture offset. Actors 0 and 1 are the two guests in front of the listener. Actor 2 sits at the far table.\n')
