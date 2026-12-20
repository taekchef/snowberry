/* Check the real 3D preview geometry, including its three-joint skinned mesh,
   over every frame. The maximum radius bounds projection at arbitrary angles. */
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib');
const root=path.resolve(process.argv[2]||'build/model');
const home=process.argv[3];
const gallery=home && JSON.parse(fs.readFileSync(path.join(home,'media','actions.js'),'utf8')
  .replace(/^export default /,'').replace(/;\s*$/,''));
const catalog=[...require('../art/states.json'),...require('../art/reactions.json')];
global.document={createElement:()=>({remove(){}})};
global.window={Snowberry:{scenes:{}}};
require('../web/mesh.js');
const app=window.Snowberry;
const {center,edge,exportZoom,width}=app.geometry.framing;
async function check(outfit) {
  const glb=fs.readFileSync(path.join(root,outfit,'Snowberry.glb'));
  if (home) {
    const script=fs.readFileSync(path.join(home,'media',outfit,'scene.js'),'ascii');
    app.scenes[outfit]=script.split('"')[3];
  } else {
    app.scenes[outfit]=zlib.gzipSync(glb,{level:1}).toString('base64');
  }
  const scene=await app.geometry.load(outfit);
  assert.ok(Buffer.from(scene.bytes).equals(glb),outfit+' GLB bytes changed in transit');
  const {records,order,palette,doc}=scene;
  const supports=['hips','foot L','foot R'].map(part=>order.find(n=>n.name==='CTRL · '+part));
  const pitch=Math.atan2(.975,14);
  const geometry=[];
  for (const node of order) {
    if (node.mesh===undefined) continue;
    for (const p of doc.meshes[node.mesh].primitives) {
      const attrs=p.attributes;
      const pos=records[attrs.POSITION].data;
      const skin=node.skin!==undefined;
      geometry.push({node,pos,skin,
        weights:skin?records[attrs.WEIGHTS_0].data:null,joints:skin?records[attrs.JOINTS_0].data:null});
    }
  }
  const transform=new Float64Array(16);
  let frames=0,points=0,maxR=0,maxW=0;
  let high,wide;
  for (const state of catalog) {
    assert.equal(scene.clips.get(state.id).count,state.frames);
    const floor=gallery?.find(c=>c.id===state.id)?.ground;
    if (gallery) assert.equal(floor.length,state.frames);
    for(let t=0;t<state.frames;t++){
      scene.update(state.id,t);
      if (floor) {
        // Check the separate 2D contact spots against the moving GLB itself.
        assert.equal(floor[t].length,9);
        supports.forEach(({world:m},i)=>{
          const x=500+1000*m[12]/4.31;
          const y=500+1000*(2.065*Math.cos(pitch)+m[14]*Math.sin(pitch))/4.31;
          const lift=Math.max(0,m[13]-(i ? .156 : 0));
          const a=100*Math.max(0,1-lift*(i ? 5 : 1.8));
          [x,y,a].forEach((v,j)=>assert(Math.abs(floor[t][3*i+j]-v)<.501,
            [outfit,state.id,t,i,j,v,floor[t][3*i+j]].join('/')));
        });
      }
      let visible=0,vertical=0,horizontal=0;
      for(const {node,pos,skin,weights,joints} of geometry) {
        if (node.hidden) continue;
        const matrix=skin?transform:node.world;
        for(let i=0,j=0;i<pos.length;i+=3,j+=4) {
          if (skin) {
            const a=joints[j]*16,b=joints[j+1]*16,c=joints[j+2]*16;
            const u=weights[j],v=weights[j+1],w=weights[j+2];
            for(let k=0;k<16;k++){
              matrix[k]=u*palette[a+k]+v*palette[b+k]+w*palette[c+k];
            }
          }
          const a=pos[i],b=pos[i+1],c=pos[i+2];
          const x=matrix[0]*a+matrix[4]*b+matrix[8]*c+matrix[12];
          const y=matrix[1]*a+matrix[5]*b+matrix[9]*c+matrix[13]-center;
          const z=matrix[2]*a+matrix[6]*b+matrix[10]*c+matrix[14];
          const radius=x*x+z*z;
          horizontal=Math.max(horizontal,radius);
          vertical=Math.max(vertical,radius+y*y);
        }
        visible+=pos.length/3;
      }
      assert(Number.isFinite(vertical) && visible>2000);
      if(vertical>maxR) {maxR=vertical;high=[state.id,t];}
      const adjusted=horizontal*width(state.id)**2;
      if(adjusted>maxW) {maxW=adjusted;wide=[state.id,t];}
      points+=visible;
      frames++;
    }
  }
  const v=2*Math.sqrt(maxR)/edge;
  const h=2*Math.sqrt(maxW)/edge;
  console.log(outfit,frames,'frames,',points,'visible vertices. Maximum extent as % half-frame',
              {vertical:+(v*100).toFixed(2),high,horizontal:+(h*100).toFixed(2),wide});
  assert.equal(frames,catalog.reduce((sum,q)=>sum+q.frames,0));
  assert(v<.985&&h<.965,'Potential clipping at default zoom');
  assert(v*exportZoom<.97,'Camera leaves too little room to generate a cursor');
}
(async()=>{for (const outfit of ['berry','daisy']) await check(outfit);})().catch(error=>{
  console.error(error);
  process.exitCode=1;
});
