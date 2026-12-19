// Exercise the shipped pointer driver with a repeatable 60 Hz input path.
// No pointer is moved, and no screen or system events are read. The renderer
// records the exact source cell and transform requested on each animation tick.
import {strict as assert} from 'node:assert';
import {simulate} from './pointer_sim.mjs';
const width=484,height=342,fps=60,edge=64;
const stage=simulate(width,height,fps,edge);
const {trace}=stage;
let x=60,y=215,pressed=false;
function input(type){stage.input(type,x,y);}
function tick(){return stage.tick(x,y,pressed);}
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
stage.close();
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
for(let i=1;i<trace.length;i++){
  const before=trace[i-1], now=trace[i];
  if(now.id===before.id && ['climb','glide'].includes(now.id))
    assert.equal(now.flip,before.flip,'mirrored the old pose just before a turn');
  if(now.id!==before.id && ['climb','glide'].includes(now.id))
    assert.equal(now.flip,now.x>before.x,'stepped out facing the last direction');
}
const release=trace.findIndex((s,i)=>i&&trace[i-1].id==='tug'&&!s.pressed);
assert(release>0 && trace[release].id==='land');
assert(Math.abs(trace[release].left+edge/2-trace[release].x)<3,'suspension offset');
assert(trace[release].top>trace[release].y);
if (process.argv.includes('--json'))console.log(JSON.stringify({width,height,fps,edge,trace}));
else console.log(trace.length+' ticks',spans.map(s=>s.id+'×'+s.ticks).join(' '));
