// Feed four deliberate strokes through the production gesture recognizer.
// Each chapter starts at rest, just as if the pointer had left the preview.
import {strict as assert} from 'node:assert';
import {simulate} from './pointer_sim.mjs';
const width=484,height=342,fps=60,edge=64;
const chapters=[
  ['shiver',48,32,t=>{
    const u=1-Math.abs((t*4)%2-1);
    return [126+204*(.78*u+.22*u*u*(3-2*u)),153];
  }],
  ['love',40,84,t=>{
    const a=2*Math.PI*t;
    return [219+119*Math.sin(a)**3,144-6.4*(13*Math.cos(a)-5*Math.cos(2*a)-2*Math.cos(3*a)-Math.cos(4*a))];
  }],
  ['sparkle',40,76,t=>[219+109*Math.sin(2*Math.PI*t),156-109*Math.cos(2*Math.PI*t)]],
  ['yawn',48,78,t=>{
    const q=3*t;
    return [117+201*(q<=1?q:q<=2?2-q:q-2),68+178*Math.max(0,Math.min(1,q-1))];
  }]
];
const trace=[];
for(const [id,count,n,at] of chapters){
  const begin=trace.length;
  const stage=simulate(width,height,fps,edge);
  let [x,y]=at(0);
  stage.input('move',x,y);
  for(let i=0;i<18;i++)await stage.tick(x,y);
  for(let i=1;i<=n;i++){
    [x,y]=at(i/n);
    stage.input('move',x,y);
    await stage.tick(x,y);
  }
  for(let i=0;i<3*count+17;i++)await stage.tick(x,y);
  stage.close();
  const matches=stage.trace.filter(x=>x.id===id);
  assert.ok(Math.abs(matches.length-count*fps/20)<=1, id+' duration '+matches.length);
  assert.deepEqual(Array.from(new Set(matches.map(p=>p.frame))),Array.from({length:count},(_,i)=>i));
  assert.ok(stage.trace.slice(0,n+18).every(p=>p.id!==id&&!p.pressed));
  assert.ok(!stage.trace.some(p=>p.id==='grabbing'||p.id==='tug'));
  for (const p of stage.trace)trace.push({...p,chapter:id,from:begin+17,through:begin+17+n});
}
if(process.argv.includes('--json'))console.log(JSON.stringify({fps,width,height,edge,trace}));
else console.log(trace.length+' ticks, complete clips: '+chapters.map(x=>x[0]).join(' '));
