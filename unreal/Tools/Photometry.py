"""Read-only light metering on the two original RGBE sky panoramas."""
import numpy as np
from pathlib import Path
for name in ['Afternoon','Apricot','Clouds','Twilight']:
    with (Path(__file__).resolve().parents[1]/'Art'/'Scans'/(name+'.hdr')).open('rb') as f:
        while f.readline().strip():pass
        _,h,_,w=f.readline().strip().split();h=int(h);w=int(w)
        RGBE=np.zeros([h,w,4],np.uint8)
        for row in range(h):
            head=f.read(4);assert head==bytes((2,2,w>>8,w&255))
            for channel in range(4):
                dst=RGBE[row,:,channel]
                x=0
                while x<w:
                    cnt=f.read(1)[0]
                    if cnt>128:
                        cnt-=128
                        dst[x:x+cnt]=f.read(1)[0]
                    else:dst[x:x+cnt]=np.frombuffer(f.read(cnt),dtype=np.uint8)
                    x+=cnt
    rgb=RGBE[:,:,:3].astype('f')*np.exp2(RGBE[:,:,3:].astype('f')-136.)
    luminance=rgb@np.array([.2126,.7152,.0722])
    y,x=np.unravel_index(np.argmax(luminance),luminance.shape)
    print(name,'sun yaw',(x/w-.5)*360-90,'alt',90-180*y/h,'peak',rgb[y,x])
    for a in [0,5,10,20,30,45,65,90]:
        print(a,np.round(np.median(rgb[int(h*(90-a)/180)],axis=0),3))
