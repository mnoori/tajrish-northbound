"""Read the neutral FBX meshes exported by our CharacterLab. Contains no network code.
In the tailoring frame X is anterior, Y points to the character's right, Z up. Units cm.
"""
from Form import *
import re
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
from dataclasses import dataclass
char=root/'_work'/'Characters'
def values(src,label,cols=1,dtype=float):
    match=re.search(r'\b'+label+r': \*(\d+) \{\s*a:\s*([^}]*)\}',src)
    if match is None:raise RuntimeError('Missing FBX field '+label)
    a=np.fromstring(match.group(2).strip(),sep=',',dtype=dtype)
    assert a.size==int(match.group(1)),(label,a.size,match.group(1))
    return a.reshape(-1,cols) if cols>1 else a
def xyz(p):
    return p[...,[1,0,2]]*[-1.,1.,1.]
class Sculpt:
    def __init__(self,tag,unit='Head'):
        self.tag=tag;self.female=tag=='Laleh'
        self.source=char/(tag+'_'+unit+'.fbx')
        text=self.source.read_text(encoding='utf8')
        landmarks=arr(json.loads((char/(tag+'.points.json')).read_text()))
        self.marks=landmarks[:,[1,0,2]]
        section=text[text.index('Geometry::'+tag+'_'+unit):]
        section=section[:section.index('\n\t}')]
        self.pos=xyz(values(section,'Vertices',3))
        f=values(section,'PolygonVertexIndex',3,np.int32)
        assert (f[:,-1]<0).all() and (f[:,:2]>=0).all()
        f[:,2]=-f[:,2]-1
        self.f=f
        self.mats=values(section,'Materials',1,np.int32)
        self.n=xyz(values(section,'Normals',3))
        self.nidx=values(section,'NormalsIndex',3,np.int32)
        self.uv=values(section,'UV',2);self.uv[:,1]=1.-self.uv[:,1]
        self.uidx=values(section,'UVIndex',3,np.int32)
        self.normals=np.zeros_like(self.pos)
        np.add.at(self.normals,f.ravel(),self.n[self.nidx.ravel()])
        self.normals=unit_vector(self.normals)
        self.maps={};ids=[];cols=[];weights=[];self.joints={};self.names=[]
        groups=re.finditer(r'\n\tDeformer: \d+, "SubDeformer::DefaultSkin_([^"]+)", "Cluster" \{(.*?)\n\t\}',text,re.S)
        for i,group in enumerate(groups):
            name,attrs=group.groups()
            self.names.append(name)
            idx=values(attrs,'Indexes',1,np.int32)
            influence=values(attrs,'Weights')
            rest=values(attrs,'TransformLink',4)
            self.joints[name]=xyz(rest[3,:3])
            self.maps[name]=(idx,influence)
            ids.append(idx);weights.append(influence);cols.append(np.full(len(idx),i))
        self.influence=coo_matrix((np.concatenate(weights),(np.concatenate(ids),np.concatenate(cols))),shape=(len(self.pos),len(cols))).tocsr()
        self.heads=np.unique(self.f[self.mats==0].ravel())
        self.tree=cKDTree(self.pos[self.heads])
    def mask(self,expr,neg=''):
        query=re.compile(expr)
        return self.influence@arr([1. if query.search(name) and (not neg or not re.search(neg,name)) else 0. for name in self.names])
    def section(self,k,color=W,keep=None,points=None,normals=None):
        take=self.mats==k
        if keep is not None:take&=keep[self.f].all(axis=1)
        idx=self.f[take].ravel()
        wedges=np.stack([idx,self.nidx[take].ravel(),self.uidx[take].ravel()],axis=1)
        unique,inv=np.unique(wedges,axis=0,return_inverse=True)
        vi,ni,ui=unique.T
        v=np.empty(len(vi),dtype=dt)
        v['p']=(self.pos if points is None else points)[vi]
        v['n']=unit_vector(self.n[ni] if normals is None else normals[vi])
        v['uv']=self.uv[ui];v['c']=tint(color) if isinstance(color,str) or np.ndim(color)==1 else color[vi]
        f=inv.reshape(-1,3)
        a,b,c=np.moveaxis(v['p'][f],1,0)
        direction=(np.cross(b-a,c-a)*v['n'][f[:,0]]).sum(axis=1)
        if np.count_nonzero(direction<0)>len(direction)*.52:f=f[:,::-1].copy()
        return v,vi,f
    def inspect(self):
        print(self.tag,len(self.pos),len(self.f),len(self.names),self.influence.sum(axis=1).min(),self.influence.sum(axis=1).max())
        for k in np.unique(self.mats):
            v,idx,f=self.section(k)
            print(k,len(idx),len(f),v['p'].min(0).round(2),v['p'].max(0).round(2),'uv',v['uv'].min(0).round(2),v['uv'].max(0).round(2))
        print('landmarks dist cm',np.median(self.tree.query(self.marks)[0]))
        for name in ['FACIAL_C_Jaw','FACIAL_L_Eye','FACIAL_C_TeethUpper','FACIAL_C_LipUpper','FACIAL_L_LipCorner','head','neck_01']:
            if name in self.maps:print(name,len(self.maps[name][0]),self.joints[name].round(3))
unit_vector=unit
if __name__=='__main__':Sculpt('Laleh').inspect()
