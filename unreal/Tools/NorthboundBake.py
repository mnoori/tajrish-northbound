"""Compile the three original shop artworks and HUD sheets without touching the skyline."""
from pathlib import Path
source=Path(__file__).resolve().with_name('Bake.py')
exec(source.read_text(encoding='utf8').rsplit('\nmain()',1)[0],globals())
def paint(mat_id,source_name,bright=0.,paper=False):
    imp(art/'Northbound'/(source_name+'.png'),'T_'+source_name,'label')
    begin(mat_id,two=True)
    tc0=node('TextureCoordinate')
    albedo=sample(source_name)
    grit=sample('Dust_D',uv=mul(tc0,2.23))
    base=hlsl("""float3 ink=pow(max(0.00001,Print.rgb),.96);
    return ink*PaperColor.rgb*lerp(.889,1.097,saturate(.16+DustTex.r*1.6));""",Print=albedo,PaperColor=c,DustTex=grit)
    pin(base,'BASE_COLOR')
    pin(mul(base,bright),'EMISSIVE_COLOR')
    pin(hlsl('return saturate(R+.35*(T.x-.19));',num=1,R=const(.68 if paper else .452),T=grit),'ROUGHNESS')
    pin(const(.262 if paper else .347),'SPECULAR')
    if not paper:pin(const(.148),'METALLIC')
    finish()
paint('ShemiranPrint','PosterSheet',.145,True)
paint('SimorghPaint','Simorgh',.080)
paint('Handbill','Placards',.11,True)
for f in sorted((art/'Type').glob('Atlas*.png')):imp(f,'T_'+f.stem,'ui')
jobs=['obj_'+v.split('\t')[0] for v in (root/'Content'/'Drive'/'Northbound.plan').read_text(encoding='utf8').splitlines() if v.strip()]
bake_objects()
emit('Northbound ready '+str(len(jobs)))

