"""Additional conversational lines. Develop with the offline studio, ship as sound waves."""
from pathlib import Path
import csv,hashlib
def phrases():
    topics={}
    for s in (Path(__file__).parent/'CityLines.txt').read_text(encoding='utf8').splitlines():
        if not s.strip() or s.startswith('#'):continue
        if s.startswith('['):
            topic=s.strip('[]')
            assert topic not in topics
            topics[topic]=[]
            continue
        fa,en,*pronunciation=s.split('|')
        topics[topic].append((fa,en,pronunciation[0] if pronunciation else fa))
    assert all(len(v)==12 for v in topics.values())
    return topics
def register(line,actors):
    for topic,items in phrases().items():
        for i,text in enumerate(items):line(topic+str(i),actors[i],*text)
def sheet(folder,keys=(),attempt=0,replacements=None):
    from Screenplay import local_cast
    order=phrases()
    folder.mkdir(exist_ok=True,parents=True)
    path=folder/('lines%d.tsv'%attempt)
    p=0
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        t=csv.writer(f,delimiter='\t')
        t.writerow(('ID','Role','Farsi','Emote','Temperature','Seed'))
        for i,a in enumerate(local_cast):
            for topic,items in order.items():
                key=topic+str(i)
                if keys and key not in keys:continue
                fa,en,pronounce=items[i]
                pronounce=(replacements or {}).get(key,pronounce)
                seed=121+int(hashlib.sha256((key+'Tehran'+str(attempt)).encode()).hexdigest()[:7],16)%999991
                t.writerow((key,a,pronounce,.526+.052*(seed%6)/5,.537+.068*(seed%9)/8,seed))
                p+=1
    print('Scheduled',p,'at',path)
if __name__=='__main__':
    from DialogueSource import cache
    sheet(cache/'avenue')
