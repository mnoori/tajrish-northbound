// Standalone tests for the downloaded phone driving model. Keep both routes isolated.
import fs from 'node:fs'
import assert from 'node:assert/strict'
const args=process.argv.slice(2)
export const stock=args.includes('stock')
export const short=args.includes('short')
globalThis.location={search:short?'':'?route=vanak'}
globalThis.fetch=async key=>{
 const buf=fs.readFileSync(key)
 return {ok:true,arrayBuffer:()=>buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.byteLength)}
}
const prefix=stock?'./stock/':'./'
const {Drive,loadRoute,L,ahead,mod,stops}=await import(prefix+'route.js')
const {junction,survey,signalArm,reserve,updateSignal,governed,north}=await import(prefix+'layout.js')
const {locate}=await import(prefix+'asphalt.js')
export {Drive,L,junction,survey,signalArm,reserve,updateSignal,governed,north,mod,ahead,locate,stops}
export const road=await loadRoute()
export const H=1/120
export const sample=(s=11,t=0,car=1)=>{
 let g=new Drive(road).start('free',car,0,s)
 g.time=t
 if(survey)updateSignal(g)
 return g
}
export const wr=(name,record)=>{
 const path='reports/'+(stock?'stock':'candidate')+(short?'-short':'')+'-'+name+'.json'
 fs.mkdirSync('reports',{recursive:true})
 fs.writeFileSync(path,JSON.stringify(record,null,1)+'\n')
}
export const round=(n,p=3)=>Math.round(n*10**p)/10**p
export function stopAt(g,s,d=0){
 const p=road.at(s,d)
 g.s=s;g.d=d;g.v=0;g.yaw=0;g.cruise=false;g.input={park:true}
 Object.assign(g.body,{x:p.x,y:p.y,a:p.a,c:Math.cos(p.a),s:Math.sin(p.a),vx:0,vy:0,w:0})
}
export function gap(a,b){
 const dx=b.x-a.x,dy=b.y-a.y
 if(Math.abs(dx)>6||Math.abs(dy)>6)return 10
 const c=Math.abs(a.c*b.c+a.s*b.s),s=Math.abs(a.s*b.c-a.c*b.s)
 return Math.max(Math.abs(dx*a.c+dy*a.s)-a.l-c*b.l-s*b.b,
                 Math.abs(dy*a.c-dx*a.s)-a.b-c*b.b-s*b.l,
                 Math.abs(dx*b.c+dy*b.s)-b.l-c*a.l-s*a.b,
                 Math.abs(dy*b.c-dx*b.s)-b.b-c*a.b-s*a.l)
}
const hash=(x,y)=>((Math.imul(x,13171)^Math.imul(y,113721))&4095)
const tile=(x,y)=>Math.floor(x/9)+Math.floor(y/9)*4096
export class Monitor{
 constructor(game){
  this.g=game
  this.stat={}
  this.first=[]
  this.current=new Map()
  this.head=new Int32Array(4096)
  this.next=new Int32Array(1024)
  this.k=0
  this.prevS=game.traffic.map(c=>c.s)
  this.totals=[0,0];this.crossRed=[0,0];this.queues=[0,0];this.passed=[0,0];this.maxWait=0
  this.wait=new Float64Array(1024)
  this.worst=null
 }
 note(type,id,c,d,z){
  const old=this.current.get(id)
  this.current.set(id,this.k)
  const repeat=old!==undefined&&this.k-old<(id>=3000000?41:3)
  let record=(this.stat[type]??={episodes:0,samples:0,max:0})
  const deep=record.max< -z
  record.max=Math.max(record.max,round(-z))
  record.samples++
  if(!repeat)record.episodes++
  if((!repeat&&record.episodes<=3)||(deep&&z< -1&&type!=='kerb')){
   const info=p=>({s:round(p.s),d:round(p.d),v:round(p.v),id:p.id,model:p.model,parked:!!p.parked,loose:!!p.loose,yaw:p.yaw?round(p.yaw):undefined,age:p.age?round(p.age):undefined})
   const example={type,t:round(this.g.time),a:info(c),b:d&&info(d),depth:round(-z),phase:[...this.g.phase]}
   if(!repeat&&record.episodes<=3)this.first.push(example)
   if(deep&&z< -1)this.worst=example
  }
 }
 check({walls=false}={}){
  const g=this.g,t=g.traffic
  this.k++
  const first=this.head,next=this.next
  first.fill(-1)
  const q=[0,0]
  for(let i=0;i<t.length;i++){
   const c=t[i],b=c.body
   assert(Number.isFinite(c.s+c.v+c.d+b.x+b.y+b.a))
   if(!c.parked&&survey){
    const arm=signalArm(c.s)
    if(arm>=0){
     const pos=c.s-junction[arm],prev=this.prevS[i]-junction[arm]
     if(pos>=0&&prev<0)this.totals[arm]++
     if(pos>=-16.6&&prev< -16.6&&g.phase[arm]===0)this.crossRed[arm]++
     if(pos< -6&&c.v<.22){
      q[arm]++
      this.wait[i]+=H
      this.maxWait=Math.max(this.maxWait,this.wait[i])
     }else this.wait[i]=0
    }
   }
   this.prevS[i]=c.s
   const u=Math.floor(b.x/8),v=Math.floor(b.y/8)
   for(let h=-1;h<=1;h++)for(let k=-1;k<=1;k++)for(let j=first[hash(u+h,v+k)];j>=0;j=next[j]){
    const d=t[j],z=gap(b,d.body)
    if(z>=-.003)continue
    const name=c.loose&&c.age>3.2&&!d.loose||d.loose&&d.age>3.2&&!c.loose?'asleep':c.loose||d.loose?'loose':c.parked&&d.parked?'bothParked':c.parked||d.parked?'movingParked':Math.abs(ahead(c.s,d.s))>110?'cross':'moving'
    this.note(name,i*1024+j,c,d,z)
   }
   const key=hash(u,v);next[i]=first[key];first[key]=i
   const playerGap=gap(g.body,b)
   if(playerGap<-.003)this.note('player',2000000+i,c,g,playerGap)
   if(walls){
    const nearby=road.kerbs.get(tile(b.x,b.y))
    if(nearby)for(let w=0;w<nearby.length;w++){
     const z=gap(b,nearby[w])
     if(z<-.003)this.note(c.parked?'bayKerb':'kerb',3000000+i,c,null,z)
    }
   }
  }
  for(let i=0;i<2;i++){this.queues[i]=Math.max(this.queues[i],q[i]);this.passed[i]=q[i]}
 }
 finish(){
  const g=this.g
  return {at:round(g.s),lane:round(g.d),time:round(g.time),travel:round(g.travel),crashes:g.crashes,turns:g.turns,lesson:g.lesson,cruise:g.cruise,
          moving:g.traffic.filter(o=>!o.parked).length,parked:g.traffic.filter(o=>o.parked).length,loose:g.traffic.filter(o=>o.loose).length,
          passed:this.totals,stopline:this.crossRed,queuePeak:this.queues,remaining:this.passed,maxWait:round(this.maxWait),
          stats:this.stat,first:this.first,worst:this.worst}
 }
}
export function simulate(name,g,seconds,controls,config={}){
 const mon=new Monitor(g)
 let begin=performance.now(),ms=0
 mon.check({walls:true})
 for(let i=0;i<seconds*120;i++){
  if(controls)controls(g,i)
  const start=performance.now()
  g.step(H)
  ms+=performance.now()-start
  mon.check({walls:i%40===39})
 }
 let report=mon.finish()
 report.duration=round((performance.now()-begin)/1000)
 report.stepUs=round(ms*1000/(seconds*120),2)
 wr(name,report)
 const {first,worst,...skim}=report
 if(!config.silent)console.log(name,JSON.stringify(skim))
 if(config.print)console.log(JSON.stringify(first.slice(0,8)))
 return report
}
