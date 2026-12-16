"""Intersections between the chase lens, car and active road, per compacted asset."""
import os, sys, numpy as np, json, gzip, struct
from pathlib import Path
from scipy.spatial import cKDTree
root=Path(os.environ['TAJRISH_PLAN'])/'Mobile/SecondSun/dist/data'
def geometry():
 b=gzip.decompress((root/'city.tjz').read_bytes())
 n,=struct.unpack_from('<I',b)
 ix=4+n
 for name,nv,nf,count,x,y,z,w,h,d in json.loads(b[4:ix]):
  v=np.frombuffer(b,dtype='<u2',count=3*nv,offset=ix).reshape(3,nv).T/65535*np.array([w,h,d])+np.array([x,y,z])
  typ=np.frombuffer(b,'u1',count=nv,offset=ix+9*nv)
  col=np.frombuffer(b,'u1',count=nv*3,offset=ix+10*nv).reshape(3,nv).T
  ix+=17*nv
  f=np.frombuffer(b,'<u2',count=nf,offset=ix).reshape(-1,3);ix+=2*nf
  for a in np.frombuffer(b,'<f4',count=count*10,offset=ix).reshape(count,10):
   x0,y0,z0,az,el,rl,X,Y,Z,l=a
   A,B,C=np.deg2rad([az,el,rl])
   c,s,p,q,r,t=np.cos(A),np.sin(A),np.cos(B),np.sin(B),np.cos(C),np.sin(C)
   m=np.array([[c*p,s*p,q],[-s*r+c*q*t,c*r+s*q*t,-p*t],[-s*t-c*q*r,c*t-s*q*r,p*r]])
   pts=(v*np.array([X,Y,Z]))@m+a[:3]
   yield name,pts,f.astype(int),typ,col
  ix+=40*count
def scan():
 data=np.fromfile(root/'route.bin','<f4').reshape(-1,6)
 stations=np.arange(0,len(data)-1,2)
 center=data[stations,:3]
 xy=cKDTree(center[:,:2])
 found=[]
 for name,v,f,ty,co in geometry():
  if name.startswith(('Alborz','Lawn','Pavement','Valiasr0','Valiasr1','Valiasr2','Valiasr3','Valiasr4','Pedestal','TreeBase','Drain','Cover','Shrub','GreenRailing','MeydanRail')):continue
  lo=v.min(0);hi=v.max(0);a=(lo+hi)*.5
  if xy.query(a[:2])[0]>np.linalg.norm(hi[:2]-lo[:2])*.5+5:continue
  tx,tyy=data[stations,4:].T
  q=center[(center[:,0]>lo[0]-4)&(center[:,0]<hi[0]+4)&(center[:,1]>lo[1]-4)&(center[:,1]<hi[1]+4)]
  if len(q)==0:continue
  g=v[f]
  # Test upright lines in all playable lanes and at the chase camera across all stations.
  good=(g[:,:,2].max(1)>q[:,2].min()+.05)&(g[:,:,2].min(1)<q[:,2].max()+6.8)
  g=g[good]
  if len(g)==0:continue
  lengths=np.linalg.norm(g[:,:,:2]-g[:,:,:2].mean(1)[:,None,:],axis=-1).max(1)
  dist,where=xy.query(g[:,:,:2].mean(1))
  near=dist<lengths+4.16
  g=g[near];lens=lengths[near]
  if not len(g):continue
  matches=xy.query_ball_point(g[:,:,:2].mean(1),lens+4.26)
  ids=np.repeat(np.arange(len(matches)),list(map(len,matches)))
  sidx=np.concatenate(matches).astype(int)
  if not len(sidx):continue
  for d in [0,-2.87,2.87]:
   q=center[sidx,:2]+np.c_[-tyy[sidx],tx[sidx]]*d
   z=center[sidx,2]
   gg=g[ids]
   a=gg[:,0];e1=gg[:,1]-a;e2=gg[:,2]-a
   def cross(a,b):return a[:,0]*b[:,1]-a[:,1]*b[:,0]
   den=cross(e1,e2);valid=abs(den)>1.e-9
   den=np.where(valid,den,1.)
   u=cross(q-a[:,:2],e2)/den;v1=cross(e1,q-a[:,:2])/den
   depth=a[:,2]+e1[:,2]*u+e2[:,2]*v1-z
   hit=valid&(u>=0)&(v1>=0)&(u+v1<=1)&(depth>.089)&(depth<6.83)
   if hit.any():
    at=stations[sidx[hit]]*.4629885
    found.append((name,d,len(at),round(at.min()),round(at.max()),round(depth[hit].min(),2),round(depth[hit].max(),2)))
 print('hits',len(found))
 for row in sorted(found,key=lambda u:-u[2])[:32]:print(*row)
if __name__=='__main__':scan()
