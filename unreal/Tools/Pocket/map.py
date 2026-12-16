import sys,json,os,numpy as np,collections
from pathlib import Path
root=Path(__file__).resolve().parents[2]
os.chdir(root);sys.path.insert(0,str(root/'Tools'))
import Route as r
out=Path(os.environ['TAJRISH_PLAN'])/'Mobile/SecondSun/dist/data'
layers=[[] for i in range(6)]
cache=set()
for label in ['Valiasr','Surrounds','StreetPlan']:
 d=json.loads((root/'Art/Map'/(label+'.json')).read_text(encoding='utf8'))
 for i,v,t in d['ways']:
  if i in cache:continue
  cache.add(i)
  if 'highway' in t:
   hw=t['highway'];z=4 if hw in ['primary','tertiary','secondary','trunk'] else 3 if hw in ['unclassified','residential','service','living_street'] else 2
  elif 'building' in t:z=0
  elif 'waterway' in t or t.get('natural')=='water':z=1
  elif t.get('leisure')=='park' or t.get('landuse') in ['grass','orchard','forest','greenfield']:z=5
  else:continue
  if label=='StreetPlan':v=[d['nodes'][str(n)] for n in v]
  p=np.array([r.basis@(r.ecef(*w)-r.origin) for w in v])
  if p.max(0)[0]<-1480 or p.min(0)[0]>490 or p.max(0)[1]<-1300 or p.min(0)[1]>530:continue
  layers[z].append(np.rint(p).astype(int).ravel().tolist())
print([len(u) for u in layers])
(out/'plan.json').write_text(json.dumps(layers,separators=(',',':')))
