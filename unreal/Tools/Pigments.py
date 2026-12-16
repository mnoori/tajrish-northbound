# Sample the on-disk colour fields. The output is a table of multipliers,
# never an edited texture or a replacement face asset.
from Tailor import *
from PIL import Image
def pigment(tag):
    raw,ll=unpack(target/(tag+'.tj'))
    name,v,r,f=next(s for s in ll[0] if s[0].startswith('Portraiture'))
    who=name[len('Portraiture'):]
    base=cache.parent/'Characters'
    src=base/'Performances'/who/(who+'_Basecolor.png')
    if not src.exists():src=base/(who+'_Basecolor.png')
    def rgb(tex,section,ok):
        with Image.open(tex) as field:
            uv=section['uv'][ok]%1.
            return np.array([field.getpixel(tuple(np.int32(p)))[:3] for p in uv*[field.width,field.height]])/255.
    k,t,rt,ft=next(s for s in ll[0] if s[0].startswith(('Young','Adult')))
    gender='female' if 'female' in k else 'male'
    age='young' if k.startswith('Young') else 'middleage'
    hands=art/'Cast'/'Library'/'skins'/(age+'_caucasian_'+gender)/(age+'_lightskinned_'+gender+'_diffuse.png')
    P=v['p']*100
    C=v['c']/255.
    high=P[:,2]-np.median(r[:,13])
    ok=(v['n'][:,0]>.57)&(abs(P[:,1])>2.71)&(abs(P[:,1])<5.09)&(high>-.01)&(high<2.79)&(C[:,0]<.16)&(C[:,1]<.32)&(C[:,3]>.64)
    if ok.sum()<5:ok=(v['n'][:,0]>.67)&(abs(P[:,1])<4.91)&(high>6.3)&(C[:,0]<.09)&(C[:,1]<.07)
    cheek=np.median(rgb(src,v,ok),0)**2.2*[1.193,1.185,1.073]
    finger=(rt[:,1]>.77)&(t['p'][:,2]<1.)&(abs(t['p'][:,1])>.176)
    albedo=np.median(rgb(hands,t,finger),0)**2.2
    current=albedo*(np.median(t['c'][finger,:3],axis=0)/255.)**2.2
    old=albedo*(.453*np.array([.95,.941,.923])+.547*(np.median(t['c'][finger,:3],axis=0)/255.)**2.2)*[.958,1.051,1.112]
    print(who,ok.sum(),finger.sum(),np.rint(255.*np.array([cheek,albedo,old])**(1/2.2)).astype(int).ravel(),flush=True)
    return dict(cheek=cheek.tolist(),base=albedo.tolist(),original=old.tolist())
if __name__=='__main__':
    result={tag:pigment(tag) for tag in cast}
    assert all(np.all(np.isfinite(rec['cheek']+rec['base'])) for rec in result.values())
    (cache.parent/'Pigments.json').write_text(json.dumps(result,indent=2))
