"""A repeatable moving and static contact study, in each actor's chair frame."""
from Form import *
def build():
    lines=[]
    hip=np.loadtxt(data/'Covers.tsv')
    def view(i,rel,target,lens,sec):
        _,x,y,z,a,g,k=hip[i]
        D=rot(a)
        p=vec(x,y,z)+D@arr(rel)
        q=D@(arr(target)-arr(rel))
        row=[*p,degrees(atan2(q[1],q[0])),degrees(atan2(q[2],dist(q[:2]))),lens,0.,'XYZ']
        line=' '.join(('%.7f'%v if type(v)!=str else v) for v in row)
        if sec is not None:line+=' TEATIME %.6f'%sec
        lines.append(line)
    front=(1.021,.893,.82)
    centre=(.18,.067,.436)
    for t in [0.,2.99,4.19,4.86,7.17,9.67]:
        view(0,front,centre,44.,t)
    view(0,(.851,.362,.588),(.345,.14,.323),35.,1.)
    view(0,(.584,.599,.74),(.17,.03,.613),28.,4.92)
    view(0,(.737,-.45,.43),(.176,.0,.454),49.,4.86)
    view(0,(.63,-1.863,.85),(.634,0.,.461),66.,4.49)
    for t in [1.9,10.02,12.58,13.95,17.88]:
        view(1,(.847,-1.146,.881),(.164,.07,.441),42.,t)
    view(1,(.897,.323,.698),(.358,.134,.246),36.,8.5)
    view(1,(.693,.56,.75),(.19,.044,.647),27.,13.99)
    for t in [1.3,7.32,9.18,14.,21.88]:
        view(2,(1.147,.81,.846),(.211,.056,.436),51.,t)
    view(2,(.017,-.311,.779),(.624,.0,.204),42.,2.9)
    view(2,(.628,-.171,.514),(.627,-.04,.183),45.,2.9)
    view(2,(.886,-.027,.364),(.54,.072,.211),63.,2.9)
    view(2,(.189,.821,.30),(.478,.288,.226),39.,.7)
    (data/'Tea.cameras').write_text('\n'.join(lines)+'\n')
    lines=[]
    for i,t in [(0,4.92),(1,13.98),(2,9.29)]:
        h=[.64,.657,.684][i]
        for cam,lens in [((.353,-.46,h+.02),34.),((.41,-.166,h+.209),48.),((.032,-.475,h+.03),42.),((.21,.456,h+.049),36.),((.87,-.672,h+.22),42.)]:
            view(i,cam,(.15+.022*i,-.019,h-.027),lens,t)
        view(i,(.544,-.41,.499),(.41,.13,.32-.04*i),31.,0.)
        view(i,(.376,.313,.9),(.39,.138,.3-.04*i),36.,0.)
    (data/'Lip.cameras').write_text('\n'.join(lines)+'\n')
    lines=[]
    for prefix,at,look,angle,i in [('Drink',front,centre,44.,0),('GardenTea',(.73,-1.844,.714),(.665,0.,.411),68.,0),('Hands',(.92,.312,.61),(.362,.141,.32),39.,0),('Kaveh',(1.123,.619,.67),(.25,.033,.389),51.,2)]:
        lines=[]
        view(i,at,look,angle,None)
        (data/(prefix+'.cameras')).write_text(lines[0]+'\n')
if __name__=='__main__':build()
