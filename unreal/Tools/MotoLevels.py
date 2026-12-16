"""View-distance detail, occlusion and the unoccupied electrical state for two wheelers."""
from Levels import *
from Fanous import access
from Peyk import SKUS

def unlit(lev):
    out=[]
    for tag,v,r,f in lev:
        if tag in ('StopStrip','TurnStrip'):
            albedo=vec(154,21,13) if tag=='StopStrip' else vec(211,100,15)
            tag='Car';v['c'][:,:3]=albedo
        elif tag in ('Light','White','Sign'):
            dark=v['p'][:,0]<.26
            v['c'][dark,:3]=np.minimum(255.,v['c'][dark,:3]*.898)
            v['c'][~dark,:3]=v['c'][~dark,:3]*.721
            tag='Metal'
        out.append((tag,v,r,f))
    return united(out)

def simplify(lev,stage,wheel=False):
    # Keep real glass, spoke thickness, number plates and the fitted helmet up close.
    result=[]
    for row in lev:
        key,v,r,f=row
        if key in ('Glass','Shadow'):
            if key=='Glass' and stage>1:continue
            result.append(row);continue
        if key in ('Light','White','Sign','TurnStrip','StopStrip'):
            if key=='White' and stage>1:continue
            result.extend(coach([row],stage,wheel));continue
        if key.startswith('Moto'):
            result.append(cut(row,.267 if stage==1 else .062,32));continue
        if key=='Sidewalls':
            result.append(remap(cut(row,.394 if stage==1 else .177),(.861,.023)))
            continue
        if len(f)>411:
            t=.009 if stage==1 else .026
            row=prune(row,t*2,t)
            if not len(row[3]):continue
        val={'Rubber':(.742,.049),'Chrome':(.223,.81),'Metal':(.369,.686),'Car':(.202,.354),'DarkGlass':(.124,.549)}.get(key,(.631,.082))
        result.append(remap(cut(row,.359 if stage==1 else .129,27),val))
    return result
def build():
    names=[]
    for key,*_ in SKUS:
        for suffix in ('Still','Body','Rider','Helmet','Fork','Axle'):
            if (cache/(key+suffix+'.tj')).exists():names.append(key+suffix)
    for name in names:
        lev=read(name)[0]
        still=name.endswith('Still')
        wheel=name.endswith('Axle')
        if still:lev=unlit(lev)
        access(lev,22 if still else 26)
        # Tyre contacts and the centre of each spoked hub stay visible. Fall back to
        # the coloured rim and drum at under 20 pixels on a 1080p monitor.
        middle=simplify(lev,1,wheel)
        far=simplify(lev,2,wheel)
        thresholds=[1.,.091,.041] if still or name.endswith('Body') else [1.,.042,.019]
        if name.endswith('Helmet'):thresholds=[1.,.033,.014]
        publish(name,[lev,middle,far],thresholds)
if __name__=='__main__':build()
