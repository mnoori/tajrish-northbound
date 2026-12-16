// Exercise the existing decoder in Node with a memory-only GL target.
// No game launch, checkout writes, external resources or third-party modules.
import fs from 'node:fs'
import path from 'node:path'
import assert from 'node:assert/strict'
import { fileURLToPath } from 'node:url'
import crypto from 'node:crypto'

const folder=path.dirname(fileURLToPath(import.meta.url))
const stage=folder
const web=path.resolve(process.argv[2]||path.resolve(folder,'../../../web'))
const source=fs.readFileSync(path.join(web,'game/mesh.js'),'utf8')
const data=path.resolve(stage,'../MobileSurvey/data/survey')
const geo=fs.readFileSync(path.join(stage,'Mobile/city.tjz'))
const metadata=JSON.parse(fs.readFileSync(path.join(data,'meta.json')))
const digest=b=>crypto.createHash('sha256').update(b).digest('hex')
const loads=[]
globalThis.fetch=async url=>{
  assert.equal(url,'data/survey/city.tjz')
  loads.push(url)
  return new Response(geo,{status:200,headers:{'content-length':String(geo.length)}})
}
const mesh=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'))
let modelCount=0,vBytes=0,iBytes=0,trBytes=0,attributes=0
const target={
  ARRAY_BUFFER:1,ELEMENT_ARRAY_BUFFER:2,STATIC_DRAW:3,DYNAMIC_DRAW:4,
  FLOAT:5,BYTE:6,UNSIGNED_BYTE:7,HALF_FLOAT:8,UNSIGNED_SHORT:9,UNSIGNED_INT:10,
  createVertexArray(){modelCount++;return {}},createBuffer(){return {}},
  bindVertexArray(){},bindBuffer(){},enableVertexAttribArray(){},vertexAttribDivisor(){},
  vertexAttribPointer(){attributes++},
  bufferData(kind,bytes,usage){
    if(usage===4){trBytes+=bytes;return}
    if(kind===1){
      assert.equal(bytes.byteLength%24,0)
      let data=new DataView(bytes)
      for(let i=0;i<bytes.byteLength;i+=24){
        assert(Number.isFinite(data.getFloat32(i,true)))
        assert(Number.isFinite(data.getFloat32(i+4,true)))
        assert(Number.isFinite(data.getFloat32(i+8,true)))
        assert(data.getUint8(i+15)<=43)
      }
      vBytes+=bytes.byteLength
    }else iBytes+=bytes.byteLength
  }
}
const store=new Map(),batch=[]
await mesh.loadSet('survey/city',target,store,batch)
assert.equal(store.size,batch.length)
assert.equal(loads.length,1)
assert.equal(attributes,9*modelCount)
for(const key of ['CornerVanakChai','BacklotCornerVanakRim','ParkwaySlow','ParkwayStop','AvenueSignal','CornerKiosk0','CornerVanak','CornerMellat','ValiasrGuide0729','Valiasr05','Valiasr36','Valiasr37','Valiasr870','Valiasr800',
                  'AtlasParkwayEast','AtlasParkwayWest','AtlasVanak','AtlasMellat','PearlTraffic',
                  'AftabTraffic','SkyBlueTraffic','OxbloodTraffic','CedarTraffic']){
  assert(store.has(key),key)
}
for(const key of ['Crescent','LongDivider','Valiasr19','Valiasr20','Valiasr21','Valiasr22','Valiasr23']){
  assert(!store.has(key),key)
}
for(const m of batch)for(const p of m.instances){
  assert([p.x,p.y,p.z,p.r,p.far,...p.a].every(Number.isFinite))
}
const routeFile=fs.readFileSync(path.join(data,'route.bin'))
const route=new Float32Array(routeFile.buffer,routeFile.byteOffset,routeFile.length/4)
assert.equal(route.length,6*metadata.samples)
const sample=(station)=>{
  const i=Math.round((metadata.samples-1)*station/metadata.length)*6
  const [x,y,z,k,fx,fy]=route.slice(i,i+6)
  return {x,y,z,a:Math.atan2(fy,fx)}
}
function view(station,aspect,quality=1){
  const p=sample(station),z=p.z+2.14
  const c=mesh.camera([p.x-5.7*Math.cos(p.a),p.y-5.7*Math.sin(p.a),z],p.a,-.124,0,aspect)
  const ex=Math.sqrt(1+c.tx*c.tx),ey=Math.sqrt(1+c.ty*c.ty)
  const range=quality?.869:.697
  let draws=0,instances=0,triangles=0
  for(const m of batch){
    if(!m.static)continue
    let count=0
    for(const o of m.instances){
      const r=o.r,dx=o.x-c.eye[0],dy=o.y-c.eye[1],dz=o.z-c.eye[2],l2=dx*dx+dy*dy
      if(!m.mountain){
        const far=r+(m.label.startsWith('Walker')?37:o.far)*range
        if(l2>far*far)continue
        const dot=v=>dx*v[0]+dy*v[1]+dz*v[2],d=dot(c.fw)
        if(d< -r||Math.abs(dot(c.rt))>c.tx*d+r*ex||Math.abs(dot(c.up))>c.ty*d+r*ey)continue
      }else if(c.fw[0]<-.88&&c.tx<.9) continue
      count++
    }
    if(count){draws++;instances+=count;triangles+=m.ni*count/3}
  }
  return {station,draws,instances,triangles}
}
function stats(aspect,quality){
  let views=[]
  for(let s=20;s<metadata.length;s+=72)views.push(view(s,aspect,quality))
  const summary=arr=>{
    const sorted=arr.map(x=>x.triangles).sort((a,b)=>a-b)
    return {samples:sorted.length,p50:sorted[Math.floor(sorted.length/2)],
      p95:sorted[Math.floor(.95*sorted.length)],peak:arr.reduce((a,b)=>a.triangles>b.triangles?a:b),
      draws95:arr.map(x=>x.draws).sort((a,b)=>a-b)[Math.floor(.95*arr.length)]}
  }
  return {aspect,quality,original:summary(views.filter(v=>v.station<1528||v.station>=11493)),
    extension:summary(views.filter(v=>v.station>1528&&v.station<11493))}
}
const keyviews=[6910,6940,6950,6969,6993,6998,7030,7053,2299,2323,2343.68,2380.49,2486,3012,3321,3448,6892,6945.74,6962,7050,9142,10626,10672.8]
const landmarkViews=keyviews.map(t=>view(t,19/9,1))
console.log('Landmark views',JSON.stringify(landmarkViews))
for (const key of ['ParkwayStop','ParkwaySlow']){
 const m=batch.find(v=>v.label===key)
 assert.equal(m.instances.length,2)
}
const report={landmarkViews,package:digest(geo),decoder:digest(source),requested:loads,
  models:modelCount,instances:batch.reduce((n,m)=>n+m.instances.length,0),vBytes,iBytes,trBytes,
  renderEstimate:[stats(9/19,1),stats(19/9,1),stats(19/9,0)]}
fs.writeFileSync(path.join(stage,'decoder.json'),JSON.stringify(report,null,2)+'\n')
console.log('Decoder',modelCount,'models',report.instances,'instances',((vBytes+iBytes+trBytes)/1048576).toFixed(1),'MiB buffers')
for(const r of report.renderEstimate){
  console.log('Aspect',r.aspect.toFixed(2),'quality',r.quality,'original vs extension P50/P95',
      r.original.p50,r.original.p95,r.extension.p50,r.extension.p95,'draws p95',r.extension.draws95)
}
