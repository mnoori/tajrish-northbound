"""A tabletop tea urn and small convection plumes in the adjoining teahouse."""
from Form import *
from Signsmith import script
brass='bb783c';gold='ebc687';ebony='351b16';blue='145254'
def warm(m,center,phase=0.,d=1.):
    with m.at(center,phase*57,d):
        for a in [0.,pi*.5]:
            m.rect('Vapour',Z*.106,.112,.213,'ffffee',right=polar(a),uv=quv+[round(phase*4.),.0])
def samovar(m,where):
    with m.at(where,17.):
        m.bevel('Metal',O,(.304,.452,.018),.008,brass)
        m.bevel('Lustre',Z*.011,(.289,.442,.012),.005,gold)
        for x in [-.094,.094]:
            for y in [-.089,.089]:
                m.ball('Lustre',(x,y,.041),(.016,.014,.027),gold,n=9,v=6)
        m.bevel('Metal',Z*.073,(.238,.269,.041),.012,brass,steps=2)
        m.lathe('Lustre',O,[(.091,.098),(.104,.092),(.138,.077),(.169,.079),(.173,.102),(.189,.084),(.196,.081),(.211,.107),(.233,.11),(.276,.144),(.302,.152),(.364,.156),(.441,.148),(.489,.131),(.506,.149),(.519,.149),(.523,.011)],'dc9e59',n=36)
        for z,r,d in [(.106,.09,.004),(.161,.081,.006),(.197,.09,.004),(.226,.11,.006),(.294,.148,.006),(.41,.153,.005),(.498,.14,.004),(.521,.144,.004)]:
            m.hoop('Metal',Z*z,r,d,brass,n=30)
        for a in np.arange(28)*(tau/28):
            m.tube('DarkGlass',polar(a,.081)+Z*.115,polar(a,.08)+Z*.148,.0057,'230c07',n=5)
            p=polar(a,.154)+Z*.349
            m.ball('Metal',p,(.0075,.012,.045),gold,[degrees(a),0.,.0],n=6,v=4)
        for sign in [-1,1]:
            for x in [-.057,.057]:
                m.pipe('Metal',[(x,.12*sign,.434),(x,.188*sign,.436),(x,.213*sign,.405),(x,.213*sign,.347)],.0087,gold,n=9)
            m.tube('Timber',(-.074,sign*.213,.344),(.074,sign*.213,.344),.014,ebony,n=12)
            m.ball('Timber',(.0,.114*sign,.536),(.017,.014,.018),ebony,n=11,v=6)
        # Tea concentrate is brewed above the boiling water chamber.
        m.lathe('Metal',O,[(.52,.071),(.568,.075),(.579,.091),(.597,.09),(.599,.0)],gold,n=25)
        m.lathe('EnamelPaint',O,[(.599,.058),(.615,.066),(.647,.093),(.693,.084),(.719,.067),(.726,.052),(.727,.01)],'fff0d3',n=24)
        for z,r,col in [(.641,.088,blue),(.65,.093,blue),(.704,.076,brass),(.724,.068,blue)]:
            m.hoop('EnamelPaint',Z*z,r,.0023,col,n=24,sides=5)
        m.pipe('EnamelPaint',[(.0,-.054,.644),(.0,-.101,.658),(.0,-.127,.674),(.0,-.162,.727)],.013,'f5dcbc',n=11)
        m.hoop('EnamelPaint',(.0,.095,.674),.044,.008,blue,n=21,axis=X)
        m.ball('EnamelPaint',Z*.727,(.062,.062,.017),'f3d8ad',n=14,v=7)
        m.ball('Lustre',Z*.756,.017,gold,n=13,v=7)
        # Tapered tap and a dark wooden butterfly key.
        m.pipe('Metal',[(.101,0,.248),(.208,0,.248),(.226,0,.234),(.226,0,.199)],.0149,gold,n=12)
        m.tube('Lustre',(.194,0.,.236),(.194,0.,.296),.0136,brass,n=13)
        m.tube('Timber',(.194,-.039,.296),(.194,.039,.296),.0104,ebony,n=11)
        warm(m,[.0,-.16,.726],1.24,.79)
def silver(m,p):
    # Spoon on the folded paper, its rolled edge and recessed bowl.
    with m.at(p,-17.):
        m.ball('Lustre',X*.044,(.024,.016,.0034),'b1a79b',n=16,v=6)
        m.tube('Chrome',X*.028,X*(-.06),.0034,'c8b69c',n=8)
        m.ball('Lustre',X*(-.065),(.017,.0074,.0031),'dcd4bd',n=10,v=5)
