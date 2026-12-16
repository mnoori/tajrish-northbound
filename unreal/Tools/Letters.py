"""Original shop lettering, wayfinding, plates and in-car decals. Entirely authored vector type."""
from Form import *
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image,ImageFont,ImageDraw
from functools import lru_cache
fonts=art/'Fonts'
Vazi=str(next(fonts.glob('Vazirmatn*.ttf')))
Man=str(next(fonts.glob('Manrope*.ttf')))
@lru_cache(512)
def font(size=96,face='fa',weight=700):
    name=Vazi if face=='fa' else Man if face=='lat' else str(fonts/('BarlowCondensed-'+('Black' if weight>=820 else 'Bold' if weight>=670 else 'SemiBold')+'.ttf'))
    f=ImageFont.truetype(name,round(size))
    if face in ['fa','lat']:f.set_variation_by_axes([int(np.clip(weight,200,900 if face=='fa' else 800))])
    return f
def shape(t):return get_display(arabic_reshaper.reshape(t))
def tx(draw,s,x,y,maxW,maxH,color,face='fa',weight=740,align=0,stroke=0):
    if face=='fa':s=shape(s)
    f=font(100,face,weight)
    a,b,c,d=f.getbbox(s)
    fs=int(min(maxW/(c-a),maxH/max(1,d-b))*100)
    f=font(max(fs,4),face,weight)
    a,b,c,d=f.getbbox(s)
    draw.text((round(x-(a+c)*.5-align*(c-a)*.5),round(y-(b+d)*.5)),s,font=f,fill=color,stroke_width=stroke,stroke_fill=color)
    return int(c-a)
def burst(draw,x,y,r,col,n=16,hole=0,start=0):
    for i in range(n):
        a=tau*i/n+start
        draw.polygon([(int(x+l*r*cos(a+b)),int(y+l*r*sin(a+b))) for l,b in [(hole,-.78*pi/n),(1,-pi/n*.26),(1.,pi/n*.26),(hole,.78*pi/n)]],fill=col)
def stamp(draw,x,y,r,kind,col,back):
    cx,cy=x,y
    ell=draw.ellipse
    def circ(dx,dy,dr,c):ell((x+dx*r-dr*r,y+dy*r-dr*r,x+dx*r+dr*r,y+dy*r+dr*r),fill=c)
    if kind%6==0:
        circ(-.05,.18,.76,col);circ(-.07,.16,.62,back)
        for k in range(8):
            draw.pieslice((x-.60*r,y-.36*r,x+.46*r,y+.7*r),k*45+2,k*45+40,fill=col)
        draw.polygon([(x,y-.43*r),(x+.35*r,y-.93*r),(x+.92*r,y-r),(x+.58*r,y-.58*r)],fill=col)
    elif kind%6==1:
        burst(draw,x,y,r,col,12,.28);circ(0,0,.23,col)
    elif kind%6==2:
        for side in (-1,1):
            for a in [0,.19,.38]:
                draw.line((x+side*r*.13,y+(.34+a)*r,x+side*.43*r,y+(.14+a)*r,x+side*.91*r,y+(.03+a)*r),fill=col,width=int(.094*r))
            draw.polygon([(x+.09*side*r,y+.15*r),(x+side*.61*r,y-.28*r),(x+side*.75*r,y-r),(x+.24*r*side,y-.63*r)],fill=col)
    elif kind%6==3:
        for i in range(8):circ(.60*cos(i*pi/4),.60*sin(i*pi/4),.27,col)
        circ(0,0,.2,col)
    elif kind%6==4:
        draw.regular_polygon((x,y,r),8,rotation=22.5,outline=col,width=7)
        draw.regular_polygon((x,y,.7*r),4,rotation=0,fill=col)
        draw.regular_polygon((x,y,.7*r),4,rotation=45,fill=col)
        circ(0,0,.24,back)
    else:
        draw.arc((x-.86*r,y-.8*r,x+.86*r,y+.86*r),0,180,fill=col,width=10)
        for j in [-.44,-.04,.36]:draw.arc((x+j*r,y-r,x+(.28+j)*r,y-.1*r),80,273,fill=col,width=7)
shops=[
 # Persian, Latin, backing, mark, icon
 ('آبمیوهٔ بهار','BAHÂR  •  JUICE & ICE CREAM','0b6463','ffde77',0),
 ('آجیل و خشکبار','NÂRANJ   /   TAJRISH','7d2431','ffe4ac',1),
 ('کتاب‌فروشی ماه','MÂH   /   KETÂB','23304a','fff1d1',2),
 ('پوشاک گندم','GANDOM','deba8d','532d31',3),
 ('بستنی زعفرانی','Z A F E R Â N','ebb13a','31221c',0),
 ('شیرینی نگین','NEGIN    •    PATISSERIE','344039','f6db9b',4),
 ('خانهٔ موسیقی','H O U S E    O F    S O U N D','22314c','91e4e5',1),
 ('گالری ترمه','T E R M E H','663747','ffdebd',3),
 ('کافه آفتاب','A F T Â B   /   C A F É','442923','ffcd74',5),
 ('چای و قهوه','D Â N E H','1c4741','ede0bd',5),
 ('کتاب شمیران','S H E M I R Â N','d5dad0','2b4944',2),
 ('رنگین‌کمان','R A N G I N','ad3b35','f9d0be',1),
 ('آب انار تازه','ANÂR    •    POMEGRANATE','803c35','ffd2a9',0),
 ('سوغات تهران','Y Â D E G Â R','50616c','ffdc8c',4),
 ('کاغذ و قلم','G H A L A M','e2d7c5','263f33',2),
 ('بوتیک بهار','B A H Â R','213c5a','ebd9bd',3),
 ('چایخانهٔ سرو','SARV  /  TEA HOUSE','2d5446','e4bd7c',5),
 ('نقل و نبات','N O G H L','792832','ffdc9c',4),
 ('هنر و کتاب','H O N A R','344c54','f7d8aa',2),
 ('پارچه‌سرای لاله','L Â L E H','d9b5a8','552b31',3),
 ('کافه روشن','R O S H A N','1b2f30','f4a745',5),
 ('زعفران','SHABNAM','ffbe55','8e1d26',1),
 ('صفحه و نوار','S O T   /   R E C O R D S','261e25','ff7251',1),
 ('خانهٔ ابریشم','A B R I S H A M','1e4542','e4bb79',3),
 ('میوهٔ تازه','B Â G H','176651','ffe4ab',0),
 ('شیرینی بهار','B A H A R','f2d4ba','8b4332',4),
 ('چاپ و عکس','N O O R','202d33','f6f4d8',1),
 ('کیف و کفش','R Â H','44394e','f8dfac',3),
 ('آبمیوه‌سرای سیب','S I B','436b30','e9e67a',0),
 ('گز اصفهان','G A Z   /   I S F A H A N','477b77','f7c577',3),
 ('مرکز هنر','A R T   C E N T R E','dbddd9','302e2b',2),
 ('بهارستان','BAHÂRESTÂN','38485a','f3b77d',1)]
signs=[
 ('خیابان ولیعصر','Valiasr St.','075d59'),
 ('میدان تجریش','Tajrish Sq.','064f7c'),
 ('باغ فردوس','Ferdows Garden','24574f'),
 ('بازار تجریش','Tajrish Bazaar','304f75'),
 ('میدان راه‌آهن','Rah Ahan Sq.','255c50'),
 ('ایستگاه تجریش','TAJRISH   •   BRT','126594'),
 ('خیابان شریعتی','Shariati St.','0f664c'),
 ('امامزاده صالح','Imamzadeh Saleh','177368'),
 ('میدان قدس','Qods Sq.','20587b'),
 ('مسیر ویژهٔ اتوبوس','BUS   ONLY','933539'),
 ('تجریش  ←  راه‌آهن','07      •      T A J R I S H','19191e'),
 ('پایانه تاکسی','TAXI   STATION','164f52'),
 ('تاکسی','TAXI','f9c838'),
 ('شمیران','SHEMIRAN','225287'),
 ('ورودی بازار','B A Z A A R','006856'),
 ('تجریش','T A J R I S H','11455b')]
def make_atlas():
    directory=art/'Type';directory.mkdir(exist_ok=True)
    pic=Image.new('RGB',(4096,4096),'#272826')
    d=ImageDraw.Draw(pic)
    for j,(fa,en,bg,fg,mark) in enumerate(shops):
        x=j%4*1024;y=j//4*256;b='#'+bg;c='#'+fg
        d.rectangle((x,y,x+1023,y+255),fill=b)
        if j%4!=2:d.rounded_rectangle((x+15,y+13,x+1008,y+242),radius=11,outline=c,width=3)
        if j%5 in (0,1,2):
            stamp(d,x+152,y+126,75,mark,c,b)
            d.line((x+277,y+39,x+277,y+217),fill=c,width=2)
            tx(d,fa,x+641,y+104,633,122,c,weight=820)
            tx(d,en,x+636,y+203,576,27,c,'lat',690)
        elif j%5==3:
            tx(d,fa,x+512,y+111,641,129,c,weight=670)
            for h in (-1,1):stamp(d,x+512+h*392,y+117,53,mark,c,b)
            tx(d,en,x+512,y+203,530,25,c,'lat',760)
        else:
            tx(d,fa,x+723,y+128,465,132,c,weight=830)
            tx(d,en,x+266,y+129,355,74,c,'cond',680)
            d.line((x+471,y+55,x+471,y+201),fill=c,width=4)
    for index,(fa,en,bg) in enumerate(signs):
        j=index+32;x=j%4*1024;y=j//4*256
        b='#'+bg;c='#121518' if index==12 else '#ffc84d' if index==10 else '#fafbf1'
        d.rectangle((x,y,x+1023,y+255),fill=b)
        d.rounded_rectangle((x+17,y+17,x+1006,y+238),radius=19,outline=c,width=6)
        if index in [0,2,6,4]:
            d.polygon([(x+96,y+119),(x+158,y+57),(x+220,y+119),(x+186,y+119),(x+186,y+191),(x+134,y+191),(x+134,y+119)],fill=c)
            d.line((x+261,y+45,x+261,y+210),fill=c,width=2);cx=640;w=640
        else:cx=512;w=900
        tx(d,fa,x+cx,y+93,w,101,c,weight=820)
        tx(d,en,x+cx,y+182,w,47,c,'lat',730)
    for j in range(48,64):
        x=j%4*1024;y=j//4*256
        if j<=54:
            b='#f9ca3b' if j in [48,52] else '#ebece1'
            d.rectangle((x,y,x+1023,y+255),fill=b)
            d.rounded_rectangle((x+10,y+9,x+1013,y+246),radius=11,outline='#22252b',width=8)
            d.rectangle((x+17,y+16,x+124,y+240),fill='#18599b')
            for z,col in enumerate(['#25a45c','#f8f6ec','#ab372e']):d.rectangle((x+32,y+36+z*16,x+107,y+52+z*16),fill=col)
            tx(d,'IR',x+71,y+199,82,47,'white','lat')
            d.line((x+799,y+12,x+799,y+237),fill='#11161c',width=9)
            tx(d,['۱۷  ت  ۲۰۵','۴۵  م  ۷۹۱','۲۴  س  ۱۱۳','۸۶  د  ۳۹۸','۲۲  ت  ۴۹۵','۹۰  ع  ۲۹۰','۱۳  ج  ۱۰۴'][j-48],x+462,y+126,598,142,'#0f151b',weight=870)
            tx(d,'ایران',x+900,y+63,142,65,'#121b21',weight=850)
            tx(d,'۱۴۰۵',x+903,y+168,151,103,'#121416',weight=870)
        elif j==55:
            d.rectangle((x,y,x+1023,y+255),fill='#faad22')
            for i in range(8):
                for l in range(2):
                    a=x+128*i;h=y+128*l
                    if (i+l)%2==0:d.rectangle((a,h,a+128,h+128),fill='#12161e')
        else:
            lab=[('تاکسی تهران','205'),('تجریش','TAJRISH'),('۲۰:۱۷','FM  102.7'),('آفتاب دوم','02'),('فرش بهار','1978'),('پارکینگ','P'),('ایستگاه','BRT'),('بهار در تجریش','1405')][j-56]
            b,c=[('#eeb225','#1a221f'),('#146c76','#f5eace'),('#141918','#ffb336'),('#153f46','#ffac27'),('#892526','#ffdabc'),('#235785','#f0f6f7'),('#b33f32','#ffefe7'),('#f3bf48','#274246')][j-56]
            d.rectangle((x,y,x+1023,y+255),fill=b)
            tx(d,lab[0],x+671,y+126,606,132,c,weight=870)
            tx(d,lab[1],x+183,y+126,244,118,c,'cond',760)
    pic.save(directory/'Calligraphy.png')
def swatch(j):
    return (j%4*.25+.002,(j//4)/16+.001,.246,.0605)
def window(k):
    return (k%2*.5+.005,k//2*.5+.006,.49,.488)
# Screen-right and up vectors specify the visual orientation on the face.
def label(m,j,p,w,h,right=-X,up=Z,c=W,backlit=True):
    m.rect('Signs' if backlit else 'Ink',p,w,h,c,swatch(j),right=right,up=up)
if __name__=='__main__':make_atlas()
