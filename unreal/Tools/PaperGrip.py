"""Photo stand for the interior. The small print leans 19 degrees back.
Coordinates are in the vehicle frame. Lower clip and feet touch the .822 m shelf.
"""
from Form import *
from Pishtaz import tiny
cream='ffedce';ink='1f3439'
def make():
    m=Mesh('PaperGrip')
    s=Mesh('PaperPhoto')
    o=vec(.724,.237,.822)
    yaw=-147.
    with m.at(o,yaw):
        m.bevel('Rubber',Z*.004,(.062,.104,.009),.002,'25232a',steps=3)
        m.bevel('Timber',Z*.014,(.046,.093,.016),.003,'a46e3f',steps=3)
        m.box('Metal',(.019,.0,.022),(.005,.096,.008),'e7bd8c')
        for sign in (-1,1):
            p=vec(.022,.04*sign,.02)
            m.disc('Metal',p,.0021,'564839',X,n=11)
        with m.at((-.004,.0,.012),(0,19.,0.)):
            m.bevel('Solid',Z*.063,(.00154,.184,.123),.00073,cream,steps=2)
            m.box('Timber',(-.0012,.0,.063),(.0011,.182,.121),'734524')
            m.rect('Namak',vec(.001324,-.071,.0144),.027,.018,'ffffff',(1.,0.,-1.,1.))
            for r in [.0099,.0083]:
                m.hoop('Solid',vec(.00177,-.058,.015),r,.00036,ink,axis=X,n=24,sides=5)
            m.disc('Solid',vec(.00197,-.058,.015),.00214,'9e491a',X,n=12)
            tiny(m,'یادگار تجریش',vec(.001671,.044,.0151),.069,.0098,ink,k=773)
    with s.at(o,yaw):
        with s.at((-.004,.0,.012),(0,19.,0.)):
            s.rect('CardImage',vec(.00148,.0,.07156),.168,.0945,'ffffff',(1.,0.,-1.,1.))
    print('Frame and print',m.save(),s.save())
if __name__=='__main__':make()
