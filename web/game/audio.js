import {clamp} from './route.js'
export const playlist=[
 ['Chenar','چنار'],['Shomal','شمال'],['Neon Taxi','تاکسی نئون'],
 ['Aab o Aayeneh','آب و آینه'],['Peyk','پیک'],['Blue Hour','ساعت آبی'],
 ['Gilas','گیلاس'],['Valiasr','ولیعصر'],['Haft','هفت'],['Last Light','آخرین نور']
]
// The mastered tails differ in length. Leave a quarter second of air after
// the last quiet decay before releasing this track for the next decode.
function playTime(buffer){
 const rate=buffer.sampleRate,stop=Math.max(0,buffer.length-Math.ceil(2.6*rate))
 let last=stop
 for(let i=0;i<buffer.numberOfChannels;i++){
  const samples=buffer.getChannelData(i)
  for(let j=samples.length-1;j>last;j--){
   if(Math.abs(samples[j])>.0019){last=j;break}
  }
 }
 return Math.min(buffer.duration,(last+1)/rate+.25)
}
export class Mix{
 constructor(prefs){
  this.pref=prefs;this.clips={};this.channels={};this.takes={};this.wasBraking=false;this.epoch=0
  this.index=Number.isInteger(prefs.station)&&prefs.station>=0&&prefs.station<playlist.length?prefs.station:0
  this.position=0;this.ticket=0;this.onAir=null;this.loading=null;this.holdOff=0
  // A route change creates a fresh document and can lose the original tap.
  // Recover inside a trusted pedal, steering, tap or keyboard gesture, even
  // when the game prevents a click and handles the control on pointerdown.
  const resume=e=>{
   if(e.isTrusted&&this.pref.sound&&!document.hidden&&this.requested&&this.c?.state!=='running')this.wake()
  }
  for(const name of ['pointerdown','pointerup','touchend','keydown','click'])
   window.addEventListener(name,resume,{capture:true,passive:true})
 }
 get title(){return playlist[this.index][this.pref.fa?1:0]}
 dial(step){
  this.offAir(false)
  this.index=(this.index+step+playlist.length)%playlist.length
  this.pref.station=this.index;this.pref.music=true;this.holdOff=0
  this.sfx('Shift',.34)
 }
 offAir(remember=true){
  this.ticket++
  this.loading?.abort();this.loading=null
  if(!remember)this.position=0
  if(!this.onAir)return
  const a=this.onAir,t=this.c.currentTime
  if(remember)this.position=Math.max(0,t-a.at)
  a.b.onended=null
  // The intro and song have a shared fader. A dial change also cuts a
  // spoken line without leaving a second voice over the new station.
  a.bus.gain.setTargetAtTime(0,t,.028)
  try{a.b.stop(t+.155)}catch{}
  if(a.dj)try{a.dj.stop(t+.155)}catch{}
  this.onAir=null
 }
 async station(){
  const tag=String(this.index+1).padStart(2,'0'),ticket=++this.ticket
  this.loading=new AbortController()
  try{
   // Keep just one decoded track in memory. The ten-track library does
   // not enter the critical path for initial loading, map or garage.
   const intro=this.position<.01&&this.pref.intros!==false?this.clip('DJ'+tag):null
   const resp=await fetch('audio/FM'+tag+'.mp3',{signal:this.loading.signal})
   if(!resp.ok)throw Error('Track unavailable')
   const data=await resp.arrayBuffer()
   if(ticket!==this.ticket)return
   const c=this.c,song=await c.decodeAudioData(data)
   if(ticket!==this.ticket)return
   const line=intro?await Promise.race([intro,new Promise(r=>setTimeout(()=>r(null),650))]):null
   if(ticket!==this.ticket||!this.pref.music||!this.pref.sound||document.hidden)return
   const b=c.createBufferSource(),bus=c.createGain(),g=c.createGain(),now=c.currentTime+.016
   const end=playTime(song),offset=this.position<end?this.position:0
   b.buffer=song;b.connect(g);g.connect(bus);bus.connect(this.out)
   g.gain.value=0;g.gain.setTargetAtTime(line ? .198 : .411,now,.17)
   const programme=this.onAir={b,bus,at:now-offset}
   if(line){
    const dj=programme.dj=c.createBufferSource(),level=c.createGain()
    dj.buffer=line;level.gain.value=.615;dj.connect(level);level.connect(bus);dj.start(now)
    dj.onended=()=>{programme.dj=null}
    g.gain.setTargetAtTime(.411,now+line.duration,.28)
   }
   b.start(now,offset,end-offset)
   b.onended=()=>{
    if(this.onAir?.b!==b)return
    this.onAir=null;this.position=0;this.index=(this.index+1)%playlist.length
    this.pref.station=this.index
   }
  }catch{
   if(ticket===this.ticket)this.holdOff=performance.now()+8500
  }finally{if(ticket===this.ticket)this.loading=null}
 }
 wake(){
  if(!this.pref.sound)return
  // Some mobile browsers reject the constructor before a user gesture.
  // Remember the request even if there is no context to resume yet.
  this.requested=true
  try{
   if(!this.c||this.c.state==='closed'){
    const A=window.AudioContext||window.webkitAudioContext
    if(!A)return
    if(this.c){
     this.ticket++;this.epoch++;this.loading?.abort();this.loading=null
     this.onAir=null;this.channels={}
    }
    const c=this.c=new A()
    this.out=c.createGain();this.out.gain.value=.67;this.out.connect(c.destination)
   }
   const c=this.c
   if(c.state!=='running'){
    c.resume().catch(()=>{})
    const b=c.createBufferSource();b.buffer=c.createBuffer(1,2,22050);b.connect(this.out);b.start()
   }
  }catch{}
 }
 clip(key){
  if(!this.clips[key]){
   this.clips[key]=fetch('audio/'+key+'.mp3').then(r=>{
    if(!r.ok)throw Error('Audio unavailable')
    return r.arrayBuffer()
   }).then(a=>this.c.decodeAudioData(a)).catch(()=>{delete this.clips[key];return null})
  }
  return this.clips[key]
 }
 mute(off){
  if(off)this.offAir()
  if(this.out)this.out.gain.setTargetAtTime(off?0:.67,this.c.currentTime,.032)
 }
 async sfx(key,amp=.63,hold=0){
  if(!this.c||!this.pref.sound||document.hidden)return
  const epoch=this.epoch
  const clip=await this.clip(key)
  if(!clip||this.epoch!==epoch||!this.pref.sound||document.hidden)return
  const b=this.c.createBufferSource(),g=this.c.createGain()
  g.gain.value=amp;b.buffer=clip;b.connect(g);g.connect(this.out);b.start()
  if(hold>0){
   const fade=this.c.currentTime+hold
   g.gain.setTargetAtTime(0,fade,.044);b.stop(fade+.23)
  }
 }
 impact(speed){
  const key=speed>4.2?'BodyCrush':speed>1.29?'BodyHit':'BodyTap'
  const take=this.takes[key]||0
  this.takes[key]=1-take
  this.sfx(key+take,clamp(.28+speed*.082,.25,.93))
  // A moving, shallow scrape has a different contact from a parked tap.
  if(this.c&&this.speed>4.8&&speed<3.8&&this.c.currentTime>=(this.nextScrape||0)){
   this.nextScrape=this.c.currentTime+.53
   this.sfx('Scrub',.23*clamp(this.speed/12,.4,1),.22+.08*clamp(this.speed/18))
  }
 }
 horn(){
  if(!this.pref.sound||document.hidden)return false
  this.wake()
  if(!this.c||this.c.currentTime<(this.nextHorn||0))return false
  const take=this.takes.horn||0
  this.takes.horn=1-take;this.nextHorn=this.c.currentTime+.22
  this.lastHorn=this.driveTime??0
  this.sfx('DriverHorn'+take,.52)
  return true
 }
 sprinkle(level=null){
  // An explicit value controls the sound mix only. Null follows the road.
  this.rainLevel=level==null?null:clamp(Number(level)||0)
 }
 loop(key,vol,rate=1){
  if(this.channels[key]?.retryAt<=this.c.currentTime)delete this.channels[key]
  if(!this.channels[key]){
   const g=this.c.createGain()
   const b=this.c.createBufferSource()
   let entry=this.channels[key]={g,b,ready:false}
   g.gain.value=0
   this.clip(key).then(data=>{
    if(this.channels[key]!==entry)return
    if(!data){entry.retryAt=this.c.currentTime+4;return}
    b.loop=true;b.buffer=data;b.connect(g);g.connect(this.out)
    if(key==='Sprinkle'&&data.duration>=18.28){
     // Retain an exact 18 seconds inside the padded, decoded recording.
     b.loopStart=.28;b.loopEnd=18.28;b.start(0,b.loopStart)
    }else b.start()
    entry.ready=true
   })
  }
  const o=this.channels[key]
  if(!o.ready)return
  const t=this.c.currentTime
  o.g.gain.setTargetAtTime(vol,t,key==='Sprinkle' ? .315 : .108)
  o.b.playbackRate.setTargetAtTime(rate,t,.068)
 }
 tick(s,dt){
  if(!this.pref.sound||!this.c||this.c.state!=='running'||document.hidden)return
  const speed=Math.abs(s.v),p=clamp(speed/24),pull=clamp(s.dv/3),load=s.input.gas?1:s.cruise?.5*pull+.25:.07
  this.speed=speed;this.driveTime=s.time
  if(!this.channels.CamIdle){this.clip('DriverHorn0');this.clip('DriverHorn1')}
  const gear=s.reverse?0:(this.gear||0),shifts=[9.4,15.7,24,40]
  let g=gear
  if(!s.reverse&&gear<3&&speed>shifts[gear])g++
  if(gear>0&&speed<shifts[gear-1]*.76)g--
  if(g!==gear&&s.manual)this.sfx('Shift',.17)
  this.gear=g
  const rpm=Math.max(870+load*200,speed*[470,291,212,154][g])
  const targets=[900,1680,3120,5160],names=['CamIdle','CamUrban','CamPull','CamTop']
  const gain=(.18+.245*load+.04*p)*(this.onAir?.86:1)
  for(let i=0;i<4;i++){
   const w=rpm<targets[i]?(i?clamp((rpm-targets[i-1])/(targets[i]-targets[i-1])):1):(i<3?clamp((targets[i+1]-rpm)/(targets[i+1]-targets[i])):1)
   this.loop(names[i],gain*Math.sqrt(w),clamp(rpm/targets[i],.64,1.54))
  }
  const wet=this.rainLevel??clamp(Number(s.rain)||0)
  if(wet>0||this.channels.Sprinkle)this.loop('Sprinkle',(.302-.037*p)*wet)
  this.loop('Navab',(.235-.077*p)*(1.-.173*wet))
  this.loop('Tires',(.134+.021*wet)*p,.57+.676*p)
  // Match the 2.63 m wheelbase and grip values in the planar simulation.
  const demand=Math.abs(Math.tan(s.steer||0))*speed*speed/2.63
  const limit=(s.rain?6.03:8.58)*(1-.09*(s.body?.damage||0))
  const slip=clamp((demand/limit-.83)*.81)
  const skid=clamp(speed/3)*(s.input.park?1:slip)
  if(s.input.park&&!this.wasParked&&speed>5)this.sfx('TyreLash',.385)
  this.wasParked=!!s.input.park
  this.loop('TyreDry',.51*skid,.813+.36*p)
  if(s.body?.damage>.12)this.loop('CamWear',.26*s.body.damage,.78+.4*p)
  else if(this.channels.CamWear)this.loop('CamWear',0)
  if(s.time-(this.lastHorn??-99)>8){
   const boxed=s.traffic.find(a=>!a.parked&&!a.loose&&a.s<s.s&&s.s-a.s<11&&s.s-a.s>4&&Math.abs(s.d-a.d)<1.63&&s.v<1)
   if(boxed){this.sfx('RoadHorn',.179);this.lastHorn=s.time}
  }
  if(this.pref.music){
   if(!this.onAir&&!this.loading&&performance.now()>=this.holdOff)this.station()
  }else if(this.onAir||this.loading)this.offAir()
  if(s.input.brake&&!this.wasBraking&&s.v>4)this.sfx('Brake',.36)
  this.wasBraking=!!s.input.brake
 }
 clear(){
  this.offAir()
  this.epoch++
  if(!this.c)return
  let t=this.c.currentTime
  for(const key in this.channels){
   const {g,b,ready}=this.channels[key]
   g.gain.setTargetAtTime(0,t,.034)
   if(ready)try{b.stop(t+.22)}catch{}
  }
  this.channels={};this.gear=0;this.lastHorn=-99;this.wasBraking=false
  this.speed=0;this.wasParked=false;this.nextScrape=0
  this.nextHorn=0;this.driveTime=0
 }
}
