// node tests/live.mjs build/model/berry/Snowberry.glb
// Exercise the real pre-skinning layer without relying on the GPU or a monitor.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {gzipSync} from 'node:zlib';
const table=name=>JSON.parse(readFileSync(new URL('../art/'+name+'.json',import.meta.url)));
const glb=readFileSync(process.argv[2]||'build/model/berry/Snowberry.glb');
const outfit=JSON.parse(glb.subarray(20,20+glb.readUInt32LE(12))).extras.outfit;
globalThis.document={createElement:()=>({remove(){}})};
const app={states:table('states'),reactions:table('reactions'),outfits:[outfit],
  scenes:{[outfit]:gzipSync(glb,{level:1}).toString('base64')}};
globalThis.window={Snowberry:app};
await import('../web/mesh.js');
await import('../web/live.js');
const scene=await app.geometry.load(outfit);
const root=scene.order[1],head=scene.order.find(n=>n.name==='CTRL · head');
const view={draw(id,at,yaw,pitch,zoom,clay,layer){scene.update(id,at,layer);}};
function check(fps) {
  const player=app.motionPlayer(scene);
  let phase,falls=0,maxTurn=0,previous,old,elapsed=0,landed,rested;
  const headings=[];
  function step(id,vx=0,vy=0,frame=0) {
    const out=player.draw(view,{id,right:vx>0,vx,vy,frame,dt:1/fps});
    assert(scene.palette.every(Number.isFinite));
    assert(Math.abs(Math.hypot(...head.translation)-.703)<1e-5);
    assert(Math.abs(Math.hypot(...root.rotation)-1)<1e-5);
    for (const tail of ['','.001']) {
      const shown=scene.order.filter(n=>n.name.endsWith(tail) &&
        /^CTRL · (open eye|laughing eye|sleeping eye|squeezed eye|worried eye|startled eye|lowered eyelid)(\.001)?$/.test(n.name)
        && n.name.endsWith('.001')===Boolean(tail) && !n.hidden);
      assert.equal(shown.length,1,id);
    }
    if (previous) {
      const dot=previous.reduce((sum,v,j)=>sum+v*root.rotation[j],0);
      maxTurn=Math.max(maxTurn,2*Math.acos(Math.min(1,Math.abs(dot))));
    }
    previous=[...root.rotation];
    if (id==='run' && old==='run' && Math.floor(phase*2)!==Math.floor(out.phase*2))falls++;
    phase=out.phase;
    old=id;
    return out;
  }
  step('arrow');
  for(let i=0;i<fps;i++)step('walk',-250);
  for(let i=0;i<2*fps;i++){
    const frame=step('run',i<fps?-1800:1800);
    if(i===fps-1||i===2*fps-1)assert(frame.sprint);
    if(i>=fps)headings.push(frame.bearing);
  }
  for(let i=0;i<fps*.7;i++)step('brake',0,0,i*20/fps);
  for(let i=0;i<2*fps;i++) {
    const state=step('arrow',0,0,i*20/fps);
    if(state.breathing)elapsed+=1/fps;
    if(i===2*fps-1)rested=!state.breathing;
  }
  assert(rested && elapsed>1 && elapsed<1.8);
  assert(headings[0]<-.80 && headings[Math.floor(fps*.21)]>.84);
  assert(headings.some(a=>Math.abs(a)<.26),'turn skipped the front view');
  assert(falls>=9 && falls<=11);
  assert(maxTurn<23/fps,'one-tick reflection');
  for(const [id,x,y] of [['climb',-520,-690],['rise',0,-640],['glide',750,590],
                         ['dive',0,690],['tug',760,170],['land',0,0]]) {
    const frames=scene.clips.get(id).count;
    for(let i=0;i<fps*.7;i++){
      const t=i/fps;
      step(id,id==='tug'?x*Math.sin(t*10):x,y,t*20%frames);
      if (id==='land')landed=Math.abs(root.translation[2])<.01;
    }
  }
  assert(landed);
  console.log(outfit,fps+' Hz,',falls,'footfalls, max root turn',
    (maxTurn*180/Math.PI).toFixed(1)+' deg, recovery',elapsed.toFixed(2)+' s');
  const postDrag=step('arrow');
  assert(!postDrag.breathing,'drag retained effort from an old sprint');
}
check(60);
check(120);

// A second repaint at the same timestamp must not snap the head to its
// target. Sample a reversal at the same instant across display rates.
function reversal(fps) {
  const test=app.motionPlayer(scene);
  const input={id:'run',frame:0,right:true,vx:1600,vy:-540,dt:1/fps};
  test.draw(view,{...input,right:false,vx:-1600,vy:0});
  let bearing;
  for(let i=0;i<fps/12;i++) bearing=test.draw(view,input).bearing;
  const ear=scene.order.find(n=>n.name==='CTRL · ear L');
  const pose=()=>[...root.rotation,...head.rotation,...ear.rotation];
  const first=pose();
  for(let i=0;i<3;i++) {
    const frozen=test.draw(view,{...input,dt:0});
    assert.equal(frozen.bearing,bearing);
    assert.deepEqual(pose(),first);
  }
  test.reset();
  const fresh=test.draw(view,input);
  assert(fresh.bearing>1,'reset retained the previous direction');
  return bearing;
}
assert(Math.abs(reversal(60)-reversal(120))<1e-6);

const player=app.motionPlayer(scene);
for(const {id,frames} of [...app.states,...app.reactions]){
  for(let i=0;i<frames*3;i++){
    player.draw(view,{id,frame:i/3,vx:-480,vy:-210,dt:1/60});
    assert(scene.palette.every(Number.isFinite),id);
    for(const node of scene.order) if(!node.hidden) assert(node.world.every(Number.isFinite),id);
  }
}
scene.update('arrow',0);
assert(Buffer.from(scene.bytes).equals(glb),'live playback changed an authored key');
console.log('OK · 64 actions, continuous turns, planted feet and unmodified source keys');
