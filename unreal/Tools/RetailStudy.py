from Form import *
def shopcams():
    seen={}
    stations={}
    for tag in ('Shared','DriveSouth'):
        for line in (data/(tag+'.plan')).read_text().splitlines():
            vals=line.split()
            if not vals or not vals[0].startswith('Dokan'):continue
            j=int(vals[0][-2:])
            p=arr([float(f) for f in vals[1:4]])
            yaw=float(vals[4])
            m=rot(yaw)
            extent=float(vals[7])
            if j not in seen:seen[j]=(p,m,extent)
    card=[];close=[];curb=[];reverse=[];loose=[]
    def place(book,j,h,w,eye,target):
        x,m,scale=seen[j]
        p=x+m@(arr(eye)*vec(scale,1.,1.))
        view=x+m@(arr(target)*vec(scale,1.,1.))-p
        yaw=degrees(atan2(view[1],view[0]))
        pitch=degrees(atan2(view[2],dist(view[:2])))
        book.append(' '.join('%.6f'%f for f in [*p,yaw,pitch,w,0.])+' XYZ')
    for j in range(35):
        if j not in seen: print('omitted',j);continue
        scale=seen[j][2]
        place(card,j,0.,71.,(.0,-max(6.037,6.07*scale),1.883),(.01,.0,2.067))
        place(close,j,0.,61.,(-1.032,-1.74,1.629),(.361,.36,1.561))
    for row in (root/'_work'/'SignFaces.tsv').read_text().splitlines():
        if not row.endswith('free'):continue
        label,mat,x,y,z,*_=row.split()
        if label.startswith('Dokan'):
            j=int(label[-2:])
            place(loose,j,0.,59.,(float(x)-.186,-1.416,float(z)-.139),(float(x),float(y),float(z)))
        elif label=='MahBooks':
            loose.append('%.6f %.6f %.6f 1.281 0 48 0 XYZ'%(float(x)-1.51,float(y)-.034,float(z)))
    for j in [3,18,1,0,5,6,8,26,7,14,10,11,31]:
        if j in seen:
            place(curb,j,0.,73.,(-6.713,-3.283,1.611),(.731,-1.34,1.819))
    for j in [0,1,5,6,17,29]:
        for side in (1,-1):
            x=2.473*(1 if j%4 in [0,3] else -1)
            place(reverse,j,0.,48.,(x+1.84*side,-1.92,2.61),(x,-1.037,3.402+.077*(j%5)))
    for name,lines in [('Printed',loose),('TwoSides',reverse),('Parade',card),('Cases',close),('FollowShops',curb)]:
        (data/(name+'.cameras')).write_text('\n'.join(lines)+'\n')
    print('Frames',len(card),len(close),len(curb))
if __name__=='__main__':shopcams()
