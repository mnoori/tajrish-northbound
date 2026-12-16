// Keep the two route loads separate. A device visiting the short drive
// never has to download or allocate the extended terrain and buildings.
const query=new URLSearchParams(globalThis.location?.search||'')
export const survey=query.get('route')==='vanak'
export const folder=survey?'data/survey/':'data/'
export const L=survey?13227.770293:3530.28733
export const shift=survey?9697.482981:0
export const south=729.08,north=survey?12288.779403828:2591.2964
export const vanak=6945.735955,parkway=2336,mellat=9142
export const landmarks=[
 [parkway,'Parkway','پارک‌وی','Parkway'],
 [3472,'Jordan','جردن','Jordan'],
 [5889,'Mirdamad','میرداماد','Mirdamad'],
 [vanak,'Vanak Square','میدان ونک','Vanak'],
 [mellat,'Mellat Park','پارک ملت','Mellat'],
 [10672.799492,'Parkway north','پارک‌وی به شمال','ParkwayNorth']
]

// A single at-grade junction under the bridge. Coordinates and phase
// clock are shared with FParkwaySignals in the Windows drive.
export const junction=[2380.49637,10672.799492]
export function reserve(s){return survey&&(Math.abs(s-junction[0])<13||Math.abs(s-junction[1])<13)}
export function signalArm(s){return !survey?-1:Math.abs(s-junction[0])<88?0:Math.abs(s-junction[1])<88?1:-1}
export function updateSignal(g){
 if(!survey)return
 const [east,north]=junction
 let first=Math.abs(g.s-east)<10.8,second=Math.abs(g.s-north)<10.8
 for(const a of g.traffic){
  if(a.parked&&!a.loose)continue
  if(Math.abs(a.s-east)<10.8)first=true
  if(Math.abs(a.s-north)<10.8)second=true
 }
 const t=(g.time+8)%48,u=(t+24)%48
 g.phase[0]=second||t>=21?0:t>=18?1:2
 g.phase[1]=first||u>=21?0:u>=18?1:2
}
export function governed(g,s,v,cap){
 const i=signalArm(s)
 if(i<0||g.phase[i]===2)return cap
 const gap=junction[i]-s-16.6
 if(gap< -2.1||g.phase[i]===1&&v>.48&&gap<.17*v+v*v/7.6)return cap
 return gap<=.14?0:Math.min(cap,gap*.94,Math.sqrt(5.2*gap))
}
