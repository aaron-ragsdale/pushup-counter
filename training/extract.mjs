// Run the deployed calibration and rep logic with a headless DOM stub.
// Input is the original consolidated MotionLab CSV, never uploaded.
import fs from 'node:fs';
import readline from 'node:readline';
import {features,channels} from '../features.mjs';
import {windowInput,summary} from '../vendor/motion.mjs';
const spec={channels,steps:24,period:50,maxGap:200,stride:150};
const clips=new Map();
const lines=readline.createInterface({input:fs.createReadStream(process.argv[2])});
let indices;
for await(const line of lines){
  const parts=line.split(',');
  if(!indices){
    indices=['clip_id','elapsed_ms','landmark_id','visibility','image_raw_x','image_raw_y','image_raw_z','world_raw_x','world_raw_y','world_raw_z'].map(k=>parts.indexOf(k));
    if(indices.includes(-1))throw Error('Expected MotionLab consolidated header');
    continue;
  }
  const [name,t,i,v,x,y,z,X,Y,Z]=indices.map(k=>parts[k]);
  if(!/^diagonal_left_\d\d$/.test(name))continue;
  if(!clips.has(name))clips.set(name,[]);
  const d=clips.get(name);
  if(d.at(-1)?.t!==+t)d.push({t:+t,im:Array(33),wo:Array(33)});
  if(!x||!y)continue;
  d.at(-1).im[i]={visibility:+v,x:+x,y:+y,z:+z};
  if(X&&Y&&Z)d.at(-1).wo[i]={visibility:+v,x:+X,y:+Y,z:+Z};
}
const src=fs.readFileSync(new URL('../index.html',import.meta.url),'utf8').split('const WASM=')[1].split('function render')[0];
const replay=new Function('frames','step','emit',`
let now=0,performance={now:()=>now},el={},document={createElement:()=>({getContext:()=>null}),getElementById:id=>el[id]??={value:({view:'3d',depth:100,floor:90})[id],classList:{toggle(){}},style:{},readyState:0,videoWidth:640,videoHeight:480,getContext:()=>null}};
const WASM=${src}
mode='setup';
for(let f=0;f<frames.length;f+=step){
 const {t,im,wo}=frames[f];now=1000+t;
 if(mode==='countdown'){countStart=now-3100;tick()}
 analyze(smoothLm(im,'i',now),smoothLm(wo,'w',now,im),now);
}
`);
const windows=[];
for(const [name,frames] of clips)for(const step of [2,3,4]){
  const history=[];
  replay(frames,step,(time,angle,span,knee,leg,pts,id)=>{
    history.push([time,...features(angle,span,knee,leg,pts)]);
    if(id==null)return;
    const x=windowInput(history,spec);
    if(x)windows.push({name,step,id,x,stats:summary(x)});
  });
}
console.log(JSON.stringify({spec,windows}));
