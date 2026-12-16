// Compare a fresh checkout to the reference game before editing it.
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const ref=JSON.parse(readFileSync(new URL('../docs/measurements/NorthMediaFinal.json',import.meta.url)))
let count=0,bytes=0
for(const [name,hash] of Object.entries(ref.hashes)){
  const file=readFileSync(new URL('../web/'+name,import.meta.url))
  assert.equal(createHash('sha256').update(file).digest('hex'),hash,name)
  ++count
  bytes+=file.length
}
assert.equal(bytes,ref.totalBytes)
console.log(count+' browser files verified, '+bytes+' bytes.')
