"""Rasterize vector typography to transparent game atlases. No OS fonts used at runtime."""
from Captions import *
from PIL import ImageDraw,ImageFont,Image
import math
def printplate():
    words=captions().items
    maximum=4096
    sheets=[]
    lines=[]
    def page():
        im=Image.new('RGBA',(maximum,maximum),(255,255,255,0))
        sheets.append(im)
        return ImageDraw.Draw(im)
    definitions=[]
    for tag,(label,face,sz,weight,track) in words.items():
        f=font(sz,face,weight)
        s=shape(label) if face=='fa' else label
        def layout(s,f,track):
            pos=[];x=0.
            for ch in list(s) if track else [s]:
                if ch!=' ':
                    a,b,c,d=f.getbbox(ch)
                    pos.append((ch,x,a+x,b,c+x,d))
                x+=f.getlength(ch)+track
            a=min(i[2] for i in pos);b=min(i[3] for i in pos)
            c=max(i[4] for i in pos);d=max(i[5] for i in pos)
            return math.floor(a),math.floor(b),math.ceil(c-a),math.ceil(d-b),pos
        a,b,w,h,pos=layout(s,f,track)
        if not 0<w<=maximum-24:raise ValueError((tag,s,w))
        # baseline relative to the centre of an H, for stable digits and bilingual menu lists
        _,top,_,bottom=f.getbbox('۳' if face=='fa' else 'H')
        mid=(top+bottom)*.5-b
        definitions.append((tag,f,pos,sz,a,b,w,h,mid))
    # Stable skyline packing. Never clip a small dot below the Persian baseline.
    draw=page();pad=4
    rows=[];nextY=0
    for tag,f,pos,sz,a,b,w,h,mid in sorted(definitions,key=lambda v:-v[7]):
        ww=w+pad*2;hh=h+pad*2
        options=[row for row in rows if row[1]>=hh and row[2]+ww<=maximum]
        if options:dest=options[0]
        else:
            if nextY+hh>maximum:draw=page();rows=[];nextY=0
            dest=[nextY,hh,0];rows.append(dest);nextY+=hh
        x,y=dest[2]+pad,dest[0]+pad
        dest[2]+=ww
        for ch,dx,*_ in pos:
            draw.text((round(x-a+dx),y-b),ch,font=f,fill=(255,255,255,255))
        lines.append(f'{tag}\t{len(sheets)-1}\t{x}\t{y}\t{w}\t{h}\t{sz}\t{mid}')
    # A small library of procedural masks for the graphics drawn by the HUD.
    shapes=[
        ('glow',256,256,lambda x,y:(np.clip(1-(2*x-1)**2-(2*y-1)**2,0,1))**2.73),
        ('disc',180,180,lambda x,y:np.clip((1-(x*2-1)**2-(y*2-1)**2)*56,0,1)),
        ('haze',768,8,lambda x,y:1-(x*x*(3-2*x))),
        ('edge',8,256,lambda x,y:1-(y*y*(3-2*y))),
        ('shade',8,256,lambda x,y:y*y*(3-2*y)),
        ('halo',256,256,lambda x,y:np.clip(1.-np.abs(np.sqrt((2*x-1)**2+(2*y-1)**2)-.944)*21.,0,1)**.65),
    ]
    for tag,w,h,func in shapes:
        ww,hh=w+2*pad,h+2*pad
        if not 'dest' in locals() or dest[1]<hh or dest[2]+ww>maximum:
            if nextY+hh>maximum:draw=page();rows=[];nextY=0
            dest=[nextY,hh,0];nextY+=hh
        x,y=dest[2]+pad,dest[0]+pad;dest[2]+=ww
        xx,yy=np.meshgrid(np.linspace(0.,1.,w),np.linspace(0.,1.,h))
        q=func(xx,yy);q=np.clip(q,0.,1.)
        # Draw monochrome procedural masks directly into the new atlas.
        pix=sheets[-1].load()
        for j in range(h):
            for k in range(w):pix[x+k,y+j]=(255,255,255,int(255*q[j,k]))
        lines.append(f'{tag}\t{len(sheets)-1}\t{x}\t{y}\t{w}\t{h}\t{h}\t{h/2}')
    for k,s in enumerate(sheets):
        s.save(art/'Type'/f'Atlas{k}.png',compress_level=4)
    print(len(words),'type elements, sheets',len(sheets),'last height',nextY)
    (data/'type.tsv').write_text('\n'.join(lines)+'\n',encoding='utf8')
if __name__=='__main__':printplate()
