"""Hand-set Farsi signage for the Valiasr shopfronts. All businesses fictional."""
from Letters import stamp,tx,shape,shops
from Form import *
from PIL import Image,ImageDraw
import math
# Use on the display, ticket and projecting sign. A second line can actually
# describe the shop rather than repeating a romanization thirty times.
notes=[
 ('بهار','معجون و آبمیوهٔ طبیعی','شیرموز','BAHAR'),
 ('نارنج','آجیل و خشکبار اعلای ایرانی','پسته اکبری','NARANJ'),
 ('ماه','ادبیات ایران و جهان','تازه‌ها','MAH'),
 ('گندم','پوشاک زنانه و مردانه','مجموعهٔ تابستان','GANDOM'),
 ('زعفرانی','بستنی سنتی و فالوده','فالودهٔ شیرازی','ZAFERAN'),
 ('نگین','شیرینی خانگی و کیک تولد','کیک روز','NEGIN'),
 ('خانهٔ موسیقی','آموزش و تعمیر سازهای ایرانی','کلاس سه‌تار','KHANEH'),
 ('ترمه','رومیزی و پارچه‌های دست‌باف','ترمهٔ یزد','TERMEH'),
 ('آفتاب','قهوه و صبحانه','قهوهٔ امروز','AFTAB'),
 ('دانه','برشته‌کاری قهوه و چای ایرانی','چای لاهیجان','DANEH'),
 ('شمیران','کتاب و مجله','چاپ تازه','SHEMIRAN'),
 ('رنگین‌کمان','رنگ و لوازم نقاشی','آبرنگ','RANGIN'),
 ('انار','آب انار و رب انار محلی','آب انار طبیعی','ANAR'),
 ('یادگار','هدیه و صنایع دستی ایران','میناکاری','YADEGAR'),
 ('قلم','لوازم تحریر و کاغذ','دفتر و خودکار','GHALAM'),
 ('بهار','پوشاک و اکسسوری','حراج فصلی','BAHAR'),
 ('سرو','چایخانهٔ سنتی','چای و نبات','SARV'),
 ('نقل و نبات','نقل بیدمشک و نبات زعفرانی','نقل تازه','NOGHL'),
 ('هنر و کتاب','کتاب‌های هنری و معماری','کتاب هفته','HONAR'),
 ('لاله','پارچه‌سرای لاله','پارچهٔ نخی','LALEH'),
 ('روشن','قهوه و شیرینی تازه','کیک هویج','ROSHAN'),
 ('شبنم','زعفران و زرشک قائنات','زعفران سرگل','SHABNAM'),
 ('صوت','خرید و فروش صفحه و نوار','صفحه‌های نو','SOT'),
 ('ابریشم','شال و روسری ابریشمی','رنگ‌های تازه','ABRISHAM'),
 ('باغ','میوه و سبزی تازه','هلو و شبرنگ','BAGH'),
 ('شیرینی بهار','شیرینی تر و خشک','زبان و پاپیونی','BAHAR'),
 ('نور','عکاسی و چاپ فوری عکس','ظهور و چاپ','NOOR'),
 ('راه','کیف و کفش چرم دست‌دوز','چرم طبیعی','RAH'),
 ('سیب','آبمیوه و بستنی','آب هویج','SIB'),
 ('گز اصفهان','گز آردی و لقمه‌ای','گز پسته‌ای','GAZ'),
 ('مرکز هنر','نگارخانه و قاب‌سازی','نمایشگاه','HONAR'),
 ('بهارستان','هنر و صنایع دستی','ظروف مسی','BAHARESTAN'),
 ('دوک','خیاطی و تعمیرات لباس','روزهای زوج','DOOK'),
 ('ساعت‌ساز','تعمیرات ساعت','تعطیل','SAAT'),
 ('نقش','قاب عکس و چاپ','تعطیل','NAGHSH')]
closed=[('خیاطی دوک','DOOK','453a44','fff0ad',3),('ساعت‌ساز','SAAT','254471','fff7e4',4),('قاب‌سازی نقش','NAGHSH','424644','e7c865',2)]
records=shops+closed
# (facade type, release panel finish, portion of the interior atlas)
# Specialty scenes  0 juice, 1 nuts, 2 books, 3 clothing
# 4 instruments, 5 records, 6 coffee beans, 7 espresso
# 8 tea, 9 pastry, 10 stationery, 11 cameras
# 12 textiles, 13 leather, 14 handicrafts, 15 fruit
interior=[0,1,2,3,0,9,4,12,7,6,2,10,15,14,10,3,8,9,2,12,7,1,5,12,15,9,11,13,0,9,14,14]
facing=[2,1,4,0,4,3,1,2,0,4,2,3,1,3,3,4,2,0,4,0,3,2,1,4,2,3,2,0,1,2,3,4,1,3,0]
paper='#F4E7C8'
def fa(value):
    return str(value).translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹'))
def banner(j):
    return ((j%4)*.25+.0014,(j//4)*.0625+.00125,.2472,.0600)
def lozenge(j):
    return ((j%16)*.0625+.0007,(j//16+9)*.0625+.0007,.0611,.0611)
def ticket(j):
    y,x=divmod(j,8)
    return ((x)*.125+.001,(y+24)*.03125+.0009,.123,.02945)
def door(j):
    y,x=divmod(j,16)
    return ((x)*.0625+.001,(y+29)*.03125+.0009,.0605,.02945)
# Ticket in a window describes the item. A separate taped note on the
# corresponding door describes the service. Pack the notes in unused atlas cells.
services={
  0:'شیرموز با شیر تازه', 1:'بسته‌بندی هدیه', 2:'سفارش کتاب می‌گیریم',
  4:'بستنی کیلویی هم داریم', 5:'سفارش کیک تولد',7:'ترمهٔ دست‌باف',
  8:'قهوهٔ بیرون‌بر',10:'مجلّه‌های این ماه رسید',11:'لوازم نقاشی و طراحی',
  12:'انار رو جلوی خودتون آب می‌گیریم',13:'بسته‌بندی رایگان',14:'خدمات کپی و چاپ',
  16:'صبحانه از ۸ تا ۱۱',17:'سفارش برای مراسم',19:'برش به اندازهٔ دلخواه',
  20:'صبحانه تا ساعت ۱۲',22:'صفحهٔ دست‌دوم می‌خریم',23:'شال و روسری نخی',
  24:'میوهٔ فصل رسید',25:'لطفاً در رو آروم ببندین',26:'عکس فوری',
  28:'آبمیوه بدون شکر',29:'گز آردی هم داریم',31:'سفارش ساخت می‌پذیریم'}
service_cells=([(x,y) for y in (22,23) for x in range(2,8)]+
               [(x,28) for x in range(3,8)]+[(x,31) for x in range(2,8)]+[(6,16)])
def note(i):
    x,y=service_cells[list(services).index(i)]
    return x*.125+.001,y*.03125+.0009,.123,.02945
def main():
    sheet=Image.new('RGB',(4096,4096),'#472e22')
    d=ImageDraw.Draw(sheet)
    for j,((fa_name,en,paint,ink,mark),(short,service,buy,word)) in enumerate(zip(records,notes)):
        a='#'+paint;c='#'+ink
        style=facing[j]
        # The front light box, four columns on 1024 by 256 panels.
        x,y=1024*(j%4),256*(j//4)
        def box(u,v,w,h,col):
            d.rectangle((x+u,y+v,x+u+w-1,y+v+h-1),fill=col)
        def line(q,s,t,w,h,col,kind='fa',wt=740):
            tx(d,q,x+s,y+t,w,h,col,kind,wt)
        box(0,0,1024,256,a)
        if style==0:
            # Left wordmark over a pair of thin lines.
            line(short,716,122,493,139,c,'fa',885)
            line(word,217,104,306,91,c,'cond',820)
            line(service,224,180,366,47,c,'fa',510)
            box(431,52,3,149,c)
        elif style==1:
            stamp(d,x+886,y+125,74,mark,c,a)
            line(fa_name,431,97,682,109,c,'fa',795)
            line(service,429,193,707,47,paper,'fa',590)
            for s in [27,219]:box(43,s,55,5,c);box(953-36,s,62,5,c)
        elif style==2:
            line(fa_name,513,124,737,147,c,'fa',880)
            for dx in (88,932):
                stamp(d,x+dx,y+122,50,mark,c,a)
            box(37,218,950,3,c);box(37,31,950,3,c)
        elif style==3:
            box(4,171,1016,82,c)
            line(fa_name,649,89,656,120,c,'fa',890)
            line(service,515,211,844,53,a,'fa',730)
            line(word,168,80,247,71,c,'cond',780)
            box(53,134,226,6,c)
        else:
            for t in (15,23):
                d.rounded_rectangle((x+t,y+t,x+1023-t,y+255-t),radius=12,outline=c,width=3)
            line(fa_name,514,107,781,106,c,'fa',745)
            line(word,514,195,366,43,c,'lat',540)
            for b0 in [90,684]:box(b0,193,245,3,c)
        # A two-sided blade sign. Kept within a 45 percent radius for round fixtures.
        x,y=256*(j%16),256*(j//16+9)
        bg,fg=(a,c) if j%3==0 else (paper,a)
        if a in ['#deba8d','#f2d4ba','#d5dad0','#d9b5a8','#e2d7c5','#ffbe55','#dbddd9','#ebb13a']:bg,fg=a,c
        box(0,0,256,256,bg)
        if j%2==0:
            d.ellipse((x+14,y+14,x+242,y+242),outline=fg,width=5)
            d.ellipse((x+23,y+23,x+233,y+233),outline=fg,width=1)
        else:d.rounded_rectangle((x+10,y+10,x+246,y+246),radius=17,outline=fg,width=4)
        stamp(d,x+128,y+81,42,mark,fg,bg)
        line(short,128,154,178,52,fg,'fa',805)
        if len(word)<10:line(word,128,197,102,21,fg,'cond',730)
        # Replaceable announcement taped to the pane
        x,y=512*(j%8),128*(24+j//8)
        base,letter=[('#f7edce','#9f2324'),('#fbe980','#1d2b55'),('#d5e7c4','#1e4941'),('#fffdf5','#822c24')][j%4]
        box(0,0,512,128,base)
        d.rectangle((x+11,y+10,x+500,y+118),outline=letter,width=3)
        line(buy,256,62,445,82,letter,'fa',690)
        # Individual blue enamel address plate. Only decorative in-world shop numbers.
        x,y=256*(j%16),128*(29+j//16)
        box(0,0,256,128,'#183e7c')
        d.rounded_rectangle((x+12,y+10,x+243,y+118),radius=14,width=6,outline='#bfd8eb')
        line(fa(124+(j*31)%253),129,62,172,69,'#fffdfa','fa',790)
    for j,(col,row) in zip(services,service_cells,strict=True):
        x,y=col*512,row*128
        bg,fg=[('#fcf4e6','#792125'),('#fcf6dd','#274e57'),('#fff3a6','#142a4c')][j%3]
        box(0,0,512,128,bg)
        d.rectangle((x+12,y+11,x+500,y+117),outline=fg,width=3)
        line(services[j],256,62,447,69,fg,'fa',672)
    target=art/'Type'/'TradeSigns.png'
    sheet.save(target)
if __name__=='__main__':main()
