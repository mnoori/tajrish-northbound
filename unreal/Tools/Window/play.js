'use strict';
const el=id=>document.getElementById(id);
const film=el('game'),curtain=el('curtain'),go=el('go'),message=el('message'),dock=el('dock');
const ws=new WebSocket('ws://'+location.host+'/play');
let pc=null,channel=null,live=false,frame=false,finished=false,focus=false;
let waiting=[],keys=new Set(),buttons=new Set(),tracks=new MediaStream(),lastX=32768,lastY=32768;
film.srcObject=tracks;
function send(data){if(ws.readyState===1)ws.send(JSON.stringify(data));}
function diagnose(code){send({type:'stats',code});}
const translations=new Map([
 ['Starting Unreal Engine on this PC…','بازی روی همین کامپیوتر داره اجرا می‌شه…'],
 ['The game is ready on this PC.','بازی آماده‌ست.'],
 ['Connecting picture, sound and controls…','در حال وصل کردن تصویر، صدا و کنترل‌های بازی…'],
 ['Session closed. Use Play in browser to start again.','بازی بسته شد. برای شروع دوباره، روی «Play in browser» دوبار کلیک کن.'],
 ['Thanks for visiting Tajrish.','به امید دیدار توی تجریش!'],
 ['The game is already open in another tab.','بازی توی یه برگهٔ دیگه بازه.'],
 ['Unreal closed before the session was ready.','قبل از اینکه بازی آماده بشه، آنریل بسته شد.'],
 ['The local video connection failed.','اتصال تصویر برقرار نشد.'],
 ['The controller lost its link.','ارتباط با کنترل‌های بازی قطع شد.'],
 ['Couldn’t negotiate the local player.','اتصال به بازی روی این کامپیوتر برقرار نشد.'],
 ['Still waiting for the game. Reconnect here, or use Play Second Sun in the project folder to play directly on Windows.','هنوز منتظر بازی هستیم. دوباره وصل شو یا «Play Second Sun» رو از پوشهٔ پروژه باز کن تا توی ویندوز بازی کنی.']
]);
let fa=false,notice=message.textContent,again=false;
function localize(){
  const t=(en,ir)=>fa?ir:en;
  curtain.lang=dock.lang=t('en','fa');
  el('locale').textContent=t('فارسی','English');el('locale').lang=t('fa','en');
  const alt=el('altTitle');alt.textContent=t('تجریش • آفتاب دوم','TAJRISH · SECOND SUN');alt.lang=t('fa','en');alt.dir=t('rtl','ltr');
  el('title').textContent=t('TAJRISH','تجریش');
  el('subtitle').textContent=t('Second Sun','آفتاب دوم');
  el('tips').hidden=fa||finished;el('tipsFa').hidden=!fa||finished;
  message.textContent=fa?(translations.get(notice)||notice):notice;
  go.textContent=again?t('Reconnect','اتصال دوباره'):live?t('Play Second Sun  →','شروع بازی  ←'):t('Getting ready','کمی صبر کن');
  el('sound').textContent=film.muted?t('Unmute','پخش صدا'):t('Mute','قطع صدا');
  el('lock').textContent=document.pointerLockElement?t('Release mouse','آزاد کردن ماوس'):t('Mouse lock','قفل ماوس');
  el('pause').textContent=t('Pause','مکث');el('stop').textContent=t('End session','پایان بازی');el('full').textContent=t('Fullscreen','تمام‌صفحه');
}
el('locale').onclick=()=>{fa=!fa;localize();};
localize();
function status(msg,retry=false){
  notice=msg;again=retry;localize();
  if(retry){go.disabled=false;go.onclick=()=>location.reload();el('wait').hidden=true;curtain.hidden=false;}
}
function finish(text){
  finished=true;focus=false;curtain.hidden=false;dock.hidden=true;go.hidden=true;el('tips').hidden=true;el('wait').hidden=true;status(text);
  if(document.pointerLockElement)document.exitPointerLock();
  if(pc)pc.close();
}
ws.onclose=()=>{if(!finished){release();finish('Session closed. Use Play in browser to start again.');}};
async function receive(msg){
  if(msg.type==='occupied')return finish('The game is already open in another tab.');
  if(msg.type==='status'){
    if(msg.status==='finished'||msg.status==='error')finish(msg.status==='finished'?'Thanks for visiting Tajrish.':'Unreal closed before the session was ready.');
    if(msg.status==='ready'&&!live)status('Connecting picture, sound and controls…');
  }
  if(msg.type==='offer'){
    if(pc)pc.close();
    pc=new RTCPeerConnection({iceServers:[],bundlePolicy:'max-bundle'});
    const peer=pc;
    peer.ontrack=e=>{
      if(!tracks.getTracks().some(t=>t.id===e.track.id))tracks.addTrack(e.track);
      diagnose('track '+e.track.kind);
      film.play().catch(()=>{});
    };
    peer.onconnectionstatechange=()=>{
      if(pc!==peer||finished)return;
      diagnose(peer.connectionState);
      if(peer.connectionState==='failed')status('The local video connection failed.',true);
    };
    peer.ondatachannel=e=>{
      channel=e.channel;channel.binaryType='arraybuffer';
      function opened(){diagnose('controls open');packet(1);check();}
      if(channel.readyState==='open')opened();else channel.onopen=opened;
      channel.onclose=()=>{if(live&&!finished)status('The controller lost its link.',true);};
    };
    peer.onicecandidate=e=>{if(e.candidate)send({type:'iceCandidate',candidate:e.candidate.toJSON()});};
    await peer.setRemoteDescription({type:'offer',sdp:msg.sdp});
    for(const c of waiting.splice(0))await peer.addIceCandidate(c);
    await peer.setLocalDescription(await peer.createAnswer());
    send({type:'answer',sdp:peer.localDescription.sdp});
  }
  if(msg.type==='iceCandidate'){
    if(pc?.remoteDescription)await pc.addIceCandidate(msg.candidate);
    else waiting.push(msg.candidate);
  }
}
let work=Promise.resolve();
ws.onmessage=e=>{work=work.then(()=>receive(JSON.parse(e.data))).catch(err=>{diagnose(err.name);status('Couldn’t negotiate the local player.',true);});};
function check(){
  if(finished||live||!frame||channel?.readyState!=='open')return;
  live=true;go.disabled=false;el('wait').hidden=true;
  status('The game is ready on this PC.');
  go.onclick=()=>{
    focus=true;film.muted=false;localize();film.play().catch(()=>{film.muted=true;film.play();localize();});
    curtain.hidden=true;dock.hidden=false;film.focus();packet(70);peek();
  };
}
function onFrame(){
  if(frame||!film.videoWidth||!film.videoHeight)return;
  frame=true;diagnose('first frame '+film.videoWidth+'x'+film.videoHeight);check();
}
if(typeof film.requestVideoFrameCallback==='function')film.requestVideoFrameCallback(onFrame);
else film.addEventListener('playing',onFrame);
setTimeout(()=>{
  if(finished||live||!go.disabled)return;
  status('Still waiting for the game. Reconnect here, or use Play Second Sun in the project folder to play directly on Windows.',true);
},52500);
const byte=n=>Math.max(0,Math.min(255,Math.round(n)))&255;
function packet(...v){if(channel?.readyState==='open')channel.send(Uint8Array.from(v));}
function word(x){const y=Math.round(x);return [y&255,(y>>8)&255];}
function key(k,down,repeat=false){if(down){keys.add(k);packet(60,k,repeat?1:0);}else{keys.delete(k);packet(61,k);}}
function release(){
  for(const k of keys)key(k,false);
  for(const b of buttons)packet(73,b,...word(lastX),...word(lastY));
  buttons.clear();packet(71);
}
function lock(){if(document.pointerLockElement)document.exitPointerLock();else film.requestPointerLock()?.catch(()=>{});}
document.addEventListener('pointerlockchange',localize);
function translate(e){
  if(e.code.startsWith('Key'))return e.code.charCodeAt(3);
  if(e.code.startsWith('Digit'))return e.code.charCodeAt(5);
  const names={Space:32,Enter:13,NumpadEnter:13,ArrowLeft:37,ArrowUp:38,ArrowRight:39,ArrowDown:40,Escape:27,Tab:9,ShiftLeft:16,ShiftRight:16,Backspace:8,ControlLeft:17,ControlRight:17};
  return names[e.code]||0;
}
function keyEvent(e){
  if(!focus||finished||e.metaKey||e.altKey||e.ctrlKey)return;
  const k=translate(e);if(!k)return;
  e.preventDefault();
  if(k===74&&e.type==='keydown'&&!e.repeat){lock();return;}
  if(k!==74)key(k,e.type==='keydown',e.repeat);
}
document.addEventListener('keydown',keyEvent);
document.addEventListener('keyup',keyEvent);
window.addEventListener('blur',release);
window.addEventListener('focus',()=>{if(focus)packet(70);});
function point(e){
  const r=film.getBoundingClientRect(),ar=(film.videoWidth||1600)/(film.videoHeight||900);
  const w=Math.min(r.width,r.height*ar),h=w/ar;
  const norm=x=>Math.max(0,Math.min(65535,x*65535));
  lastX=norm((e.clientX-r.left-(r.width-w)*.5)/w);
  lastY=norm((e.clientY-r.top-(r.height-h)*.5)/h);
  const dev=(x,d)=>Math.max(-32767,Math.min(32767,x*16384/d));
  return [...word(lastX),...word(lastY),...word(dev(e.movementX,w)),...word(dev(e.movementY,h))];
}
film.onmouseenter=()=>packet(70);film.onmouseleave=()=>{if(!document.pointerLockElement)packet(71);};
film.onmousemove=e=>{if(focus)packet(74,...point(e));};
film.onmousedown=e=>{if(!focus)return;film.focus();buttons.add(e.button);packet(72,byte(e.button),...point(e).slice(0,4));};
window.addEventListener('mouseup',e=>{if(buttons.delete(e.button))packet(73,e.button,...point(e).slice(0,4));});
film.oncontextmenu=e=>e.preventDefault();
film.onwheel=e=>{e.preventDefault();if(focus)packet(75,...word(-Math.sign(e.deltaY)*120),...point(e).slice(0,4));};
let timer;
function peek(){dock.classList.add('peek');clearTimeout(timer);timer=setTimeout(()=>dock.classList.remove('peek'),2100);}
document.addEventListener('mousemove',e=>{if(e.clientY<52&&!document.pointerLockElement)peek();});
el('sound').onclick=()=>{film.muted=!film.muted;localize();film.focus();};
el('full').onclick=()=>{if(document.fullscreenElement)document.exitFullscreen();else document.documentElement.requestFullscreen();film.focus();};
el('pause').onclick=()=>{key(27,true);setTimeout(()=>key(27,false),72);film.focus();};
el('lock').onclick=()=>{lock();film.focus();};
el('stop').onclick=()=>{release();finish('Session closed. Use Play in browser to start again.');send({type:'closeGame'});};
window.addEventListener('pagehide',()=>{release();ws.close();});
