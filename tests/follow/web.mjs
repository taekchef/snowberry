import {readFileSync} from 'node:fs';
import {simulate} from '../pointer_sim.mjs';

const rows=readFileSync(0,'utf8').trim().split('\n');
let i=0;
while(i<rows.length){
  const [count,w,h,edge,gap,hz]=rows[i++].split(' ').map(Number);
  const {input,tick,close}=simulate(w,h,hz,edge,{gap});
  let pressed=false;
  const out=[];
  for(let j=0;j<count;j++){
    const [x,y,held]=rows[i++].split(' ').map(Number);
    const down=!!held;
    input(pressed===down?'move':down?'down':'up',x,y);
    const c=await tick(x,y,down);
    out.push([c.id,c.frame,Number(c.flip),c.left,c.top].join(' '));
    pressed=down;
  }
  close();
  process.stdout.write(out.join('\n')+'\n');
}
