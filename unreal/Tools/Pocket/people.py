"""Small street pedestrians exclusively from MakeHuman CC0 and original wardrobe.
The walking weights use the same joint families as the full game's control rig.
No Epic models, character photos or character texture atlases are exported."""
import os, sys, struct
from pathlib import Path
parent=Path(__file__).resolve().parents[1]
os.chdir(parent.parent);sys.path.insert(0,str(parent))
from Cast import Body,archetypes,fabric,dt,np
work=Path('_work/Pocket')
for i in [1,2,3,4,5,6,7,8,10,11]:
 gender,age,a,b,outfit,hair,shoes,brow,skin,cloth,dye,scarf,h=archetypes()[i]
 if i==6:cloth=fabric('4e4b46','292e3f',1)
 if i==10:cloth=fabric('ffce71','3c5b52',.98)
 body=Body(gender,age,a,b,'stand',h)
 body.wear('clothes',outfit,outfit,cloth)
 body.wear('clothes',shoes,shoes,'353435' if i%2 else 'e7d8be')
 body.wear('hair',hair,hair,['342223','4e322a','291d19','2a2029','674133','8a7660'][i%6])
 body.wear('eyebrows',brow,brow,'3a271b')
 body.wear('eyes','low-poly','Iris','352427')
 body.face(['b16e4f','d49370','ac7659','ca8f76','e1a980'][i%5])
 body.finalize(scarf)
 blob=bytearray(struct.pack('<II',0x34314a54,len(body.parts)))
 for raw in body.parts:
  label,v,rig,f=body.section(*raw)
  # Keep joint weights as two half precision channels on the phone.
  v['uv'][:,0]=rig[:,0]-rig[:,2]
  v['uv'][:,1]=rig[:,1]-rig[:,3]
  label=label.encode('ascii')
  blob+=struct.pack('<III',len(label),len(v),f.size)+label+v.tobytes()+f.tobytes()
 (work/f'Walker{i:02}.tj').write_bytes(blob)
 print(i,len(blob),flush=True)
