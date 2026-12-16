"""Pull the audition slate into one WAV, without changing any of the source takes."""
from DialogueSource import cache
from pathlib import Path
import wave,sys,array,base64,math
if __name__=='__main__':
    vals=array.array('h')
    fs=16000
    for n in sys.argv[2:]:
        with wave.open(str(cache/sys.argv[1]/(n+'.wav')),'rb') as r:
            f=r.getframerate();x=array.array('h',r.readframes(r.getnframes()))
            assert r.getnchannels()==1 and r.getsampwidth()==2
        threshold=max(140,max(x)*.119)
        m=[j for j,v in enumerate(x) if abs(v)>threshold]
        if not m:m=[0,len(x)]
        a=max(0,m[0]-int(f*.11));b=min(len(x),m[-1]+int(f*.163))
        vals.extend(x[int(a+j*f/fs)] for j in range(int((b-a)*fs/f)))
        vals.extend([0]*int(.278*fs))
    temp=cache/'slate.wav'
    with wave.open(str(temp),'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(fs);w.writeframes(vals.tobytes())
    print(base64.b64encode(temp.read_bytes()).decode('ascii'),end='')
