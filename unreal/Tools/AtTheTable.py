"""Re-cut the café costumes for their sitting or working pose at every distance."""
from Dressmaker import *
from CardMaking import simplify

def suit(sections):
    return next(s for s in sections if s[0].startswith('male_'))
def character(i):
    name=('Seated%02d'%i) if i!=5 else 'Barista05'
    raw,levels=unpack(source(name))
    item=suit(levels[0])
    rest=suit(Levels.read('Local%02d'%i)[0])
    current=[s for s in levels[0] if s[0]!=item[0]]
    if i==5:
        # Shorter ease near the bib to maintain shirt/apron clearance.
        looks[i]=('Summer','Marl','e9d7bc','293646','f7dfbf','cab290',3,.013,.003,.872)
    cloth=panels(i,item,current,rest)
    count=sum(len(s[3]) for s in cloth)
    for lod,stack in enumerate(levels):
        before=len(suit(stack)[3])
        other=[s for s in stack if s[0]!=item[0]]
        if lod:other.extend(simplify(s,min(.54,max(.03,1.4*before/count))) for s in cloth)
        else:other.extend(cloth)
        levels[lod]=Levels.united(other)
    finish(name,raw,levels,hashlib.sha256(raw).hexdigest())
if __name__=='__main__':
    for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else (1,4,5,10)):character(i)
