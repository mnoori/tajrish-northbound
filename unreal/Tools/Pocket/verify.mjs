import {readFileSync as read,readdirSync as files,existsSync} from 'node:fs'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import {gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
const root=resolve(process.env.TAJRISH_PLAN,'Mobile/SecondSun/dist')
const {Drive,Road,L,ahead}=await import(pathToFileURL(join(root,'game/route.js')))
const data=name=>read(join(root,'data',name))
const v=Buffer.from(data('route.bin'))
const r=new Road(new Float32Array(v.buffer,v.byteOffset,v.length/4))
for(const n of ['city','garage']){
 const b=gunzipSync(data(n+'.tjz'))
 const a=b.readUInt32LE(0),entries=JSON.parse(b.toString('utf8',4,a+4))
 let pos=4+a
 for(const [name,count,indices,instances,...rest] of entries){
  assert.equal(rest.length,6)
  assert.ok(count>0)
  const ix=count<65536?2:4
  assert.equal(indices%3,0)
  pos+=count*17
  for(let i=0;i<indices;i++)assert.ok(b.readUIntLE(pos+i*ix,ix)<count,name)
  pos+=ix*indices+40*instances
 }
 assert.equal(pos,b.length)
 console.log(n,entries.length,'models indexed')
}
const source=files(join(root,'game')).map(file=>read(join(root,'game',file),'utf8')).join('\n')+read(join(root,'index.html'),'utf8')+read(join(root,'style.css'),'utf8')+read(join(root,'manifest.webmanifest'),'utf8')
for(const path of files(root,{recursive:true}).filter(f=>/\.(mp3|webp|png|zip|mp4|bin|tjz|ttf)$/.test(f))){
 const name=path.split(/[\\/]/).at(-1).split('.')[0]
 assert.ok(source.includes(name),path)
}
assert.ok(!/\b(?:fetch|import)\(['"]https?:/i.test(source))
for(let i=0;i<4;i++){
 const s=new Drive(r).start(i<2?'story':'free',i%3,i%2)
 let closest=1e3,top=0
 for(let t=0;t<41000;t++){
  if(i===3)s.input.gas=true
  if(s.gate&&s.handTime<=0&&s.gate[1]!==s.laneIndex)s.nudge(Math.sign(s.gate[1]-s.laneIndex))
  s.step(1/120)
  assert.ok(isFinite(s.s)&&Math.abs(s.d)<=3.25)
  for(const q of s.traffic){if(Math.abs(q.d-s.d)<1.88)closest=Math.min(closest,Math.abs(ahead(s.s,q.s)))}
  top=Math.max(top,s.v)
  if(s.done||s.lap)break
 }
 assert.ok(s.story?s.done&&s.hits===s.file.gates.length:s.lap===1)
 assert.ok(closest>4.6)
 console.log(i,'time',s.time.toFixed(2),'traces',s.hits,'lap',s.lap,'nearest same-lane axes',closest.toFixed(2),'peak',Math.round(3.6*top))
}
const braking=new Drive(r).start('free')
for(let i=0;i<900;i++)braking.step(1/120)
braking.pedal(true)
for(let i=0;i<350;i++)braking.step(1/120)
assert.equal(braking.v,0);assert.equal(braking.cruise,false)
console.log('Brake test and local asset check passed')
