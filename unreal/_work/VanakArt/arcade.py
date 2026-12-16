"""Recessed returns against the exact four exposed concrete party walls."""
from plaza import *

def shop_return(w,m,name,where,side,indices,z):
    # Each upper facade retains its original floor height, slope and azimuth.
    f=next(f for f,g in w.sites if f[0]==name and dist(arr(f[1:3])-CENTER-where)<.61)
    row=arr(f[1:11]);base=row[:3];yaw=row[3];sx,sy,sz=row[6:9]
    R=rot(yaw)
    normal=R[:,0]*side;across=R[:,1];heading=yaw+90.*side
    # The displaced storefront datum is 1.36 m outside the existing concrete.
    # The wall itself starts 1.56 m from the primary facade, and spans 12.12 m.
    middle=base+normal*(5.965*sx+1.36)+across*(7.62*sy)
    top=base[2]+4.31*sz
    wide=12.118*sy
    for i,index in enumerate(indices):
        q=middle+across*wide*(i*.5-.25)
        p=ground(w.r,q[:2],z)
        scale=(wide/11.42,1.,(top-p[2]-.035)/4.226)
        w.place('Dokan%02d'%index,p,heading,scale,197.)
    with m.at(middle,heading):
        height=top-middle[2]
        # New posts turn the glass around the corner, covering the slot
        # between the projecting fascia and the original blind wall.
        for x in [-wide*.5,0.,wide*.5]:
            m.box('Stucco',(x,.637,height*.5-.158),(.217,1.543,height+.382),'c0a687')
            m.box('Metal',(x,-.141,height*.473),(.078,.059,height*.87),'596461')
            m.box('Granite',(x,-.056,.34),(.299,.281,1.281),'806b55')
            m.box('Metal',(x,-.196,1.176),(.301,.039,.068),'c49a59')
        m.box('Stone',(0,.222,height+.061),(wide+.387,2.541,.241),'d5c4a5')
        m.box('Metal',(0,-1.046,height+.047),(wide+.436,.107,.127),'8c704d')
        m.box('Light',(0,-.877,height-.077),(wide-.238,.06,.039),'ffe6ae')
        for side0 in [-1.,1.]:
            m.box('Brick',(side0*wide*.49,.71,.936),(.156,1.446,3.041),'a58161')
        m.box('Cement',(0,.493,-.526),(wide+.19,1.72,.938),'b09e80')

def tenancy(w):
    m=Mesh('CornerVanakFronts')
    shop_return(w,m,'Imarat04',(47.76,-41.),-1.,(6,21),.159)
    shop_return(w,m,'Imarat19',(89.07,-35.35),1.,(16,12),.159)
    shop_return(w,m,'Imarat05',(-21.86,-59.03),-1.,(19,32),.25)
    shop_return(w,m,'Imarat00',(15.78,-60.94),1.,(9,8),.25)
    w.bake(m,266.,True,'front')
    # One modest new arcade encloses the triangular north plot, keeping the
    # existing taller silhouettes visible. The west street recedes between
    # two varied rows with a tree-covered bend beyond the taxi stand.
    for x,y,yaw,name,shops,scale,z in [
        (68.81,-46.95,179.4,'Imarat18',(30,28),(.924,.913,1.),.158),
        (-20.21,-81.42,89.4,'Imarat12',(1,14),(1.01,.923,1.),.248),
        (-20.54,-93.86,89.4,'AtlasOffice04',(27,4),(1.012,.896,1.),.248),
        (-21.91,-107.81,82.,'Imarat04',(11,10),(.935,.894,1.),.248),
        (5.24,-82.87,-91.,'Imarat07',(2,16),(1.041,.948,1.),.248),
        (5.06,-95.78,-91.,'Imarat11',(8,25),(1.065,.949,1.),.248),
        (4.82,-108.66,-91.,'Imarat03',(33,13),(1.046,.943,1.),.248),
        (-2.49,-120.91,179.,'AtlasOffice05',(21,22),(.963,.771,1.),.16)]:
        market_block(w,xy0(x,y),yaw,name,shops,scale,z)
    # Low planted walls close the slot beyond the two shop returns.
    for x,y,a,name,z,scale in [(74.43,-41.21,-90.,'Hayat2',.151,(.605,.76,.93)),
                              (58.24,-60.7,179.,'Hayat3',.142,.954)]:
        w.put(name,x,y,a,z,scale,157.,False)
    w.report['newShopReturns']=8
    w.report['newMixedUsePlots']=8

def details(w):
    rng=seed('Late sun across the western tea courtyard');un=rng.uniform
    # Openly spaced chenar reserve a view of the merchants from the driver
    # seat, while a second ring of trees hides the former bare horizon.
    trees=[
        (54.37,-26.38,.157,'Chenar04',.924),(70.15,-27.674,.158,'Chenar05',1.119),
        (56.56,-33.56,.155,'Chenar01',.834),(69.27,-39.42,.153,'Chenar04',.863),
        (78.47,-30.48,.155,'CourtyardTree2',.824),(60.12,-10.27,.159,'CourtyardTree3',.723),
        (76.67,-20.48,.155,'Cypress0',.88),(58.88,-66.17,.122,'CourtyardTree2',1.372),
        (-11.91,-59.76,.249,'Chenar01',.892),(6.48,-61.52,.244,'Chenar02',.927),
        (-12.88,-72.02,.237,'Cypress1',.778),(6.75,-72.55,.238,'Cypress1',.911),
        (-13.23,-79.78,.244,'Chenar00',.78),(-16.24,-91.88,.247,'CourtyardTree0',1.123),
        (-1.86,-116.07,.24,'Chenar02',1.275),(-21.62,-116.84,.225,'Cypress2',1.114),
        (-6.43,-113.45,.24,'CourtyardTree1',1.12),
        (-28.53,-124.41,.204,'Chenar04',.936),(-14.19,-128.68,.214,'CourtyardTree4',1.633)]
    for x,y,z,n,scale in trees:
        w.put(n,x,y,un(0.,360.),z,scale,245.,False)
    for x,y,a,z,scale in [(51.28,-23.11,78.,.164,.931),(68.17,-12.92,-33.,.157,.968),
                          (77.38,-27.89,139.,.156,1.),(-5.42,-55.69,181.,.25,.924),
                          (9.26,-58.89,171.,.246,1.047)]:
        w.put('RingLamp',x,y,a,z,scale,209.)
    for n,x,y,a,z,scale in [
        ('QueueBench',56.18,-19.87,84.,.162,.888),('QueueBench',71.22,-22.69,-39.,.16,.917),
        ('QueueBench',53.18,-29.76,36.,.165,.822),('QueueBench',-9.04,-57.39,170.,.248,.862),
        ('QueueBench',8.81,-68.21,-94.,.248,.856),
        ('CornerKiosk2',74.81,-32.037,143.,.158,.908),
        ('CornerKiosk0',-10.246,-63.199,115.,.249,.774),
        ('CornerKiosk1',4.691,-74.14,-115.,.249,.842)]:
        w.put(n,x,y,a,z,scale,146.)
    # A low, offset group of white and saffron cabs on the western lay-by.
    for n,x,y,a in [('Citrus',-15.63,-79.76,-93.),('Pearl',-16.22,-85.89,-92.),
                    ('Zard',.84,-87.1,-92.),('Pearl',.774,-93.16,-94.)]:
        w.put(n,x,y,a,.252,.924,133.)
    for x,y,z in [(54.37,-26.38,.157),(70.15,-27.674,.158),(56.56,-33.56,.154),
                  (69.27,-39.42,.157),(-11.91,-59.76,.25),(6.48,-61.52,.25)]:
        for j in range(5):
            a=(j+.5)*math.tau/5
            n='Shrub%d'%(j%3) if j%2 else 'CornerBloom%d'%((j+2)%3)
            w.put(n,x+.949*math.cos(a),y+.927*math.sin(a),un(-180.,180.),z,un(.627,.886),91.)
    for j in range(5):
        w.put('CornerPost',63.11+1.273*j,-14.843-.717*j,153.,.164,.864,71.)
    # The narrow planted runner marks the far end of the walk at the BRT.
    for j in range(7):
        w.put('Shrub%d'%(j%3),79.63+.412*j,-25.05-1.128*j,un(0.,340.),.156,
              un(.631,.935),94.)
    w.report['newShadeTrees']=len(trees)

def create(w):
    tenancy(w);details(w)
