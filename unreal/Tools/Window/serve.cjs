'use strict';
/* A single seat for the PC that launched the game. No public routes, ICE
   services, external site, remote microphone, recording or command endpoint. */
const http = require('node:http');
const { randomBytes } = require('node:crypto');
const { readFileSync, existsSync,writeFileSync,mkdirSync,unlinkSync } = require('node:fs');
const { join, resolve, dirname, extname } = require('node:path');
const { spawn } = require('node:child_process');
const { WebSocketServer, WebSocket } = require('ws');
const root = __dirname;
// The review runner uses a clean album. The ordinary shortcut always
// keeps the player's own photographs and progress in BrowserProfile.
const reviewing=process.env.TJ_BROWSER_TAB==='none'&&process.env.TJ_BROWSER_REVIEW==='1';
const profile=join(process.env.LOCALAPPDATA,'Tajrish',reviewing?'BrowserReview':'BrowserProfile');
mkdirSync(profile,{recursive:true});
const mark=join(profile,'session-'+randomBytes(12).toString('hex')+'.active');
function releaseSession(){try{unlinkSync(mark);}catch(e){if(e.code!=='ENOENT')console.warn('Could not remove browser session marker.');}}
const program=resolve(process.argv[2]);
const test=extname(program).toLowerCase()==='.uproject';
const engine=test?process.env.TAJRISH_ENGINE:null;
const exe=test?join(engine,'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'):program;
if (!existsSync(program)|| !existsSync(exe))throw Error('Missing Second Sun game');
const streamerPath='/ue-'+randomBytes(18).toString('hex');
const host='127.0.0.1';
let game, url, origin, ue, page, seat=0, bound=false;
let quitting=false, later, ended=false, status='starting', engineAt=0, lastOffer=0;
const ws=new WebSocketServer({noServer:true,clientTracking:true,maxPayload:1024*256,perMessageDeflate:false});
const server=http.createServer((req,res)=>{
    if(req.headers.host!==origin||req.method!=='GET'){res.writeHead(403);res.end();return;}
    const path=req.url.split('?')[0];
    const file=new Map([['/',['play.html','text/html; charset=UTF-8']],['/play.js',['play.js','text/javascript; charset=UTF-8']],['/cover.png',['cover.png','image/png']],['/sun.svg',['sun.svg','image/svg+xml']],['/Fa.ttf',['Fa.ttf','font/ttf']],['/En.ttf',['En.ttf','font/ttf']]]).get(path);
    if(!file || !existsSync(join(root,file[0]))){res.writeHead(404);res.end();return;}
    res.writeHead(200,{'Content-Type':file[1],'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY',
        'Content-Security-Policy':"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self' ws://"+origin+"; img-src 'self' data:; media-src 'self' blob:; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
        'Permissions-Policy':'camera=(), microphone=(), geolocation=()'});
    res.end(readFileSync(join(root,file[0])));
});
function send(sock,data){if(sock?.readyState===WebSocket.OPEN)sock.send(JSON.stringify(data));}
function report(){send(page,{type:'status',status});}
function arm(ms){clearTimeout(later);later=setTimeout(close,ms);later.unref();}
function close(){
    if(quitting)return;
    quitting=true;clearTimeout(later);
    if(ue)send(ue,{type:'playerDisconnected',playerId:String(seat)});
    for(const c of ws.clients)c.terminate();
    ws.close();server.close();server.closeAllConnections();
    if(game&&!ended){
        // Only touch the game process tree started here. A separate Windows
        // session of the same game is independent.
        releaseSession();
        const fallback=setTimeout(()=>{
        if(ended)return;
        if(process.platform==='win32'&&game.pid){
            const stop=spawn(process.env.SystemRoot+'\\System32\\taskkill.exe',['/PID',String(game.pid),'/T','/F'],{windowsHide:true,stdio:'ignore'});
            stop.once('exit',()=>process.exit(0));
        }else game.kill();
        },14000);
        fallback.unref();
    }else process.exit(0);
}
function pair(){
    if(bound||!ue||!page||ended||quitting)return;
    const warmup=engineAt+2200-Date.now();
    if(warmup>0){setTimeout(pair,warmup+50).unref();return;}
    bound=true;++seat;
    console.log('Connecting local player',seat);
    send(ue,{type:'playerConnected',playerId:String(seat),dataChannel:true,sfu:false,sendOffer:true});
    // The packaged renderer may join before its first swap chain is ready.
    // Renew only a stalled initial offer. Never disturb an established player.
    const turn=seat, peer=page, engine=ue;
    setTimeout(()=>{
        if(quitting||ended||!bound||!ue||ue!==engine||page!==peer||seat!==turn||lastOffer===turn)return;
        console.log('Waiting for video. Renewing the local player.');
        send(ue,{type:'playerDisconnected',playerId:String(turn)});
        bound=false;setTimeout(pair,480).unref();
    },8200).unref();
}
const config={type:'config',peerConnectionOptions:{iceServers:[]}};
function attach(sock,isUE){
    if(isUE){
        ue=sock;engineAt=Date.now();status='ready';report();
        send(ue,config);send(ue,{type:'identify'});
        console.log('Engine connected');
        setTimeout(pair,390);
    }else{
        if(page){send(sock,{type:'occupied'});sock.close(1000);return;}
        clearTimeout(later);page=sock;report();send(sock,config);pair();
    }
    sock.on('error',()=>sock.terminate());
    sock.on('close',()=>{
        if(quitting)return;
        if(isUE&&ue===sock){ue=null;bound=false;status=ended?'finished':'starting';report();}
        if(!isUE&&page===sock){
            if(bound&&ue)send(ue,{type:'playerDisconnected',playerId:String(seat)});
            bound=false;page=null;arm(test?60000:14000);
        }
    });
    sock.on('message',(raw,binary)=>{
        if(binary)return;
        let msg;try{msg=JSON.parse(raw.toString('utf8'));}catch{return;}
        if(!msg||typeof msg.type!=='string')return;
        if(msg.type==='ping'){send(sock,{type:'pong',time:msg.time});return;}
        if(isUE){
            if(msg.type==='endpointId'||msg.type==='streamerId'){
                send(ue,{type:'endpointIdConfirm',committedId:msg.id||'DefaultStreamer'});
                return;
            }
            if(msg.type!=='iceCandidate')console.log('Engine',String(msg.type).slice(0,40));
            if(['offer','iceCandidate','answer','disconnectPlayer','peerDataChannels'].includes(msg.type)){
                if(msg.playerId!==undefined&&String(msg.playerId)!==String(seat))return;
                if(msg.type==='offer')lastOffer=seat;
                delete msg.playerId;send(page,msg);
            }
        }else if(sock===page){
            if(msg.type==='closeGame'){close();return;}
            if(msg.type==='stats'&&test){console.log('Browser status',String(msg.code).slice(0,90));return;}
            if(!bound||!ue)return;
            if(msg.type==='answer'&&typeof msg.sdp==='string'){
                console.log('Browser accepted media offer');
                send(ue,{type:'answer',sdp:msg.sdp,playerId:String(seat)});
            }
            if(msg.type==='iceCandidate'&&typeof msg.candidate?.candidate==='string')
                send(ue,{type:'iceCandidate',candidate:msg.candidate,playerId:String(seat)});
        }
    });
}
server.on('upgrade',(req,sock,head)=>{
    if(quitting||req.headers.host!==origin||sock.remoteAddress!==host){sock.destroy();return;}
    const isUE=req.url===streamerPath;
    if(isUE?!!ue:(req.url!='/play'||req.headers.origin!==url)){sock.destroy();return;}
    ws.handleUpgrade(req,sock,head,peer=>attach(peer,isUE));
});
server.on('error',err=>{console.error('Cannot start the local player',err.code);process.exit(1);});
server.listen({port:process.env.TJ_BROWSER_PORT?Number(process.env.TJ_BROWSER_PORT):0,host,exclusive:true},()=>{
    origin=host+':'+server.address().port;url='http://'+origin;
    console.log('Local game',url);
    const args=(test?[program,'-game','-NoLiveCoding','-stdout','-FullStdOutLogOutput']:[]).concat([
        '-RenderOffscreen','-WINDOWED','-ForceRes','-ResX=1600','-ResY=900','-NoSplash','-unattended','-NoAnalytics','-NoP4','-AudioMixer',
        '-PixelStreamingConnectionURL=ws://'+origin+streamerPath,'-PixelStreamingEncoderCodec=H264',
        '-PixelStreamingWebRTCDisableReceiveAudio','-PixelStreamingWebRTCFps=50','-PixelStreamingWebRTCMinBitrate=9000000','-PixelStreamingWebRTCMaxBitrate=32000000',
        '-UserDir='+profile]);
    writeFileSync(mark,'On this computer only.',{flag:'wx'});
    game=spawn(exe,args,{cwd:dirname(program),env:{...process.env,TJ_SECOND_SUN_SESSION:mark},windowsHide:true,stdio:['ignore','pipe','pipe']});
    for(const stream of [game.stdout,game.stderr])stream.on('data',chunk=>{
        if(!test)return;
        for(const line of chunk.toString().split(/\r?\n/)){
            if(/(LogPixelStreaming|LogEpicRtc|LogWebRTC|TJ :: |Fatal error|Error: )/i.test(line)&&!/(candidate|sdp|fingerprint|ufrag|password)/i.test(line))
                console.log(line.split(streamerPath).join('/local').slice(0,245));
        }
    });
    game.once('error',()=>{releaseSession();ended=true;status='error';report();arm(8000);});
    game.once('exit',code=>{releaseSession();ended=true;if(quitting)process.exit(0);console.log('Game exited',code);if(!quitting){status=code?'error':'finished';report();arm(3300);}});
    arm(180000);
    if(process.env.TJ_BROWSER_TAB!=='none'&&process.platform==='win32'){
        spawn(process.env.SystemRoot+'\\System32\\rundll32.exe',['url.dll,FileProtocolHandler',url+'/'],{windowsHide:true,stdio:'ignore',detached:true}).unref();
    }
});
process.once('SIGTERM',close);process.once('SIGINT',close);
