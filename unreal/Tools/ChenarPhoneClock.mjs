// Node-only exercise of the local phone mixer. No site, browser or device.
import {readFileSync} from 'node:fs'
import {resolve,join,dirname} from 'node:path'
import {fileURLToPath,pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'

const base=resolve(process.argv[2])
const qa=resolve(dirname(fileURLToPath(import.meta.url)),'../_work/Chenar/PhoneCheck')
const catalog=JSON.parse(readFileSync(join(qa,'Decoded.json')))
const input=readFileSync(join(base,'game/main.js'),'utf8')
assert.match(input,/if\(event==='impact'\)\{sound\.impact\(value\)/)
assert.match(input,/sound\.horn(?:\?\.)?\(\)/)
assert.match(input,/game\.rain\s*=\s*!{0,2}pref\.rain/)
assert.match(input,/function start\([^)]*\)\{\s*sound\.wake\(\)/)
assert.match(input,/location\.assign\(to\.href\)/)
assert.match(input,/if\(launch\.searchParams\.has\('now'\)\)/)
globalThis.location={search:'?route=vanak&start=parkway&now=1'}
globalThis.document={hidden:false}
const handlers={},active=[],requests=[],seen=new Set()
let gesture=false,fail='',pending='',block
function fire(name,trusted=true){
 gesture=trusted
 for(const fn of handlers[name]||[])fn({isTrusted:trusted})
 gesture=false
}
const flush=()=>new Promise(r=>setImmediate(r))
const near=(actual,expected,threshold=.0002)=>assert.ok(Math.abs(actual-expected)<threshold,actual+' vs '+expected)
class Parameter{
 constructor(){this.value=1;this.targets=[]}
 setTargetAtTime(value,at,decay){
  assert.ok(Number.isFinite(value)&&Number.isFinite(at)&&decay>0)
  this.targets.push({value,at,decay});this.value=value
 }
}
class AudioNode{
 connect(to){this.output=to;return to}
}
class Source extends AudioNode{
 constructor(context){super();this.c=context;this.playbackRate=new Parameter()}
 start(at=0,offset=0,duration=this.buffer.duration){
  assert.ok(this.buffer&&this.output)
  this.at=at||this.c.currentTime;this.offset=offset
  this.until=this.loop?Infinity:this.at+duration
  this.duration=duration;active.push(this);seen.add(this.buffer.id)
 }
 stop(at=0){this.stopped=true;this.until=Math.min(this.until,at||this.c.currentTime)}
}
class Clock{
 constructor(){this.state='suspended';this.currentTime=0;this.destination={}}
 resume(){
  if(gesture)this.state='running'
  return Promise.resolve()
 }
 createGain(){const x=new AudioNode();x.gain=new Parameter();return x}
 createBufferSource(){return new Source(this)}
 createBuffer(){return {id:'unlock',duration:.0001}}
 async decodeAudioData(id){
  const clip=catalog[id];assert.ok(clip,'Missing MP3 '+id)
  // Synthesize only the measured tail envelope at a reduced clock rate.
  const sampleRate=2000,duration=clip.duration,length=Math.round(sampleRate*duration)
  return {id,duration,length,sampleRate,numberOfChannels:2,getChannelData(){
   const x=new Float32Array(length);x[Math.min(length-1,Math.round(sampleRate*(duration-clip.tail_s)))]=.4;return x
  }}
 }
 advance(n){
  assert.equal(this.state,'running')
  this.currentTime+=n
  for(const node of active){
   if(node.ended||node.until>this.currentTime)continue
   node.ended=true;node.onended?.()
  }
 }
}
globalThis.window={
 AudioContext:Clock,
 addEventListener(name,fn,flags){
  assert.ok(flags.capture&&flags.passive)
  ;(handlers[name]??=[]).push(fn)
 }
}
globalThis.fetch=async(url,{signal}={})=>{
 const id=/^audio\/(\w+)\.mp3$/.exec(url)?.[1]
 assert.ok(catalog[id],url)
 requests.push(id)
 if(id===fail){fail='';return {ok:false}}
 if(id===pending)await new Promise(r=>{block=r})
 if(signal?.aborted)throw new Error('aborted test fetch')
 return {ok:true,arrayBuffer:async()=>id}
}
const {Mix,playlist}=await import(pathToFileURL(join(base,'game/audio.js')))
const pref={sound:true,music:true,station:7}
const m=new Mix(pref)
const road={v:11,dv:2,input:{},time:0,traffic:[],manual:true,body:{damage:0}}
const tick=async()=>{m.tick(road,1/60);await flush()}
const count=id=>active.filter(n=>n.buffer.id===id).length
const live=()=>active.filter(n=>!n.ended&&/^(DJ|FM)/.test(n.buffer.id)).map(n=>n.buffer.id).sort()
const checkVoice=()=>{
 const a=m.onAir,tag=String(m.index+1).padStart(2,'0')
 assert.ok(a&&a.b.buffer.id==='FM'+tag&&a.dj?.buffer.id==='DJ'+tag)
 assert.equal(a.b.output.output,a.bus)
 assert.equal(a.dj.output.output,a.bus)
 near(a.b.at,a.dj.at)
 near(a.b.output.gain.targets[1].at-a.b.at,catalog['DJ'+tag].duration)
 near(a.b.duration,Math.min(catalog['FM'+tag].duration,catalog['FM'+tag].duration-catalog['FM'+tag].tail_s+.25),.002)
}
m.wake()
const c=m.c
await tick()
assert.equal(requests.length,0,'Do not queue songs while autoplay is blocked')
fire('pointerup',false);assert.equal(c.state,'suspended')
pref.sound=false;fire('keydown');assert.equal(c.state,'suspended')
pref.sound=true;document.hidden=true;fire('touchend');assert.equal(c.state,'suspended')
document.hidden=false;fire('pointerup')
assert.equal(c.state,'running')
fail='Navab'
await tick();checkVoice()
assert.equal(m.channels.Navab.ready,false)
c.advance(.7)
const old=m.onAir
pref.music=false;await tick()
assert.ok(old.b.stopped&&old.dj.stopped)
assert.equal(old.bus.gain.value,0)
c.advance(.18);assert.deepEqual(live(),[])
pref.music=true;await tick()
assert.ok(m.onAir.b.offset>.6&&!m.onAir.dj)
c.advance(4.2);await tick()
assert.equal(m.channels.Navab.ready,true)
assert.equal(requests.filter(x=>x==='Navab').length,2)
console.log('Full reload unlock, mute, radio-off, seek and loop recovery passed')

m.dial(1);await tick();checkVoice()
const outgoing=m.onAir
c.advance(.1);m.dial(1);await tick();checkVoice()
assert.ok(outgoing.dj.stopped)
c.advance(.2)
assert.deepEqual(live(),['DJ10','FM10'])
pending='DJ04'
m.dial(4);await tick()
assert.ok(block&&m.loading&&!m.onAir)
m.dial(1);await tick();checkVoice()
pending='';block();await flush()
assert.equal(count('DJ04'),0)
const stable=m.onAir
c.advance(.21)
assert.deepEqual(live(),['DJ05','FM05'])
m.clear();c.advance(.25)
assert.equal(stable.bus.gain.value,0)
assert.deepEqual(live(),[])
console.log('Rapid dial, late intro, stopped voice and pause passed')

m.dial(-m.index)
for(let i=0;i<playlist.length;i++){
 await tick()
 assert.equal(m.index,i);checkVoice()
 const b=m.onAir.b
 c.advance(b.duration+.08)
 assert.ok(!m.onAir)
 assert.equal(pref.station,(i+1)%10)
}
assert.deepEqual(live(),[])
console.log('All ten intros, track lengths, individual ducking, auto advance and wrap passed')

pref.intros=false
await tick()
assert.ok(m.onAir&&!m.onAir.dj)
m.mute(true);c.advance(.23);assert.deepEqual(live(),[])
m.mute(false);m.offAir(false)
fail='FM01'
await tick();assert.ok(m.holdOff>performance.now()&&!m.onAir)
m.holdOff=0;await tick();assert.ok(m.onAir)
m.clear();c.advance(.2)
for(const gestureName of ['keydown','pointerdown','pointerup','touchend','click']){
 c.state='interrupted';fire(gestureName);assert.equal(c.state,'running')
}
console.log('Intro disabled, failed station retry and gesture recovery passed')

road.input={brake:true};road.body.damage=.41
await tick()
road.input={park:true};await tick();await tick()
assert.equal(count('TyreLash'),1)
for(const [cue,speed] of Object.entries({BodyTap:.65,BodyHit:2.1,BodyCrush:6.1})){
 m.impact(speed);m.impact(speed);await flush()
 assert.equal(count(cue+'0'),1);assert.equal(count(cue+'1'),1)
}
assert.equal(count('Scrub'),1)
assert.ok(active.find(x=>x.buffer.id==='Scrub').stopped)
road.time=10;road.s=81;road.d=1;road.v=0;road.traffic=[{s:73,d:1}]
await tick()
for(const tag of ['CallBell','OnScale','Paper','PassFast','PassSoft','PickUp','Proof','Resolve','Shift'])await m.sfx(tag)
assert.equal(requests.filter(x=>x==='Sprinkle').length,0)
assert.equal(m.horn(),true);assert.equal(m.horn(),false)
await flush()
assert.equal(count('DriverHorn0'),1)
c.advance(.224);assert.equal(m.horn(),true);await flush()
assert.equal(count('DriverHorn1'),1)
pref.sound=false;c.advance(.4);assert.equal(m.horn(),false);pref.sound=true
road.rain=true
await tick();await tick()
const sprinkle=m.channels.Sprinkle
assert.equal(requests.filter(x=>x==='Sprinkle').length,1)
near(sprinkle.b.loopStart,.28)
near(sprinkle.b.loopEnd-sprinkle.b.loopStart,18.)
near(sprinkle.b.offset,.28)
near(sprinkle.g.gain.value,.302)
m.sprinkle(.43);await tick()
near(sprinkle.g.gain.value,.43*.302)
m.sprinkle(0);await tick()
near(sprinkle.g.gain.value,0.)
m.sprinkle(null);await tick()
near(sprinkle.g.gain.value,.302)
road.rain=false;await tick()
near(sprinkle.g.gain.value,0.)
assert.equal(requests.filter(x=>x==='Sprinkle').length,1)
console.log('Driver horn guard, alternate take, mute, dry load, 18 s rain loop and level overrides passed')
const legacy=['Aftab','Chenar','DriveBy0','Low','Raah','Rev']
const unseen=Object.keys(catalog).filter(x=>!seen.has(x)&&!legacy.includes(x))
assert.deepEqual(unseen,[])
m.clear()
assert.equal(Object.keys(m.channels).length,0)
console.log('Played '+(Object.keys(catalog).length-legacy.length)+' current cues with a simulated clock. All six legacy files decoded separately.')

window.AudioContext=class extends Clock{
 constructor(){
  if(!gesture)throw new Error('Context requires a fresh tap')
  super()
 }
}
const blocked=new Mix({sound:true,music:true})
blocked.wake()
assert.equal(blocked.c,undefined)
fire('touchend',false)
assert.equal(blocked.c,undefined)
fire('touchend')
assert.equal(blocked.c.state,'running')
const closed=blocked.c
closed.state='closed'
fire('keydown')
assert.ok(blocked.c!==closed&&blocked.c.state==='running')
console.log('Rejected context construction and closed-context recovery passed')
