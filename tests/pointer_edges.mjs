// Probe the same layout used by the web cursor, without reading any real input.
import {strict as assert} from 'node:assert';
import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('../site/motion.js',import.meta.url),'utf8')+
  '\nexport {followerPosition}';
const {followerPosition}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
let ticks=0, maxStep=0, worst;
const tau=2*Math.PI;
for(const [width,height] of [[320,480],[844,390],[1366,768]]){
  globalThis.window={innerWidth:width,innerHeight:height};
  for(const edge of [40,48,64,80,96])for(const gap of [4,8,16])
  for(const touch of [false,true])for(const fps of [30,60,90,120,144]){
    const follow=followerPosition();
    let prev;
    function tick(x,y,drag,reset=false,measure=false){
      const [left,top]=follow(x,y,edge,gap,drag,touch,1/fps,reset);
      assert(0<=left && left+edge<=width+1e-6 && 0<=top && top+edge<=height+1e-6);
      const space=Math.max(left-x, x-left-edge,top-y,y-top-edge);
      if(space<gap-1e-6)assert.fail(JSON.stringify({x,y,edge,gap,drag,touch,fps,width,height,left,top,space}));
      if(measure && prev){
        const step=Math.hypot(left-prev.left,top-prev.top);
        if(step>maxStep){
          maxStep=step;
          worst={edge,gap,touch,fps,width,height,x,y,prev,left,top};
        }
      }
      prev={left,top,x,y};
      ticks++;
    }
    // Two figure eights sweeping all edges, then jump straight across
    // corners to exercise a trackpad fling and a multi-monitor jump.
    for(let i=0;i<=6*fps;i++){
      const a=tau*i/(3*fps);
      tick((width-1)*(.5-.5*Math.cos(a)),(height-1)*(.5+.5*Math.sin(a*2)),i>3*fps,i===0);
    }
    for(const x of [0,width-1,width*.5])for(const y of [0,height-1,height*.5])tick(x,y,true);
    // A slow vertical drag should roll round the pointer at the edge.
    for(let i=0;i<=4*fps;i++){
      const t=i/(4*fps);
      tick(width*.5,(height-1)*(.5-.49*Math.cos(t*tau)),true,i===0,i>0);
    }
  }
}
console.log(ticks+' ticks clear of the chosen gap; largest slow-edge step: '+maxStep.toFixed(1)+' px');
if(process.argv.includes('--detail'))console.log(worst);
assert(maxStep<40,'discontinuous vertical crossing at the screen edge');
