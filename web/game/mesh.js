// Static packages are local, gzip-compressed typed arrays. The garage is loaded
// independently from the streets and reused between vehicle selection and play.
const mem=new Map()
function once(url,make){
 if(!mem.has(url))mem.set(url,make().catch(e=>{mem.delete(url);throw e}))
 return mem.get(url)
}
export function picture(key){
 return once(key,async()=>{
  const i=new Image();i.decoding='async'
  await new Promise((ok,bad)=>{i.onload=ok;i.onerror=()=>bad(Error(key));i.src='atlas/'+key+'.webp'})
  return i
 })
}
export const textures=['Clouds','road','walk','Platanus','Plane','Sayeh','type','trade','Panjere','Shops','ChaharSu','Shishe','Toranj','blooms','Bazar']
export async function inflate(name,onprogress=()=>{}){
 return once(name,async()=>{
  const response=await fetch('data/'+name+'.tjz')
  if(!response.ok)throw Error('Missing '+name)
  let size=0
  const length=Number(response.headers.get('content-length'))||(name==='garage'?607000:7012000)
  const progress=new TransformStream({transform(chunk,ctl){size+=chunk.length;onprogress(Math.min(1,size/length));ctl.enqueue(chunk)}})
  const stream=response.body.pipeThrough(progress).pipeThrough(new DecompressionStream('gzip'))
  return new Response(stream).arrayBuffer()
 })
}
export async function loadSet(name,gl,store,gpu,onprogress=()=>{}){
 const buf=await inflate(name,f=>onprogress(.79*f))
 const n=new DataView(buf).getUint32(0,true)
 const list=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,n)))
 let off=4+n,step=0,cut=performance.now()
 const raw=new DataView(buf)
 for(const [label,nv,ni,count,x0,y0,z0,w,h,depth] of list){
  const vao=gl.createVertexArray();gl.bindVertexArray(vao)
  const vertices=new ArrayBuffer(nv*24)
  const dv=new DataView(vertices),bytes=new Uint8Array(buf),bt=new Uint8Array(vertices)
  const s=w/65535,t=h/65535,u=depth/65535
  for(let i=0;i<nv;i++){
   const a=24*i,b=i*2+off
   dv.setFloat32(a,x0+s*raw.getUint16(b,true),true)
   dv.setFloat32(a+4,y0+t*raw.getUint16(b+2*nv,true),true)
   dv.setFloat32(a+8,z0+u*raw.getUint16(b+4*nv,true),true)
   bt[a+12]=bytes[off+nv*6+i];bt[a+13]=bytes[off+nv*7+i];bt[a+14]=bytes[off+nv*8+i]
   bt[a+15]=bytes[off+nv*9+i]
   bt[a+16]=bytes[off+nv*10+i];bt[a+17]=bytes[off+nv*11+i];bt[a+18]=bytes[off+nv*12+i]
   dv.setUint16(a+20,raw.getUint16(b+13*nv,true),true)
   dv.setUint16(a+22,raw.getUint16(b+15*nv,true),true)
  }
  off+=nv*17
  const vbo=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vbo)
  gl.bufferData(gl.ARRAY_BUFFER,vertices,gl.STATIC_DRAW)
  const attribute=(i,n,type,unit,p)=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,type,unit,24,p)}
  attribute(0,3,gl.FLOAT,false,0);attribute(1,3,gl.BYTE,true,12);attribute(2,1,gl.UNSIGNED_BYTE,false,15)
  attribute(3,3,gl.UNSIGNED_BYTE,true,16);attribute(4,2,gl.HALF_FLOAT,false,20)
  const ibo=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ibo)
  const stride=nv<65536?2:4
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint8Array(buf,off,stride*ni),gl.STATIC_DRAW)
  off+=ni*stride
  const instances=[],rad=Math.sqrt(w*w+h*h+depth*depth)*.5,center=[x0+w*.5,y0+h*.5,z0+depth*.5]
  const mountain=label.startsWith('Alborz'),isCar=label.endsWith('Traffic'),tiny=/^(Shrub|Bahari|BoxRow|Lawn|Drain|Cover|GreenRailing|TreeBase|MeydanRail|Boxwood)/.test(label)
  for(let j=0;j<count;j++){
   const f=[]
   for(let k=0;k<10;k++){f.push(raw.getFloat32(off,true));off+=4}
   const a=basis(f[0],f[1],f[2],f[3]*Math.PI/180,f[4]*Math.PI/180,f[5]*Math.PI/180,f[6],f[7],f[8])
   const c=transform(a,center)
   const r=rad*Math.max(f[6],f[7],f[8])
   const far=mountain?50000:Math.min(tiny?63:isCar?110:label.startsWith('Chenar')?129:205,Math.max(tiny?34:64,f[9]))
   instances.push({a,x:c[0],y:c[1],z:c[2],r,far})
  }
  const b=gl.createBuffer()
  gl.bindBuffer(gl.ARRAY_BUFFER,b)
  const room=new Float32Array((count+64)*16)
  gl.bufferData(gl.ARRAY_BUFFER,room.byteLength,gl.DYNAMIC_DRAW)
  for(let k=0;k<4;k++){gl.enableVertexAttribArray(5+k);gl.vertexAttribPointer(5+k,4,gl.FLOAT,false,64,k*16);gl.vertexAttribDivisor(5+k,1)}
  gl.bindVertexArray(null)
  const model={vao,ni,b,instances,mountain,isCar,tiny,room,type:stride===2?gl.UNSIGNED_SHORT:gl.UNSIGNED_INT,label,
    static:count>0,n:0,shadow:!mountain&&!/^(Pavement|Valiasr\d|OuterPlan|Junctions|Lawn|Mahalle|LongDivider|LowBanks|JoubLawns|FlowerBanks|Backlot)/.test(label)}
  store.set(label,model);gpu.push(model)
  if(performance.now()-cut>23){onprogress(.79+.20*step/list.length);await new Promise(r=>setTimeout(r,0));cut=performance.now()}
  step++
 }
 if(off!==buf.byteLength)throw Error('Invalid city package')
 onprogress(1)
}
export function basis(x,y,z,yaw=0,pitch=0,roll=0,sx=1,sy=1,sz=1,state=0){
 const c=Math.cos(yaw),s=Math.sin(yaw),p=Math.cos(pitch),q=Math.sin(pitch),r=Math.cos(roll),t=Math.sin(roll)
 return [x,y,z,state,c*p*sx,s*p*sx,q*sx,0,(-s*r+c*q*t)*sy,(c*r+s*q*t)*sy,-p*t*sy,0,
 (-s*t-c*q*r)*sz,(c*t-s*q*r)*sz,p*r*sz,0]
}
export function local(b,x,y,z,a=0,p=0,r=0,s=1,state=0){
 const q=basis(x,y,z,a,p,r,s,s,s,state)
 for(let i=0;i<16;i+=4){
  const x=q[i],y=q[i+1],z=q[i+2]
  for(let j=0;j<3;j++)q[i+j]=b[4+j]*x+b[8+j]*y+b[12+j]*z+(i===0?b[j]:0)
 }
 return q
}
export function transform(b,q){
 return [0,1,2].map(i=>b[i]+q[0]*b[i+4]+q[1]*b[i+8]+q[2]*b[i+12])
}
export function camera(eye,angle,pitch,roll,aspect,wide=.82,narrow=.54){
 const q=basis(...eye,angle,pitch,roll),y=Math.max(narrow,wide/Math.max(aspect,1.02))
 return {eye,fw:q.slice(4,7),rt:q.slice(8,11),up:q.slice(12,15),tx:y*aspect,ty:y,angle,pitch}
}
export function project(cam,p,w,h){
 const x=p[0]-cam.eye[0],y=p[1]-cam.eye[1],z=p[2]-cam.eye[2]
 const dot=a=>a[0]*x+a[1]*y+a[2]*z
 const d=dot(cam.fw)
 return d<.15?null:[(.5+.5*dot(cam.rt)/(cam.tx*d))*w,(.5-.5*dot(cam.up)/(cam.ty*d))*h,d]
}
