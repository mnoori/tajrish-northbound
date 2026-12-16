import {sample,road,junction,H,survey,wr,Monitor,round,ahead,signalArm,stopAt,mod,north,locate} from './Field.mjs'
const n=+process.argv[2]||20
const tests=[]
function steer(g,d){
 const b=g.body
 const reach=Math.max(3.7,Math.min(9.55,2.86+Math.abs(g.v)*.405))
 const aim=road.at(g.s+reach-1.48,d)
 const dx=aim.x-b.x+1.48*b.c,dy=aim.y-b.y+1.48*b.s
 const maxSteer=Math.max(.117,.615/(1+.0043*g.v*g.v))
 return Math.max(-1,Math.min(1,Math.atan(5.26*(b.c*dy-b.s*dx)/Math.max(1,dx*dx+dy*dy))/maxSteer))
}
function trial(x,phase,d,time=48){
 const g=sample(x,phase)
 g.input={gas:true}
 // Physically drive into a vehicle, keep the handbrake on, then watch ordinary traffic.
 if(!process.argv.includes('full'))g.traffic=g.traffic.filter(c=>Math.abs(ahead(c.s,x))<time*17+35||Math.abs(x-junction[0])<300&&Math.abs(ahead(c.s,junction[1]))<time*17+35)
 const mon=new Monitor(g)
 let hit=null,settled
 let moved=false
 for(let i=0;i<time*120;i++){
  if(hit===null)g.input.steer=steer(g,d)
  g.step(H)
  if(hit===null&&g.crashes){
   hit={time:round(i*H),s:round(g.s),d:round(g.d),v:round(g.v),impact:round(g.shock),id:g.traffic.find(c=>c.loose)?.id}
   g.input={park:true}
  }
  if(hit&&i*H>hit.time+4&&!settled){
   settled=g.traffic.filter(c=>c.loose).map(c=>({id:c.id,s:round(c.s),d:round(c.d),yaw:round(c.yaw),age:round(c.age)}))
  }
  if(hit&&i*H>hit.time+5&&!moved&&process.argv.includes('out')){
   moved=g.reset(true);g.input={}
  }
  mon.check()
  if(!hit&&i>16*120)break
 }
 const m=mon.finish(),bad=m.stats.asleep||m.stats.moving||m.stats.movingParked||m.stats.cross||m.stats.bothParked||m.stats.loose?.max>.095||m.stats.player?.max>.07
 const row={x,d,phase,hit,settled,stats:m.stats,loose:m.loose,crashes:m.crashes}
 if(bad||process.argv.includes('verbose'))console.log(JSON.stringify(row))
 tests.push({row,bad:!!bad,report:m})
 return row
}
const starts=survey?[2184,11,6759.735955,8998,2310.49637,10602.799492,150.4]:[11,3357,150.4]
const aim=[0,1.34,2.82,-1.38,-2.87,1.57,-.97,3.27,-1.81,.17,.69,-.53,-.29,1.12,.84,.38,-.72,2.16,1.89]
if(process.argv.includes('case')){
 trial(+process.argv[3],+process.argv[4],+process.argv[5],+process.argv[6]||48)
 wr('crashcase',tests)
}else{
 for(const x of starts)for(let k=0;k<n&&k<aim.length;k++)trial(x,0,aim[k])
 wr(process.argv.includes('out')?'wrecks':'crash',tests)
}
console.log('Impact tests',tests.length,'first collisions',tests.filter(x=>x.row.hit!==null).length,'severe',tests.filter(x=>x.bad).length,'sleep-through',tests.filter(x=>x.row.stats.asleep).length)
