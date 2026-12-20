// Exercise direction changes around rest, near vertical and at every part of
// the suspended arc. Start times and speeds are measured in real seconds.
import {strict as assert} from 'node:assert';
import {simulate} from './pointer_sim.mjs';

const results={starts:0,wrong:0,axis:0,noise:0,shakes:0,swaps:0,jumps:0};
const intro=[];
let random=82;
const jitter=()=>{
  random=(Math.imul(1664525,random)+1013904223)>>>0;
  return (random%5)-2;
};
for(const fps of [30,60,90,120,144]){
  const {input,tick,close}=simulate(1024,768,fps,64);
  let x=256,y=230;
  async function move(dx,dy){
    x+=dx;
    y+=dy;
    input('move',x,y);
    return tick(x,y);
  }
  const wait=async seconds=>{
    for(let i=0;i<Math.ceil(fps*seconds);i++)await tick(x,y);
  };
  await move(0,0);
  await wait(.18);
  // Alternate directions after long and very short pauses. A stale facing
  // is visible for a render tick even when the second step corrects it.
  for(const pause of [.55,.105]){
    for(const [dx,dy] of [[1,1],[-1,-1],[1,0],[-1,0],[1,-1],[-1,1]]){
      let entered=false;
      let previous=0;
      const length=Math.round(fps*.55);
      for(let i=1;i<=length;i++){
        const t=i/length,s=68*(3-2*t)*t*t;
        const cell=await move((s-previous)*dx,(s-previous)*dy);
        previous=s;
        const id=dy===0?'walk':dy>0?'glide':'climb';
        if(cell.id===id){
          if(!entered)results.starts++;
          entered=true;
          if(cell.flip!==(dx>0)){
            results.wrong++;
            if(intro.length<2)intro.push({fps,dx,dy,i,pause,id,actual:cell.flip});
          }
        }
      }
      assert(entered);
      await wait(pause);
    }
  }
  // Wobbling one pixel either side of the axis is a particularly difficult
  // case on 120/144 Hz displays. Keep it a clean vertical gesture.
  for(const dy of [1,-1]){
    for(const speed of [60,100]){
      const origin=x;
      let entered=false;
      for(let i=1;i<=fps*1.5;i++){
        const cell=await move(origin+(i%2===0?-1:1)-x,dy*speed/fps);
        const id=dy>0?'dive':'rise';
        if(cell.id===id)entered=true;
        if(i>fps*.16){
          results.axis++;
          if(cell.id!==id)results.noise++;
        }
      }
      assert(entered || process.argv.includes('--report'));
      await wait(.35);
    }
  }
  for(let i=0;i<fps;i++){
    const cell=await move(i%2===0?2:-2,0);
    if(['walk','run','climb','glide','rise','dive'].includes(cell.id))results.shakes++;
  }
  // After genuinely moving, sensor noise alone must let her settle too.
  for(const dy of [1,-1]){
    const origin=x;
    await wait(.35);
    for(let i=1;i<=fps;i++){
      const cell=await move(origin+jitter()-x,dy*60/fps);
      if(i>fps*.18)assert.equal(cell.id,dy>0?'dive':'rise');
    }
    for(let i=1;i<=fps;i++){
      const cell=await move(origin+jitter()-x,0);
      if(i>fps*.35)assert.equal(cell.id,'arrow');
    }
  }
  // Under reversal, the new mirrored frame must be half a cycle away
  // from the old one, plus at most one successive 20 Hz frame.
  await wait(.25);
  input('down',x,y);
  await wait(.16);
  let prev=await move(38,0);
  assert.equal(prev.id,'tug');
  let sign=-1;
  for(let n=0;n<Math.round(fps*3.6);n++){
    const cell=await move(sign*8,0);
    assert.equal(cell.id,'tug');
    if(prev.flip!==cell.flip){
      results.swaps++;
      const jump=(cell.frame+24-prev.frame)%24;
      if(jump!==12 && jump!==13)results.jumps++;
    }
    if(n%7===6)sign*=-1;
    prev=cell;
  }
  input('up',x,y);
  assert.equal((await tick(x,y)).id,'land');
  close();
}
// A deliberate diagonal can slow to one pixel on each axis every 50 ms.
// Its length is enough for a stride even when neither axis alone is.
for (const fps of [60,120]) for (const round of [Math.floor, x=>x]) {
  const {input,tick,close}=simulate(1024,768,fps,64);
  try {
    for (let n=0;n<=2.25*fps;n++) {
      const t=n/fps;
      const d=round(120*Math.min(.25,t)+20*Math.max(t-.25,0));
      input('move',200+d,200+d);
      const cell=await tick(200+d,200+d);
      if(t>.25) assert.equal(cell.id,'glide',fps+' Hz after '+t+' seconds');
    }
  } finally {
    close();
  }
}
console.log('turns',results);
if(intro.length)console.log('first wrong headings',intro);
if(!process.argv.includes('--report')){
  assert.equal(results.starts,60);
  assert(results.swaps>=150);
  for(const key of ['wrong','noise','shakes','jumps'])assert.equal(results[key],0,key);
}
