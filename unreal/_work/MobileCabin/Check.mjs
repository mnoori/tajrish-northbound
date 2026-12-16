// Node smoke test. Load through the actual phone mesh reader and record the
// exact vertex buffers, uniforms and shader program for the native ES3 probe.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {resolve,dirname} from 'node:path'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
const out=dirname(fileURLToPath(import.meta.url)),preview=resolve(out,'preview')
const mobile=process.argv[2]||resolve(out,'../../../web/game')
const meta=JSON.parse(readFileSync(resolve(out,'manifest.json'),'utf8'))
mkdirSync(preview,{recursive:true})
function mod(code){return 'data:text/javascript;base64,'+Buffer.from(code).toString('base64')}
const mesh=readFileSync(resolve(mobile,'mesh.js'),'utf8')
const script=readFileSync(resolve(out,'cockpit.js'),'utf8').replace("'./mesh.js'","'"+mod(mesh)+"'")
const {loadCockpit}=await import(mod(script))
globalThis.fetch=async name=>new Response(readFileSync(resolve(out,name)))
const copies=[]
globalThis.document={createElement:type=>{assert.equal(type,'canvas');return {getContext:()=>({drawImage:(img,...a)=>copies.push(a),fillRect(){}})}}}
globalThis.Image=class{set src(v){this.onload()}}
let bound=null,lastBuffer=null,active=0,tex=null
const uniforms={},shaders=[]
const gl={
 FLOAT:5126,BYTE:5120,UNSIGNED_BYTE:5121,HALF_FLOAT:5131,
 ARRAY_BUFFER:34962,ELEMENT_ARRAY_BUFFER:34963,UNSIGNED_SHORT:5123,UNSIGNED_INT:5125,
 TEXTURE_2D:3553,TEXTURE0:33984,TEXTURE14:33998,TRIANGLES:4,
 createShader:()=>({}),shaderSource:(s,t)=>shaders.push(t),compileShader(){},getShaderParameter:()=>true,
 createProgram:()=>({}),getProgramParameter:()=>true,attachShader(){},deleteShader(){},linkProgram(){},
 getUniformLocation:(p,k)=>k,createVertexArray:()=>({attrs:[]}),createBuffer:()=>({}),
 bindVertexArray:a=>bound=a,bindBuffer:(target,b)=>{lastBuffer=b;if(bound&&target===34963)bound.index=b},
 bufferData:(target,data)=>{lastBuffer.data=typeof data==='number'?new Uint8Array(data):new Uint8Array(data)},
 vertexAttribPointer:(id,...attr)=>{if(id<5){bound.v=lastBuffer;bound.attrs.push([id,...attr])}},
 vertexAttribDivisor(){},enableVertexAttribArray(){},activeTexture:u=>active=u,
 createTexture:()=>({atlas:true}),bindTexture:(t,q)=>{assert.equal(active,33998);tex=q},
 texImage2D(){},generateMipmap(){},texParameteri(){},useProgram(){},clear(){},
 depthFunc(){},depthMask(){},enable(){},disable(){},blendFuncSeparate(){},deleteTexture(){},deleteVertexArray(){},deleteBuffer(){},deleteProgram(){},
 uniform3fv:(k,v)=>uniforms[k]=Array.from(v),uniform4fv:(k,v)=>uniforms[k]=Array.from(v),
 uniform1i:(k,v)=>uniforms[k]=v,uniform1f:(k,v)=>uniforms[k]=v,uniform2f:(k,...v)=>uniforms[k]=v,
 uniformMatrix4fv:(k,t,v)=>{assert(!t);uniforms[k]=Array.from(v)},
 drawElements:(type,n,format,offset)=>{
    assert.equal(type,4);assert.equal(format,5123);assert.equal(offset,0)
    assert.equal(bound.index.data.byteLength,2*n)
    if(n<15000&&uniforms.mirrorReady)assert.equal(tex.mirror,true)
    else assert.equal(tex.atlas,true)
 }
}
const previous={city:true},mirror={mirror:true}
const renderer={gl,texUnits:Array(14).fill(null).concat([previous]),calls:0,drawn:0,sun:[-.265,-.88,.393],day:0,wet:0}
const cockpit=await loadCockpit(renderer)
assert.equal(copies.length,13)
assert.equal(shaders.length,2)
const models=[]
for(const m of cockpit.batch){
 const vao=m.vao
 writeFileSync(resolve(preview,m.label+'.vbo'),vao.v.data)
 writeFileSync(resolve(preview,m.label+'.ibo'),vao.index.data)
 models.push({label:m.label,attrs:vao.attrs,indices:m.ni})
}
const shots=[]
const player={x:-1829.245,y:-1063.791,z:-114,a:2.89,pitch:.046,roll:.008,k:.00041}
const sim={time:1.,manual:true,car:1,v:13.,steer:0,lat:.02,dv:.12,input:{gas:false},bump:.02,body:{crush:[0,0,0,0]}}
function shoot(tag,w,h,day,station,reflect=true){
 renderer.day=day
 renderer.calls=0;renderer.drawn=0
 let c=cockpit.view(player,sim,w/h),back=cockpit.mirrorView(player,384/112)
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
 assert(dot(c.fw,back.fw)<-.93)
 for(const camera of [c,back]){
  assert(Math.abs(dot(camera.fw,camera.up))<1e-7)
  assert(Math.abs(dot(camera.fw,camera.rt))<1e-7)
  assert(Math.abs(dot(camera.fw,camera.fw)-1)<1e-7)
 }
 cockpit.draw(renderer,c,player,sim,station,reflect?mirror:null)
 assert.equal(renderer.calls,2);assert.equal(renderer.drawn,meta.triangles)
 assert.equal(tex,previous);assert.equal(active,gl.TEXTURE0)
 assert(Object.values(uniforms).flat().every(Number.isFinite))
 assert.equal(uniforms.radio,station)
 if(tag)shots.push({tag,w,h,uniforms:structuredClone(uniforms)})
}
shoot('wide',1366,768,1,0)
shoot('portrait',600,1300,1,4)
shoot('phone',1560,720,0,10)
shoot('square',880,880,1,7,false)
const parked=uniforms['poses[0]'].slice(32,64)
let releases=0
for(let i=1;i<=480;i++){
 sim.time+=1/60
 sim.v=18+15*Math.sin(i/33);sim.steer=.51*Math.sin(i/28)
 sim.dv=3.9*Math.cos(i/33);sim.lat=4.5*Math.sin(i/28)
 if(i===240){sim.car=0;sim.body.crush[0]=.8}
 if(i===360)sim.car=2
 shoot(i===88?'bend':i===262?'damage':i===403?'sunset':null,1366,768,i>280?0:1,i%11)
 const flex=uniforms['flex[0]']
 if(Math.max(flex[3],flex[7])>.35)releases++
 assert(Math.min(flex[3],flex[7])<.2,'both hands released')
}
assert(releases>10)
assert.notDeepEqual(parked,uniforms['poses[0]'].slice(32,64))
sim.car=1;sim.steer=0;sim.lat=0;sim.dv=0;sim.body.crush[0]=0
sim.rain=true;sim.wet=1;sim.v=14.7
let top=-Infinity,bottom=Infinity
for(let i=0;i<330;i++){
 sim.time+=1/120
 if(i===236)sim.rain=false
 const angleTag=i===28?'rain':i===67?'upstroke':i===155?'rest':i===227?'verticalRain':null
 shoot(angleTag,i===227?600:1366,i===227?1300:768,1,3)
 const angle=Math.atan2(uniforms.wipe[1],uniforms.wipe[0])*180/Math.PI
 if(i===70){
  const hold=uniforms.wipe[2]
  shoot(null,1366,768,1,3);assert.equal(uniforms.wipe[2],hold)
 }
 top=Math.max(top,angle);bottom=Math.min(bottom,angle)
 if(i===236)assert(angle>30)
 if(i===329)assert(Math.abs(angle-4)<1e-6)
}
assert(top>76.495&&top<=76.500001&&Math.abs(bottom-4)<1e-5)
sim.wet=0
sim.time+=1/60
shoot('parked',1366,768,1,2)
assert.equal(uniforms.wetness,0)
cockpit.dispose()
assert.equal(cockpit.gl,null)
writeFileSync(resolve(preview,'calls.json'),JSON.stringify({models,copies,shaders,shots}))
console.log('Verified loadSet, 816 frames, 11 presets, steering and alternating grips, '+releases+' lifted poses, mirror, wet/dry wiper travel and sampler restoration.')
