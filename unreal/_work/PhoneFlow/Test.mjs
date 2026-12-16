import {sample,simulate,stopAt,junction,H,survey,wr,Monitor} from './Field.mjs'
const [name='normal',n='60',phase='0',arm='0',dist='0']=process.argv.slice(2)
const duration=+n
let g=sample(11,+phase)
if(name==='normal'){g.cruise=true;simulate('normal',g,duration,null,{print:true})}
if(name==='parking'){g.input={park:true};simulate('parking',g,duration)}
if(name==='junction'){
 const s=junction[+arm]+(+dist)
 g=sample(s,+phase)
 g.input={park:true}
 simulate('parkway'+arm+'_'+phase+'_'+dist,g,duration,(g,i)=>{if(i===Math.min(55,Math.floor(duration*.55))*120){g.input={};g.cruise=true}},{print:true})
}
if(name==='lesson'){
 g=sample(712.5,+phase);g.input={steer:-1}
 simulate('lesson',g,duration,g=>{if(g.lesson==='finish')g.input={}})
}
