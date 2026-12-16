"""Build the cast of the square as walkable, locally animated characters."""
from Acting import *
from Pedestrians import archetypes
from Errands import task
import sys
locals_cast='Kamran Darya Arvin Zahra Hamed Niki Ahmad Simin Pouya Farnaz Kaveh Yas'.split()
def faceplate(index):
    s=calibrated(locals_cast[index])
    s.female=bool(index%2)
    s.pivot=s.front-(vec(7.42,0,3.18) if s.female else vec(8.38,0,4.04))
    return s
def contacts():
    for index in range(len(locals_cast)):
        s=faceplate(index)
        diffuse_access(s,64)
        print(s.tag,s.front.round(2),s.pivot.round(2),flush=True)
if __name__=='__main__' and 'light' in sys.argv:contacts()

from CardMaking import FIBRES,fit_cards,sample_warp,simplify,savelevels,combine
from TajCloth import closures
from SilkStreet import veil
def cuts(b,i):
    # Different silhouettes for the long overcoat, shorter field jacket and the shirt.
    import trimesh
    label,q,w,uv,faces,rgb=b.parts[0]
    if label not in ('male_casualsuit03','male_casualsuit05'):return
    clips=trimesh.graph.connected_components(trimesh.geometry.faces_to_edges(faces[:,:,0]),min_len=60)
    dye=np.broadcast_to(tint('ffffff'),(len(q),4)).copy()
    sleeve=np.clip((w[:,:3]+w[:,6:9]).sum(1),0.,1.)
    if label=='male_casualsuit05':
        top,pants,vest,lapel,extension={
          3:('35645e04','43474f07','dba66d04','30544c07',.137),
          4:('98573715','51545e0a','aaa1986b','78462c16',.0),
          7:('54384b09','2f313d0e','a4a8ab5d','3c2e3d16',.081),
          11:('e9b69014','39373709','f7ebd00f','c0957421',-.061)}[i]
        for ix in clips:
            count=len(ix)
            if count==886:dye[ix]=tint(pants)
            if count==373:dye[ix]=tint(vest)
            if count==277:dye[ix]=tint(lapel)
            if count!=1659:continue
            dye[ix]=tint(top)
            body=(1.-smooth(sleeve[ix]*3.))
            low=smooth((.19-q[ix,2])/.32)*body
            waist=np.exp(-((q[ix,2]-.215)/.127)**2)*body
            q[ix,1]*=1.-.091*waist+max(.0,extension)*1.481*low
            q[ix,0]+=.0067*np.cos(q[ix,1]*46.+.4)*low
            q[ix,0]*=1.+max(.0,extension)*low*1.33
            q[ix,2]-=extension*low
    else:
        top,pants={0:('d4ba9590','4f47450e'),5:('55678f3c','36374508'),8:('61809626','64554105')}[i]
        for ix in clips:dye[ix]=tint(pants if len(ix)==886 else top)
    b.parts[0]=(label,q,w,uv,faces,dye)
def prepare(i,seated=False):
    gender,age,a,e,outfit,trim0,shoes,brow,skin,cloth,dye,scarf,height=archetypes()[i]
    b=Body(gender,age*.67,a,e,('drive' if i==0 else 'seat') if seated else 'stand',height)
    if seated and i==0:
        from CoachUniform import wheel_hands
        wheel_hands(b)
    if i in [2,9]:cloth=W
    if i==1:outfit='male_casualsuit01';cloth=fabric('df8b6d')
    if i==5:cloth=fabric('707f9a')
    b.wear('clothes',outfit,outfit,cloth)
    b.wear('clothes',shoes,shoes)
    cuts(b,i)
    skin=['c39883','ebc2b0','cfb5a2','bb846a','ad755f','dec1b4','d2b498','e5bdab','cf9d8c','dbad95','bf9677','d1a48e'][i]
    b.face(skin);jawline(b);b.finalize()
    if seated:
        # Eye, card and strand pivots are relative to the hip here.
        (data/('Seated%02d.scalp'%i)).write_text(' '.join(str(q) for q in [*(100.*b.hp),1.019 if gender=='female' or i%2 else .994])+'\n')
    return b
def thin(section,n,step,width):
    name,v,R,ix=section
    stride=2*n
    N=len(v)//stride
    ids=np.arange(N)[::step]
    plex=v.reshape(-1,n,2)[ids].copy()
    v0=plex['p'].mean(axis=2,keepdims=True)
    plex['p']=v0+(plex['p']-v0)*width
    f=np.arange(plex.size,dtype='i4').reshape(-1,n,2)[:,:-1,:1]+np.array([0,2,3,0,3,1])[None,None,:]
    return name,plex.ravel(),R.reshape(-1,n*2,14)[ids].reshape(-1,14),f.ravel()
def browstyle(i,s):
    brow=['M_Messy','M_Natural','M_Shaded','M_Swept','M_Full','M_Thin','M_Messy','M_Natural','M_Thick','M_SlightArch','M_Dense','M_Natural'][i]
    style='Eyebrows_'+brow
    if not (char/(style+'.curves')).is_file():style='Eyebrows_M_Natural' if s.female else 'Eyebrows_M_Full'
    return style
def fields():
    from Follicles import field
    for i in range(12):
        s=faceplate(i)
        # Modulate the projected contrast with grey hair and pre-existing strands.
        field(s,Scalp(s),browstyle(i,s),[.42,.78,.52,.64,.53,.73,.3,.64,.56,.71,.45,.67][i])
def outfit(i,shop=False,seated=False):
    s=faceplate(i)
    b=prepare(i,seated)
    print('fitting',s.tag,b.hp.round(3),flush=True)
    wardrobe,head,ratio,scalp,R=theatre(b,s,'local',True)
    if seated:
        from CoachUniform import riders
        wardrobe+=riders(b,wardrobe,i)
    else:wardrobe+=closures(b,i,wardrobe,shop)
    if shop:
        from Patisserie import bib
        wardrobe+=bib(b,wardrobe,'برگ' if i==5 else 'نسترن')
    elif not seated:wardrobe+=task(b,i)
    if i in (3,7,9):wardrobe+=veil(b,i,wardrobe[0],(s.pos-s.pivot)*ratio)
    shades=['544840','2c1c19','150f0e','32211e','241c19','5f3526','6c6861','372621','2f201d','372222','1e1715','34201f']
    names=[FIBRES[i]]
    if i in [0,4,6]:names.append({0:'Mustache_S_Full',4:'Beard_S_Full',6:'Beard_M_Curly'}[i])
    style=browstyle(i,s)
    eyebrow=strandset(s,b,head,ratio,scalp,R,style,'Brow')
    lash=strandset(s,b,head,ratio,scalp,R,'Eyelashes_L_SlightCurl' if s.female else 'Eyelashes_S_Fine','Lash')
    main=[];medium=[];far=[]
    # Same rest shape at each distance, with progressively fewer articulated surfaces.
    for mat,v,rigging,ix in combine(wardrobe):
        section=(mat,v,rigging,ix)
        main.append(section)
        if mat=='Dentine':continue
        if mat=='Waterline':continue
        if mat=='IrisGlass':amount=.281;distant=.116
        elif mat.startswith('Portraiture'):amount=.202;distant=.049
        elif mat.startswith('shoes'):amount=.302;distant=.115
        elif mat.startswith(('Young','Adult')):amount=.214;distant=.06
        else:amount=.491;distant=.245
        medium.append(simplify(section,amount))
        far.append(simplify(section,distant))
    for name in names:
        warp=sample_warp(scalp,name)
        material=shades[i]
        high=fit_cards(s,b,head,name,material,warp,'Full',i)
        mid=fit_cards(s,b,head,name,material,warp,'Med',i)
        main.extend(high)
        medium.extend(mid)
        far.extend(simplify(sec,.417) for sec in mid)
    if i==0 and seated:
        for sections in (main,medium,far):
            for key,v,r,f in sections:
                if not key.startswith('Fibre_Hair_'):continue
                p=v['p']
                t=smooth((p[:,2]-b.hp[2]-.003)/.033)
                p[:,1]*=1.-.261*t;p[:,0]+=(.015-p[:,0])*.135*t
    main.extend(lash)
    medium.extend(thin(section,9,5,1.41) for section in lash)
    savelevels(('Barista05' if i==5 else 'Masoud') if shop else ('Seated%02d' if seated else 'Local%02d')%i,[main,medium,far])
if __name__=='__main__' and 'light' not in sys.argv:
    if 'shop' in sys.argv:
        outfit(0,True);sys.argv.remove('shop')
        if len(sys.argv)==1:sys.exit(0)
    if 'stage' in sys.argv:
        import CardMaking as deck
        deck.cache=char/'Backstage'
        deck.cache.mkdir(exist_ok=True)
        sys.argv.remove('stage')
    seated='seat' in sys.argv
    if seated:sys.argv.remove('seat')
    for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(12)):outfit(i,seated=seated)
