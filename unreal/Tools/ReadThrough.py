from VoiceSource import local
from piper_tts import PiperVoice,SynthesisConfig
import numpy as np
import soundfile as sf
import scipy.signal as ss
def engine():return PiperVoice.load(local/'model.onnx')
def say(v,i,line,tempo=1.,noise=.56):
    cfg=SynthesisConfig(speaker_id=i,noise_scale=noise,length_scale=tempo,noise_w_scale=.75)
    return np.concatenate([c.audio_float_array for c in v.synthesize(line,cfg)])
if __name__=='__main__':
    v=engine()
    text='اِین دَفعه، تاکسی رو دُنبال نَکُن. تو آینه نِگاه کُن!'
    print([ ''.join(a) for a in v.phonemize(text)])
    for i in range(7):
        x=say(v,i,text)
        print(i,round(len(x)/22050,2))
        sf.write(local/f'take{i}.wav',ss.resample_poly(x,320,441),16000)
