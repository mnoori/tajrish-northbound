"""Apply or invert three Laleh-only edits in the material authoring script.

The script might have independent edits for props and other characters. Only
the exact scoped expressions below are patched. Unknown changes are refused.
"""
import ast

edits=(
('''            float streak=pow(saturate(.467+.556*sin(44.1*Root.x+6.48*sin(Root.y*8.1))),2.);
            float3 warm=float3(1.59,1.247,.914);
            float k=saturate(streak)*smoothstep(.02,.561,U);
            return T*lerp(float3(.584,.63,.582),warm,.31*q+k*.887);''',
 '''            float phase=33.5*Root.x+4.126*sin(9.4*Root.y+.93)+2.17*sin(12.56*Root.x+5.32*Root.y);
            float streak=pow(saturate(.46+.45*sin(phase)+.09*cos(13.7*Root.y-5.3*Root.x)),2.);
            float3 warm=float3(1.399,1.195,.991);
            float k=streak*smoothstep(.084,.61,U);
            return T*lerp(float3(.692,.717,.706),warm,.243*q+.618*k);'''),
('''"return .289+.137*R;" if who=='Laleh' ''',
 '''"return .359+.113*R;" if who=='Laleh' '''),
('''albedo=hlsl((root/'Tools'/'Beauty.ush').read_text(),Relief=cavity''',
 '''albedo=hlsl((root/'Tools'/('LalehSkin.ush' if who=='Laleh' else 'Beauty.ush')).read_text(),Relief=cavity''')
)
def decorate(raw,undo=False):
    src=raw.decode('utf8')
    cr='\r\n' if '\r\n' in src else '\n'
    for a,b in edits:
        if undo:a,b=b,a
        a,b=a.replace('\n',cr),b.replace('\n',cr)
        if src.count(a)!=1 or src.count(b)!=0:
            raise ValueError('Material hook has changed. Review the Laleh inputs before proceeding.')
        src=src.replace(a,b)
    ast.parse(src)
    return src.encode('utf8')
