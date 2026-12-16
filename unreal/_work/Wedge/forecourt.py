"""The trellis, kiosk and shop returns connect the east square to the approach."""
from wedge import *
from packet import pack

def terminal(w):
    # The local origin of the pre-authored JoubCross paving is in Tajrish.
    # Move its WALKING surface onto the break in the paving and align the blue
    # rail with the stub of the non-drivable visual lane. The raised stone pots
    # must stay on the deck at their true transformed locations.
    base=ph(w,-2.063,99.234,.142)
    scale=arr((1.347,.999,.966))
    angles=ramp(w.r,base[:2],-93.65)
    basis=axisrot(angles)*scale
    local=arr((-133.825075,-23.471975,-2.37645))
    origin=base-basis@local
    w.place('JoubCross',origin,angles,scale,292.,0)
    for t in [-1.,1.]:
        tip=local+rot(2.904)@arr((.346,t*4.267,.417))
        p=origin+basis@tip
        w.place('Shrub0',p,86.*t,.709,102.)
        w.place('CornerBloom2',p+Z*.203,111.*t,.77,103.)
    # Raised soil bed ties the ramp to the adjoining shop fronts.
    w.put('TreeBase',-9.116,99.255,90.,.095,(3.575,8.273,2.37),166.)
    w.plant(-8.831,98.845,.151,1.05,'Chenar01',False)
    w.plant(-10.73,99.812,.151,.696,'Cypress1',False)
    for x,y,s in [(-9.85,98.46,.814),(-7.97,100.52,.934),(-10.52,97.49,.754),(-7.27,97.76,.842)]:
        w.put('Shrub0',x,y,x*99.,.156,s,109.)
    w.flowers(-10.91,101.277,-6.87,101.276,7,.155,.82)
    w.flowers(-11.02,97.256,-6.71,97.241,7,.156,.87)
    # Low planting on the near side. Keep both paths from the rail clear.
    w.put('TreeBase',-1.998,100.93,0.,.151,(3.644,1.013,1.831),93.)
    for i in range(3):w.put('Boxwood%d'%(i%2),-3.71+1.72*i,100.997,0.,.189,.762,108.)
    w.flowers(-4.21,100.593,.209,100.559,8,.184,.821)
    # Retain the existing divider and its original shrubs. Cover the exposed
    # strip beneath the last reflector with a compact, curb-width soil bed.
    w.put('TreeBase',2.417,101.443,-1.72,.067,(.56,3.249,1.047),121.)
    w.flowers(2.416,100.609,2.409,102.298,4,.099,.51)

def facade(w):
    # Turn the first shopfront around the exact blank party wall. The rear
    # carries a sunset mountain mural, its parapet just below the first window.
    east=next(f for f,g in w.sites if f[0]=='Imarat06' and float(f[1])-CENTER[0]<0)
    w.shop_pair(east,1.,(21,30))
    a=arr(east[1:11]);rear=a[:3]+rot(a[3])[:,1]*(13.68*a[7]+.277)
    rear[:2]-=CENTER
    w.wall(1,*rear[:2],a[3]+180.,.688,.987,.098)
    # Complete the square's row. Buildings cover the slope beyond the walk and
    # maintain gaps at the two original corners.
    for x,y,angle,block,shops,size in [
       (-12.135,84.55,90.,'Imarat15',(6,22),(.983,.91,.959)),
       (-12.115,96.786,90.,'AtlasOffice02',(15,31),(1.017,.783,1.)),
       (-12.196,109.14,90.,'Imarat02',(28,4),(1.01,.914,1.023)),
       (19.674,99.508,-90.,'Imarat13',(17,11),(1.151,.818,.955))]:
        market_block(w,xy0(x,y),angle,block,shops,size,.086)
    # Face the return toward drivers coming out of the square. This second
    # concrete shell is visible on the right side of the approach too.
    opposite=next(f for f,g in w.sites if f[0]=='Imarat06' and 17.<float(f[1])-CENTER[0]<21.)
    w.shop_pair(opposite,1.,(1,25))
    w.wall(0,24.954,92.241,0.,.594,.866,.088)

def canopy(w):
    # Original pomegranate-juice kiosk, cloth sunshade, upholstered chairs,
    # bicycle, and guests. Leave the curb side as an open walking route.
    w.put('CornerKiosk1',-6.634,91.88,102.,.078,.931,182.)
    w.put('CornerVanakGuest2',-4.38,92.892,173.,.072,1.005,98.,True)
    w.put('CornerVanakGuest1',-4.092,91.892,154.,.072,.947,98.,True)
    w.put('CornerVanakCycle',-6.607,94.946,4.,.076,.947,118.)
    w.put('CornerVanakCafe',-4.814,86.184,122.,.074,1.,129.)
    w.put('CornerVanakShade',-4.814,86.184,77.,.074,1.,143.)
    w.put('CornerVanakCafe',-6.825,84.51,104.,.074,.954,129.)
    w.put('QueueBench',-3.862,80.623,83.,.074,.952,127.)
    w.put('QueueBench',2.187,62.153,109.,.113,.93,118.)
    w.put('CornerVanakCycle',-1.366,61.678,-81.,.116,.927,107.)
    # The gap between planting groups frames the mountains on the ceramic wall.
    for x,y,z,s,n in [
        (-.493,94.603,.072,.891,'Chenar05'),(-8.141,80.411,.072,.638,'Cypress0'),
        (-.309,81.189,.074,1.071,'Chenar02'),(2.621,69.603,.076,.787,'Chenar06'),
        (.836,58.202,.119,.891,'Chenar03'),(7.295,57.494,.119,.679,'Cypress2'),
        (-7.164,109.043,.117,.878,'Chenar04'),(15.562,105.62,.11,.842,'Chenar06'),
        (18.874,89.729,.11,1.034,'Chenar03'),(25.057,89.351,.073,.805,'Cypress0')]:
        w.plant(x,y,z,s,n)
    for x,y,z,a,s in [(-1.017,87.14,.078,93.,.916),(1.369,75.543,.074,94.,.982),
                       (5.507,60.413,.119,111.,.869),(16.278,99.504,.112,-90.,.913)]:
        w.put('RingLamp',x,y,a,z,s,187.)
    for x,y,z,yaw,size in [(-.514,94.624,.071,90.,1.22),(-.33,81.224,.076,90.,1.48),
                        (2.68,69.59,.074,105.,1.38),(.906,58.202,.117,79.,1.31),
                        (18.85,89.705,.106,0.,1.27)]:
        dx,dy=rot(yaw)[:2,0]*size
        for sign in [-1,1]:w.put('Shrub1',x+sign*.687*dx,y+sign*.687*dy,yaw+sign*37.,z+.008,.674,101.)
        vx,vy=rot(yaw-90.)[:2,0]*.536
        w.flowers(x-dx+vx,y-dy+vy,x+dx+vx,y+dy+vy,5,z+.013,.733)
    # Narrow jasmine beds break up the curb, keeping the zebra crossing and
    # lines to the ring monument open.
    w.flowers(-1.176,86.193,-1.054,88.373,4,.084,.698)
    w.flowers(4.516,60.081,6.477,60.581,4,.119,.769)
    w.flowers(20.708,90.857,23.802,90.857,6,.11,.839)
    w.put('QueueBench',22.861,89.544,180.,.074,.963,138.)
    w.put('TreeBase',-.513,87.318,90.,.066,(1.717,.85,1.1),103.)

def stage():
    w=Wedge()
    terminal(w);facade(w);canopy(w)
    return w

if __name__=='__main__':
    w=stage()
    w.save()
    pack(w)
