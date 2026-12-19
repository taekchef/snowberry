// One mouse movement, shown for three companion setups with a 32px tool.
import {strict as assert} from 'node:assert';
import {simulate} from './pointer_sim.mjs';
const sets=[];
for(const [edge,gap] of [[40,4],[64,8],[96,16]]){
  const {input,tick,trace,close}=simulate(720,540,60,edge,{gap});
  let x=285,y=220,pressed=false;
  const move=async (n,X=x,Y=y)=>{
    const x0=x,y0=y;
    for(let i=1;i<=n;i++){
      const t=i/n,f=t*t*(3-2*t);
      x=x0+(X-x0)*f;
      y=y0+(Y-y0)*f;
      input('move',x,y);
      await tick(x,y,pressed);
    }
  };
  function hold(value){
    pressed=value;
    input(value?'down':'up',x,y);
  }
  await move(66);
  hold(true);
  await move(12);
  await move(19,299,213);
  await move(23,332,199);
  await move(25,351,205);
  await move(36,306,207);
  await move(20,285,220);
  hold(false);
  await move(75);
  hold(true);
  await move(4);
  hold(false);
  await move(86);
  close();
  for(const id of ['arrow','grab','grabbing','tug','land','joy']){
    assert(trace.some(sample=>sample.id===id));
  }
  const steps=trace.filter((_,i)=>!(i%3));
  if(sets.length)assert.deepEqual(steps.map(s=>[s.x,s.y,s.id,s.frame,s.flip]),
                                  sets[0].steps.map(s=>[s.x,s.y,s.id,s.frame,s.flip]));
  sets.push({edge,gap,steps});
}
if(process.argv.includes('--json'))console.log(JSON.stringify(sets));
else console.log('OK: identical steps, poses and pointer coordinates for 40/4, 64/8, 96/16.');
