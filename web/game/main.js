import {Drive,loadRoute,stops,models,L,ahead,mix,clamp,mod,lane,caseFiles} from './route.js'
import {survey,south,north,vanak,parkway,mellat,signalArm,junction,shift} from './layout.js'
import {ico,mark} from './icons.js'
import {Renderer} from './render.js'
import {project,picture} from './mesh.js'

const $=id=>document.getElementById(id)
const ui=$('ui'),world=$('world'),paint=$('painting'),flat=$('light'),fl=$('flares')
const saveKey='tjr.northbound.2'
let pref={fa:false,sound:true,music:true,day:0,rain:false,car:0,chapter:0,quality:'auto',cards:[],case1:false,case2:false,ending:0,fruit:[],lap:0,camera:0,choice:0}
try{Object.assign(pref,JSON.parse(localStorage.getItem(saveKey)||'{}'))}catch{}
const launch=new URL(location.href)
const entries={tajrish:11,parkway:parkway-152,vanak:vanak-186,mellat:mellat-144,turn:712.5}
let departure=Object.hasOwn(entries,launch.searchParams.get('start'))?launch.searchParams.get('start'):survey?'parkway':'tajrish'
if(!survey&&!['tajrish','turn'].includes(departure))departure='tajrish'
const baseQuality=pref.quality
let directLight=launch.searchParams.get('mode')==='light'||launch.hash==='#light'
if(directLight)pref.quality='light'
const save=()=>{try{localStorage.setItem(saveKey,JSON.stringify(directLight?{...pref,quality:baseQuality}:pref))}catch{}}
const tr=(en,fa)=>pref.fa?fa:en
const fmt=k=>pref.fa?String(k).replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[+d]).replace('.', '٫'):String(k)
const clock=x=>fmt(Math.floor(x/60)+':'+String(Math.floor(x%60)).padStart(2,'0'))
const dist=x=>x>=1000?fmt((x/1000).toFixed(2))+tr(' km',' کیلومتر'):fmt(Math.round(Math.max(0,x)))+tr(' m',' متر')
const stopName=i=>stops[i][pref.fa?2:1]
const btn=(act,key,text,kind='action quiet',attrs='')=>'<button type="button" class="'+kind+'" data-do="'+act+'" '+attrs+'>'+(key?ico(key):'')+'<span>'+text+'</span></button>'
const circle=(act,key,label,kind='')=>'<button type="button" class="round '+kind+'" data-do="'+act+'" aria-label="'+label+'" title="'+label+'">'+ico(key)+'</button>'
const back=(route='back')=>circle(route,'close',tr('Close','بستن'))
const primary=(a,k,l)=>btn(a,k,l,'action primary')
const soundBtn=()=>circle('sound',pref.sound?'sound':'mute',pref.sound?tr('Mute','قطع صدا'):tr('Enable sound','پخش صدا'))
const faBtn=()=>btn('language','globe',tr('فارسی','English'),'round lang')
const screens=()=>document.fullscreenEnabled?circle('full',document.fullscreenElement?'shrink':'full',tr('Full screen','تمام‌صفحه'),'full'):''
let view='home',prev='home',render,road,routeTask,game,lite=false,ticket=0,accum=0,last=0
let garageAngle=.61,garageTime=0,rotation=null,garageMoved=0,focusStop=0,chosen=0,detailSource='map',zoom=null
let tipTimer=0,restore=null,frame=0
let recentRate=0,sampleFrames=0,sampleSeconds=0
import {Mix} from './audio.js'
const sound=new Mix(pref)
const route=()=>road?Promise.resolve(road):routeTask??=(loadRoute().then(r=>road=r).catch(e=>{routeTask=null;throw e}))
function lang(){
 const root=document.documentElement
 root.lang=tr('en','fa');root.dir=tr('ltr','rtl');root.classList.toggle('fa',pref.fa)
 document.title=tr('Tajrish · Northbound','تجریش · رو به شمال')
}
function scene(name,html,bg='poster'){
 if(view==='driving'&&name!=='driving')resetInput()
 clearTimeout(tipTimer);$('announce').className='';$('announce').textContent=''
 view=name
 document.body.dataset.screen=name
 ui.innerHTML=html
 paint.hidden=bg!=='poster'
 world.hidden=bg!=='game'||lite
 flat.hidden=bg!=='game'||!lite
 fl.hidden=name!=='driving'
 last=0;accum=0
 if(window.scrollY)window.scrollTo(0,0)
}
function tip(s,ms=1900){
 clearTimeout(tipTimer)
 $('announce').innerHTML='<span>'+s+'</span>'
 $('announce').className='visible'
 tipTimer=setTimeout(()=>$('announce').className='',ms)
}
function departName(){
 return ({tajrish:survey?tr('Drive to Vanak','به سمت ونک'):tr('Free drive','گشت آزاد'),parkway:tr('From Parkway','از پارک‌وی'),vanak:tr('Vanak Square','میدان ونک'),mellat:tr('Mellat Park','پارک ملت'),turn:tr('Practice U-turn','تمرین دور زدن')})[departure]
}
function routes(){
 const ride=(id,en,fa,main=false)=>btn('go-'+id,'wheel',tr(en,fa),'action '+(main?'primary':'quiet'))
 dialog('routes',tr('Where to?','کجا بریم؟'),
 '<p class="muted">'+tr('13.23 km round trip · in development. Start at the square or jump closer to a landmark.','مسیر رفت‌وبرگشت ۱۳٫۲۳ کیلومتره و هنوز داریم روش کار می‌کنیم. می‌تونی از تجریش راه بیفتی یا از یکی از این جاها شروع کنی.')+'</p><div class="stack journeys">'+
 ride('parkway','Parkway to Vanak','از پارک‌وی تا ونک',true)+
 '<div class="actions">'+ride('vanak','Vanak Square','میدان ونک')+ride('mellat','Mellat Park','پارک ملت')+'</div>'+
 ride('tajrish','Full route from Tajrish','مسیر کامل از تجریش')+
 '<div class="line"><span class="eyebrow">'+tr('3.53 km · local loop','۳٫۵۳ کیلومتر · گشت محلی')+'</span></div>'+
 '<div class="actions">'+ride('local','Free drive','گشت آزاد')+ride('turn','U-turn practice','تمرین دور زدن')+'</div></div>','','poster','home')
}
function chooseRoad(id){
 const isLong=!['local','turn','story'].includes(id)
 const at=id==='local'?'tajrish':id
 if(survey===isLong){
  if(id==='story')return storyIntro(pref.case1&&!pref.case2?1:0)
  departure=at
  launch.searchParams.set('start',at)
  launch.searchParams.delete('now')
  history.replaceState(null,'',launch.href)
  return start('free',entries[at])
 }
 const to=new URL(location.href)
 if(isLong)to.searchParams.set('route','vanak')
 else to.searchParams.delete('route')
 to.searchParams.set('start',at)
 to.searchParams.set('now','1')
 location.assign(to.href)
}
function home(){
 ticket++;game=null;zoom=null;prev='home';sound.clear()
 const title=tr('TAJRISH','تجریش')
 scene('home','<section class="screen" aria-label="'+title+'">'+
 '<div class="top"><div class="brand">'+mark+'<b>TEHRAN 1405</b><span lang="fa" dir="rtl">تهران ۱۴۰۵</span></div><div class="tools">'+faBtn()+soundBtn()+screens()+'</div></div>'+
 '<div class="headline"><div class="logotype"><h1 class="title">'+title+'</h1><p class="subtitle">'+(survey?tr('TAJRISH  /  VANAK','تجریش تا ونک'):tr('NORTHBOUND','رو به شمال'))+'</p></div>'+
 (pref.quality==='light'?'<div class="lm">'+btn('settings','settings',tr('Light mode','حالت سبک'),'chip glass')+'</div>':'')+
 '<div class="actions">'+primary('free','wheel',departName())+
 btn('routes','map',survey?tr('Routes','مسیرها'):tr('Parkway & Vanak','پارک‌وی و ونک'))+'</div>'+
 '<div class="story-entry">'+btn('story','play',pref.case1&&!pref.case2?tr('Continue story','ادامهٔ ماجرا'):tr('Story drive','داستان'),'chip glass')+'</div></div>'+
 '<div class="foot"><div class="footer-actions">'+btn('garage','garage',tr('Garage','گاراژ'),'link')+
 btn('map','map',tr('City map','نقشه'),'link')+btn('help','help',tr('How to play','راهنما'),'link')+
 '</div><button class="link film" data-do="film" aria-label="'+tr('Watch the Windows trailer','تماشای ویدیوی نسخهٔ ویندوز')+'"><span class="disc">'+ico('play',15)+'</span><span class="filmtext">'+tr('Windows footage','ویدیوی ویندوز')+'</span></button></div></section>')
}
function dialog(name,label,body,kind='',bg='poster',exit='back'){
 scene(name,'<section class="screen veil"><div class="dialog fade '+kind+'" role="dialog" aria-modal="true" aria-labelledby="heading"><div class="line"><h2 id="heading">'+label+'</h2>'+back(exit)+'</div>'+body+'</div></section>',bg)
}
function updateSound(){
 save()
 const e=ui.querySelector('[data-do=sound]')
 if(e)e.outerHTML=soundBtn()
 sound.mute(!pref.sound)
 if(pref.sound)sound.wake()
}
function movie(){
 dialog('film',tr('The turn on Valiasr','دور زدن توی ولیعصر'),'<video id="movie" playsinline controls autoplay preload="none" poster="atlas/TurnPoster.webp" src="atlas/drive.mp4"></video><p class="muted">'+tr('16 seconds from the Windows game. The phone edition draws a lighter version of this street on your device.','۱۶ ثانیه از بازی ویندوز. نسخهٔ موبایل همین خیابان را با جزئیات سبک‌تر روی گوشی‌تان نمایش می‌دهد.')+'</p>'+btn('match','eye',tr('Compare the same view','مقایسه از یک زاویه')),'cinema')
 $('movie').muted=!pref.sound
}
function tutorial(){
 prev=view==='pause'?'pause':'home'
 dialog('help',tr('How to play','راهنمای بازی'),'<div class="stack guide">'+[
 ['wheel',tr('Steer with the two wheel buttons. Hold the brake to reverse. Tap U-turn, then hold left by itself until you face Tajrish. Either pedal gives you full control.','برای فرمون دادن، چپ یا راست رو نگه دار. اگه بعد از توقف ترمز رو نگه داری، ماشین می‌ره عقب. برای تمرین دور زدن، «دوربرگردان» رو بزن و فقط چپ رو نگه دار تا رو به تجریش برگردی. با گاز یا ترمز، کنترل کامل دست خودته.')],
 ['auto',tr('Tap the speedometer for cruise. Steering or braking gives you control. In Story drive, the car follows the road and a tap changes lanes.','برای کروز سرعت‌سنج رو بزن. با چرخوندن فرمون یا ترمز گرفتن کنترل دست خودته. توی داستان، ماشین پیچ‌ها رو می‌گیره و با یه ضربه خط عوض می‌کنی.')],
 ['pin',tr('Drive through the glowing rings to collect evidence. In Free drive, find the city stops and open their postcards.','برای پیدا کردن سرنخ‌ها از حلقه‌های نورانی رد شو. توی گشت آزاد، ایستگاه‌ها رو پیدا کن و کارت‌پستال‌هاشون رو ببین.')],
 ['music',tr('Tap the note to switch Radio Chenar on or off. Tap the title to skip a track. Try the horn and rain buttons. On a keyboard use K and U.','با دکمهٔ نت، رادیو چنار رو روشن یا خاموش کن. اسم آهنگ رو بزن تا بری سراغ بعدی. دکمه‌های بوق و بارون رو هم امتحان کن. روی کیبورد با K بوق بزن و با U بارون رو روشن کن.')],
 ['camera',tr('Switch views with the eye. Pause to take a photo or change graphics.','با دکمهٔ چشم زاویهٔ دید رو عوض کن. بازی رو متوقف کن تا عکس بگیری یا گرافیک رو تغییر بدی.')],
 ].map(([i,s])=>'<div>'+ico(i,25)+'<p>'+s+'</p></div>').join('')+'</div><p class="muted">'+tr('Keyboard · A/D steer, W gas, S brake or reverse, Space handbrake, B cruise, C camera, R recover, F2 U-turn, N radio, Esc pause.','کیبورد · A و D فرمون، W گاز، S ترمز یا دنده‌عقب، فاصله ترمزدستی، B کروز، C دوربین، R تعمیر، F2 دوربرگردان، N رادیو.')+'</p><div class="line">'+btn('settings','settings',tr('Settings','تنظیمات'),'link')+btn('about','info',tr('About the game','دربارهٔ بازی'),'link')+'</div>','wide',game?'game':'poster')
}
function loading(what){
 scene('loading','<div class="loading"><span class="eyebrow">'+tr('Tehran 1405','تهران ۱۴۰۵')+'</span><div class="line"><h2>'+what+'</h2><strong id="pc">'+fmt(0)+'%</strong></div><div class="meter" role="progressbar" aria-label="'+tr('Loading','بارگذاری')+'"><i id="bar"></i></div>'+btn('home','close',tr('Cancel','انصراف'),'link')+'</div>')
}
async function prepare(what,cb){
 const key=++ticket
 loading(what==='garage'?tr('Garage','گاراژ'):(survey?tr('Loading Valiasr','خیابان ولیعصر'):tr('Heading to Tajrish','به‌سمت تجریش')))
 const progress=f=>{if(view==='loading'&&key===ticket){$('bar').style.width=f*100+'%';$('pc').textContent=fmt(Math.round(f*100))+'%'}}
 try{
  await route();progress(.065)
  if(key!==ticket)return
  lite=pref.quality==='light'
  if(!lite)try{
   if(!render)render=new Renderer(world,pref.quality)
   if(render.quality!==pref.quality)render.setQuality(pref.quality)
   await render.prepare(what,f=>progress(.065+.935*f))
   render.resize()
  }catch(e){console.warn('3D fallback',e);lite=true}
  if(lite&&what==='drive')await loadAtlas()
  if(key!==ticket)return
  progress(1)
  resize();cb()
 }catch(e){
  console.error(e)
  if(key===ticket)dialog('error',tr('Couldn’t load this drive','مسیر باز نشد'),'<p>'+tr('Check your connection, then try again.','اتصال اینترنت رو بررسی کن و دوباره امتحان کن.')+'</p>'+primary('home','home',tr('Main menu','منوی اصلی')))
 }
}
function start(mode,spawn=11,section=0){
 sound.wake()
 prepare('drive',()=>{
  game=new Drive(road).start(mode,pref.car,section,spawn)
  game.rain=!!pref.rain;game.wet=pref.rain?1:0
  driveUI()
 })
}
function resize(){
 render?.resize()
 const r=Math.min(2,devicePixelRatio||1)
 for(const el of [flat,fl]){
  if(el.width!==Math.round(r*innerWidth)||el.height!==Math.round(r*innerHeight)){
   el.width=Math.round(r*innerWidth);el.height=Math.round(r*innerHeight)
   el.getContext('2d').setTransform(el.width/innerWidth,0,0,el.height/innerHeight,0,0)
  }
 }
 if(view==='map')mapDraw()
}
let holds=new Map(),pressed=new Set()
function resetInput(){
 holds.clear();pressed.clear()
 if(game){game.input={};game.handTime=0}
}
function realtime(){
 if(view!=='driving'||!game)return
 const k=new Set([...holds.values(),...pressed])
 const steer=+k.has('right')-k.has('left')
 if(steer!==game.input.steer&&steer)game.nudge(steer)
 game.input.steer=steer;game.input.gas=k.has('gas');game.pedal(k.has('brake'))
 game.input.park=k.has('park');game.input.lookBack=k.has('look')
 for(const c of ui.querySelectorAll('[data-hold]'))c.classList.toggle('held',k.has(c.dataset.hold))
}
function driveUI(){
 recentRate=sampleFrames=sampleSeconds=0
 resetInput();zoom=null;resize()
 const knob=(k,i,l)=>'<button class="key '+k+'" data-hold="'+k+'" aria-label="'+l+'">'+ico(i,32)+'</button>'
 const left=tr('Steer left','فرمان به چپ'),right=tr('Steer right','فرمان به راست')
 const radio='<div class="broadcast" dir="ltr"><button data-do="radio" class="radio-sw" aria-label="'+tr('Radio on or off','روشن و خاموش کردن رادیو')+'">'+ico('music',18)+'</button><button id="fm" data-do="tune" dir="auto" aria-label="'+tr('Next track','آهنگ بعدی')+'"></button><button class="weather-btn" data-do="rain" aria-pressed="'+!!pref.rain+'" aria-label="'+tr('Rain','باران')+'">'+ico('shower',21)+'</button></div>'
 const extra=game.manual?'<div class="maneuvers">'+btn('turn','replay',tr('U-turn','دوربرگردان'),'jump')+'<button class="horn" data-do="horn" aria-label="'+tr('Horn','بوق')+'">'+ico('klaxon',21)+'</button><button type="button" class="park" data-hold="park" aria-label="'+tr('Handbrake','ترمز دستی')+'"><span>Ⓟ</span></button></div><button id="fix" class="repair" data-do="recover" hidden></button>':''
 scene('driving','<div class="screen hud"><div class="dashboard"><div class="gauges">'+circle('pause','pause',tr('Pause','توقف'))+
  '<div class="objective" id="goal"></div></div><div class="tools">'+soundBtn()+(lite?'':circle('cam','eye',tr('Camera view','نمای دوربین')))+
  circle('day',pref.day?'moon':'sun',tr('Change time of day','تغییر ساعت'))+'</div></div>'+
  radio+extra+'<div class="keys"><div class="steer">'+knob('left','wheel',left)+knob('right','wheel',right)+'</div>'+
  '<button class="speed" data-do="cruise" aria-label="'+tr('Toggle cruise control','کروز')+'"><span id="km">0</span><span class="unit">'+tr('KM/H','km/h')+'</span><span class="auto" id="cr">'+ico('auto',17)+tr('Cruise','کروز')+'</span></button>'+
  '<div class="pedals">'+knob('brake','brake',tr('Brake','ترمز'))+knob('gas','gas',tr('Accelerate','گاز'))+'</div></div>'+
  '<div class="hint" id="cue"></div><div id="stopPrompt"></div><div class="tracebar" id="track"></div></div>','game')
 prev='driving'
 game.input.steer=0
 sound.tick(game,0)
 if(game.time<.01&&!game.lesson)tip(game.manual?tr('Hold the pedal to go · tap speed to cruise','گاز رو نگه دار یا برای کروز روی سرعت بزن'):tr('Tap left or right to change lanes','برای تغییر خط چپ یا راست رو بزن'),2650)
 showDrive(0)
}
function pause(){
 if(!game)return home()
 resetInput();sound.clear();prev='driving'
 const fps=recentRate?' · '+fmt(recentRate)+tr(' fps',' فریم در ثانیه'):''
 dialog('pause',tr('Drive paused','بازی متوقف شد'),'<div class="muted">'+dist(game.travel)+' · '+clock(game.time)+' · '+fmt(Math.round(game.peak*3.6))+tr(' km/h peak',' کیلومتر بر ساعت اوج سرعت')+fps+'</div>'+
 '<div class="stack">'+primary('resume','play',tr('Resume','ادامه'))+
 '<div class="actions">'+btn('restart','replay',tr('Restart','از اول'))+(lite?'':btn('photo','camera',tr('Photo','عکس')) )+'</div>'+
 '<div class="actions">'+btn('settings','settings',tr('Settings','تنظیمات'))+btn('help','help',tr('Help','راهنما'))+'</div></div>'+
 btn('home','home',tr('Main menu','منوی اصلی'),'link'),'','game','resume')
}
function showDrive(dt){
 game.wet=clamp((game.wet||0)+(game.rain?.38:-.18)*Math.min(dt,.18))
 game.preset=pref.sound&&pref.music?(sound.index||0)+1:0
 if(lite)lightScreen()
 else render.drive(game,pref.day,pref.camera)
 drawFx()
 if(dt&&!lite)render?.adapt(dt)
 sound.tick(game,dt)
 const goal=$('goal')
 ui.querySelector('.hud').classList.toggle('cabin',!!(!lite&&render?.cam?.cabin))
 const assist=game.manual&&game.lesson
 const txt=assist?(assist==='finish'?tr('Facing Tajrish','رو به تجریش'):tr('U-turn practice','تمرین دور زدن')):game.story?tr('Traces','سرنخ')+' '+fmt(game.hits)+(game.hits<game.file.need?' / '+fmt(game.file.need):' ✓'):stopName(game.next)
 const next=assist?(assist==='finish'?tr('Release · then gas','رها کن، بعد گاز بده'):assist==='ready'?tr('Hold left only','فقط چپ رو نگه دار'):game.input.steer<0?tr('Keep holding left','چپ رو نگه دار'):tr('Hold left to go','چپ رو نگه دار')):game.story?(game.gate?tr('Next ring','حلقهٔ بعدی')+' · '+dist(game.gate[0]-game.s):tr('Finish','پایان')+' · '+dist(game.file.end-game.s)):
  (game.distance>1?dist(game.distance):tr('Here','اینجا'))+'  ·  '+tr('Lap ','دور ')+fmt(game.lap+1)
 const arm=game.manual?signalArm(game.s):-1
 const aheadOfSignal=arm>=0&&game.s<junction[arm]-11.1
 const aspect=aheadOfSignal?game.phase[arm]:-1
 const indication=aspect===0?tr('Red light','چراغ قرمز'):aspect===1?tr('Amber','چراغ زرد'):tr('Green light','چراغ سبز')
 const target='<b>'+txt+'</b><span>'+(aheadOfSignal?'<i class="aspect light'+aspect+'"></i>'+indication+' · '+dist(Math.max(0,junction[arm]-game.s-16.6)):next)+'</span>'
 if(goal.dataset.value!==target){goal.innerHTML=target;goal.dataset.value=target}
 const v=(game.manual&&game.reverse?'R ':'')+fmt(Math.round(Math.abs(game.v)*3.6))
 const fm=$('fm'),name=!pref.sound||!pref.music?tr('Radio off','رادیو خاموش'):sound.holdOff>performance.now()?tr('Reconnecting','در حال اتصال'):sound.title
 if(fm.textContent!==name)fm.textContent=name
 if(game.manual){
  const repair=$('fix'),damaged=game.body.damage>.019||game.body.crush.some(v=>v>.052)
  repair.hidden=!damaged
  const label=tr('Repair','تعمیر')+'  ·  '+fmt(Math.max(1,Math.round(game.body.damage*100)))+'%'
  if(damaged&&repair.textContent!==label)repair.textContent=label
 }
 ui.querySelector('[data-hold="left"]').classList.toggle('guide-turn',!!assist&&assist!=='finish'&&!game.input.steer)
 if($('km').textContent!==v)$('km').textContent=v
 $('cr').classList.toggle('on',game.cruise)
 const bar=$('track')
 const u=game.story?(game.s-game.file.start)/(game.file.end-game.file.start):game.travelLap/L
 bar.style.setProperty('--u',clamp(u)*100+'%')
 let hint=game.blink>0?tr('Letting traffic pass','عبور خودرو'):''
 if(game.manual){
  const gap=(game.s<1400?south:north)-game.s
  if(assist)hint=''
  else if(aheadOfSignal&&aspect<2)hint=''
  else if(gap>-7&&gap<50&&Math.abs(game.yaw)<1.3&&game.time-game.lastTurn>3)hint=gap>3?tr('U-turn','دوربرگردان')+' · '+dist(gap):tr('Hold left','چپ رو نگه دار')
  else if(game.v<-.12)hint=tr('Reverse','دنده‌عقب')
  else if(game.time>3&&game.v<.05&&!game.cruise&&!game.input.park&&!game.input.brake&&game.distance>38)hint=tr('Hold gas or tap cruise','گاز رو نگه دار یا کروز رو بزن')
 }else if(game.v<.4&&!game.cruise)hint=tr('Tap Cruise to move','کروز رو بزن تا حرکت کنی')
 if($('cue').textContent!==hint)$('cue').textContent=hint
 const stop=!assist&&!game.story&&game.distance<38?game.next:-1
 if($('stopPrompt').dataset.s!==String(stop)){
  $('stopPrompt').dataset.s=stop
  $('stopPrompt').innerHTML=stop<0?'':btn('visit','pin',stop===7?tr('Enter bazaar','ورود به بازار'):tr('View stop','دیدن ایستگاه'),'chip glass')
 }
}
function animate(now){
 frame=requestAnimationFrame(animate)
 const elapsed=last?(now-last)/1000:0
 last=now
 if(view==='driving'){
  if(elapsed>0&&elapsed<1){
   sampleSeconds+=elapsed;sampleFrames++
   if(sampleSeconds>=3){recentRate=Math.round(sampleFrames/sampleSeconds);sampleSeconds=sampleFrames=0}
  }
  accum+=Math.min(.17,elapsed)
  while(accum>=1/120){game.step(1/120);accum-=1/120}
  showDrive(elapsed)
  for(const [event,value] of game.events.splice(0))onEvent(event,value)
 }else if(view==='garage')drawGarage(elapsed)
 else if(view==='photo'&&zoom)render.drive(game,pref.day,pref.camera,zoom)
}
function drawFx(){
 const c=fl.getContext('2d'),w=innerWidth,h=innerHeight
 c.clearRect(0,0,w,h)
 if(!lite&&game.story&&game.gate){
  const cam=render.cam,q=road.at(game.gate[0],game.gate[1]*lane,1.64)
  const p=project(cam,[q.x,q.y,q.z],w,h),gap=game.gate[0]-game.s
  const color=game.file.color
  if(p&&gap<148){
   const r=1.49*h/(p[2]*cam.ty*2)
   c.save();c.translate(p[0],p[1]);c.globalAlpha=clamp((148-gap)/46)*clamp((gap+.18)*.38)
   c.shadowColor=color;c.shadowBlur=16;c.lineWidth=Math.max(2,r*.055);c.strokeStyle=color
   c.beginPath();c.arc(0,0,r,0,2*Math.PI);c.stroke()
   c.lineWidth=Math.max(.88,r*.013);c.strokeStyle='#fffad7';c.stroke()
   c.rotate(game.time*1.7);c.shadowBlur=8;c.fillStyle='#fffada'
   for(let i=0;i<9;i++){
    c.rotate(Math.PI*2/9);c.beginPath();c.arc(r*1.13,0,Math.max(.94,r*.031),0,Math.PI*2);c.fill()
   }
   c.restore()
  }
 }
 if(game.story&&game.gate){
  const aim=game.gate[1],x=w/2,y=Math.max(81,$('goal').getBoundingClientRect().bottom+21)
  c.save();c.translate(x,y)
  c.fillStyle='rgba(2,20,24,.68)';c.beginPath();c.roundRect(-49,-13,98,26,13);c.fill()
  for(let i=-1;i<=1;i++){
   const a=i===aim
   c.lineWidth=2;c.strokeStyle=a?game.file.color:'#95a7a5';c.beginPath()
   c.arc(i*30,0,a?7:4,0,Math.PI*2);c.stroke()
   if(Math.round(game.d/lane)===i){c.fillStyle='#fff';c.beginPath();c.arc(i*30,0,2.6,0,Math.PI*2);c.fill()}
  }
  c.restore()
 }
 if(game.flash>0){
  c.save();c.globalAlpha=game.flash/.6;c.strokeStyle=game.file.color;c.lineWidth=6
  c.shadowBlur=40;c.shadowColor=game.file.color;c.strokeRect(1,1,w-2,h-2);c.restore()
 }
}
function onEvent(event,value){
 if(event==='uturn'){tip(value?tr('North to Tajrish','به سمت تجریش'):tr('South on Valiasr','ولیعصر به سمت جنوب'),1730)}
 if(event==='impact'){sound.impact(value);if(value>2)navigator.vibrate?.(44)}
 if(event==='end')return result(value)
 if(event==='miss'){tip(tr('Missed a trace','یه سرنخ از دست رفت'),1140)}
 if(event==='pass'){sound.sfx(game.v>17?'PassFast':'PassSoft',.48)}
 if(event==='trace'){sound.sfx('Proof');tip(tr('Trace found','سرنخ پیدا شد')+' · '+fmt(value),1070)}
 if(event==='discover'){
  if(!pref.cards.includes(value)){
   pref.cards.push(value);save();if(game.time>5)sound.sfx('CallBell',.38)
   if(game.time>5)tip(tr('Postcard · ','کارت‌پستال · ')+stopName(value))
  }
 }
 if(event==='lap'){
  const best=!pref.lap||pref.lap>value
  if(best){pref.lap=value;save()}
  sound.sfx('Resolve');tip(tr('Lap complete','دور کامل شد')+' · '+clock(value),3200)
 }
}
function action(a){
 if(a==='home')return home()
 if(a==='routes')return routes()
 if(a.startsWith('go-'))return chooseRoad(a.slice(3))
 if(a==='story')return survey?chooseRoad('story'):storyIntro(pref.case1&&!pref.case2?1:0)
 if(a==='free')return start('free',entries[departure])
 if(a==='film')return movie()
 if(a==='match')return prepareMatch()
 if(a.startsWith('lens-'))return showMatch(Number(a.slice(5)))
 if(a==='driveLens')return start('free',matchedStart())
 if(a==='compare3d')return prepareMatch(true)
 if(a==='help')return tutorial()
 if(a==='garage')return garage()
 if(a==='map')return mapView()
 if(a==='pause')return pause()
 if(a==='resume')return driveUI()
 if(a==='restart')return start(game.mode,game.origin,game.section)
 if(a==='language'){pref.fa=!pref.fa;save();lang();return view==='settings'?settings():home()}
 if(a==='sound'){pref.sound=!pref.sound;return updateSound()}
 if(a==='full'){
  const p=document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
  p.catch(()=>tip(tr('Full screen unavailable','نمای تمام‌صفحه در دسترس نیست')))
  return
 }
 if(a==='back'){
  if(view==='about'||view==='settings'&&prev==='help')return tutorial()
  if(game)return pause()
  return home()
 }
 if(a==='rain'){
  pref.rain=!pref.rain;game.rain=pref.rain;save()
  ui.querySelector('[data-do=rain]').setAttribute('aria-pressed',!!pref.rain)
  tip(pref.rain?tr('Wet roads · brake earlier','خیابون خیسه، زودتر ترمز بگیر'):tr('Rain easing','بارون داره بند میاد'),1800)
  return
 }
 if(a==='horn'){if(pref.sound)sound.horn?.();return}
 if(a==='cam'){pref.camera=(pref.camera+1)%3;save();return}
 if(a==='day'){pref.day=1-pref.day;save();const b=ui.querySelector('[data-do=day]');if(b)b.innerHTML=ico(pref.day?'moon':'sun');return}
 if(a==='cruise'){game.lesson='';game.cruise=!game.cruise;sound.sfx('Shift');return}
 if(a==='turn'||a==='recover'){
  resetInput()
  if(!game.reset(a==='turn')){tip(tr('Wait for a gap','صبر کن تا راه باز شه'));return}
  sound.sfx('Shift')
  $('announce').className=''
  if(a==='turn')showDrive(0)
  else tip(tr('Car repaired','ماشین تعمیر شد'),1450)
  return
 }
 if(a==='radio'){if(!pref.sound){pref.sound=true;pref.music=true;updateSound()}else pref.music=!pref.music;save();tip(pref.music?tr('Radio Chenar','رادیو چنار'):tr('Radio off','رادیو خاموش'),1200);return}
 if(a==='tune'||a==='prevtrack'){
  if(!pref.sound){pref.sound=true;updateSound()}
  sound.dial(a==='tune'?1:-1);save()
  tip(tr('Radio Chenar','رادیو چنار')+' · '+sound.title,1430);return
 }
 return more(a)
}
function bind(){
 const fired=new WeakMap()
 ui.addEventListener('click',e=>{
  const el=e.target.closest('[data-do]')
  if(!el||el.disabled||(e.detail>0&&performance.now()-(fired.get(el)||-1000)<750))return
  if(pref.sound&&el.dataset.do!=='sound')sound.wake()
  action(el.dataset.do)
 })
 ui.addEventListener('pointerdown',e=>{
  const quick=e.target.closest('[data-do="horn"],[data-do="rain"],[data-do="turn"],[data-do="recover"],[data-do="radio"],[data-do="tune"],[data-do="cruise"]')
  if(quick&&view==='driving'&&e.button===0){
   e.preventDefault()
   fired.set(quick,performance.now())
   if(pref.sound)sound.wake()
   return action(quick.dataset.do)
  }
  const el=e.target.closest('[data-hold]')
  if(el&&view==='driving'){
   e.preventDefault();el.setPointerCapture(e.pointerId)
   holds.set(e.pointerId,el.dataset.hold);realtime()
  }else if((view==='photo'||view==='garage')&&!e.target.closest('button')){
   rotation=[e.pointerId,e.clientX,e.clientY]
   e.target.setPointerCapture(e.pointerId)
  }
 })
 ui.addEventListener('pointermove',e=>{
  if(!rotation||rotation[0]!==e.pointerId)return
  const dx=e.clientX-rotation[1],dy=e.clientY-rotation[2]
  rotation=[e.pointerId,e.clientX,e.clientY]
  if(view==='garage'){
   garageAngle-=dx*.012;garageMoved=garageTime
  }
  if(view==='photo'&&zoom){zoom.angle-=dx*.011;zoom.elevation=clamp(zoom.elevation+dy*.005,-.034,.93)}
 })
 function release(e){
  if(holds.delete(e.pointerId))realtime()
  if(rotation&&rotation[0]===e.pointerId)rotation=null
 }
 for(const ev of ['pointerup','pointercancel','lostpointercapture'])window.addEventListener(ev,release)
 const keys={KeyV:'look',ArrowUp:'gas',KeyW:'gas',ArrowDown:'brake',KeyS:'brake',ArrowRight:'right',KeyD:'right',ArrowLeft:'left',KeyA:'left'}
 addEventListener('keydown',e=>{
  if(e.altKey||e.ctrlKey||e.metaKey)return
  if(e.code==='Escape'||e.code==='KeyP'){
   if(e.repeat)return
   if(view==='driving')return pause()
   if(view==='pause')return driveUI()
   if(view!=='home'&&view!=='loading')return action(ui.querySelector('.round[aria-label="'+tr('Close','بستن')+'"]')?.dataset.do||'back')
  }
  if(view!=='driving')return
  if(game.manual&&e.code==='Space'){e.preventDefault();pressed.add('park');realtime();return}
  if(keys[e.code]){
   e.preventDefault();pressed.add(keys[e.code]);realtime()
  }else if(!e.repeat){
   if(e.code==='KeyC'&&!lite)action('cam')
   if(e.code==='Space'||e.code==='KeyB'){e.preventDefault();action('cruise')}
   if(game.manual&&e.code==='F2'){e.preventDefault();action('turn')}
   if(game.manual&&e.code==='KeyR')action('recover')
   if(e.code==='KeyN')action('radio')
   if(e.code==='KeyU')action('rain')
   if(e.code==='KeyK')action('horn')
   if(e.code==='Period')action('tune')
   if(e.code==='Comma')action('prevtrack')
   if(e.code==='KeyM')action('sound')
   if(e.code==='KeyT')action('day')
  }
 })
 addEventListener('keyup',e=>{if(pressed.delete(e.code==='Space'?'park':keys[e.code]))realtime()})
 addEventListener('blur',()=>{if(view==='driving')pause()})
 document.addEventListener('visibilitychange',()=>{
  if(document.hidden){if(view==='driving')pause();sound.clear()}
 })
 addEventListener('resize',resize)
 document.addEventListener('fullscreenchange',()=>{if(view==='home')home();resize()})
 world.addEventListener('webglcontextlost',event=>{
  event.preventDefault()
  lite=true;render=null
  if(view==='driving'){driveUI();tip(tr('Switched to Light mode','حالت سبک فعال شد'))}
 })
}
lang();bind();home();frame=requestAnimationFrame(animate)

// Bilingual, fully local story. Choices persist on the device.
function storyIntro(part=0){
 chosen=part
 const b=caseFiles[part],first=part===0
 const label=first?tr('The second fare','کرایهٔ دوم'):tr('The return trip','مسیر برگشت')
 const line=first?tr('“See that yellow cab? My brother got out at Tajrish ten minutes ago. So why is his fare still going up?”','«اون تاکسی زرده رو می‌بینی؟ داداشم ده دقیقه پیش تجریش پیاده شد. پس چرا کرایه‌ش هنوز داره می‌ره بالا؟»'):
 pref.choice===1?tr('“We got his money back. Now twenty more fares have popped up under his name. Rooz says they all end at the same kiosk.”','«پولش برگشت. ولی الان بیست تا سفر دیگه به اسمشه! روز می‌گه تهِ همه‌شون به یه دکه می‌رسه.»'):
 tr('“Same plate, two fares. The second cab only shows up when both suns are out. Let’s see who’s cashing in.”','«یه پلاک، دو تا کرایه. تاکسی دوم فقط وقتی پیداش می‌شه که هر دو تا خورشید تو آسمونن. ببینیم پول به جیب کی می‌ره.»')
 const mission=first?tr('Follow the cab. Catch 5 of the 9 gold rings to reconstruct the receipt.','تاکسی رو دنبال کن. از ۵ تا از ۹ حلقهٔ طلایی رد شو تا رسید سفر رو پیدا کنی.'):tr('Collect 6 of the 11 turquoise rings on the way back to the square.','توی مسیر برگشت به میدون، از ۶ تا از ۱۱ حلقهٔ فیروزه‌ای رد شو.')
 const label2=first?tr('Northbound','به‌سمت تجریش'):tr('The second fare','کرایهٔ دوم')
 const pic=first?'LalehStreetLight':'FrameLalehUnreal'
 scene('intro','<div class="screen storypage"><div class="portrait" style="background-image:url(atlas/'+pic+'.webp)"></div><div class="storycopy fade">'+
 '<span class="eyebrow">'+tr('Laleh · ','لاله · ')+fmt(first?'20:17':'20:26')+'</span><h2>'+label+'</h2>'+
 '<p class="quote">'+line+'</p><div class="brief"><span class="loopmark '+(first?'':'teal')+'"></span><p>'+mission+'</p></div>'+
 '<div class="actions">'+primary('mission','play',tr('Start drive','شروع حرکت'))+
 (pref.case1?btn('part','replay',label2,'link'):'')+'</div></div><div class="close">'+back('home')+'</div></div>','none')
}
function result(win){
 sound.clear();sound.sfx(win?'Resolve':'Paper')
 const f=game.file,h=game.hits,second=game.section===1
 const summary=fmt(h)+' / '+fmt(f.gates.length)+tr(' traces',' سرنخ')+' · '+clock(game.time)+' · '+dist(game.travel)
 if(!win){
  dialog('result',tr('A missing piece','یه جای کار می‌لنگه'),'<span class="eyebrow">'+summary+'</span><p>'+tr('Rooz needs '+(f.need-h)+' more '+(f.need-h===1?'trace':'traces')+' to match the fares. Use the three dots at the top to line up with the next ring.','روز به '+fmt(f.need-h)+' سرنخ دیگه نیاز داره. سه تا نقطهٔ بالای صفحه نشون می‌دن حلقهٔ بعدی توی کدوم خطه.')+'</p><div class="actions">'+primary('restart','replay',tr('Try again','دوباره'))+btn('home','home',tr('Menu','منو'))+'</div>','','game','home')
  return
 }
 if(!second)pref.case1=true
 else pref.case2=true
 save()
 const title=second?tr('Two suns, one till','دو خورشید، یه دخل'):tr('One ride, two receipts','یه سفر، دو تا رسید')
 const quote=second?tr('“The kiosk is charging the same trip twice. Rooz traced every extra fare to a single wallet. We can send the money back, or keep the line open and watch the next payout.”','«دکه برای هر سفر دو بار پول می‌گیره. روز ردِ پول رو گرفته. همه‌ش می‌ره توی یه کیف پول. پول مردم رو برگردونیم یا صبر کنیم ببینیم کی میاد برداشت کنه؟»'):tr('“Look at the time on the second receipt. Tomorrow, at 8:17. And that’s my brother’s signature.”','«ساعتِ رسید دوم رو ببین. فردا، هشت و هفده دقیقهٔ شب. اینم امضای داداشمه!»')
 const choice=second?[tr('Return the fares','پس دادن کرایه‌ها'),tr('Follow the money','رد پول')]:[tr('Refund the ride','پس گرفتن کرایه'),tr('Trace the plate','رد پلاک')]
 dialog('result',title,'<span class="eyebrow">'+summary+'</span><img class="casepic" src="atlas/'+(second?'RoozAtTheKiosk':'YellowTaxi')+'.webp" alt=""><p>'+quote+'</p><div class="stack">'+primary('choice1','check',choice[0])+btn('choice2','pin',choice[1])+'</div>','','game','home')
}
function decision(n){
 if(!game.section){
  pref.choice=n;save();game=null
  return storyIntro(1)
 }
 pref.ending=n;save()
 const copy=n===1?tr('At 20:31 every meter on Valiasr spins backwards. A hundred phones chime at once. Only one fare stays open. Tomorrow’s.','ساعت هشت و سی‌ویک دقیقه، همهٔ تاکسی‌مترهای ولیعصر شروع می‌کنن به عقب شمردن. صد تا گوشی با هم صدا می‌دن. فقط یه سفر باز می‌مونه. سفر فردا.'):tr('The payout goes to a taxi that left the square in 1356. On its dashboard, a brand-new photo of the three of you.','پول به حساب تاکسی‌ای می‌ره که سال ۱۳۵۶ از میدون رفته. روی داشبوردش یه عکس تازه‌ست. عکس هر سه‌تاتون.')
 dialog('ending',n===1?tr('Change for everyone','پول خُرد برای همه'):tr('An old friend','یه آشنای قدیمی'),'<img class="casepic" src="atlas/FirstLightTajrish.webp" alt=""><p>'+copy+'</p><div class="actions">'+primary('square','wheel',tr('Free drive','گشت آزاد'))+btn('home','home',tr('Menu','منو'))+'</div>','','game','home')
}
function settings(){
 if(view!=='settings')restore=view
 const selected=pref.quality
 const qualities=[['auto',tr('Auto','خودکار')],['high',tr('High','بالا')],['eco',tr('Eco','اقتصادی')],['light',tr('Light','سبک')]]
 const explain={
  auto:tr('3D resolution adjusts as you drive.','وضوح تصویر سه‌بعدی با سرعت دستگاه تنظیم می‌شه.'),
  high:tr('Sharper 3D image and detailed shadows. Uses more battery.','تصویر سه‌بعدی با وضوح و سایه‌های دقیق‌تر. مصرف باتری بیشتره.'),
  eco:tr('Fewer pixels and simplified shadows for slower phones.','تصویر سه‌بعدی سبک‌تر و سایه‌های ساده‌تر.'),
  light:tr('Overhead 2D driving. Runs without WebGL.','رانندگی دوبعدی از بالا، بدون نیاز به WebGL.')
 }
 dialog('settings',tr('Settings','تنظیمات'),'<div class="line">'+faBtn()+soundBtn()+btn('music','music',pref.music?tr('Music on','موسیقی روشن'):tr('Music off','موسیقی خاموش'),'chip glass')+btn('host',null,pref.intros===false?tr('Instrumental only','فقط موسیقی'):tr('Persian radio host','گویندهٔ رادیو'),'chip glass','aria-pressed="'+(pref.intros!==false)+'"')+'</div>'+
 '<div class="stack"><h3>'+tr('Graphics','گرافیک')+'</h3><div class="modes">'+qualities.map(([v,l])=>btn('quality-'+v,null,l,'chip glass '+(selected===v?'on':''),'aria-pressed="'+(selected===v)+'"')).join('')+'</div><p class="muted">'+explain[selected]+'</p></div>'+
 btn('apply','check',tr('Done','تمام'),'action primary'),'',''+(game?'game':'poster'),'apply')
}
function applySettings(){
 if(!game)return restore==='help'?tutorial():home()
 if(!lite&&pref.quality!=='light'){
  render.setQuality(pref.quality);render.drive(game,pref.day,pref.camera);return pause()
 }
 prepare('drive',()=>{driveUI();pause()})
}
function about(){
 dialog('about',tr('Tajrish · Northbound','تجریش · رو به شمال'),
 '<p>'+tr('Tajrish in 1405. Drive the 3.53 km district or try 13.23 km via Parkway to Vanak. The extension is an early reconstruction. Traffic patterns, links, people and businesses are fictional.','تجریش ۱۴۰۵. مسیر کوتاه ۳٫۵۳ کیلومتره و مسیر بلند از پارک‌وی تا ونک می‌ره و برمی‌گرده. مسیر ۱۳٫۲۳ کیلومتری هنوز در دست ساخته. ترافیک، تقاطع‌ها، آدم‌ها و مغازه‌ها تخیلی‌ان.')+'</p>'+
 '<p class="muted">'+tr('Progress stays in this browser. The driving simulation, story and soundtrack all run on your device.','پیشرفتت توی همین مرورگر ذخیره می‌شه. رانندگی، داستان و موسیقی روی خود دستگاه اجرا می‌شن.')+'</p>'+
 '<div class="sources"><p><a href="Radio-Chenar-Credits.txt" target="_blank" rel="noopener">'+tr('Radio Chenar · music and field recordings','رادیو چنار · موسیقی و صداهای محیط')+'</a></p><p>© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap contributors</a> · ODbL 1.0 · <a href="data/geography.zip" download>'+tr('Map data','داده‌های نقشه')+'</a> · <a href="data/survey/geography.zip" download>'+tr('Vanak data','داده‌های ونک')+'</a></p><p>Terrain produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA. All rights reserved. Game terrain and route grades are approximations.</p><p>Street pedestrians use <a href="data/citizens.json" target="_blank">MakeHuman community assets</a> · CC0, and original garments. Windows footage and stills rendered in Unreal Engine 5.9. Fictional close-up characters created with Epic MetaHuman.</p><p>Sky and road surfaces from <a href="https://polyhaven.com/" target="_blank" rel="noopener">Poly Haven</a> · CC0. Greg Zaal, Jarod Guest, Rob Tuytel, Dario Barresi and Charlotte Baglioni.</p><p>SIL OFL 1.1 · <a href="fonts/barlowcondensed-OFL.txt" target="_blank">Barlow Condensed</a> · <a href="fonts/Manrope-OFL.txt" target="_blank">Manrope</a> · <a href="fonts/Vazirmatn-OFL.txt" target="_blank">Vazirmatn</a></p></div>','wide',game?'game':'poster','help')
}
function garage(){
 chosen=pref.car
 if(view!=='garage'){
  garageAngle=.71;garageTime=0;garageMoved=-10
  return prepare('garage',()=>{view='garage';garage()})
 }
 const cars=[[tr('Aftab','آفتاب'),tr('Yellow city cab','تاکسی زرد')],[tr('Cedar','سرو'),tr('Graphite saloon','سدان زغالی')],[tr('Oxblood','عنابی'),tr('Crimson compact','سدان عنابی')]]
 scene('garage','<section class="screen showcar"><div class="top"><div class="brand">'+mark+'<h2>'+tr('Garage','گاراژ')+'</h2></div>'+back('home')+'</div><div class="carPicker">'+
 '<div class="paints">'+cars.map(([name,typ],i)=>btn('car-'+i,null,'<i></i>'+name,'swatch '+(chosen===i?'active':''),'aria-pressed="'+(chosen===i)+'"')).join('')+'</div>'+
 '<div class="vehIntro">'+cars[chosen][1]+' · '+fmt([94,101,108][chosen])+tr(' km/h',' کیلومتر بر ساعت')+'</div>'+
 '<div class="actions">'+primary('free','wheel',tr('Free drive','گشت آزاد'))+btn('story','play',tr('Story drive','داستان'))+'</div></div></section>','game')
 drawGarage(0)
}
function drawGarage(dt){
 garageTime+=dt
 if(!rotation&&garageTime-garageMoved>2.4)garageAngle+=dt*.165
 if(!lite)render.garage(chosen,garageAngle,garageTime)
 else paintGarage(flat,chosen,garageAngle)
}
function photo(keep=false){
 if(!keep)zoom={angle:2.65,radius:6.3,elevation:.263}
 scene('photo','<section class="screen photo"><div class="top"><span class="chip glass">'+tr('Drag to look around','برای چرخش، بکش')+'</span>'+back('pause')+'</div><div class="photobar">'+circle('zoomout','full',tr('Zoom out','نمای باز'))+primary('capture','camera',tr('Save photo','ذخیرهٔ عکس'))+circle('zoomin','shrink',tr('Zoom in','نمای نزدیک'))+'</div></section>','game')
}
function capture(){
 const img=render.print(game,pref.day,pref.camera,zoom)
 const filename='Tajrish-'+Math.round(game.s)+'.jpg'
 scene('print','<section class="screen print"><div class="top"><span>'+tr('Press and hold the picture to save it','برای ذخیره، انگشتت رو روی عکس نگه دار')+'</span>'+back('retake')+'</div><img id="print" alt="'+tr('Your photo of Valiasr','عکس شما از ولیعصر')+'"><div class="printbar">'+btn('retake','camera',tr('Retake','عکس دوباره'))+'<a id="savepic" class="action primary">'+ico('full')+'<span>'+tr('Download','دانلود')+'</span></a>'+btn('pause','close',tr('Done','تمام'))+'</div></section>','game')
 $('print').src=img
 $('savepic').href=img;$('savepic').download=filename
 sound.sfx('PickUp')
}
function more(a){
 if(a==='mission')return start('story',caseFiles[chosen].start,chosen)
 if(a==='part')return storyIntro(1-chosen)
 if(a==='choice1'||a==='choice2')return decision(+a.slice(-1))
 if(a==='square')return start('free',3357+shift)
 if(a==='settings')return settings()
 if(a==='apply')return applySettings()
 if(a==='about')return about()
 if(a==='music'){pref.music=!pref.music;save();return settings()}
 if(a==='host'){pref.intros=pref.intros===false;save();return settings()}
 if(a.startsWith('quality-')){directLight=false;launch.searchParams.delete('mode');if(launch.hash==='#light')launch.hash='';history.replaceState(null,'',launch.href);pref.quality=a.slice(8);save();return settings()}
 if(a.startsWith('car-')){pref.car=+a.slice(-1);save();sound.sfx('Shift');return garage()}
 if(a==='photo')return photo()
 if(a==='retake')return photo(true)
 if(a==='capture')return capture()
 if(a==='zoomin'||a==='zoomout'){zoom.radius=clamp(zoom.radius+(a==='zoomin'?-1:1),4.1,9.5);return}
 return cityAction(a)
}

import {atlas,loadAtlas,mini,paintGarage} from './atlas.js'
let pins=[],overview=true,goalKg=1000,bag=new Set()
function lightScreen(){mini(flat,game,pref.day)}
function mapDraw(){
 if(view!=='map'||!$('streetplan')||!road)return
 pins=atlas($('streetplan'),road,focusStop,pref.cards,pref.fa,overview)
}
async function mapView(){
 const id=++ticket
 if(!road)loading(tr('City map','نقشهٔ شهر'))
 try{await Promise.all([route(),loadAtlas()])}catch{return home()}
 if(id!==ticket)return
 const s=stops[focusStop],unlocked=pref.cards.includes(focusStop)
 const dot=tr('Stops','ایستگاه‌ها')
 scene('map','<section class="screen atlas"><canvas id="streetplan"></canvas><div class="tint"></div><div class="top"><h2>'+tr('City map','نقشهٔ شهر')+'</h2>'+back('home')+'</div>'+
 '<div class="geo"><button class="chip glass" data-do="scale">'+ico(overview?'shrink':'full',18)+tr(overview?'Zoom in':'Full route',overview?'بزرگ‌نمایی':'مسیر کامل')+'</button></div>'+
 '<a class="osm" href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap contributors</a>'+
 '<section class="places"><div class="line"><span class="eyebrow">'+(survey?tr('13.23 km loop','مسیر ۱۳٫۲۳ کیلومتری'):tr('3.53 km loop','مسیر ۳٫۵۳ کیلومتری'))+'</span><span class="collection">'+ico('card',18)+fmt(pref.cards.filter(i=>i<stops.length).length)+' / '+fmt(stops.length)+'</span></div>'+
 '<div class="selects" role="group" aria-label="'+dot+'">'+stops.map((v,i)=>btn('place-'+i,pref.cards.includes(i)?'check':null,stopName(i),'chip glass '+(i===focusStop?'on':''),'aria-pressed="'+(i===focusStop)+'"')).join('')+'</div>'+
 '<button class="postcard" data-do="inspect" style="background-image:linear-gradient(transparent 24%,#021317 105%),url(atlas/'+s[3]+'.webp)"><span>'+stopName(focusStop)+'</span>'+ico(unlocked?'check':'card',25)+'</button>'+
 '<div class="actions">'+primary('ridehere','wheel',tr('Drive from here','از اینجا برون'))+btn('inspect',focusStop===7?'bag':'card',focusStop===7?tr('Bazaar','بازار'):tr('Postcard','کارت‌پستال'))+'</div></section></section>','none')
 mapDraw()
 const chosen=ui.querySelector('.selects .on')
 chosen?.scrollIntoView({block:'nearest',inline:'center'})
 $('streetplan').onclick=e=>{
  const label=pins.labels?.find(({x,y,w,h})=>e.clientX>=x-4&&e.clientY>=y-4&&e.clientX<x+w+4&&e.clientY<y+h+4)
  if(label){focusStop=label.i;overview=false;return mapView()}
  const near=pins.map(([x,y,i])=>[Math.hypot(x-e.clientX,y-e.clientY),i]).sort((a,b)=>a[0]-b[0])[0]
  if(near&&near[0]<28){focusStop=near[1];overview=false;mapView()}
 }
}
function place(from){
 detailSource=from
 if(from==='drive'){
  sound.clear()
  focusStop=game.next
  if(!pref.cards.includes(focusStop)){pref.cards.push(focusStop);save()}
 }
 const stories=[
  ['At the lip of the fountain a metal bird unfolds. For a moment its wings carry two shadows.','لب حوض، یه پرندهٔ فلزی بال‌هاشو باز می‌کنه. یه لحظه، بال‌هاش دو تا سایه دارن.'],
  ['The city slips downhill between two rows of plane trees. A yellow taxi is three turns ahead.','شهر از بین دو ردیف چنار سرازیری می‌ره پایین. یه تاکسی زرد سه تا پیچ از ما جلوتره.'],
  ['Cool water runs along the curb. Between the leaves you can hear a second set of wheels.','آب خنک کنار جدول راه گرفته. لای خش‌خش برگ‌ها صدای یه ماشین دیگه میاد.'],
  ['Look back towards the mountains. The road ahead is the road you came down, lit from the other side.','رو به کوه که برمی‌گردی، نور افتاده اون طرف همون خیابونی که ازش اومدی.'],
  ['The garden’s long pool points to a Qajar mansion. Rooz has left two tickets under the last bench.','اون سر حوض، عمارت قاجاری باغه. روز زیر نیمکت آخری دو تا بلیت گذاشته.'],
  ['Six posters outside the museum. Count again in the reflection.','بیرون موزه شیش تا پوستر هست. توی شیشه دوباره بشمر.'],
  ['There’s a chemist on one side and warm bread on the other. Meet Laleh by the green sign.','یه طرف داروخونه‌ست، یه طرف بوی نون داغ. لاله کنار تابلوی سبز منتظرته.'],
  ['The fruit merchant has a challenge for you. Fill a bag to the exact weight, without cutting a single fruit.','میوه‌فروش یه شرط گذاشته. بی‌اینکه میوه‌ای رو نصف کنی، وزن کیسه رو دقیق دربیار.'],
  ['Sunlight catches the blue tiles above the bazaar. The square goes quiet for a breath.','نور افتاده روی کاشی‌های آبی بالای بازار. میدون یه لحظه ساکت می‌شه.'],
  ['Two points of light move across the water. Only one of them belongs to a lamp.','دو تا نقطهٔ نور روی آب تکون می‌خورن. فقط یکیشون مال چراغه.']
 ]
 if(survey){
  stories[3]=['One gap in the plane trees, a flash of yellow. The other taxi is still ahead of us.','لای چنارها یه لحظه رنگ زرد می‌بینی. اون یکی تاکسی هنوز جلومونه.']
  stories.push(
   ['The taxi disappears in the shade of the bridge. Look for a second sun on the windscreen.','تاکسی زیر سایهٔ پل گم می‌شه. دنبال آفتاب دوم روی شیشه بگرد.'],
   ['The radio skips half a beat. A bus shelter catches a stripe of evening light.','رادیو یه لحظه می‌پره. یه خط نور افتاده روی ایستگاه اتوبوس.'],
   ['A ticket on the dashboard reads 20:17. So does every clock we pass.','روی بلیتِ روی داشبورد نوشته ۲۰:۱۷. هر ساعتی هم که از کنارش رد می‌شیم همینو نشون می‌ده.'],
   ['Two yellow taxis make the same turn. Only one has a shadow.','دو تا تاکسی زرد با هم می‌پیچن. فقط یکیشون سایه داره.'],
   ['The road turns green again. Laleh winds down her window to hear the trees.','دوباره همه‌جا سبز می‌شه. لاله شیشه رو می‌ده پایین تا صدای برگ‌ها رو بشنوه.'],
   ['One more pass under the bridge. On this side of the road, the fare starts counting backwards.','دوباره از زیر پل رد می‌شیم. این طرف خیابون تاکسی‌متر برعکس می‌شمره.']
  )
 }
 const spot=stops[focusStop]
 dialog('post',stopName(focusStop),'<img class="casepic" src="atlas/'+spot[3]+'.webp" alt="'+stopName(focusStop)+'"><div class="line"><span class="eyebrow">'+(pref.cards.includes(focusStop)?tr('Postcard collected','کارت‌پستال پیدا شد'):tr('Visit to collect','برای دریافت اینجا توقف کن'))+'</span><span>'+dist(spot[0])+'</span></div><p>'+tr(...stories[focusStop])+'</p>'+
 '<div class="actions">'+(focusStop===7?primary('fruit','bag',tr('Weigh fruit','میوه بکش')):'')+
 (from==='drive'?btn('resume','play',tr('Drive on','ادامهٔ مسیر'),focusStop===7?'action quiet':'action primary'):btn('ridehere','wheel',tr('Drive from here','از اینجا برون'),focusStop===7?'action quiet':'action primary'))+
 '</div>','wide',from==='drive'?'game':'poster',from==='drive'?'resume':'map')
}
const fruitTypes=[
 [180,'Apple','سیب','#d34a2b'],[105,'Pear','گلابی','#adbb42'],[210,'Anar','انار','#a52428'],[145,'Peach','هلو','#ee935f'],
 [90,'Plum','آلو','#7c4571'],[160,'Orange','پرتقال','#e18520'],[195,'Quince','بِه','#dda534'],[165,'Nectarine','شلیل','#cd5a25']
]
function challenge(first=false){
 if(first){bag.clear();goalKg=[1000,500,750].find(k=>!pref.fruit.includes(k))||1000}
 const grams=Array.from(bag).reduce((n,i)=>n+fruitTypes[i][0],0)
 const yes=grams===goalKg
 if(yes&&!pref.fruit.includes(goalKg)){pref.fruit.push(goalKg);save();sound.sfx('Resolve')}
 const delta=Math.abs(goalKg-grams)
 const message=yes?tr('Just right!','دقیقاً همینه!'):fmt(delta)+tr(grams>goalKg?' g over':' g to go',grams>goalKg?' گرم اضافه':' گرم مونده')
 const picks=fruitTypes.map(([g,en,fa,col],i)=>'<button class="fruit '+(bag.has(i)?'picked':'')+'" data-do="fruit-'+i+'" aria-pressed="'+bag.has(i)+'"><i style="--f:'+col+'"></i><span>'+tr(en,fa)+'</span><b>'+fmt(g)+tr(' g',' گرم')+'</b></button>').join('')
 scene('market','<section class="screen market veil"><div class="dialog vendor"><div class="line"><h2>'+tr('A kilo of summer','یک کیلو تابستون')+'</h2>'+back('post')+'</div>'+
 '<div class="line weights">'+[1000,500,750].map(g=>btn('kg-'+g,pref.fruit.includes(g)?'check':null,fmt(g)+tr(' g',' گرم'),'chip glass '+(g===goalKg?'on':''))).join('')+'</div>'+
 '<div class="scale '+(yes?'made':grams>goalKg?'heavy':'')+'"><b>'+fmt(grams)+tr(' g',' گرم')+'</b><span>'+message+'</span></div>'+
 '<div class="fruitbox">'+picks+'</div><p>'+tr('Tap fruit to pack or unpack it. Match the weight on the scale.','روی هر میوه بزن تا بذاریش توی کیسه یا برش داری. وزن رو به عدد بالا برسون.')+'</p><div class="line">'+btn('empty','replay',tr('Empty bag','خالی کردن'),'link')+
 (yes?primary('nextkg','check',pref.fruit.length===3?tr('Finish','پایان'):tr('Next bag','کیسهٔ بعدی')):'')+'</div></div></section>','none')
}
function cityAction(a){
 if(a==='scale'){overview=!overview;return mapView()}
 if(a.startsWith('place-')){focusStop=+a.slice(6);overview=false;return mapView()}
 if(a==='visit')return place('drive')
 if(a==='inspect')return place('map')
 if(a==='post')return place(detailSource)
 if(a==='ridehere'){
  const s=stops[focusStop][0],arm=signalArm(s)
  // A dropped pin may lie in the junction itself. Give the player the
  // approach, a readable signal and room to stop for the traffic line.
  return start('free',mod(arm<0?s-8.6:junction[arm]-70))
 }
 if(a==='fruit')return challenge(true)
 if(a==='nextkg')return pref.fruit.length===3?place(detailSource):challenge(true)
 if(a.startsWith('kg-')){goalKg=+a.slice(3);bag.clear();return challenge()}
 if(a==='empty'){bag.clear();return challenge()}
 if(a.startsWith('fruit-')){
  const i=+a.slice(6)
  if(bag.has(i))bag.delete(i);else bag.add(i)
  sound.sfx('OnScale');return challenge()
 }
}

// Same-position comparisons. This device draws the left-hand side on
// demand. The other side is the shipped PC scene at corresponding poses.
const matchedViews=survey?[
 ['Parkway','Parkway','پارک‌وی',[2331,-1.06,1.64,6,2,70,.30]],
 ['Mirdamad','Mirdamad','میرداماد',[5864,-1,1.54,0,3,70,0]],
 ['Vanak','Vanak','میدان ونک',[6910,.24,1.46,-12,3,74,0]],
 ['Mellat','Mellat','پارک ملت',[9144,-2.35,1.50,-65,2,68,0]],
 ['ParkwayNorth','Parkway north','پارک‌وی به شمال',[10650,-1.2,1.56,-1.5,3,64,.36]]
]:[
 ['FirstBlock','Valiasr','ولیعصر',[64,1.1,1.58,-1,2,76,.45]],
 ['TreeTunnel','The shops','مغازه‌ها',[86,-1.68,1.45,5,2,68,.2]],
 ['AtTheTurn','U-turn','دوربرگردان',[718,-2.82,1.49,-24,2,73,.52]],
 ['TajrishPlaza','The square','میدان تجریش',[13092-9697.482981, -2.1,1.53,3,2,71,.52]]
]
let matchIndex=0
function matchedStart(){
 const [name,,,p]=matchedViews[matchIndex]
 if(name==='AtTheTurn')return entries.turn
 const arm=signalArm(p[0])
 return arm<0?Math.max(11,p[0]-28):junction[arm]-80
}
function prepareMatch(once=false){
 const quality=pref.quality
 if(quality==='light'&&!once)return dialog('litecompare',tr('Street comparison','مقایسهٔ خیابون'),'<p>'+tr('This view needs 3D. You can try it here without changing your driving settings.','برای مقایسه باید حالت سه‌بعدی رو روشن کنی. تنظیمات رانندگی‌ت تغییری نمی‌کنه.')+'</p>'+primary('compare3d','eye',tr('Try 3D here','مقایسهٔ سه‌بعدی')),'','poster','home')
 if(once)pref.quality='auto'
 return prepare('drive',()=>{
  if(lite)return dialog('nomatch',tr('3D unavailable','حالت سه‌بعدی در دسترس نیست'),'<p>'+tr('Try Light mode or watch the Windows recording.','حالت سبک رو امتحان کن یا ویدیوی ویندوز رو ببین.')+'</p>'+primary('film','play',tr('Watch footage','تماشای ویدیو')),'','poster','home')
  showMatch(matchIndex)
 }).finally(()=>{if(once)pref.quality=quality})
}
function showMatch(i){
 matchIndex=i
 const [file,en,fa,pose]=matchedViews[i],sim=new Drive(road).start('free',pref.car,0,pose[0])
 sim.time=4
 const live=render.compare(sim,pose)
 const label=tr('Drag to compare','برای مقایسه، خط رو بکش')
 const choices=matchedViews.map((v,j)=>btn('lens-'+j,null,tr(v[1],v[2]),'chip glass'+(i===j?' on':''),'aria-pressed="'+(i===j)+'"')).join('')
 const text=tr('Your browser draws the left image. The right is an Unreal screenshot. Both cameras share a position and lens. Traffic and sunlight vary.','تصویر چپ رو مرورگر خودت می‌سازه. تصویر راست از بازی ویندوزه. جای دوربین و زاویهٔ دید یکیه. ماشین‌ها و نور فرق دارن.')
 scene('match','<section class="screen matched"><div class="pair"><div class="line"><div><span class="eyebrow">'+label+'</span><h2>'+tr(en,fa)+'</h2></div>'+back('home')+'</div>'+
  '<div class="slider" dir="ltr" id="slider"><img alt="'+tr('Windows view','نمای ویندوز')+'" src="atlas/'+file+'.webp"><img id="here" alt="'+tr('Local 3D view','نمای سه‌بعدی این دستگاه')+'">'+
  '<b class="here">'+tr('This browser','این مرورگر')+'</b><b class="pc">Unreal 5.9</b><div class="split"><i>‹ ›</i></div><input id="drag" type="range" min="0" max="100" value="50" aria-label="'+label+'"></div>'+
  '<div class="switches">'+choices+'</div><div class="pair-caption"><p>'+text+'</p>'+primary('driveLens','wheel',tr('Drive here','شروع از اینجا'))+'</div></div></section>','none')
 $('here').src=live
 const range=$('drag')
 const update=v=>{
  range.value=clamp(v,0,100)
  $('slider').style.setProperty('--cut',range.value+'%')
  $('slider').querySelector('.here').style.opacity=v<29?'0':'1'
  $('slider').querySelector('.pc').style.opacity=v>71?'0':'1'
 }
 range.oninput=()=>update(+range.value)
 const move=e=>{const box=range.getBoundingClientRect();update(Math.round(100*(e.clientX-box.left)/box.width))}
 range.onpointerdown=e=>{e.preventDefault();range.setPointerCapture(e.pointerId);range.focus();move(e)}
 range.onpointermove=e=>{if(range.hasPointerCapture(e.pointerId))move(e)}
 ui.querySelector('.switches .on')?.scrollIntoView({block:'nearest',inline:'center'})
}
// Deep links present a start button. A move between the two route packs
// was requested by a button, so honour it once and clean the address.
if(launch.searchParams.has('now')){
 launch.searchParams.delete('now')
 history.replaceState(null,'',launch.href)
 if(launch.searchParams.get('start')==='story')storyIntro(pref.case1&&!pref.case2?1:0)
 else start('free',entries[departure])
}
else if(launch.searchParams.get('compare')==='1'){
 launch.searchParams.delete('compare')
 history.replaceState(null,'',launch.href)
 prepareMatch()
}
