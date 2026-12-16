"""Continuous approach sweep of the bus against the inside traffic lane on Valiasr."""
from FerdowsRoute import *
def samplesAt(s):
    out=np.loadtxt(data/'Shuttle.tsv')
    sd=np.arange(len(out))*L/len(out)
    return np.stack([np.interp(s,sd,v,period=L) for v in out.T],axis=-1)
def worst(s,table,buffer=0.):
    d=table[...,0]
    a=np.deg2rad(az(s)+table[:,2])
    f=np.stack([np.cos(a),np.sin(a)],axis=-1)[:,None,:]
    r=f[...,::-1]*[-1,1]
    b=pos(s,d)[:,None,:2]
    v=np.linspace(-12.,12.,241)
    ds=s[:,None]+v[None,:]
    t=tangent(ds)
    g=right(ds)
    p=pos(ds,np.maximum(-inner(ds)+1.18,-2.94))[...,:2]
    rel=p-b
    def dot(a,b):return abs(np.sum(a*b,axis=-1))
    gap=np.maximum.reduce([dot(k,rel)-dot(f,k)*5.389-dot(r,k)*(1.271+buffer)-dot(t,k)*2.24-dot(g,k)*.945 for k in (r,f,g,t)])
    return gap.min(axis=1),v[gap.argmin(axis=1)]
def audit():
    for a,b in [(-50.,-1.),(-1.,21.),(21.,45.),(58.,85.),(Ustart-30.,Uend+23.)]:
        s=np.arange(a,b,.061)
        table=samplesAt(s)
        g,v=worst(s,table);i=g.argmin()
        print('%.1f..%.1f, worst separation %.3f at s %.2f, other %.2f'%(a,b,g[i],s[i],s[i]+v[i]))
    s=np.arange(0.,10.,.25)
    lane=samplesAt(s)
    g,v=worst(s,lane)
    for i in range(0,len(s),5):print(s[i],round(g[i],2),round(v[i],2))
if __name__=='__main__':audit()


def sides(s,table):
    a=(table[:,2]+az(s))*pi/180.
    c=pos(s,table[:,0])
    n=np.stack([-np.sin(a),np.cos(a)],axis=-1)
    f=np.stack([np.cos(a),np.sin(a)],axis=-1)
    edges=[]
    for sign in (-1,1):
        limits=[]
        for step in (-5.389,-3.,.0,3.,5.389):
            corner=c[:,:2]+f*step+n*1.271*sign
            js=s+step
            for _ in range(4):js+=np.sum((corner-center(js))*tangent(js),axis=-1)
            lat=np.sum((corner-center(js))*right(js),axis=-1)
            limits.append((width(js) if sign>0 else inner(js))-sign*lat)
        edges.append(np.min(limits,axis=0))
    return arr(edges)
def tune():
    from LinePlan import solve
    for p in (0.,.26,.347,.443,.52,.637):
        t=solve(p,True);n=len(t);step=L/n
        js=np.arange(-round(44/step),round(41/step))
        s=js*step
        gap,at0=worst(s,t[js])
        e=sides(s,t[js])
        i=gap.argmin()
        j=e[1].argmin()
        print('%.3f buffer %.3f at %.2f, near kerb %.3f at %.2f, peak steer %.3f'%(
            p,gap.min(),s[i],e[1,j],s[j],np.rad2deg(np.arctan(5.541*abs(t[js,4]))).max()))

