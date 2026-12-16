import assert from 'node:assert/strict'
import {listen} from './play.mjs'
import {readFileSync} from 'node:fs'
const server=await listen(0)
const base='http://127.0.0.1:'+server.address().port+'/'
try{
  for(const url of ['','?route=vanak&start=parkway','?start=turn','?mode=light']){
    const page=await fetch(base+url)
    assert.equal(page.status,200)
    assert.match(await page.text(),/src="game\/main.js"/)
  }
  for(const path of ['game/route.js','style.css','data/route.bin','data/survey/city.tjz','fonts/Vazirmatn.ttf','atlas/title.webp']){
    const response=await fetch(base+path,{method:'HEAD'})
    assert.equal(response.status,200,path)
    assert.ok(Number(response.headers.get('content-length'))>0)
  }
  for(const name of ['atlas/drive.mp4','audio/FM01.mp3']){
    const length=readFileSync(new URL('../web/'+name,import.meta.url)).length
    for(const [header,start,end] of [['bytes=11-27',11,27],['bytes=-20',length-20,length-1]]){
      const r=await fetch(base+name,{headers:{Range:header}})
      assert.equal(r.status,206)
      assert.equal(r.headers.get('content-range'),'bytes '+start+'-'+end+'/'+length)
      assert.equal((await r.arrayBuffer()).byteLength,end-start+1)
    }
    const r=await fetch(base+name,{headers:{Range:'bytes='+length+'-'}})
    assert.equal(r.status,416)
  }
  assert.equal((await fetch(base+'package.json')).status,404)
  assert.equal((await fetch(base+'game/missing.js')).status,404)
  assert.equal((await fetch(base,{method:'POST'})).status,405)
  console.log('Loopback, start modes, audio/video seeking and game-only serving passed.')
}finally{server.close()}
