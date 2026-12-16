"""Generate and verify an independent Vanak overlay without opening the editor."""
from plaza import Vanak
import paving,arcade,tea,checks,pack,review

def build():
    w=Vanak();paving.create(w);arcade.create(w);tea.create(w)
    w.save()
    pack.build()
    report=checks.check(w)
    assert not report['overlaps']
    assert not report['desktop']['contacts'] and not report['phone']['contacts']
    for data in report['clearance'].values():
        assert data['new']['exposed']==0 and data['new']['open']==0
    review.contacts(w);review.decoder();review.cameras(w)
if __name__=='__main__':build()
