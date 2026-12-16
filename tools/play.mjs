// Local development server. Only the browser game is visible over loopback.
import {createServer} from 'node:http'
import {createReadStream} from 'node:fs'
import {realpath,stat} from 'node:fs/promises'
import {resolve,extname,sep} from 'node:path'
import {fileURLToPath} from 'node:url'
import {pipeline} from 'node:stream/promises'

const web=await realpath(fileURLToPath(new URL('../web/',import.meta.url)))
const types={
  '.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8',
  '.css':'text/css; charset=utf-8','.json':'application/json','.webmanifest':'application/manifest+json',
  '.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.ttf':'font/ttf',
  '.mp3':'audio/mpeg','.mp4':'video/mp4','.zip':'application/zip','.txt':'text/plain; charset=utf-8',
  '.bin':'application/octet-stream','.tjz':'application/octet-stream'
}
function bytes(value,length){
  if (!value) return [0,length-1]
  const m=/^bytes=(\d*)-(\d*)$/.exec(value)
  if(!m||(!m[1]&&!m[2])) return null
  const start=m[1]?Number(m[1]):Math.max(0,length-Number(m[2]))
  const end=m[1]&&m[2]?Math.min(length-1,Number(m[2])):length-1
  return start<=end ? [start,end] : null
}
export function gameServer(){
  return createServer(async(req,res)=>{
    const fail=(n)=>{res.writeHead(n);res.end()}
    try {
      if(!['GET','HEAD'].includes(req.method))return fail(405)
      if(!/^(127\.0\.0\.1|localhost)(:\d+)?$/i.test(req.headers.host||''))return fail(403)
      const path=decodeURIComponent(req.url.split('?')[0])
      const parts=(path==='/'?'/index.html':path).split('/').slice(1)
      if(parts.some(x=>!x||x.startsWith('.')||/[\\/:*\x00-\x1f]/.test(x)))return fail(404)
      const file=await realpath(resolve(web,...parts))
      const type=types[extname(file)]
      if(!type||!file.startsWith(web+sep))return fail(404)
      const info=await stat(file)
      if(!info.isFile())return fail(404)
      const range=bytes(req.headers.range,info.size)
      if(!range){
        res.setHeader('Content-Range','bytes */'+info.size)
        return fail(416)
      }
      const [start,end]=range
      const headers={'Accept-Ranges':'bytes','Content-Type':type,'Content-Length':end-start+1,
        'Cache-Control':'no-cache','X-Content-Type-Options':'nosniff'}
      if(req.headers.range)headers['Content-Range']='bytes '+start+'-'+end+'/'+info.size
      res.writeHead(req.headers.range?206:200,headers)
      if(req.method==='HEAD')return res.end()
      await pipeline(createReadStream(file,{start,end}),res)
    }catch(e){
      if(!res.headersSent)fail(e instanceof URIError?400:404)
      else res.destroy()
    }
  })
}
export async function listen(port){
  const server=gameServer()
  await new Promise((done,reject)=>server.once('error',reject).listen(port,'127.0.0.1',done))
  return server
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  const port=Number(process.argv[2]??1405)
  if(!Number.isInteger(port)||port<0||port>65535)throw Error('Choose a port between 0 and 65535.')
  const server=await listen(port).catch(async error=>{
    if(error.code!=='EADDRINUSE')throw error
    console.warn('Port '+port+' is in use. Choosing a free port.')
    return listen(0)
  })
  const address='http://127.0.0.1:'+server.address().port+'/'
  console.log('\nTajrish · Northbound\n\n  Play        '+address+'\n  Parkway     '+address+'?route=vanak&start=parkway\n  Light mode  '+address+'?mode=light\n\nPress Ctrl+C to stop.\n')
}
