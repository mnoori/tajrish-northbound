// No third-party packages. The game loops use fixed steps, independent of rendering.
import {spawnSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import {resolve} from 'node:path'

const base=fileURLToPath(new URL('../',import.meta.url))
const game=resolve(base,'web')
const full=process.argv.includes('--full')
const pocket='unreal/Tools/Pocket/'
const tasks=[
  ['tools/server-test.mjs'],
  ['unreal/Tools/ChenarPhoneClock.mjs',game],
  [pocket+'testFree.mjs',game,...(full?['long']:[])],
  [pocket+'testSurvey.mjs',game,...(full?['long']:[])],
  [pocket+'TestHandling.mjs',game,...(full?['wetLap']:[])],
  [pocket+'TestHandling.mjs',game,'survey',...(full?['wetLap']:[])],
]
for (const [path,...args] of tasks) {
  console.log('\n'+path+' '+args.slice(1).join(' '))
  const run=spawnSync(process.execPath,[resolve(base,path),...args],{cwd:base,stdio:'inherit'})
  if(run.error)throw run.error
  if(run.status!==0)process.exit(run.status||1)
}
console.log('\nAll '+tasks.length+' checks passed'+(full?' including full circuits.':'.'))
