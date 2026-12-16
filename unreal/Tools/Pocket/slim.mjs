// Offline tool only. Supply Meshoptimizer in the authoring tool directory.
import fs from "node:fs";
import {pathToFileURL} from "node:url";
import {createRequire} from "node:module";
const [tools,folder]=process.argv.slice(2);
const {MeshoptSimplifier:S}=await import(pathToFileURL(createRequire(tools+"/package.json").resolve("meshoptimizer")));
await S.ready;
const file=fs.readFileSync(folder+"/simplify.in");
let off=0,actions=0;
const out=fs.openSync(folder+"/slim.out","w");
while(off<file.length){
 const [n,m,target,style]=new Uint32Array(file.buffer,file.byteOffset+off,4);
 const err=file.readFloatLE(off+16);
 off+=20;
 const pos=new Float32Array(file.buffer,file.byteOffset+off,n*3);
 off+=n*12;
 const idx=new Uint32Array(file.buffer,file.byteOffset+off,m);
 off+=m*4;
 const flags=["ErrorAbsolute","Permissive"];
 if(style&1)flags.push("LockBorder");
 if(style&2)flags.push("Prune");
 let [result]=S.simplify(idx,pos,3,target,err,flags);
 if(style&4 && result.length>target*1.8){
  let [b]=S.simplifySloppy(idx,pos,3,null,target,Math.min(1,err*3/S.getScale(pos,3)));
  if(b.length>=target*.5 && b.length<result.length)result=b;
 }
 fs.writeSync(out,new Uint32Array([result.length]));
 fs.writeSync(out,result);
 actions++;
}
fs.closeSync(out);
console.log("Reduced",actions,"surfaces");
