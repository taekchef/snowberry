// Feed synthetic pointer events through the real controller. Only the clock,
// input surface and texture display are replaced. One stage is active at a time.
import {strict as assert} from 'node:assert';
import {readFileSync} from 'node:fs';
import {setMaxListeners} from 'node:events';
const read=name=>readFileSync(new URL('../'+name,import.meta.url),'utf8');
const moduleURL='data:text/javascript;base64,'+Buffer.from(read('site/motion.js')).toString('base64');
const {createMascot}=await import(moduleURL);
const rows=['states','reactions'].flatMap(file=>JSON.parse(read('art/'+file+'.json')));
const clips=Object.fromEntries(rows.map(clip=>[clip.id,clip]));
const NativeController=globalThis.AbortController;

export function simulate(width,height,fps,edge,tuning={}) {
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
  class SimulatedController extends NativeController {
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
  Object.defineProperty(performance,'now',{value:()=>at,configurable:true});
  const pet=createMascot(canvas,{
    source:(_,id)=>({src:id,frames:clips[id].frames}),follow:zone,touch:true,enabled:true,tuning,
    onError:(id,error)=>{throw error;},
  });
  const trace=[];
  function input(type,x,y) {
    zone.dispatchEvent(Object.assign(new Event('pointer'+type),{clientX:x,clientY:y,button:0,
      pointerType:'mouse',isPrimary:true,pointerId:1}));
  }
  async function tick(x,y,pressed=false){
    at=1000*frame++/fps;
    const queued=[...callbacks.values()];
    callbacks.clear();
    for(const fn of queued)fn(at);
    await new Promise(done=>setImmediate(done));
    assert.equal(canvas.style.visibility,'visible');
    const [left,top]=canvas.style.transform.match(/-?[0-9.]+(?=px)/g).map(Number);
    assert(left>=0&&left+edge<=width&&top>=0&&top+edge<=height);
    assert(Math.max(left-x, x-left-edge, top-y, y-top-edge)>=(tuning.gap??8)-1e-6,
      'follower touched the chosen gap');
    assert.equal(cell.id,pet.current);
    const step={...cell,x,y,left,top,pressed};
    trace.push(step);
    return step;
  }

  function close() {
    pet.destroy();
    assert(!callbacks.size);
  }
  return {tick,input,trace,close};
}
