// Exercise the shipped pointer driver with a repeatable 60 Hz input path.
// No pointer is moved, and no screen or system events are read. The renderer
// records the exact source cell and transform requested on each animation tick.
import {strict as assert} from 'node:assert';
import {readFileSync} from 'node:fs';
import {setMaxListeners} from 'node:events';
const read=name=>readFileSync(new URL('../'+name,import.meta.url),'utf8');
const moduleURL='data:text/javascript;base64,'+Buffer.from(read('site/motion.js')).toString('base64');
const {createMascot}=await import(moduleURL);
const rows=['states','reactions'].flatMap(file=>JSON.parse(read('art/'+file+'.json')));
const clips=Object.fromEntries(rows.map(clip=>[clip.id,clip]));
const width=484,height=342,fps=60,edge=64;
let at=0,frame=0,serial=0;
const callbacks=new Map();
class SimulatedSheet {
  set src(value){
    this.id=value;
    this.naturalWidth=128*8;
    this.naturalHeight=128*Math.ceil(clips[value].frames/8);
    queueMicrotask(()=>this.onload());
  }
}
class SimulatedController extends AbortController {
  constructor(){super();setMaxListeners(24,this.signal);}
}
const zone=new EventTarget();
zone.contains=el=>el===zone;
let cell;
const canvas={
  style:{},width:128,height:128,offsetWidth:edge,offsetHeight:edge,
  getContext:()=>({
    canvas,right:false,
    save(){this.right=false;},restore(){},translate(){},clearRect(){},
    scale(x){this.right=x===-1;},
    drawImage(sheet,x,y){
      const i=x/128+8*y/128;
      assert(Number.isInteger(i) && i>=0 && i<clips[sheet.id].frames);
      cell={id:sheet.id,frame:i,flip:this.right};
    },
  }),
};
Object.assign(globalThis,{
  window:Object.assign(new EventTarget(),{innerWidth:width,innerHeight:height}),
  document:zone,Image:SimulatedSheet,AbortController:SimulatedController,
  matchMedia:()=>Object.assign(new EventTarget(),{matches:false}),
  requestAnimationFrame:fn=>{callbacks.set(++serial,fn);return serial;},
  cancelAnimationFrame:id=>callbacks.delete(id),
});
Object.defineProperty(globalThis,'navigator',{value:{},configurable:true});
Object.defineProperty(performance,'now',{value:()=>at});
const pet=createMascot(canvas,{
  source:(_,id)=>({src:id,frames:clips[id].frames}),follow:zone,touch:true,enabled:true,
  onError:(id,error)=>{throw error;},
});
let x=60,y=215,pressed=false;
const trace=[];
function input(type) {
  zone.dispatchEvent(Object.assign(new Event('pointer'+type),{clientX:x,clientY:y,button:0,
    pointerType:'mouse',isPrimary:true,pointerId:1}));
}
async function tick(){
  at=1000*frame++/fps;
  const queued=[...callbacks.values()];
  callbacks.clear();
  for(const fn of queued)fn(at);
  await new Promise(done=>setImmediate(done));
  assert.equal(canvas.style.visibility,'visible');
  const [left,top]=canvas.style.transform.match(/-?[0-9.]+(?=px)/g).map(Number);
  assert(left>=0&&left+edge<=width&&top>=0&&top+edge<=height);
  assert(Math.max(left-x, x-left-edge, top-y, y-top-edge)>=8-1e-6,'follower touched the 8 px gap');
  assert.equal(cell.id,pet.current);
  trace.push({...cell,x,y,left,top,pressed});
}
async function hold(n) {for(let i=0;i<n;i++) await tick();}
async function go(n,toX,toY,curve=null) {
  const fromX=x,fromY=y;
  for(let i=1;i<=n;i++){
    const u=i/n, f=u*u*(3-2*u);
    const between=(a,b,c)=>c===undefined?a+(b-a)*f:a*(1-f)**2+2*c*(1-f)*f+b*f*f;
    x=between(fromX,toX,curve?.[0]);
    y=between(fromY,toY,curve?.[1]);
    input('move');
    await tick();
  }
}
input('move');await hold(42);
await go(47,154,215);
await go(12,365,215);await hold(49);
await go(48,220,70);await go(23,220,32);
await go(52,220,216);
await go(10,220,34);await hold(60);
await go(50,367,181);
await go(13,81,181);await hold(51);
await go(49,218,44);
await go(49,65,197);await hold(24);
pressed=true;input('down');await hold(11);
await go(16,81,198);await hold(18);
await go(74,371,95,[212,-10]);
await go(62,214,194,[172,50]);
await hold(14);
pressed=false;input('up');await hold(64);
pressed=true;input('down');await hold(4);
pressed=false;input('up');await hold(79);
pet.destroy();
assert(!callbacks.size);
const spans=[];
for(const step of trace){
  if(!spans.length||spans.at(-1).id!==step.id)spans.push({id:step.id,ticks:0});
  spans.at(-1).ticks++;
}
for(const id of ['walk','run','brake','rise','dive','climb','glide','grab','grabbing','tug','land','joy']){
  assert(spans.some(s=>s.id===id&&s.ticks>=3),id);
}
for(const id of ['climb','glide','run']){
  for(const flip of [false,true])assert(trace.some(s=>s.id===id&&s.flip===flip),id);
}
assert(!spans.some(s=>s.ticks<2),'one-tick transitional gesture');
const release=trace.findIndex((s,i)=>i&&trace[i-1].id==='tug'&&!s.pressed);
assert(release>0 && trace[release].id==='land');
assert(Math.abs(trace[release].left+edge/2-trace[release].x)<3,'suspension offset');
assert(trace[release].top>trace[release].y);
if (process.argv.includes('--json'))console.log(JSON.stringify({width,height,fps,edge,trace}));
else console.log(trace.length+' ticks',spans.map(s=>s.id+'×'+s.ticks).join(' '));
