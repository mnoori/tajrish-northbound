"""Check planters, trees and rail poles against occupied buildings."""
from basis import *
from audit import footprint
from mobile import CARS

def check():
    w=Layer();lots=[]
    for row in (STAGE/'Corners.plan').read_text('utf8').splitlines()+w.previous:
        f=row.split();p=arr(f[1:4]);q=footprint(f)
        if q is None or min(dist(p[:2]-w.O),dist(p[:2]-CENTER))>125 or p[2]-w.r.grade(p[:2])>4.8:continue
        lots.append((f[0],q))
    for j,row in enumerate((STAGE/'Corners.plan').read_text('utf8').splitlines()):
        f=row.split();n=f[0];p=arr(f[1:4])
        if min(dist(p[:2]-w.O),dist(p[:2]-CENTER))>128 or not n.startswith(('Cypress','Chenar','RingLamp','CornerPost','Shrub','CourtyardTree','CornerBloom','CornerAgave')):continue
        q=Point(p[:2])
        for name,body in lots:
            if body.distance(q)<(.45 if n.startswith(('Cypress','Chenar','RingLamp','CourtyardTree')) else .17):
                print(n,j+1,np.round(w.tolocal(p) if dist(p[:2]-w.O)<128 else p[:2]-CENTER,2),'on',name,np.round(body.distance(q),2))
if __name__=='__main__':check()
