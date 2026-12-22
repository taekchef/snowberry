(function(){
'use strict';
window.Snowberry={"states":[{"id":"arrow","name":"正常选择","group":"常用","role":"Arrow","css":"default","frames":60,"action":"招手问好","cue":"挥挥手，再眨一下眼"},{"id":"link","name":"链接选择","group":"常用","role":"Hand","css":"pointer","frames":40,"action":"比个爱心","cue":"踮脚把小红心送给你"},{"id":"text","name":"文本选择","group":"常用","role":"IBeam","css":"text","frames":52,"action":"翻自然图鉴","cue":"读着花草图鉴，抬头朝你笑"},{"id":"precision","name":"精确定位","group":"常用","role":"Crosshair","css":"crosshair","frames":40,"action":"瞄准星星","cue":"眯起一只眼，悄悄靠近"},{"id":"move","name":"移动","group":"调整","role":"SizeAll","css":"move","frames":32,"action":"左右踏步","cue":"摆着手，跟着方向走"},{"id":"wait","name":"等待","group":"常用","role":"Wait","css":"wait","frames":60,"action":"打个盹","cue":"低头打瞌睡，耳朵跟着一颤"},{"id":"unavailable","name":"不可用","group":"常用","role":"No","css":"not-allowed","frames":40,"action":"摇头提醒","cue":"举起双爪，轻轻摇头"},{"id":"help","name":"帮助","group":"常用","role":"Help","css":"help","frames":48,"action":"歪头想想","cue":"托起下巴，眉毛一高一低"},{"id":"ew","name":"水平调整","group":"调整","role":"SizeWE","css":"ew-resize","frames":36,"action":"左右拉伸","cue":"两只爪子一起向外伸"},{"id":"ns","name":"垂直调整","group":"调整","role":"SizeNS","css":"ns-resize","frames":36,"action":"向上伸展","cue":"先蹲下，再轻轻跳起"},{"id":"nwse","name":"西北东南","group":"调整","role":"SizeNWSE","css":"nwse-resize","frames":36,"action":"左边够一够","cue":"抬起左爪，身体斜向拉长"},{"id":"nesw","name":"东北西南","group":"调整","role":"SizeNESW","css":"nesw-resize","frames":36,"action":"右边够一够","cue":"换边侧身，伸出右爪"},{"id":"grab","name":"抓取","group":"拖放","role":null,"css":"grab","frames":40,"action":"张开双爪","cue":"准备接住掉下来的草莓"},{"id":"grabbing","name":"握紧","group":"拖放","role":null,"css":"grabbing","frames":40,"action":"抱紧草莓","cue":"抱住一颗熟透的草莓"},{"id":"zoom-in","name":"放大","group":"工具","role":null,"css":"zoom-in","frames":44,"action":"凑近看看","cue":"举起放大镜，向前探头"},{"id":"zoom-out","name":"缩小","group":"工具","role":null,"css":"zoom-out","frames":44,"action":"拉远看看","cue":"放下放大镜，往后退一小步"},{"id":"progress","name":"后台运行","group":"常用","role":"AppStarting","css":"progress","frames":40,"action":"转动风车","cue":"看着花朵风车慢慢转"},{"id":"pen","name":"手写输入","group":"工具","role":"NWPen","css":"auto","frames":44,"action":"画小波浪","cue":"握着铅笔，一笔一笔画"},{"id":"alternate","name":"备用选择","group":"常用","role":"UpArrow","css":"auto","frames":40,"action":"抬头仰望","cue":"踮起脚尖，向上指一指"},{"id":"location","name":"位置选择","group":"常用","role":"Pin","css":"auto","frames":48,"action":"找到地点","cue":"四处张望，摇一摇小旗"},{"id":"person","name":"人员选择","group":"常用","role":"Person","css":"auto","frames":48,"action":"礼貌鞠躬","cue":"把小爪子放在胸前行礼"},{"id":"copy","name":"复制","group":"拖放","role":null,"css":"copy","frames":40,"action":"分出一份","cue":"把两张便签展开给你看"},{"id":"alias","name":"快捷方式","group":"拖放","role":null,"css":"alias","frames":36,"action":"轻快转身","cue":"侧身一跳，指向新方向"},{"id":"context","name":"右键菜单","group":"工具","role":null,"css":"context-menu","frames":48,"action":"看看菜单","cue":"举起菜单，点一点选项"},{"id":"vertical-text","name":"竖排文本","group":"工具","role":null,"css":"vertical-text","frames":44,"action":"竖读信笺","cue":"从上到下，认真读信"},{"id":"cell","name":"单元格","group":"工具","role":null,"css":"cell","frames":40,"action":"数小格子","cue":"依次点过表格上的四个格子"},{"id":"col","name":"列宽调整","group":"调整","role":null,"css":"col-resize","frames":40,"action":"左右推推","cue":"侧着身子推一推"},{"id":"row","name":"行高调整","group":"调整","role":null,"css":"row-resize","frames":40,"action":"托高放低","cue":"两只小爪子一起抬高"},{"id":"scroll","name":"全向滚动","group":"调整","role":null,"css":"all-scroll","frames":48,"action":"画一个圈","cue":"跟着圆圈转动身体"},{"id":"no-drop","name":"禁止放置","group":"拖放","role":null,"css":"no-drop","frames":40,"action":"护住草莓","cue":"抱着草莓小心后退"},{"id":"picker","name":"吸取颜色","group":"工具","role":null,"css":"crosshair","frames":44,"action":"试试颜色","cue":"把画笔蘸进莓果红"},{"id":"erase","name":"橡皮擦","group":"工具","role":null,"css":"auto","frames":36,"action":"擦掉痕迹","cue":"抱着橡皮来回擦一擦"}],"reactions":[{"id":"walk","name":"慢移","action":"迈着小碎步","frames":22,"loop":true},{"id":"run","name":"快移","action":"迎风跑起来","frames":14,"loop":true},{"id":"brake","name":"急停","action":"刹住脚步","frames":14,"loop":false},{"id":"joy","name":"轻点","action":"送你一颗心","frames":22,"loop":false},{"id":"shy","name":"连点","action":"捧脸害羞","frames":32,"loop":false},{"id":"nap","name":"休息","action":"安静打盹","frames":72,"loop":true},{"id":"curious","name":"好奇","action":"听到什么了","frames":48,"loop":true},{"id":"dance","name":"开心","action":"踩着节拍跳舞","frames":48,"loop":true},{"id":"inspect","name":"观察","action":"看看雏菊","frames":56,"loop":true},{"id":"sing","name":"唱歌","action":"哼一首小曲","frames":64,"loop":true},{"id":"rise","name":"上移","action":"仰头踮脚","frames":16,"loop":true},{"id":"dive","name":"下移","action":"俯身探路","frames":16,"loop":true},{"id":"climb","name":"斜上","action":"向上扑腾","frames":16,"loop":true},{"id":"glide","name":"斜下","action":"顺风滑翔","frames":16,"loop":true},{"id":"tug","name":"长拖","action":"悬空踢腿","frames":24,"loop":true},{"id":"land","name":"松手","action":"弹一下站稳","frames":16,"loop":false},{"id":"shiver","name":"发抖","action":"冷得直哆嗦","frames":48,"loop":false},{"id":"sneeze","name":"喷嚏","action":"啊嚏一声","frames":40,"loop":false},{"id":"yawn","name":"哈欠","action":"困得打哈欠","frames":48,"loop":false},{"id":"stretch","name":"懒腰","action":"踮脚伸个懒腰","frames":48,"loop":false},{"id":"clap","name":"鼓掌","action":"拍拍小爪子","frames":40,"loop":false},{"id":"laugh","name":"大笑","action":"笑得前仰后合","frames":40,"loop":false},{"id":"surprise","name":"吃惊","action":"吓得跳起来","frames":32,"loop":false},{"id":"idea","name":"灵感","action":"想到好主意","frames":40,"loop":false},{"id":"cry","name":"掉泪","action":"眼泪汪汪","frames":48,"loop":false},{"id":"pout","name":"生气","action":"气得跺跺脚","frames":40,"loop":false},{"id":"sigh","name":"叹气","action":"长长叹口气","frames":40,"loop":false},{"id":"love","name":"飞吻","action":"送出一颗心","frames":40,"loop":false},{"id":"sparkle","name":"星星眼","action":"双眼亮晶晶","frames":40,"loop":false},{"id":"sweep","name":"扫地","action":"打扫小院子","frames":48,"loop":false},{"id":"water","name":"浇水","action":"照顾小花苗","frames":48,"loop":false},{"id":"snack","name":"加餐","action":"偷吃小草莓","frames":40,"loop":false}],"outfits":["berry","daisy","sailor","honey","lilac"]};
/* Small WebGL 2 viewer for Snowberry's embedded GLB files only.
   Each file is a standard glTF scene, with no external textures or code. */
(() => {
  'use strict';
  const app = window.Snowberry;
  const revision=document.documentElement?.dataset?.media;
  app.mediaQuery=revision?'?v='+revision:'';
  const jobs = new Map();
  const ready = new Map();
  const identity = () => new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]);
  // Contact shadows in each accessory's animated coordinates. Caps use
  // radius, centre height and half height. Hair clips use ellipsoid axes
  // and a positive opacity, to avoid a broad hat shadow on one temple.
  const headwear=new Map([
    ['CTRL · strawberry hat',[.557,.196,.234,0]],
    ['CTRL · sailor cap',[.43,.195,.22,0]],
    ['CTRL · honey pin',[.203,.117,.123,.17]],
    ['CTRL · lilac bow',[.311,.129,.142,.14]]
  ]);
  const emotions=new Set(app.reactions.slice(16).map(clip=>clip.id));
  // Upper bounds on the horizontal reach of each animated prop are checked
  // against every pose in tests/check_pose_bounds.js, at all camera angles.
  const framing=Object.freeze({
    center:2.02, edge:4.66, exportZoom:.76, companionPitch:.024,
    width(id) {
      if (emotions.has(id)) return 1.08;
      if (['curious','run','sing','dance','shy','joy','brake'].includes(id)) return 1.13;
      if (['progress','glide','tug','climb','rise','dive','land'].includes(id)) return 1.19;
      if (id==='location'||id==='zoom-in'||id==='zoom-out') return 1.22;
      if (id==='nap'||id==='inspect') return 1.27;
      return 1.32;
    }
  });

  // A script envelope keeps model viewing and GLB downloads available on file://.
  app.modelData = async (name, base64) => {
    const job = jobs.get(name);
    if (!job) return;
    job.received = true;
    try {
      const text = atob(base64);
      const data = new Uint8Array(text.length);
      for (let i=0; i<text.length; i++) data[i]=text.charCodeAt(i);
      const unzip = new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'));
      const buffer = await new Response(unzip).arrayBuffer();
      const scene = parse(buffer, name);
      ready.set(name,scene);
      // Keep only the last two GLBs in memory during quick outfit changes.
      if (ready.size>2) ready.delete(ready.keys().next().value);
      job.resolve(scene);
    } catch (e) { job.reject(e); }
  };
  function load(name) {
    if (!app.outfits.includes(name)) return Promise.reject(new Error('Unknown outfit'));
    if (ready.has(name)) {
      const scene=ready.get(name);
      ready.delete(name);
      ready.set(name,scene);
      return Promise.resolve(scene);
    }
    if (jobs.has(name)) return jobs.get(name).promise;
    const source = document.createElement('script');
    const job = {};
    job.promise = new Promise((resolve,reject) => {
      job.resolve=resolve;
      job.reject=reject;
    }).finally(() => {
      source.remove();
      jobs.delete(name);
    });
    jobs.set(name,job);
    if (app.scenes && app.scenes[name]) {
      app.modelData(name,app.scenes[name]);
    } else {
      source.src='media/'+name+'/scene.js'+app.mediaQuery;
      source.onerror=() => job.reject(new Error('Missing GLB'));
      source.onload=() => { if (!job.received) job.reject(new Error('Empty GLB')); };
      document.head.appendChild(source);
    }
    return job.promise;
  }

  function parse(bytes, outfit) {
    const view=new DataView(bytes);
    const get=pos => view.getUint32(pos,true);
    const packed=get(0)===0x32314253; // SB12, see src/scene_packet.py
    if ((!packed && get(0)!==0x46546c67) || get(4)!==2 || get(8)!==bytes.byteLength || get(16)!==0x4e4f534a)
      throw new Error('Invalid scene');
    const len=get(12);
    const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,len)));
    if (doc.extras.outfit!==outfit || len%4 || get(20+len)!==bytes.byteLength-28-len ||
        get(24+len)!==0x004e4942 || doc.animations.length!==app.states.length+app.reactions.length)
      throw new Error('Unexpected clip set');
    const binary=new Uint8Array(bytes,28+len);
    if (packed) {
      // Restore the original bytes, including the GLB used by the download
      // button. The last incomplete row was stored verbatim.
      const count=binary.length-binary.length%12, planes=binary.slice(0,count);
      let k=0;
      for (let lane=0; lane<12; lane++) {
        let value=0;
        for (let j=lane; j<count; j+=12) {
          value=(value+planes[k++])&255;
          binary[j]=value;
        }
      }
      view.setUint32(0,0x46546c67,true);
    }
    const arrays={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array};
    const counts={SCALAR:1,VEC3:3,VEC4:4,MAT4:16};
    const records=doc.accessors.map(a => {
      const v=doc.bufferViews[a.bufferView];
      const start=(v.byteOffset||0)+(a.byteOffset||0);
      const size=counts[a.type];
      const data=new arrays[a.componentType](bytes, binary.byteOffset+start, a.count*size);
      return { data, size, start, type:a.componentType, count:a.count, normalized:!!a.normalized };
    });
    const nodes=doc.nodes.map(n => ({
      name:n.name, mesh:n.mesh, skin:n.skin, children:n.children||[], parent:null,
      translation:n.translation||[0,0,0], rotation:n.rotation||[0,0,0,1],
      scale:n.scale||[1,1,1], local:identity(), world:identity()
    }));
    const order=[];
    function visit(i,parent) {
      const n=nodes[i];
      n.parent=parent;
      order.push(n);
      for (const j of n.children) visit(j,n);
    }
    for (const i of doc.scenes[0].nodes) visit(i,null);
    const clips=new Map();
    for (const anim of doc.animations) {
      const tracks=anim.channels.map(c => {
        const sampler=anim.samplers[c.sampler];
        const input=records[sampler.input].data;
        const out=records[sampler.output];
        const count=anim.extras.frames;
        const frames=[];
        let k=0,previous=-1,pose;
        // The extra terminal sample closes loops, or holds the last pose of
        // a one-shot. The exporter only prunes keys in constant intervals.
        for (let j=0; j<=count; j++) {
          while (k+1<input.length && input[k+1]<=j/20+.00001) k++;
          // Pruned holds can reuse one read-only view for many frames.
          if (k!==previous) pose=out.data.subarray(k*out.size,(k+1)*out.size);
          previous=k;
          frames.push(pose);
        }
        return { node:nodes[c.target.node], key:c.target.path, frames,
          step:sampler.interpolation==='STEP', sample:new Float32Array(out.size) };
      });
      clips.set(anim.name,{tracks,count:anim.extras.frames});
    }
    const skin = doc.skins[0];
    const inverse = records[skin.inverseBindMatrices].data;
    const palette = new Float32Array(16*3);
    const skinParts=skin.joints.map((id,i) => ({
      node:nodes[id], bind:inverse.subarray(i*16,i*16+16), dest:palette.subarray(i*16,i*16+16)
    }));
    let last=null;
    function update(id, frame, layer) {
      const clip=clips.get(id);
      if (last!==clip || layer) {
        for (let i=0; i<nodes.length; i++) {
          const init=doc.nodes[i], node=nodes[i];
          if (init.translation) node.translation=init.translation;
          if (init.rotation) node.rotation=init.rotation;
          if (init.scale) node.scale=init.scale;
        }
        // A live pass may override channels absent from this clip.
        last=layer ? null : clip;
      }
      if (clip) {
        const t=frame%clip.count, i=Math.floor(t), u=t-i;
        for (const track of clip.tracks) {
          const a=track.frames[i], b=track.frames[i+1];
          track.node[track.key]=!u || track.step || a.byteOffset===b.byteOffset
            ? a : between(track.sample,a,b,u);
        }
      }
      if (layer) layer(between);
      for (const n of order) {
        compose(n.local,n.translation,n.rotation,n.scale);
        if (n.parent) multiply(n.world,n.parent.world,n.local);
        else n.world.set(n.local);
        n.hidden = !!n.parent?.hidden || n.scale[0]<.0001;
      }
      for (const p of skinParts) multiply(p.dest,p.node.world,p.bind);
    }
    return { bytes, outfit, doc, binary, records, order, clips, update, palette };
  }

  // glTF LINEAR means straight translation / scale and shortest-arc
  // quaternion interpolation. Keep the original key arrays immutable.
  function between(out,a,b,u) {
    if (out.length===3) {
      for (let i=0;i<3;i++) out[i]=a[i]+(b[i]-a[i])*u;
      return out;
    }
    const dot=a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3];
    const sign=dot<0?-1:1;
    let x=1-u, y=u;
    if (Math.abs(dot)<.9995) {
      const arc=Math.acos(Math.abs(dot)), k=1/Math.sin(arc);
      x=Math.sin(x*arc)*k;
      y=Math.sin(y*arc)*k;
    }
    let norm=0;
    for (let i=0;i<4;i++) {
      out[i]=x*a[i]+y*sign*b[i];
      norm+=out[i]*out[i];
    }
    const inv=1/Math.sqrt(norm);
    for (let i=0;i<4;i++) out[i]*=inv;
    return out;
  }

  function multiply(out,a,b) {
    for (let offset=0; offset<16; offset+=4) {
      const x=b[offset], y=b[offset+1], z=b[offset+2], t=b[offset+3];
      for (let i=0; i<4; i++) out[i+offset]=a[i]*x+a[i+4]*y+a[i+8]*z+a[i+12]*t;
    }
  }
  function compose(out,v,q,s) {
    const [x,y,z,w]=q;
    const xx=2*x*x, yy=2*y*y, zz=2*z*z;
    out[0]=(1-yy-zz)*s[0]; out[1]=2*(x*y+z*w)*s[0]; out[2]=2*(x*z-y*w)*s[0];
    out[4]=2*(x*y-z*w)*s[1]; out[5]=(1-xx-zz)*s[1]; out[6]=2*(y*z+x*w)*s[1];
    out[8]=2*(x*z+y*w)*s[2]; out[9]=2*(y*z-x*w)*s[2]; out[10]=(1-xx-yy)*s[2];
    out[12]=v[0]; out[13]=v[1]; out[14]=v[2];
  }

  const vertex = `#version 300 es
    layout(location=0) in vec3 pos;
    layout(location=1) in vec3 nrm;
    layout(location=2) in vec4 pigment;
    layout(location=3) in vec4 joints;
    layout(location=4) in vec4 weights;
    layout(location=5) in vec3 lidPitch;
    uniform mat4 world, bones[3], head, coat, hat, earL, earR;
    uniform bool hasHat;
    uniform int kind;
    uniform mat3 camera;
    uniform vec3 lens;
    uniform float perspective;
    uniform bool skin, garment;
    out vec3 normal, albedo, uvw, jawSpace, coatSpace, hatSpace;
    out float height, skySide, earContact, tiltHead;
    void main() {
      mat4 transform = world;
      if (skin) {
        transform = bones[int(joints.x)]*weights.x+bones[int(joints.y)]*weights.y
                  + bones[int(joints.z)]*weights.z;
      }
      vec3 at=pos;
      // At steep head angles the painted rings would skew in opposite
      // directions. Glide the outer corners along the actual eye bed.
      tiltHead=normalize(camera*head[2].xyz).z;
      if (lidPitch.x!=0.) {
        float tilt=clamp(tiltHead*2.44,-1.,1.);
        at.z+=tilt*lidPitch.x;
        at.y+=tilt*(lidPitch.y+tilt*lidPitch.z);
      }
      vec3 p=(transform*vec4(at,1.)).xyz;
      // Local coordinates keep soft contact attached to the head, collar
      // and hat through turns and non-uniform squashes.
      jawSpace=garment ? (inverse(head)*vec4(p,1.)).xyz : vec3(0.);
      bool velvet=kind==2 || kind>=6;
      coatSpace=velvet ? (inverse(coat)*vec4(p,1.)).xyz : vec3(0.);
      hatSpace=hasHat && velvet ? (inverse(hat)*vec4(p,1.)).xyz : vec3(0.,0.,2.);
      normal=normalize(camera*transpose(inverse(mat3(transform)))*nrm);
      albedo=pigment.rgb;
      uvw=(kind==1 || kind==5) ? (inverse(head)*vec4(p,1.)).xyz : pos;
      height=p.y;
      // A broad side light catches the whole cheek, not just the normal
      // of the small muzzle. Its direction is fixed in camera space.
      skySide=0.;
      earContact=0.;
      if (kind==1 || kind==5 || kind==6) {
        skySide=(camera*mat3(head)*uvw).x;
        if (kind==6 && pos.z>.20) {
          // Approximate the ear with an ellipsoid in its own moving
          // frame. Bake the soft occlusion into the interpolated light.
          mat4 ear=pos.x<0. ? earL : earR;
          vec3 local=(inverse(ear)*vec4(p,1.)).xyz;
          float d=length((local-vec3(0.,-.077,.012))/vec3(.408,.408,.181));
          earContact=1.-smoothstep(.89,1.53,d);
        }
      }
      vec3 pt=camera*(p-vec3(0.,lens.z,0.));
      vec3 center=camera*(head[3].xyz-vec3(0.,lens.z,0.));
      // Optional perspective about the head pivot keeps the reference
      // camera registered through a nod. A zero lens stays orthographic.
      float w=1.-(pt.z-center.z)*perspective;
      gl_Position=vec4((pt.xy+(w-1.)*center.xy)*lens.xy,-pt.z*.156,w);
    }`;
  const fragment = `#version 300 es
    precision highp float;
    uniform highp int kind;
    uniform highp sampler3D fleece;
    uniform bool garment, clay, embroidery;
    uniform vec4 capSize;
    in vec3 albedo, normal, uvw, jawSpace, coatSpace, hatSpace;
    in float height, skySide, earContact, tiltHead;
    out vec4 color;
    vec3 srgb(vec3 c) {
      c=max(vec3(0),c);
      return mix(12.92*c,1.055*pow(c,vec3(.416667))-.055,step(.0031308,c));
    }
    // A broad area source softens the terminator on the convex cheeks.
    float diffuse(float x) { return .5*(x+sqrt(x*x+.089)); }
    float collarLight(vec3 q) {
      // Approximate the six lower rings of art/face.py in terms of r².
      // The muzzle extends forward. The back of the head is shallower.
      float y=(q.y+.118*exp(-4.7*q.x*q.x)*smoothstep(0.,.4,-q.y))/(q.y<0.?.894:.856);
      float r2=q.x*q.x+y*y;
      float underside=-.974+r2*(.1923+r2*(.0394+.1157*r2));
      return mix(.58,1.,smoothstep(-.054,.219,underside-q.z));
    }
    // A matching soft shadow on the lower jaw, paws and belly.
    // The hem is a rounded truncated cone with an elliptical section.
    float coatLight(vec3 p) {
      float r=length(p.xy*vec2(1.,1./.846));
      float z=clamp((p.z+.56)/.79,0.,1.);
      float side=r-(.932-.176*z*z);
      float cap=max(p.z-.223,-.557-p.z);
      float d=length(max(vec2(side,cap),vec2(0.)));
      return mix(.74,1.,smoothstep(-.033,.191,d));
    }
    float hatLight(vec3 p) {
      if (capSize.w>0.) {
        float r=length(p/capSize.xyz);
        return mix(1.-capSize.w,1.,smoothstep(.57,1.54,r));
      }
      float rim=max(length(p.xy)-capSize.x,abs(p.z-capSize.y)-capSize.z);
      return mix(.72,1.,smoothstep(-.031,.183,rim));
    }
    void main() {
      vec3 n=normalize(normal);
      vec3 c=albedo;
      if (clay) {
        // Raking light reveals the contours independently of the paint.
        float key=max(0.,dot(n,normalize(vec3(-.61,.68,.40))));
        float rim=1.-max(0.,n.z);
        c=vec3(.985,.936,.875)*(.147+.52*key+.114*max(0.,n.z)+.064*rim*rim);
        if (kind==2 || kind>=6) {
          c*=coatLight(coatSpace)*hatLight(hatSpace);
        }
      } else if (kind!=1) {
        vec3 light=normalize(vec3(.44,.76,.52));
        vec3 key=vec3(.352,.371,.404)*diffuse(dot(n,light));
        vec3 fill=vec3(.246,.19,.149)*diffuse(dot(n,normalize(vec3(-.7,.54,.8))));
        vec3 bounce=vec3(.154,.099,.094)*max(0.,-n.y);
        vec3 rim=vec3(.235,.206,.195)*max(0.,dot(n,normalize(vec3(.2,1.,-.7))));
        c*=vec3(.644,.62,.63)+key+fill+bounce+rim;
        if (kind==2 || kind>=5) {
          // Let the white fleece turn away from the light before lifting
          // just the tips along the silhouette.
          c=albedo*(vec3(.428,.422,.445)+key*1.06+fill*.92+.52*bounce+1.38*rim);
          c*=.948+.052*smoothstep(.1,1.7,height);
          float edge=1.-abs(n.z);
          c+=.092*vec3(1.,.924,.84)*edge*edge;
          // Two scales of local, filtered nap. They travel with the fur
          // and average to a solid tone at cursor scale.
          float down=texture(fleece,uvw*vec3(1.86,1.86,1.59)).r-.5;
          float tip=texture(fleece,uvw.zxy*vec3(3.34,3.88,3.88)).r-.5;
          c*=1.+(.159*down+.206*tip)*(kind==2 ? .84 : 1.);
          if (kind==2 || kind>=6) {
            // Let the cast shadow move with the cap.
            c*=coatLight(coatSpace)*hatLight(hatSpace);
          }
          if (kind==2) {
            // Keep the feet readable on the shaded side, particularly at 48 pt.
            float ground=1.-smoothstep(.16,.83,height);
            c+=albedo*(.188*ground+vec3(.069,.046,.035));
            // Follow the dye rather than world height to keep moving paws
            // and the feet the same mint colour when she jumps.
            float mint=smoothstep(.096,.277,albedo.g-albedo.r);
            c+=albedo*mint*vec3(.326,.218,.216);
            float belly=smoothstep(.21,.49,height)*(1.-smoothstep(.53,.85,height));
            c+=vec3(.18,.105,.105)*belly*(1.-mint);
            c+=vec3(.125,.08,.08)*belly*(.5+.5*n.x)*(1.-mint);
          }
          if (kind==5 || kind==6) {
            float peach=smoothstep(.12,.45,albedo.r-albedo.g);
            float forward=smoothstep(.12,.7,-uvw.y);
            float low=smoothstep(.3,.92,-uvw.z);
            float upper=smoothstep(-.38,.63,uvw.z);
            float floorLight=smoothstep(.54,.96,-n.y);
            float dip=smoothstep(.05,.51,tiltHead);
            float pin=smoothstep(.36,.90,n.y);
            // A broad area light travels over both round cheeks. The wide
            // softbox catches the temple while the muzzle receives sky fill.
            float key=smoothstep(-.44,.54,n.y+.13*n.x);
            float fill=smoothstep(-.21,.64,n.y-.59*n.x);
            float lit=.28*fill+.72*key;
            float turn=smoothstep(.18,.84,-n.y)*(1.-.88*floorLight);
            float rim=1.-smoothstep(.025,.60,abs(n.z));
            float under=1.-smoothstep(-.48,.55,n.y-.36*n.x);
            vec3 base=mix(vec3(.76,.689,.688),vec3(.984,.94,.923),lit);
            base+=vec3(.136,.106,.097)*smoothstep(-.53,.77,.65*skySide+.35*n.x);
            base+=vec3(.047,.046,.018)*smoothstep(.03,.7,-n.x)*forward;
            base+=vec3(.062,.054,.047)*forward*(1.-dip);
            base+=vec3(.071,.084,.074)*smoothstep(-.05,.66,-n.x)*(1.-dip);
            base-=vec3(.04,.074,.061)*turn*(.43+.57*forward);
            base+=vec3(.021,.021,.021)*floorLight*low;
            base+=vec3(.076,.094,.079)*pin+vec3(.085,.072,.069)*rim;
            base-=vec3(.191,.224,.201)*dip*under*forward;
            base+=vec3(.111,.155,.115)*smoothstep(-.28,.52,-n.x)*dip;
            base-=vec3(.131,.172,.166)*dip*forward*(1.-pin);
            base+=vec3(.040,.075,.053)*upper*(1.-dip);
            // Soft window fill across the cheeks and the base of the ear.
            float beam=smoothstep(-.71,.66,.64*skySide+.36*n.x);
            base=mix(base,vec3(.891,.694,.724)+beam*vec3(.244,.487,.443),
                     (1.-dip)*(.399-.036*forward));
            float underEye=length((vec2(abs(uvw.x),uvw.z)-vec2(.75,-.257))/vec2(.42,.3));
            base+=vec3(.027,-.011,-.008)*exp(-underEye*underEye)*forward;
            vec3 blush=mix(vec3(.864,.919,.949),vec3(1.025,1.056,1.026),lit);
            blush*=1.-vec3(.271,.461,.47)*dip*under;
            blush+=vec3(.055,.08,.114)*floorLight;
            c=albedo*mix(base,blush,peach);
            // Soft contact under the projecting muzzle, before ground fill.
            float shade=smoothstep(.08,.54,-n.y)*(1.-smoothstep(.58,.95,-n.y));
            float cheek=smoothstep(.34,.79,-uvw.z);
            float lip=peach*smoothstep(.09,.42,-uvw.z);
            c*=1.-vec3(.103,.13,.122)*shade*(lip+.16*cheek)*(.41+.59*dip);
            c+=vec3(.029,.037,.016)*peach*floorLight;
            c-=vec3(.038,.071,.058)*forward*floorLight*low*(1.-peach);
            c+=vec3(.018,.003,.0)*forward;
            c+=vec3(.034,.051,.033)*smoothstep(.24,.91,-n.x);
            c-=vec3(.031,.028,.021)*smoothstep(.45,.92,n.x)*forward;
            c*=1.+(.158*down+.152*tip);
            c*=1.-vec3(.154,.182,.163)*earContact;
          }
          if (kind==7) {
            // Warm the lining without tinting the cream rim.
            float pink=smoothstep(.15,.50,albedo.r-albedo.g);
            // The front and back of an ear share the same radial coordinates.
            // Keep the bowl's shadow inside the lining as the ear turns.
            float cavity=pink*smoothstep(-.02,.035,uvw.z)
                         *(1.-smoothstep(.218,.302,length(uvw.xy)));
            c+=albedo*vec3(.312,.269,.275)*(1.-pink);
            c+=vec3(.036,.044,.042)*smoothstep(.66,1.,n.y)*(1.-pink);
            // A narrow shadow beneath the rim leaves the centre luminous.
            float inset=smoothstep(.151,.272,length(uvw.xy));
            c*=1.-.44*cavity*inset*smoothstep(-.112,.183,uvw.y);
            c.r=mix(c.r,1.,.568*pink);
            c.gb*=1.+pink*(.058-.151*smoothstep(-.03,.17,-uvw.y));
            c+=vec3(.19,.106,.226)*cavity*(1.-.91*inset);
            float fold=smoothstep(.11,.291,length(uvw.xy))*smoothstep(-.168,.18,uvw.y);
            c*=1.-.271*pink*fold;
            c*=vec3(.88,.854,.836)+vec3(.064,.079,.082)*smoothstep(-.61,.71,n.x);
            float lip=length(uvw.xy);
            float root=smoothstep(.078,.31,-uvw.y);
            c+=vec3(.012,.011,.009)*root*(1.-pink);
            c*=1.-.178*smoothstep(.159,.249,lip)*(1.-smoothstep(.276,.323,lip))*pink;
          }
          vec3 high=max(vec3(0.),c-.85);
          c-=.75*high*high/(high+.247);
          // Preserve the plum eyelashes. Shade the peach or mint paint
          // around them, including the feathered white borders.
          if (kind==5) {
            float coverage=.68*smoothstep(.18,.54,albedo.r)+.32*smoothstep(.1,.26,albedo.g);
            c=mix(albedo,c,coverage);
            // Tint the mint centres only after feathering into the fleece.
            float mint=smoothstep(.18,.41,albedo.g-albedo.r);
            float fiber=texture(fleece,uvw*vec3(2.31,1.91,1.44)).r-.5;
            c=mix(c,albedo*.957,mint*.45);
            c*=1.-.171*mint*smoothstep(.13,.48,tiltHead);
            c=mix(c,vec3(.835,.786,.74),max(0.,fiber)*mint*.46);
            c*=1.+.213*fiber*mint;
          }
        }
        if (kind==0 || kind==3) {
          float cotton=texture(fleece,uvw*2.11).r-.5;
          c*=.964+.19*cotton;
          c*=.847+.153*smoothstep(-.62,.46,n.y+.22*n.x);
          // Continue the key light across the knitted red sweater.
          if (kind==3) c*=mix(vec3(.572,.451,.482),vec3(1.262,1.243,1.312),
                              smoothstep(-.68,.72,n.x));
          c+=.028*vec3(1.,.814,.756)*pow(max(0.,dot(n,normalize(light+vec3(0.,0.,1.)))),12.);
        }
        if (kind==3) {
          float wale=atan(uvw.x,uvw.y)*79.;
          float col=cos(wale);
          float row=144.*uvw.z+.83*col;
          c*=1.+(.066*cos(row)+.042*col)*(1.-smoothstep(1.,3.2,fwidth(row)+fwidth(wale)));
        }
        if (embroidery) {
          float phase=281.*uvw.z-76.*uvw.x;
          float sheen=.5+.5*cos(phase);
          float strength=1.-smoothstep(1.95,4.,fwidth(phase));
          c*=1.+(.45*sheen-.212)*strength;
        }
        if (kind==4) {
          float spec=pow(max(0.,dot(n,normalize(light+vec3(0,0,1)))),38.);
          c+=vec3(.33,.27,.22)*spec;
        }
      }
      if (kind==1 && !clay) {
        float wash=texture(fleece,uvw*2.72).r-.5;
        c*=.917+.21*wash+.074*smoothstep(-.5,.83,skySide+.13*n.x);
        c*=1.-.121*smoothstep(.08,.47,tiltHead);
        c*=1.-vec3(.085,.105,.104)*smoothstep(.14,.62,-n.y+.12*n.x);
      }
      if (garment) c*=collarLight(jawSpace);
      color=vec4(srgb(c),1.);
    }`;

  // A tile of short, soft fibres. Trilinear filtering in 3D avoids
  // texture seams and the mip levels suppress shimmer when turning.
  function createFleece(gl) {
    const size=32, data=new Uint8Array(size**3);
    let state=0x76ac5321;
    for (let i=0;i<data.length;i++) {
      state^=state<<13; state^=state>>>17; state^=state<<5;
      data[i]=state>>>24;
    }
    gl.bindTexture(gl.TEXTURE_3D,gl.createTexture());
    gl.texImage3D(gl.TEXTURE_3D,0,gl.R8,size,size,size,0,gl.RED,gl.UNSIGNED_BYTE,data);
    gl.texParameteri(gl.TEXTURE_3D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
    gl.generateMipmap(gl.TEXTURE_3D);
  }
  // A soft boundary where ink meets short fur. The 192 px companion and
  // smaller canvases keep their native samples, without a second pass.
  function makeLens(gl,compile) {
    const process=gl.createProgram();
    const vs=compile(gl.VERTEX_SHADER,`#version 300 es
      out vec2 uv;
      void main() {
        uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
        gl_Position=vec4(uv*2.-1.,0.,1.);
      }`);
    const fs=compile(gl.FRAGMENT_SHADER,`#version 300 es
      precision highp float;
      in vec2 uv;
      uniform vec2 delta;
      uniform sampler2D scene;
      out vec4 color;
      void main() {
        vec2 u=vec2(.925,.38)*delta, v=vec2(-.38,.925)*delta;
        vec4 base=texture(scene,uv);
        vec4 soft=.25*base+.125*(texture(scene,uv+u)+texture(scene,uv-u)
                       +texture(scene,uv+v)+texture(scene,uv-v))
               +.0625*(texture(scene,uv+u+v)+texture(scene,uv-u-v)
                       +texture(scene,uv+u-v)+texture(scene,uv-u+v));
        // Preserve the fleece and the outer silhouette. Let dark, fine
        // painted features pick up a little colour from their neighbours.
        float weight=.487+.462*(1.-smoothstep(.22,.94,soft.g));
        color=mix(base,soft,weight);
      }`);
    gl.attachShader(process,vs);
    gl.attachShader(process,fs);
    gl.linkProgram(process);
    gl.deleteShader(vs);
    gl.deleteShader(fs);
    if (!gl.getProgramParameter(process,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(process));
    const delta=gl.getUniformLocation(process,'delta');
    const copy=gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D,copy);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    let w=0,h=0;
    function finish(width,height,radius) {
      gl.bindTexture(gl.TEXTURE_2D,copy);
      if (w!==width || h!==height) {
        w=width; h=height;
        gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
      }
      gl.copyTexSubImage2D(gl.TEXTURE_2D,0,0,0,0,0,w,h);
      gl.useProgram(process);
      gl.uniform2f(delta,radius/w,radius/h);
      gl.disable(gl.DEPTH_TEST);
      gl.drawArrays(gl.TRIANGLES,0,3);
      gl.enable(gl.DEPTH_TEST);
    }
    function release() {
      gl.deleteTexture(copy);
      gl.deleteProgram(process);
    }
    return {finish,release};
  }
  function viewer(canvas) {
    let lens=null;
    const gl=canvas.getContext('webgl2',{antialias:true,alpha:true,stencil:true,preserveDrawingBuffer:true});
    if (!gl) throw new Error('WebGL 2');
    function compile(type,text) {
      const handle=gl.createShader(type);
      gl.shaderSource(handle,text);
      gl.compileShader(handle);
      if (!gl.getShaderParameter(handle,gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(handle));
      return handle;
    }
    const mask=gl.getContextAttributes()?.stencil;
    const program=gl.createProgram();
    gl.attachShader(program,compile(gl.VERTEX_SHADER,vertex));
    gl.attachShader(program,compile(gl.FRAGMENT_SHADER,fragment));
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);
    createFleece(gl);
    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LEQUAL);
    const uni=Object.fromEntries(['world','bones[0]','skin','lens','perspective','camera','kind','head','coat','garment','embroidery','hasHat','hat','capSize','clay','earL','earR']
        .map(k=>[k,gl.getUniformLocation(program,k)]));
    // Five GLB materials with separate shading for the face, paint and ears.
    const kinds=['Cotton','Ink','Velvet','Knit','Polish'];
    const channels=['POSITION','NORMAL','COLOR_0','JOINTS_0','WEIGHTS_0','_LID_PITCH'];
    let model=null, head=null, earL=null, earR=null, coat=null, hat=null, vbo=null, ebo=null, commands=[];
    // A GLB interleaves geometry with the tracks for every gesture. WebGL
    // requires separate vertex and index buffers, but neither needs the
    // animation data. Pack each accessor once, leaving the GLB untouched.
    function uploadParts(target,ids) {
      const offsets=new Map();
      let bytes=0;
      for (const id of new Set(ids)) {
        offsets.set(id,bytes);
        bytes=(bytes+model.records[id].data.byteLength+3)&~3;
      }
      const packed=new Uint8Array(bytes);
      for (const [id,offset] of offsets) {
        const {start,data}=model.records[id];
        packed.set(model.binary.subarray(start,start+data.byteLength),offset);
      }
      gl.bufferData(target,packed,gl.STATIC_DRAW);
      return offsets;
    }
    function release() {
      if (lens) {
        lens.release(); lens=null;
      }
      for (const c of commands) gl.deleteVertexArray(c.vao);
      if (vbo) gl.deleteBuffer(vbo);
      if (ebo) gl.deleteBuffer(ebo);
      model=null;
      head=earL=earR=coat=hat=null;
      commands=[];
    }
    function upload(data) {
      if (model===data) return;
      release();
      model=data;
      head=data.order.find(node=>node.name==='CTRL · head');
      earL=data.order.find(node=>node.name==='CTRL · ear L');
      earR=data.order.find(node=>node.name==='CTRL · ear R');
      coat=data.order.find(node=>node.name==='CTRL · hem');
      hat=data.order.find(node=>headwear.has(node.name));
      gl.uniform1i(uni.hasHat,hat?1:0);
      gl.uniform4fv(uni.capSize,hat?headwear.get(hat.name):[0,0,0,0]);
      const parts=data.doc.meshes.flatMap(mesh=>mesh.primitives);
      vbo=gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER,vbo);
      const vertices=uploadParts(gl.ARRAY_BUFFER,parts.flatMap(p=>Object.values(p.attributes)));
      ebo=gl.createBuffer();
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ebo);
      const triangles=uploadParts(gl.ELEMENT_ARRAY_BUFFER,parts.map(p=>p.indices));
      for (const node of model.order) {
        if (node.mesh===undefined) continue;
        for (const primitive of model.doc.meshes[node.mesh].primitives) {
          const vao=gl.createVertexArray();
          gl.bindVertexArray(vao);
          gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ebo);
          for (const [key,idx] of Object.entries(primitive.attributes)) {
            const loc=channels.indexOf(key);
            const r=model.records[idx];
            gl.enableVertexAttribArray(loc);
            gl.vertexAttribPointer(loc,r.size,r.type,r.normalized,0,vertices.get(idx));
          }
          let kind=kinds.indexOf(model.doc.materials[primitive.material].name);
          // Paint that feathers into the fleece should share its texture space.
          if (kind===1 && /^CTRL · (brow|blush|sleeping eye)/.test(node.name)) kind=5;
          // Keep the face and ear lining separate from the body fleece.
          if (kind===2 && node===head) kind=6;
          if (kind===2 && node.name.startsWith('CTRL · ear ')) kind=7;
          const garment=!!head && /^CTRL · (hem|collar|shoulder)/.test(node.name);
          // The head precedes its painted children in scene order. At a
          // grazing angle, ink raised above the fleece can project past it.
          // The blush, angry eyes and starry eyes include several materials.
          // Mask their highlights too, and suppress them all in clay mode.
          const paint=(kind===1 || kind===5 || /^CTRL · (blush|scowl|starlight)/.test(node.name)) && head &&
            (node.parent===head || node.parent?.parent===head);
          const stencil=node===head?1:paint?2:0;
          const embroidery=kind===0 && data.outfit==='daisy' && node.name==='CTRL · collar';
          commands.push({vao,node,kind,garment,embroidery,stencil,index:model.records[primitive.indices],
                         offset:triangles.get(primitive.indices)});
        }
      }
      gl.bindVertexArray(null);
    }
    function draw(id,frame,yaw=0,pitch=.069,zoom=1,clay=false,layer,perspective=0) {
      if (!model) return;
      model.update(id,frame,layer);
      const w=canvas.width, h=canvas.height;
      const cw=Math.cos(yaw), sw=Math.sin(yaw), cu=Math.cos(pitch), su=Math.sin(pitch);
      gl.viewport(0,0,w,h);
      gl.clearColor(0,0,0,0);
      gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT|gl.STENCIL_BUFFER_BIT);
      const mat=new Float32Array([cw,su*sw,-cu*sw,0,cu,su,sw,-su*cw,cu*cw]);
      gl.uniformMatrix3fv(uni.camera,false,mat);
      gl.uniform1i(uni.clay,clay?1:0);
      gl.uniform1f(uni.perspective,perspective/.976);
      const k=zoom*2/framing.edge;
      gl.uniform3f(uni.lens,k*h/w,k,framing.center+.49*Math.max(0,Math.min(1,zoom-1)));
      gl.uniformMatrix4fv(uni['bones[0]'],false,model.palette);
      if (head) gl.uniformMatrix4fv(uni.head,false,head.world);
      if (earL) gl.uniformMatrix4fv(uni.earL,false,earL.world);
      if (earR) gl.uniformMatrix4fv(uni.earR,false,earR.world);
      if (coat) gl.uniformMatrix4fv(uni.coat,false,coat.world);
      if (hat) gl.uniformMatrix4fv(uni.hat,false,hat.world);
      let garment=null, embroidery=null, stencil=0;
      for (const c of commands) {
        if (c.node.hidden || (clay && c.stencil===2)) continue;
        if (mask && stencil!==c.stencil) {
          stencil=c.stencil;
          if (stencil) {
            gl.enable(gl.STENCIL_TEST);
            // Write only visible head samples. Keep antialiasing at the rim.
            gl.stencilFunc(stencil===1?gl.ALWAYS:gl.EQUAL,1,0xff);
            gl.stencilOp(gl.KEEP,gl.KEEP,stencil===1?gl.REPLACE:gl.KEEP);
          } else gl.disable(gl.STENCIL_TEST);
        }
        if (garment!==c.garment) {
          garment=c.garment;
          gl.uniform1i(uni.garment,garment?1:0);
        }
        if (embroidery!==c.embroidery) {
          embroidery=c.embroidery;
          gl.uniform1i(uni.embroidery,embroidery?1:0);
        }
        gl.uniformMatrix4fv(uni.world,false,c.node.world);
        gl.uniform1i(uni.skin,c.node.skin===undefined?0:1);
        gl.uniform1i(uni.kind,c.kind);
        gl.bindVertexArray(c.vao);
        gl.drawElements(gl.TRIANGLES,c.index.count,c.index.type,c.offset);
      }
      if (stencil) gl.disable(gl.STENCIL_TEST);
      gl.bindVertexArray(null);
      const diameter=2.184*h*zoom/framing.edge;
      if (!clay && h>224 && diameter>106) {
        if (!lens) lens=makeLens(gl,compile);
        lens.finish(w,h,Math.min(3.05,.00411*diameter));
        gl.useProgram(program);
      }
    }
    return {upload,draw,release};
  }
  app.geometry={load,viewer,framing};
})();

/* Real-time companion. This pass runs on the local rig, before skinning.
   Input velocities are screen points per second, with positive Y down.
   It never touches the cursor hotspot, the GLB or its sampled key arrays. */
(() => {
  'use strict';
  const app=window.Snowberry;
  const walking=new Set(['walk','run','climb','glide','rise','dive']);
  const pi=Math.PI;
  const limit=(x,lo=-1,hi=1)=>Math.max(lo,Math.min(hi,x));
  function ramp(x,a,b) {
    const u=limit((x-a)/(b-a),0,1);
    return u*u*(3-2*u);
  }
  // Analytic spring. Head, trunk and suspended feet have different response
  // times, even when several input events arrive in one display interval.
  function spring() {
    let x=0,v=0;
    return (target,dt,w,ratio=1)=>{
      if (dt===null) { x=target; v=0; return x; }
      if (dt===0) return x;
      const a=ratio*w, b=w*Math.sqrt(1-ratio*ratio), d=x-target;
      const e=Math.exp(-a*dt), c=Math.cos(b*dt), s=b?Math.sin(b*dt)/b:dt;
      x=target+e*(d*c+(v+a*d)*s);
      v=e*(v*c-(a*v+w*w*d)*s);
      return x;
    };
  }
  function rotate(q,axis,angle) {
    const [x,y,z,w]=q,c=Math.cos(angle/2),s=Math.sin(angle/2);
    if (!axis) return [c*x+s*w,c*y-s*z,c*z+s*y,c*w-s*x];
    if (axis===1) return [c*x+s*z,c*y+s*w,c*z-s*x,c*w-s*y];
    return [c*x-s*y,c*y+s*x,c*z+s*w,c*w-s*z];
  }
  function pivot(q) {
    // Same neck socket as art/rig.py. Never swing the head off the collar.
    const [x,y,z,w]=q;
    return [1.406*(x*z+w*y),1.406*(y*z-w*x),.703*(1-2*(x*x+y*y))];
  }
  const visible=[1,1,1], hidden=[.00001,.00001,.00001];
  function motionPlayer(scene) {
    const table=new Map(scene.order.map(n=>[n.name,n]));
    const node=key=>table.get('CTRL · '+key);
    const root=table.get('雪美 · Flurry'),hips=node('hips'),head=node('head');
    const ears=[node('ear L'),node('ear R')];
    const sides=['','.001'];
    const lids=['open eye','laughing eye','lowered eyelid','sleeping eye','startled eye','squeezed eye','worried eye'];
    function eyes(kind) {
      for (const suffix of sides) {
        for (const key of lids) node(key+suffix).scale=kind===key?visible:hidden;
      }
    }
    // Only continuous controls take part in anatomical transitions. Different
    // eyelid and lip meshes are mutually exclusive. A prop grows at its own
    // anchor, never travelling through the face from its hidden storage point.
    const joints=scene.order.filter(n=>n===root ||
      /^CTRL · (hips|neck|head|hem|collar|ear |shoulder |foot |brow|glance|calyx|strawberry hat|sailor cap|honey pin|lilac bow)/.test(n.name));
    const bank=[];
    for (const joint of joints) {
      for (const key of ['translation','rotation','scale']) {
        if ((key==='scale' && joint.name.includes('glance')) ||
            (key==='translation' && joint===head)) continue;
        const buf=()=>new Float32Array(key==='rotation'?4:3);
        bank.push({joint,key,old:buf(),from:buf(),current:buf()});
      }
    }
    const heading=spring(),look=spring(),swing=spring(),heave=spring(),chest=spring();
    const vertical=spring(),blink=spring(),pinPitch=spring(),pinTurn=spring();
    // Each footfall sheds one short-lived curl behind the trailing heel.
    // Co-ordinates are relative to a square 4.66-unit view. No screen history.
    const dust=[];
    function trail(ctx,x,y,size) {
      if (!dust.length) return;
      ctx.save();
      ctx.translate(x,y);
      ctx.scale(size,size);
      ctx.lineCap='round';
      for (const {age,sign} of dust) {
        const u=age/.345;
        ctx.save();
        ctx.translate(.5-sign*(.22+.185*u),.836-.076*u);
        ctx.scale(sign,1);
        ctx.globalAlpha=.71*Math.sin(Math.PI*u)**.81;
        const radius=.011+.029*u;
        ctx.strokeStyle='rgba(144,125,109,.56)';
        ctx.lineWidth=.012*(1-.28*u);
        ctx.beginPath();ctx.arc(0,0,radius,2.38+u*.6,6.17+u*.6);ctx.stroke();
        ctx.strokeStyle='#fff9e1';
        ctx.beginPath();ctx.arc(.004,-.004,radius,2.75,5.65);ctx.stroke();
        ctx.fillStyle='#fffdf4';ctx.beginPath();ctx.arc(-.043,-.014,.006+.006*u,0,2*pi);ctx.fill();
        ctx.restore();
      }
      ctx.restore();
    }
    let last, elapsed=0, cross=0, cycle=0, cadence=0, velocity=0, face=-1;
    let distance=0, effort=0, recovery=0, breathing=0, shut=false, lastFrame=0, skidRight=false;
    const reset=()=>{
      last=null; dust.length=0;
      elapsed=cross=cycle=cadence=velocity=distance=effort=recovery=breathing=0;
      shut=false;
    };
    function draw(view,input) {
      const {id,frame=0,right=false,vx=0,vy=0,dt:delta=0,yaw=0,pitch=app.geometry.framing.companionPitch,zoom=1,clay=false}=input;
      if (!last || delta>.35 || delta<0) reset();
      const dt=last ? Math.min(.09,delta) : 0;
      // The very first sample initializes the filters. A repaint at the
      // same timestamp holds their state, even midway through a reversal.
      const tick=last ? dt : null;
      const moving=walking.has(id), wasMoving=walking.has(last), tug=id==='tug';
      const start=last!==id;
      const speed=Math.hypot(vx,vy);
      const change=start || (!moving && !tug && frame<lastFrame-.7 && !scene.doc.animations.find(a=>a.name===id)?.extras.loop);
      if (change) {
        // Speed is zero at the start of a skid. Retain the visible heading
        // even when the last pointer packet was already pointing back.
        if (id==='brake') skidRight=wasMoving ? root.rotation[2]>0 : right;
        elapsed=0;
        cross=!last ? 0 : moving && wasMoving ? .108 : tug ? .165 :
          id==='land' ? .108 : id==='brake' ? .116 : id==='arrow' ? .226 : .144;
        for (const v of bank) v.from.set(v.old);
        if (wasMoving && !moving) {
          effort=id==='brake' || id==='land' ? ramp(distance,320,1650) : 0;
          distance=0;
        }
        if (id==='arrow' && (last==='brake'||last==='land') && effort>.08) {
          recovery=effort;
          breathing=.82+recovery*.78;
        } else breathing=0;
        if (id!=='brake' && id!=='land') effort=0;
      }
      if (!change) elapsed+=dt;
      if (moving) {
        if (!wasMoving) cycle=0;
        distance+=dt*speed*ramp(speed,380,840);
        face=right?1:-1;
        if (id==='rise' || id==='dive') face=0;
      }
      const filter=last?1-Math.exp(-dt/.061):1;
      velocity+=(Math.min(speed,2900)-velocity)*filter;
      const sprint=id==='run' ? ramp(velocity,810,1570) : 0;
      // Schmitt thresholds keep an isolated packet from toggling the eyelids.
      shut=id==='run' && (shut?velocity>900:velocity>1340);
      const lid=blink(shut?1:0,tick,37);
      const rate=moving ? .73+.72*ramp(velocity,22,590)+1.31*ramp(velocity,460,1580) : 0;
      cadence=wasMoving ? cadence+(rate-cadence)*filter : rate;
      for (const p of dust) p.age+=dt;
      while (dust.length && dust[0].age>=.345) dust.shift();
      const foot=cycle<.5;
      if (moving && wasMoving) cycle=(cycle+dt*cadence)%1;
      if (id==='run' && foot!==(cycle<.5) && velocity>730)
        dust.push({age:0,sign:face});
      let at=moving ? cycle*scene.clips.get(id).count : frame;
      const along=id==='walk'||id==='run';
      const turn=along ? face*(id==='run'?1.012:.829) :
        moving ? face*.715 : tug ? limit(vx/840)*.47 : 0;
      const bearing=heading(turn,tick,21,.89);
      const glance=look(turn,tick,32,.96);
      const lean=swing(tug?limit(vx/1010)*.32:0,tick,12,.58);
      const lift=heave(tug?limit(vy/940)*.098:0,tick,16,.65);
      const wind=chest(sprint,tick,21,.92);
      const slope=vertical(moving?limit(vy/970):0,tick,19,.83);
      const breath=breathing>elapsed;
      // The arrow's original greeting follows the full exhale. Delay it by
      // the breath length rather than teleporting to the middle of a wave.
      if (id==='arrow' && breathing) at=(frame+scene.clips.get(id).count-Math.min(breathing,elapsed)*20)%scene.clips.get(id).count;
      function layer(between) {
        if (moving) {
          // Always keep anatomical left and right. Reverse by moving through
          // the front view, with the eyes leading and the hips following.
          const home=(id==='run'?1.012:id==='walk'?.829:face ? .735 : 0);
          root.rotation=rotate(root.rotation,2,home+bearing);
          const u=Math.sin(bearing);
          const dx=along?(id==='run'?.683:.085):id==='glide' ? .617 : id==='climb'?-.096:0;
          root.translation=[-dx*u,root.translation[1],root.translation[2]];
          const lead=limit(glance-bearing,-.42,.42);
          const headLead=lead*.92-(along?(id==='run'?.14:.068):.072)*limit(bearing/Math.max(.5,home));
          head.rotation=rotate(head.rotation,2,headLead-(along?id==='run'?.144:.067:face ? .073 : 0));
          head.rotation=rotate(head.rotation,0,slope*.059-.024*wind);
          hips.rotation=rotate(hips.rotation,0,.065*wind);
          hips.rotation=rotate(hips.rotation,1,-.082*lead);
          // Little counter-rotation follows the shoulders on a tight turn.
          ears.forEach((ear,i)=>{
            ear.rotation=rotate(ear.rotation,1,(i?1:-1)*.054*wind-.16*lead);
          });
          for (const suffix of sides) {
            const spot=node('glance'+suffix),p=spot.translation;
            const x=.016*limit(1.2*glance+1.8*lead);
            spot.translation=[x,p[1]+(suffix?1:-1)*.43*(x-p[0]),p[2]];
          }
          // A sprint passes through the half lid before the happy arc.
          if(id==='run' && lid>.12)eyes(lid<.76?'lowered eyelid':'laughing eye');
          if (id==='run' && !shut) {
            node('delight').scale=hidden;
            if (velocity>690) {
              node('smile').scale=hidden;
              node('puzzled').scale=visible;
            }
          }
        } else if (tug) {
          // Keep the crown close to the anchor while momentum pulls the legs
          // behind it. On a vertical pull the knees and ears lag separately.
          const a=at*2*pi/scene.clips.get(id).count;
          const tilt=.265*Math.sin(a)*.63+lean;
          hips.rotation=rotate(hips.rotation,1,tilt);
          head.rotation=rotate(head.rotation,2,.23+bearing);
          head.rotation=rotate(head.rotation,0,-lift);
          root.translation=[root.translation[0]-2.94*tilt,0,root.translation[2]+lift];
          root.rotation=rotate(root.rotation,2,.23-.197*Math.sin(a-.17));
          for (const ear of ears) ear.rotation=rotate(ear.rotation,0,lift*.81);
        } else if (id==='brake' && skidRight) {
          // Match the travel heading but leave the sign of the stride intact.
          const [x,y,z,w]=root.rotation;
          root.rotation=[x,-y,-z,w];
          root.translation=[-root.translation[0],root.translation[1],root.translation[2]];
          for (const p of [hips,head]) {
            const [x,y,z,w]=p.rotation;
            p.rotation=[x,-y,-z,w];
          }
        } else if (breath) {
          const t=elapsed/breathing;
          const exhale=.5-.5*Math.cos(2*pi*t*(recovery>.53?2:1));
          const weight=ramp(t,0,.09)*(1-ramp(t,.72,1));
          const drop=weight*exhale*recovery;
          hips.scale=[1+.027*drop,1+.012*drop,1-.061*drop];
          head.rotation=rotate(head.rotation,0,-.14*weight+.252*drop);
          if (weight>.28) {
            eyes(exhale>.58?'sleeping eye':'lowered eyelid');
            node('smile').scale=hidden;
            node('surprised').scale=visible;
            node('delight').scale=hidden;
          }
          ears.forEach((ear,i)=>{ear.rotation=rotate(ear.rotation,1,(i?1:-1)*.133*drop);});
        }
        for (const v of bank) {
          const {joint,key,old,from,current}=v;
          const span=cross*(joint===head ? .82 : joint.name.startsWith('CTRL · ear')?1.14:1);
          if (elapsed<span) {
            const u=ramp(elapsed,0,span);
            joint[key]=between(current,from,joint[key],u);
          }
          old.set(joint[key]);
        }
        head.translation=pivot(head.rotation);

        // Follow the final pose, including transitions. The ear tips keep
        // moving briefly when the head stops. Sine components avoid a jump
        // at a wrapped angle. Do not feed this offset back into the bank.
        const [x,y,z,w]=head.rotation, [rx,ry,rz,rw]=root.rotation;
        const nod=2*(w*x+y*z);
        const facing=2*(rw*rz+rx*ry)+1.3*(w*z+x*y);
        const tip=limit((pinPitch(nod,tick,29,.76)-nod)*.36,-.067,.067);
        const twist=limit((pinTurn(facing,tick,26,.74)-facing)*.089,-.084,.084);
        for (const ear of ears) {
          ear.rotation=rotate(rotate(ear.rotation,0,tip),1,twist);
        }
      }
      view.draw(id,at,yaw,pitch,zoom,clay,layer);
      last=id;
      lastFrame=frame;
      return {phase:cycle,frame:at,bearing,sprint:shut,breathing:breath,effort:breath?recovery:effort};
    }
    return {draw,reset,trail};
  }
  app.motionPlayer=motionPlayer;
})();

// Activated only after the visitor chooses "试试跟随". Reuse a single
// off-screen render for the pointer and the large mirror. The native 2D
// canvas survives a context loss, missing model or unsupported browser.
(() => {
  const app=window.Snowberry;
  function canFollowIn3D(canvas) {
    // Keep the same drawing buffer as geometry.viewer. Some browsers grant
    // this context even when every draw would block the input thread on CPU.
    const gl=canvas.getContext('webgl2',{alpha:true,antialias:true,stencil:true,
      preserveDrawingBuffer:true,failIfMajorPerformanceCaveat:true});
    if(!gl)return false;
    const info=gl.getExtension('WEBGL_debug_renderer_info');
    if(!info)return true;
    // Local capability check only. Never store the renderer string.
    return !/swiftshader|llvmpipe|softpipe|software rasterizer|microsoft basic render driver/i
      .test(gl.getParameter(info.UNMASKED_RENDERER_WEBGL));
  }
  app.followerRig=()=>{
    if (!window.WebGL2RenderingContext || !window.DecompressionStream ||
        navigator.connection?.saveData) return null;
    let canvas, viewer, player, look, wanted, pending, last, lost=false, slow=0;
    function release() {
      wanted=look=player=last=null;
      if(viewer) viewer.release();
      viewer=null;
      canvas=null;
      lost=true;
    }
    function prepare(name) {
      if(lost || (wanted===name && (look===name || pending)))return;
      wanted=name;
      look=player=last=null;
      if(!canvas) {
        canvas=document.createElement('canvas');
        canvas.width=canvas.height=416;
        canvas.addEventListener('webglcontextlost',release,{once:true});
        try {
          if(!canFollowIn3D(canvas)) { release(); return; }
          viewer=app.geometry.viewer(canvas);
        } catch {
          release();
          return;
        }
      }
      const job=pending=app.geometry.load(name);
      job.then(model=>{
        if (lost || pending!==job) return;
        viewer.upload(model);
        player=app.motionPlayer(model);
        look=name;
        pending=null;
      }).catch(()=>{ if (pending===job)release(); });
    }
    function draw(ctx,mirror,pose) {
      const t=performance.now();
      const dt=(t-(last??t))/1000;
      last=t;
      // A software WebGL implementation can be slower than the original
      // sheets. Don't force a visitor to stay on a stalled rendering path.
      slow=dt>.047?slow+1:Math.max(0,slow-1);
      // Two severe stalls would already span the gesture sampling window.
      // A single pause (such as switching tabs) must not disable live motion.
      if (slow>=9 || (dt>.25 && slow>=2)) { release(); return; }
      const {frame}=player.draw(viewer,{...pose,dt});
      for (const target of [ctx,mirror]) {
        if(!target)continue;
        const {width,height}=target.canvas;
        target.clearRect(0,0,width,height);
        player.trail(target,0,0,width);
        target.drawImage(canvas,0,0,width,height);
      }
      return Math.floor(frame);
    }
    return {prepare,draw,release,
      ready:name=>look===name && !!player,
      reset(){last=null;slow=0;player?.reset();}
    };
  };
})();

const clips = [{"id":"walk","name":"小碎步","action":"迈着小碎步","group":"跟随","cue":"轻轻移动鼠标，雪美跟着迈小步。","frames":22,"still":3,"ground":[[513,932,100,473,927,97,540,939,100],[513,932,100,472,927,79,541,939,100],[513,932,99,469,927,63,543,939,100],[513,932,98,464,927,49,548,938,96],[513,932,97,458,928,39,553,938,91],[513,932,97,451,928,34,560,937,87],[513,932,97,444,929,35,567,937,86],[513,932,97,437,929,42,575,936,87],[513,932,98,430,930,55,581,936,90],[513,932,99,425,930,71,587,936,94],[513,932,100,422,930,88,590,936,96],[513,932,100,421,930,100,591,936,98],[513,932,100,422,930,100,590,936,80],[513,932,99,425,930,100,586,936,62],[513,932,98,431,930,100,581,936,45],[513,932,97,437,929,98,574,937,32],[513,932,97,445,929,96,567,937,25],[513,932,97,452,928,96,559,937,25],[513,932,97,459,928,97,553,938,33],[513,932,98,465,927,97,547,938,47],[513,932,99,470,927,98,543,939,67],[513,932,100,472,927,98,540,939,87]]},{"id":"run","name":"快跑","action":"迎风跑起来","group":"跟随","cue":"鼠标移得快，她就向前倾，把两只小爪子背到身后。","frames":14,"still":4,"ground":[[626,932,80,605,926,8,615,940,100],[626,932,74,595,927,0,619,940,86],[626,932,65,580,927,0,629,939,41],[626,932,63,561,928,0,645,938,10],[626,932,63,543,929,0,664,938,0],[626,932,65,527,930,0,681,937,0],[626,932,74,519,930,53,693,937,0],[626,932,80,520,930,100,698,936,5],[626,932,74,525,930,90,687,937,0],[626,932,65,537,929,50,671,937,0],[626,932,63,555,929,23,652,938,0],[626,932,63,574,928,3,633,939,0],[626,932,65,590,927,0,620,940,0],[626,932,74,601,926,0,613,940,46]]},{"id":"brake","name":"急停","action":"刹住脚步","group":"跟随","cue":"跑起来再突然停住，她会吃惊地晃一下。","frames":14,"still":3,"ground":[[592,932,100,523,929,100,633,938,92],[574,932,100,499,929,100,612,938,96],[529,932,100,439,930,68,563,939,100],[485,932,100,384,932,13,520,939,100],[466,932,100,366,933,0,511,939,100],[479,932,94,385,932,7,538,938,85],[501,932,84,414,932,27,572,936,51],[514,932,82,430,931,52,592,935,44],[512,932,89,426,932,73,594,934,65],[505,932,100,417,933,100,589,933,94],[500,932,100,412,933,100,586,933,96],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"joy","name":"送爱心","action":"送你一颗心","group":"跟随","cue":"点一下，她会跳起来，送你一颗心。","frames":22,"still":9,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,413,933,100,587,933,100],[500,932,92,415,933,71,585,932,57],[500,932,80,415,934,29,585,931,0],[500,932,72,415,934,1,585,930,0],[500,932,66,414,935,0,586,930,0],[500,932,65,414,935,0,586,929,0],[500,932,66,414,935,0,586,930,0],[500,932,71,414,934,2,586,930,0],[500,932,79,414,934,30,586,931,0],[500,932,91,414,933,71,586,932,57],[500,932,100,412,933,100,588,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,98,585,933,98],[500,932,100,415,933,99,585,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"shy","name":"害羞","action":"捧脸害羞","group":"跟随","cue":"连点两下，她就红着脸，悄悄捧住脸颊。","frames":32,"still":13,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,95],[500,932,100,415,933,100,587,934,88],[500,932,100,415,933,100,588,934,79],[500,932,100,415,934,100,589,934,71],[500,932,100,415,934,100,591,935,63],[500,932,100,415,934,100,592,935,58],[500,932,100,415,934,100,593,935,56],[500,932,100,415,934,100,593,935,57],[500,932,100,415,934,100,593,935,58],[500,932,100,415,934,100,594,935,60],[500,932,100,414,934,100,594,935,60],[500,932,100,414,934,100,594,935,60],[500,932,100,415,934,100,594,935,60],[500,932,100,415,934,100,593,935,58],[500,932,100,415,934,100,593,935,58],[500,932,100,415,934,100,593,935,58],[500,932,100,415,934,100,593,935,59],[500,932,100,415,934,100,593,935,59],[500,932,100,415,934,100,593,935,58],[500,932,100,415,934,100,593,935,58],[500,932,100,415,934,100,592,935,61],[500,932,100,415,934,100,590,935,66],[500,932,100,415,934,100,589,934,72],[500,932,100,415,933,100,588,934,79],[500,932,100,415,933,100,587,934,86],[500,932,100,414,933,100,586,933,92],[500,932,100,414,933,100,586,933,97],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"nap","name":"打盹","action":"安静打盹","group":"跟随","cue":"安静一会儿，雪美会闭上眼睛打个盹。","frames":72,"still":6,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"curious","name":"追蝴蝶","action":"听到什么了","group":"跟随","cue":"小蝴蝶飞过耳边，雪美追着它转过头来。","frames":48,"still":11,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,415,933,100,585,933,100],[500,932,100,415,933,100,585,933,100],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,98,584,933,98],[500,932,100,415,932,98,583,934,98],[500,932,100,415,932,98,582,934,98],[500,932,100,415,932,97,582,934,97],[500,932,100,416,932,97,581,934,97],[500,932,100,416,932,97,581,934,97],[500,932,100,416,932,97,581,934,97],[500,932,100,416,932,97,581,934,97],[500,932,100,416,932,97,581,934,97],[500,932,100,416,932,97,581,934,97],[500,932,100,416,932,97,581,934,97],[500,932,100,416,932,97,581,934,97],[500,932,100,415,932,97,582,934,97],[500,932,100,415,932,98,583,934,98],[500,932,100,415,932,98,584,934,98],[500,932,100,414,933,99,585,933,99],[500,932,100,415,933,100,586,933,100],[500,932,100,416,934,100,586,932,100],[500,932,100,417,934,100,586,932,100],[500,932,100,419,935,100,586,931,100],[500,932,100,419,935,100,585,931,100],[500,932,100,419,935,100,585,931,100],[500,932,100,419,935,100,585,931,100],[500,932,100,419,935,100,585,931,100],[500,932,100,419,935,100,585,931,100],[500,932,100,419,935,100,585,931,100],[500,932,100,419,935,100,585,931,100],[500,932,100,419,935,100,585,931,100],[500,932,100,419,935,100,585,931,100],[500,932,100,419,935,100,585,931,100],[500,932,100,419,935,100,586,931,100],[500,932,100,418,934,100,586,931,100],[500,932,100,417,934,100,586,932,100],[500,932,100,416,934,100,586,932,100],[500,932,100,416,934,100,587,932,100],[500,932,100,415,934,100,587,932,100],[500,932,100,415,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"dance","name":"跳舞","action":"踩着节拍跳舞","group":"跟随","cue":"连点三下，雪美会踩着拍子跳舞。","frames":48,"still":20,"ground":[[500,932,100,415,933,97,585,933,97],[502,932,100,419,934,72,588,933,100],[504,932,100,424,935,50,591,932,100],[506,932,100,430,936,32,593,932,100],[508,932,100,436,937,20,596,932,100],[510,932,100,442,937,12,597,931,100],[512,932,100,447,937,10,598,931,100],[513,932,100,450,937,12,599,931,100],[514,932,100,452,937,20,599,931,100],[515,932,100,452,937,32,599,931,100],[516,932,100,450,936,50,598,931,100],[516,932,100,446,936,72,598,931,100],[517,932,100,442,935,97,597,931,97],[516,932,100,441,935,100,601,931,72],[516,932,100,440,935,100,604,932,50],[515,932,100,437,935,100,606,933,32],[514,932,100,435,935,100,607,933,20],[513,932,100,432,935,100,606,934,12],[512,932,100,429,935,100,605,934,10],[510,932,100,427,934,100,602,934,12],[508,932,100,424,934,100,598,934,20],[506,932,100,422,934,100,594,934,32],[504,932,100,419,934,100,590,934,50],[502,932,100,417,933,100,587,933,72],[500,932,100,415,933,97,585,933,97],[498,932,100,413,933,72,583,933,100],[496,932,100,410,934,50,581,934,100],[494,932,100,406,934,32,578,934,100],[492,932,100,402,934,20,576,934,100],[490,932,100,398,934,12,573,934,100],[488,932,100,395,934,10,571,935,100],[487,932,100,394,934,12,568,935,100],[486,932,100,393,933,20,565,935,100],[485,932,100,394,933,32,563,935,100],[484,932,100,396,932,50,560,935,100],[484,932,100,399,931,72,559,935,100],[483,932,100,403,931,97,558,935,97],[484,932,100,402,931,100,554,936,72],[484,932,100,402,931,100,550,936,50],[485,932,100,401,931,100,548,937,32],[486,932,100,401,931,100,548,937,20],[487,932,100,401,931,100,550,937,12],[488,932,100,402,931,100,553,937,10],[490,932,100,403,931,100,558,937,12],[492,932,100,404,932,100,564,937,20],[494,932,100,407,932,100,570,936,32],[496,932,100,409,932,100,576,935,50],[498,932,100,412,933,100,581,934,72]]},{"id":"inspect","name":"闻花香","action":"看看雏菊","group":"跟随","cue":"她低下头，闻一闻刚摘的小雏菊。","frames":56,"still":20,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,585,933,98],[500,932,100,413,933,100,585,933,98],[500,932,100,413,933,100,585,933,97],[500,932,100,412,933,100,585,933,96],[500,932,100,412,933,100,585,933,95],[500,932,100,412,933,100,585,933,94],[500,932,100,411,933,100,585,933,93],[500,932,100,411,933,100,585,933,93],[500,932,100,411,933,100,585,933,92],[500,932,100,410,933,100,585,933,92],[500,932,100,410,933,100,585,933,93],[500,932,100,410,933,100,585,933,93],[500,932,100,410,933,100,585,933,93],[500,932,100,410,933,100,585,933,93],[500,932,100,410,933,100,585,933,92],[500,932,100,410,933,100,585,933,92],[500,932,100,410,933,100,585,933,92],[500,932,100,410,933,100,585,933,92],[500,932,100,410,933,100,585,933,93],[500,932,100,410,933,100,585,933,93],[500,932,100,410,933,100,585,933,93],[500,932,100,410,933,100,585,933,93],[500,932,100,410,933,100,585,933,92],[500,932,100,410,933,100,585,933,92],[500,932,100,411,933,100,585,933,92],[500,932,100,411,933,100,585,933,92],[500,932,100,411,933,100,585,933,93],[500,932,100,412,933,100,585,933,94],[500,932,100,412,933,100,585,933,95],[500,932,100,413,933,100,585,933,96],[500,932,100,413,933,100,585,933,97],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,98,585,933,98],[500,932,100,415,933,98,585,933,98],[500,932,100,415,933,98,585,933,98],[500,932,100,415,933,98,585,933,98],[500,932,100,415,933,98,585,933,98],[500,932,100,415,933,98,585,933,98],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"sing","name":"唱歌","action":"哼一首小曲","group":"跟随","cue":"听不见的旋律，藏在飘起来的小音符里。","frames":64,"still":39,"ground":[[500,932,100,414,933,100,586,933,100],[501,932,100,416,933,99,587,933,100],[503,932,100,417,933,98,589,933,100],[504,932,100,419,933,97,590,933,100],[505,932,100,420,933,96,591,933,100],[506,932,100,422,933,94,592,933,100],[508,932,100,423,933,93,593,933,100],[509,932,100,425,933,92,595,933,100],[510,932,100,426,933,91,596,933,100],[510,932,100,427,933,91,597,933,100],[511,932,100,428,933,90,598,933,100],[512,932,100,428,933,90,598,933,100],[512,932,100,429,933,90,599,933,100],[513,932,100,429,933,90,600,933,100],[513,932,100,429,933,90,600,933,100],[513,932,100,430,933,90,601,933,100],[514,932,100,430,933,90,601,933,100],[513,932,100,430,933,91,601,933,100],[513,932,100,429,933,91,600,933,100],[513,932,100,429,933,91,600,933,100],[512,932,100,429,933,90,599,933,100],[512,932,100,428,933,91,599,933,100],[511,932,100,428,933,91,598,933,100],[510,932,100,427,933,91,597,933,100],[510,932,100,426,933,91,596,933,100],[509,932,100,425,933,92,594,933,100],[508,932,100,424,933,93,593,933,100],[506,932,100,422,933,94,592,933,100],[505,932,100,421,933,95,591,933,100],[504,932,100,419,933,96,590,933,100],[503,932,100,418,933,97,588,933,100],[501,932,100,416,933,98,587,933,100],[500,932,100,415,933,99,585,933,99],[499,932,100,413,933,100,584,933,98],[497,932,100,412,933,100,582,933,97],[496,932,100,411,933,100,581,933,96],[495,932,100,409,933,100,579,933,94],[494,932,100,408,933,100,578,933,93],[492,932,100,407,933,100,576,933,92],[491,932,100,406,933,100,575,933,91],[490,932,100,405,933,100,574,933,90],[490,932,100,404,933,100,573,933,90],[489,932,100,403,933,100,572,933,90],[488,932,100,402,933,100,571,933,89],[488,932,100,401,933,100,571,933,89],[487,932,100,400,933,100,571,933,90],[487,932,100,400,933,100,570,933,90],[487,932,100,400,933,100,570,933,90],[486,932,100,399,933,100,570,933,90],[487,932,100,399,933,100,570,933,90],[487,932,100,400,933,100,571,933,90],[487,932,100,400,933,100,571,933,90],[488,932,100,401,933,100,571,933,90],[488,932,100,401,933,100,572,933,91],[489,932,100,402,933,100,572,933,91],[490,932,100,403,933,100,573,933,91],[490,932,100,404,933,100,574,933,91],[491,932,100,405,933,100,575,933,92],[492,932,100,407,933,100,577,933,93],[494,932,100,408,933,100,578,933,94],[495,932,100,409,933,100,579,933,95],[496,932,100,410,933,100,581,933,96],[497,932,100,412,933,100,583,933,98],[499,932,100,413,933,100,584,933,99]]},{"id":"rise","name":"往上提","action":"仰头踮脚","group":"跟随","cue":"往上提鼠标，她仰起头，轮流伸出两只小爪子。","frames":16,"still":4,"ground":[[500,932,90,411,930,80,590,936,70],[500,932,88,412,930,41,590,936,65],[500,932,83,414,930,0,588,935,51],[500,932,78,417,931,0,587,934,38],[500,932,76,418,932,0,586,933,36],[500,932,78,417,934,0,586,932,47],[500,932,83,414,935,0,588,931,63],[500,932,88,412,936,30,589,930,77],[500,932,90,410,936,70,589,930,80],[500,932,88,410,936,65,588,930,41],[500,932,83,412,935,51,586,930,0],[500,932,78,413,934,38,583,931,0],[500,932,76,414,933,36,582,932,0],[500,932,78,414,932,47,583,934,0],[500,932,83,412,931,63,586,935,0],[500,932,88,411,930,77,588,936,30]]},{"id":"dive","name":"往下探","action":"俯身探路","group":"跟随","cue":"垂直向下移，她会朝下看，双爪收回胸前。","frames":16,"still":10,"ground":[[500,932,80,411,930,24,591,937,82],[500,932,79,413,931,0,590,936,77],[500,932,76,415,932,0,589,936,62],[500,932,73,417,933,0,587,935,44],[500,932,72,417,934,0,586,933,32],[500,932,73,415,935,0,587,932,27],[500,932,76,413,936,0,588,931,27],[500,932,79,410,937,43,589,931,26],[500,932,80,409,937,82,589,930,24],[500,932,79,410,936,77,587,931,0],[500,932,76,411,936,62,585,932,0],[500,932,73,413,935,44,583,933,0],[500,932,72,414,933,32,583,934,0],[500,932,73,413,932,27,585,935,0],[500,932,76,412,931,27,587,936,0],[500,932,79,411,931,26,590,937,43]]},{"id":"climb","name":"斜上扑","action":"向上扑腾","group":"跟随","cue":"向左上或右上方移动，她会侧身向上扑腾。","frames":16,"still":4,"ground":[[486,932,90,445,926,76,516,939,75],[486,932,88,444,927,38,519,939,70],[486,932,83,440,927,0,525,939,54],[486,932,78,433,928,0,535,938,40],[486,932,76,423,929,0,546,937,37],[486,932,78,410,930,0,558,936,46],[486,932,83,396,930,0,568,935,61],[486,932,88,387,931,34,575,935,73],[486,932,90,383,931,75,577,935,76],[486,932,88,386,931,70,575,935,38],[486,932,83,394,930,54,567,935,0],[486,932,78,406,930,40,557,936,0],[486,932,76,418,929,37,545,936,0],[486,932,78,429,928,46,533,937,0],[486,932,83,438,927,61,524,938,0],[486,932,88,443,927,73,518,939,34]]},{"id":"glide","name":"斜下滑","action":"顺风滑翔","group":"跟随","cue":"斜着往下滑，她会展开双臂顺风滑翔。","frames":16,"still":7,"ground":[[597,932,80,547,927,31,623,940,81],[597,932,79,543,927,0,625,940,76],[597,932,76,537,928,0,630,939,58],[597,932,73,528,929,0,639,938,38],[597,932,72,517,930,0,649,937,23],[597,932,73,504,930,0,661,936,15],[597,932,76,494,931,18,670,936,12],[597,932,79,488,931,65,677,935,10],[597,932,80,489,931,100,678,935,8],[597,932,79,491,931,98,672,935,0],[597,932,76,499,931,81,663,936,0],[597,932,73,509,930,61,651,936,0],[597,932,72,521,929,46,640,937,0],[597,932,73,532,928,38,630,938,0],[597,932,76,540,928,35,624,939,0],[597,932,79,545,927,33,621,940,42]]},{"id":"tug","name":"悬空踢腿","action":"悬空踢腿","group":"跟随","cue":"按住拖远一点，她就悬在指针下，晃着脚丫。","frames":24,"still":6,"ground":[[515,932,86,420,934,73,603,933,1],[559,932,84,470,932,73,638,934,40],[599,932,81,510,930,24,671,936,33],[631,932,76,539,929,0,702,938,17],[655,932,71,558,928,0,727,938,0],[669,932,68,569,929,0,742,938,0],[671,932,67,574,931,10,744,936,0],[661,932,68,569,933,62,735,934,0],[640,932,71,548,935,73,713,931,0],[610,932,76,515,937,77,684,929,0],[572,932,81,475,937,76,653,929,0],[529,932,84,433,936,70,617,930,0],[485,932,86,392,934,58,574,932,9],[441,932,84,358,932,42,525,934,65],[401,932,81,334,929,0,475,937,72],[369,932,76,318,928,0,432,939,71],[345,932,71,305,927,0,401,940,69],[331,932,68,292,927,0,387,939,68],[329,932,67,278,929,0,394,938,67],[339,932,68,269,931,0,417,936,67],[360,932,71,273,933,0,456,934,24],[390,932,76,291,935,13,497,932,0],[428,932,81,324,936,41,536,931,0],[471,932,84,369,935,62,570,931,0]]},{"id":"land","name":"弹落地","action":"弹一下站稳","group":"跟随","cue":"长拖后松开，或竖直快移后停下，看她轻轻弹回来。","frames":16,"still":4,"ground":[[500,932,76,408,934,11,586,933,31],[500,932,81,410,934,27,586,933,45],[500,932,90,413,933,63,585,933,73],[500,932,98,413,933,97,588,933,100],[500,932,100,412,933,100,590,933,100],[500,932,98,413,933,97,588,933,95],[500,932,88,415,933,65,585,931,18],[500,932,84,415,933,53,585,931,0],[500,932,87,415,933,60,585,931,6],[500,932,95,413,933,92,585,932,62],[500,932,100,412,933,100,586,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"shiver","name":"发抖","action":"冷得直哆嗦","group":"跟随","cue":"左右或上下来回晃两次，停下看她打哆嗦。","frames":48,"still":11,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,585,933,100],[500,932,100,413,933,100,585,933,100],[500,932,100,413,932,100,585,934,100],[500,932,100,412,933,100,585,934,100],[500,932,100,410,933,96,584,934,100],[500,932,100,407,933,92,583,934,100],[500,932,100,409,934,85,585,934,100],[500,932,100,412,934,81,586,934,100],[500,932,100,410,934,84,584,934,100],[500,932,100,407,933,91,582,934,99],[500,932,100,407,933,91,583,934,100],[500,932,100,410,934,85,585,934,100],[500,932,100,412,934,81,586,934,100],[500,932,100,410,934,83,585,934,100],[500,932,100,408,933,90,583,934,100],[500,932,100,407,933,91,582,934,99],[500,932,100,410,933,88,584,934,100],[500,932,100,412,933,90,584,934,100],[500,932,100,413,932,99,583,934,100],[500,932,100,413,932,100,583,934,100],[500,932,100,413,932,100,583,934,99],[500,932,100,413,932,100,583,935,92],[500,932,100,413,933,100,584,935,87],[500,932,100,412,932,100,581,935,83],[500,932,100,411,932,100,579,936,79],[500,932,100,412,932,100,581,935,83],[500,932,100,413,933,100,584,935,87],[500,932,100,412,932,100,582,935,85],[500,932,100,412,932,100,579,935,80],[500,932,100,412,932,100,580,935,81],[500,932,100,413,932,100,583,935,87],[500,932,100,413,933,100,583,935,87],[500,932,100,412,932,100,580,935,82],[500,932,100,411,932,100,579,935,81],[500,932,100,412,932,100,582,935,89],[500,932,100,412,932,100,584,934,97],[500,932,100,412,932,100,584,934,100],[500,932,100,412,932,100,585,934,100],[500,932,100,412,932,100,585,934,100],[500,932,100,412,932,100,585,934,100],[500,932,100,412,933,100,586,934,100],[500,932,100,413,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"sneeze","name":"喷嚏","action":"啊嚏一声","group":"跟随","cue":"吸一口气，啊嚏！","frames":40,"still":25,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,585,933,100],[500,932,100,414,933,100,585,933,100],[500,932,100,414,933,100,585,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,586,933,100],[500,932,100,413,932,100,586,934,100],[500,932,100,413,932,100,585,934,100],[500,932,100,414,932,100,584,934,100],[500,932,100,414,932,99,583,934,99],[500,932,100,415,932,99,583,934,99],[500,932,100,415,932,99,582,934,96],[500,932,100,415,932,98,580,935,86],[500,932,100,415,932,97,578,935,71],[500,932,100,416,932,96,576,936,56],[500,932,100,416,932,96,575,936,48],[500,932,100,416,932,96,575,936,49],[500,932,100,416,932,97,577,936,58],[500,932,100,415,932,98,579,935,73],[500,932,100,414,932,100,581,935,90],[500,932,100,413,932,100,583,934,100],[500,932,100,411,932,100,584,934,100],[500,932,100,410,932,100,585,934,100],[500,932,100,411,932,100,584,934,100],[500,932,100,413,932,100,583,934,100],[500,932,100,414,932,100,583,934,100],[500,932,100,414,932,100,583,934,100],[500,932,100,414,932,100,583,934,100],[500,932,100,414,932,100,583,934,100],[500,932,100,414,932,100,584,934,100],[500,932,100,413,932,100,585,934,100],[500,932,100,412,933,100,586,934,100],[500,932,100,413,933,100,586,933,100],[500,932,100,413,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"yawn","name":"哈欠","action":"困得打哈欠","group":"跟随","cue":"不按键画个 Z，停下看她打哈欠。","frames":48,"still":24,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,585,933,100],[500,932,100,414,933,99,585,933,100],[500,932,100,414,933,96,585,933,100],[500,932,100,413,933,93,585,934,100],[500,932,100,413,933,90,584,934,100],[500,932,100,413,933,86,584,934,100],[500,932,100,412,933,82,584,934,100],[500,932,100,412,933,77,584,934,100],[500,932,100,412,933,73,584,934,99],[500,932,100,412,933,69,584,934,99],[500,932,100,412,934,66,584,934,99],[500,932,100,412,934,64,584,934,99],[500,932,100,412,934,62,584,934,98],[500,932,100,412,934,62,584,934,98],[500,932,100,412,934,62,584,934,98],[500,932,100,412,934,62,584,934,98],[500,932,100,412,934,62,584,934,99],[500,932,100,412,934,63,584,934,99],[500,932,100,411,934,63,584,934,99],[500,932,100,411,934,64,584,934,99],[500,932,100,411,934,67,584,934,100],[500,932,100,411,933,71,584,934,100],[500,932,100,412,933,76,584,934,100],[500,932,100,412,933,81,584,934,100],[500,932,100,412,933,87,585,934,100],[500,932,100,413,933,92,585,934,100],[500,932,100,413,933,96,585,934,100],[500,932,100,413,933,100,585,934,100],[500,932,100,413,933,100,586,933,100],[500,932,100,413,933,100,586,933,100],[500,932,100,412,933,100,587,933,100],[500,932,100,412,933,100,587,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"stretch","name":"懒腰","action":"踮脚伸个懒腰","group":"跟随","cue":"伸伸胳膊，抖抖耳朵。","frames":48,"still":22,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,411,933,100,589,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,97,585,933,98],[500,932,100,415,933,93,585,933,97],[500,932,100,416,932,85,585,933,98],[500,932,100,417,932,72,584,933,100],[500,932,100,420,931,57,584,934,100],[500,932,100,423,931,43,584,934,100],[500,932,100,425,930,34,583,934,100],[500,932,100,426,930,30,583,934,100],[500,932,100,426,930,30,583,934,100],[500,932,100,424,930,36,583,934,100],[500,932,100,422,931,45,584,934,100],[500,932,100,420,931,57,584,934,100],[500,932,100,417,932,72,584,933,99],[500,932,100,416,933,91,584,933,95],[500,932,100,416,933,98,583,932,79],[500,932,100,416,933,100,581,931,62],[500,932,100,416,934,100,579,931,48],[500,932,100,417,934,100,576,930,38],[500,932,100,417,934,100,574,930,31],[500,932,100,417,934,100,574,930,30],[500,932,100,417,934,100,575,930,34],[500,932,100,416,934,100,577,931,43],[500,932,100,416,934,100,580,931,56],[500,932,100,416,933,100,582,932,71],[500,932,100,416,933,98,584,932,84],[500,932,100,416,933,97,584,933,93],[500,932,100,415,933,97,585,933,97],[500,932,100,415,933,99,585,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"clap","name":"鼓掌","action":"拍拍小爪子","group":"跟随","cue":"拍拍爪子，给你鼓鼓掌。","frames":40,"still":21,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,585,933,100],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,584,933,97],[500,932,100,413,933,100,584,933,97],[500,932,100,413,932,100,585,933,99],[500,932,100,412,932,100,585,934,100],[500,932,100,413,932,100,585,934,100],[500,932,100,414,932,100,584,934,100],[500,932,100,415,932,99,583,934,99],[500,932,100,415,932,98,582,934,100],[500,932,100,415,932,99,583,934,100],[500,932,100,414,932,100,583,934,100],[500,932,100,414,931,100,583,934,100],[500,932,100,415,931,99,582,934,100],[500,932,100,416,931,96,581,934,100],[500,932,100,416,932,96,581,934,100],[500,932,100,415,932,98,582,934,100],[500,932,100,414,932,100,583,934,100],[500,932,100,413,932,100,584,934,100],[500,932,100,413,932,100,585,934,100],[500,932,100,413,932,100,584,934,99],[500,932,100,414,932,100,584,934,96],[500,932,100,414,932,100,584,933,96],[500,932,100,414,933,100,584,933,96],[500,932,100,413,932,100,584,933,97],[500,932,100,413,932,100,584,934,98],[500,932,100,413,932,100,584,934,100],[500,932,100,413,932,100,585,934,100],[500,932,100,413,932,100,585,934,100],[500,932,100,413,932,100,584,934,100],[500,932,100,414,932,100,583,934,100],[500,932,100,415,932,99,583,934,100],[500,932,100,415,932,98,583,934,100],[500,932,100,415,932,98,584,934,100],[500,932,100,414,932,99,585,934,100],[500,932,100,414,933,99,585,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"laugh","name":"大笑","action":"笑得前仰后合","group":"跟随","cue":"笑得直不起腰。","frames":40,"still":20,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,585,933,100],[500,932,100,414,933,100,585,933,99],[500,932,100,414,932,100,585,933,98],[500,932,100,413,932,100,584,934,97],[500,932,100,413,932,100,584,934,98],[500,932,100,412,932,100,585,934,100],[500,932,100,412,932,100,585,934,100],[500,932,100,412,932,100,584,934,99],[500,932,100,414,932,100,584,934,97],[500,932,100,414,933,100,584,933,97],[500,932,100,414,933,100,585,933,99],[500,932,100,413,933,100,587,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,415,933,99,585,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,587,933,100],[500,932,100,414,934,100,589,933,100],[500,932,100,413,934,100,590,933,100],[500,932,100,414,934,100,590,933,100],[500,932,100,416,934,100,589,933,100],[500,932,100,417,934,97,588,932,100],[500,932,100,417,934,97,588,932,100],[500,932,100,416,934,97,588,933,100],[500,932,100,416,934,98,588,933,100],[500,932,100,415,934,98,588,933,100],[500,932,100,415,933,99,587,933,100],[500,932,100,415,933,99,587,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"surprise","name":"吃惊","action":"吓得跳起来","group":"跟随","cue":"吓了一跳，耳朵都竖起来了。","frames":32,"still":10,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,92,414,934,66,586,932,60],[500,932,82,415,934,17,585,932,2],[500,932,74,415,935,0,585,931,0],[500,932,67,415,935,0,585,931,0],[500,932,63,415,936,0,585,930,0],[500,932,62,415,936,0,585,930,0],[500,932,62,415,936,0,585,930,0],[500,932,64,415,936,0,585,930,0],[500,932,69,415,935,0,585,931,0],[500,932,75,415,935,0,585,931,0],[500,932,84,414,934,31,586,932,18],[500,932,95,412,933,85,588,933,81],[500,932,100,411,933,100,589,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,98,585,933,98],[500,932,100,415,933,98,585,933,98],[500,932,100,415,933,98,585,933,98],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,100,585,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"idea","name":"灵感","action":"想到好主意","group":"跟随","cue":"头顶的小灯泡亮了。","frames":40,"still":25,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,95,414,933,88,586,934,74],[500,932,89,414,933,70,586,934,40],[500,932,85,415,933,57,586,934,15],[500,932,82,416,933,48,587,935,0],[500,932,81,416,933,44,588,934,0],[500,932,81,417,934,45,589,934,0],[500,932,83,417,934,50,589,934,1],[500,932,86,417,934,59,589,934,20],[500,932,91,417,934,74,588,933,48],[500,932,97,416,934,94,588,932,85],[500,932,100,415,934,100,588,932,100],[500,932,100,415,934,100,588,932,100],[500,932,100,415,934,100,588,932,100],[500,932,100,415,934,100,587,932,100],[500,932,100,416,934,100,586,932,100],[500,932,100,417,934,100,586,932,100],[500,932,100,417,934,100,586,932,100],[500,932,100,416,934,100,586,932,100],[500,932,100,416,934,100,586,932,100],[500,932,100,415,934,100,586,932,100],[500,932,100,415,933,100,586,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"cry","name":"掉泪","action":"眼泪汪汪","group":"跟随","cue":"眼泪一颗颗往下掉。","frames":48,"still":22,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,932,99,585,933,99],[500,932,100,414,932,99,585,933,99],[500,932,100,414,932,99,585,933,99],[500,932,100,414,932,100,585,933,100],[500,932,100,413,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,586,933,100],[500,932,100,414,933,100,585,933,100],[500,932,100,414,932,99,585,933,99],[500,932,100,414,932,99,585,933,99],[500,932,100,414,932,99,585,933,99],[500,932,100,414,932,99,585,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,588,933,98],[500,932,100,413,933,100,588,933,95],[500,932,100,413,933,100,589,933,90],[500,932,100,413,934,100,589,933,86],[500,932,100,413,934,100,590,934,83],[500,932,100,413,934,100,590,934,80],[500,932,100,414,934,100,591,934,78],[500,932,100,414,934,100,590,934,77],[500,932,100,414,934,100,590,934,77],[500,932,100,414,934,100,589,934,78],[500,932,100,414,934,100,588,934,81],[500,932,100,414,933,100,588,933,84],[500,932,100,414,933,100,587,933,88],[500,932,100,414,933,100,586,933,92],[500,932,100,414,933,100,586,933,95],[500,932,100,414,933,100,586,933,98],[500,932,100,414,933,100,586,933,100]]},{"id":"pout","name":"生气","action":"气得跺跺脚","group":"跟随","cue":"皱起眉头跺跺脚。","frames":40,"still":18,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,97,586,933,100],[500,932,100,414,934,52,585,934,100],[500,932,100,412,935,19,584,934,100],[500,932,100,410,935,0,584,934,100],[500,932,100,410,935,0,583,934,100],[500,932,100,410,935,0,583,934,100],[500,932,100,411,935,5,584,934,100],[500,932,100,412,935,36,585,934,100],[500,932,100,412,934,79,587,933,100],[500,932,100,411,933,100,589,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,586,933,91],[500,932,100,415,934,100,587,934,44],[500,932,100,416,934,100,588,935,11],[500,932,100,417,934,100,590,935,0],[500,932,100,417,934,100,590,935,0],[500,932,100,416,934,100,589,935,0],[500,932,100,415,934,100,588,935,25],[500,932,100,413,934,100,588,934,69],[500,932,100,412,933,100,588,933,100],[500,932,100,411,933,100,589,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"sigh","name":"叹气","action":"长长叹口气","group":"跟随","cue":"垂下肩膀，叹一口气。","frames":40,"still":24,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,415,933,100,585,933,100],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,98,585,933,98],[500,932,100,415,933,97,585,933,97],[500,932,100,415,933,97,585,933,97],[500,932,100,416,933,97,584,933,97],[500,932,100,416,933,97,584,933,97],[500,932,100,416,933,97,584,933,97],[500,932,100,415,933,97,585,933,97],[500,932,100,415,933,97,585,933,97],[500,932,100,415,933,98,585,933,98],[500,932,100,414,932,99,584,933,99],[500,932,100,414,932,100,584,934,100],[500,932,100,414,932,100,583,934,100],[500,932,100,414,932,100,583,934,100],[500,932,100,413,932,100,583,934,100],[500,932,100,413,932,100,583,934,100],[500,932,100,413,932,100,583,934,100],[500,932,100,413,932,100,583,934,100],[500,932,100,412,932,100,583,934,100],[500,932,100,412,932,100,583,934,100],[500,932,100,412,932,100,583,934,100],[500,932,100,412,932,100,583,934,100],[500,932,100,413,932,100,583,934,100],[500,932,100,413,932,100,583,934,100],[500,932,100,413,932,100,583,934,100],[500,932,100,413,932,100,583,934,100],[500,932,100,414,932,100,583,934,100],[500,932,100,414,932,100,584,934,100],[500,932,100,414,932,100,584,934,100],[500,932,100,414,932,100,585,934,100],[500,932,100,414,933,100,585,933,100],[500,932,100,414,933,100,585,933,100],[500,932,100,414,933,100,585,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"love","name":"飞吻","action":"送出一颗心","group":"跟随","cue":"不按键画个爱心，她回你一个飞吻。","frames":40,"still":25,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,96],[500,932,100,413,933,100,586,933,86],[500,932,100,413,932,100,586,932,73],[500,932,100,413,932,100,586,932,59],[500,932,100,414,932,100,586,932,46],[500,932,100,414,932,100,587,932,34],[500,932,100,415,932,100,587,932,27],[500,932,100,415,932,100,588,932,24],[500,932,100,415,932,100,588,932,24],[500,932,100,415,932,100,588,932,24],[500,932,100,415,932,100,588,932,24],[500,932,100,415,932,100,588,932,24],[500,932,100,414,932,100,588,932,25],[500,932,100,414,932,100,588,932,31],[500,932,100,414,932,100,587,932,42],[500,932,100,413,932,100,586,932,56],[500,932,100,413,932,100,586,932,70],[500,932,100,413,933,100,586,933,83],[500,932,100,414,933,100,586,933,94],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"sparkle","name":"星星眼","action":"双眼亮晶晶","group":"跟随","cue":"不按键画一圈，看她眼里冒出星星。","frames":40,"still":20,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,934,100,586,932,98],[500,932,100,415,934,100,585,932,95],[500,932,100,415,934,100,585,932,94],[500,932,100,415,933,100,585,932,94],[500,932,100,415,933,100,585,933,94],[500,932,100,415,933,100,585,933,94],[500,932,100,414,933,100,585,933,95],[500,932,100,414,933,100,585,933,96],[500,932,100,414,933,100,585,933,97],[500,932,100,413,933,100,585,933,98],[500,932,100,413,933,100,585,933,100],[500,932,100,413,933,100,585,933,100],[500,932,100,414,932,100,585,934,100],[500,932,100,414,932,100,585,934,100],[500,932,100,414,932,98,584,934,100],[500,932,100,415,932,97,584,934,100],[500,932,100,415,932,96,584,934,100],[500,932,100,415,932,95,584,934,100],[500,932,100,415,932,94,584,934,100],[500,932,100,415,932,94,584,934,100],[500,932,100,415,932,95,585,934,100],[500,932,100,415,932,95,585,934,100],[500,932,100,415,932,95,585,934,100],[500,932,100,415,932,96,586,933,100],[500,932,100,414,933,97,586,933,100],[500,932,100,414,933,97,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"sweep","name":"扫地","action":"打扫小院子","group":"跟随","cue":"握紧小扫帚，扫扫院子。","frames":48,"still":8,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,585,933,100],[500,932,100,414,933,100,585,933,100],[500,932,100,414,932,100,584,934,100],[500,932,100,414,932,100,584,934,100],[500,932,100,414,932,99,583,934,99],[500,932,100,414,932,99,583,934,99],[500,932,100,414,932,99,583,934,99],[500,932,100,415,932,99,583,934,99],[500,932,100,414,932,99,583,934,99],[500,932,100,414,932,99,584,934,99],[500,932,100,414,932,99,584,933,99],[500,932,100,414,933,100,585,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,414,933,100,585,933,100],[500,932,100,414,932,100,584,934,100],[500,932,100,414,932,100,584,934,100],[500,932,100,414,932,100,583,934,100],[500,932,100,414,932,100,583,934,100],[500,932,100,414,932,100,584,934,100],[500,932,100,414,932,100,585,934,100],[500,932,100,413,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,415,933,99,586,933,99],[500,932,100,415,933,99,586,933,99],[500,932,100,415,933,99,586,933,99],[500,932,100,415,933,99,586,933,99],[500,932,100,415,933,99,586,933,99],[500,932,100,415,933,100,586,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"water","name":"浇水","action":"照顾小花苗","group":"跟随","cue":"给小花苗浇点水。","frames":48,"still":17,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,415,933,100,585,933,100],[500,932,100,415,933,100,585,933,100],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"snack","name":"加餐","action":"偷吃小草莓","group":"跟随","cue":"捧着草莓咬一口。","frames":40,"still":15,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,415,933,100,585,933,100],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,98,585,933,98],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,100,585,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]]},{"id":"arrow","name":"正常选择","action":"招手问好","group":"常用","cue":"挥挥手，再眨一下眼","frames":60,"still":4,"ground":[[505,932,100,419,933,100,590,934,69],[506,932,100,420,933,100,590,934,64],[507,932,100,421,933,100,591,934,60],[507,932,100,421,933,100,591,934,57],[507,932,100,421,933,100,591,934,57],[507,932,100,421,933,100,591,934,56],[507,932,100,421,933,100,591,934,56],[507,932,100,422,933,100,591,934,56],[507,932,100,422,933,100,591,934,57],[507,932,100,422,933,100,591,934,57],[507,932,100,422,933,100,591,934,57],[507,932,100,422,933,100,591,934,57],[507,932,100,422,933,100,591,934,57],[507,932,100,422,933,100,591,934,57],[507,932,100,422,933,100,591,934,57],[507,932,100,422,933,100,591,934,56],[507,932,100,422,933,100,591,934,56],[507,932,100,422,933,100,591,934,56],[507,932,100,422,933,100,591,934,56],[507,932,100,422,933,100,591,934,57],[507,932,100,421,933,100,591,934,61],[506,932,100,420,933,100,590,934,65],[505,932,100,420,933,100,590,934,69],[504,932,100,419,933,100,589,934,74],[504,932,100,418,933,100,588,934,77],[503,932,100,417,933,100,588,934,81],[502,932,100,417,933,100,587,933,85],[502,932,100,416,933,100,587,933,89],[501,932,100,415,933,100,587,933,92],[501,932,100,415,933,100,587,933,95],[501,932,100,414,933,100,586,933,97],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,587,933,100],[500,932,100,415,933,97,587,933,100],[500,932,100,415,933,97,587,933,100],[500,932,100,415,933,97,587,933,100],[500,932,100,415,933,97,587,933,100],[500,932,100,415,933,97,587,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[501,932,100,415,933,100,586,933,98],[501,932,100,415,933,100,587,933,96],[501,932,100,415,933,100,587,933,92],[502,932,100,416,933,100,587,933,89],[502,932,100,417,933,100,588,933,85],[503,932,100,417,933,100,588,934,81],[504,932,100,418,933,100,589,934,77],[504,932,100,419,933,100,589,934,73]],"groundCamera":"webgl","spinGround":[[500,932,100,414,933,100,586,933,100],[500,932,100,416,934,100,586,932,100],[500,932,100,419,934,100,585,931,100],[500,932,100,424,935,100,582,931,100],[500,932,100,430,936,100,578,930,100],[500,932,100,437,936,100,573,929,100],[500,932,100,445,937,100,566,929,100],[500,932,100,454,937,100,558,928,100],[500,932,100,464,938,100,550,928,100],[500,932,100,474,938,100,540,927,100],[500,932,100,485,938,100,530,927,100],[500,932,100,496,938,100,519,927,100],[500,932,100,508,938,100,508,927,100],[500,932,100,519,938,100,496,927,100],[500,932,100,530,938,100,485,927,100],[500,932,100,540,938,100,474,927,100],[500,932,100,550,937,100,464,927,100],[500,932,100,558,937,100,454,927,100],[500,932,100,566,936,100,445,928,100],[500,932,100,573,936,100,437,928,100],[500,932,100,578,935,100,430,929,100],[500,932,100,582,934,100,424,930,100],[500,932,100,585,933,100,419,930,100],[500,932,100,586,933,100,416,931,100],[500,932,100,586,932,100,414,932,100],[500,932,100,584,931,100,414,933,100],[500,932,100,581,930,100,415,933,100],[500,932,100,576,930,100,418,934,100],[500,932,100,570,929,100,422,935,100],[500,932,100,563,928,100,427,936,100],[500,932,100,555,928,100,434,936,100],[500,932,100,546,927,100,442,937,100],[500,932,100,536,927,100,450,937,100],[500,932,100,526,927,100,460,938,100],[500,932,100,515,927,100,470,938,100],[500,932,100,504,927,100,481,938,100],[500,932,100,492,927,100,492,938,100],[500,932,100,481,927,100,504,938,100],[500,932,100,470,927,100,515,938,100],[500,932,100,460,927,100,526,938,100],[500,932,100,450,928,100,536,938,100],[500,932,100,442,928,100,546,937,100],[500,932,100,434,929,100,555,937,100],[500,932,100,427,929,100,563,936,100],[500,932,100,422,930,100,570,936,100],[500,932,100,418,931,100,576,935,100],[500,932,100,415,931,100,581,934,100],[500,932,100,414,932,100,584,934,100]],"hotspot":[3,3],"points":{"32":[1,6],"48":[2,10],"64":[3,13],"96":[4,20]}},{"id":"link","name":"链接选择","action":"比个爱心","group":"常用","cue":"踮脚把小红心送给你","frames":40,"still":18,"ground":[[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,96],[500,932,100,414,933,100,585,933,96],[500,932,100,414,933,100,585,933,96],[500,932,100,414,933,100,585,933,96],[500,932,100,414,933,100,585,933,95],[500,932,100,414,933,100,585,933,93],[500,932,100,414,933,100,585,933,90],[500,932,100,415,933,100,585,934,86],[500,932,100,415,933,99,585,934,83],[500,932,100,415,933,97,585,934,79],[500,932,96,415,933,84,585,934,63],[500,932,92,416,933,73,585,934,49],[500,932,89,416,933,64,585,935,38],[500,932,87,416,933,57,586,935,29],[500,932,85,416,933,53,586,935,23],[500,932,85,416,933,50,586,935,20],[500,932,84,416,933,50,586,935,20],[500,932,85,416,933,52,586,935,23],[500,932,86,416,933,56,586,935,28],[500,932,88,415,933,62,586,935,36],[500,932,90,415,933,70,586,934,47],[500,932,93,415,933,80,585,934,60],[500,932,97,415,933,92,585,934,75],[500,932,100,414,933,100,585,934,86],[500,932,100,414,933,100,585,933,90],[500,932,100,414,933,100,585,933,93],[500,932,100,414,933,100,585,933,95],[500,932,100,414,933,100,585,933,97],[500,932,100,413,933,100,585,933,97],[500,932,100,413,933,100,585,933,97],[500,932,100,413,933,100,585,933,97],[500,932,100,413,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97]],"hotspot":[8,3],"points":{"32":[4,7],"48":[7,11],"64":[9,15],"96":[14,22]}},{"id":"text","name":"文本选择","action":"翻自然图鉴","group":"常用","cue":"读着花草图鉴，抬头朝你笑","frames":52,"still":20,"ground":[[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,97],[500,932,100,413,933,100,585,933,97],[500,932,100,413,933,100,585,933,97],[500,932,100,413,933,100,585,933,97],[500,932,100,413,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100]],"hotspot":[13,16],"points":{"32":[7,15],"48":[11,23],"64":[15,30],"96":[23,46]}},{"id":"precision","name":"精确定位","action":"瞄准星星","group":"常用","cue":"眯起一只眼，悄悄靠近","frames":40,"still":17,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,415,933,100,585,933,100],[500,932,100,414,933,99,585,933,100],[499,932,100,414,933,99,585,933,100],[498,932,100,413,933,99,584,933,100],[497,932,100,412,933,99,583,933,100],[496,932,100,410,933,99,582,933,100],[494,932,100,409,933,99,580,933,100],[492,932,100,407,933,98,579,933,100],[491,932,100,405,933,98,577,933,100],[489,932,100,403,933,98,575,933,100],[487,932,100,401,933,98,574,933,100],[485,932,100,400,933,98,572,933,100],[484,932,100,398,933,98,571,933,100],[482,932,100,397,933,98,570,933,100],[481,932,100,396,933,98,569,933,100],[481,932,100,395,933,98,568,933,100],[480,932,100,394,933,98,568,933,100],[480,932,100,394,933,98,568,933,100],[480,932,100,394,933,99,568,933,100],[481,932,100,395,933,99,568,933,100],[482,932,100,396,933,99,569,933,100],[483,932,100,397,933,99,570,933,100],[484,932,100,398,933,99,572,933,100],[486,932,100,400,933,100,573,933,100],[488,932,100,402,933,100,575,933,100],[490,932,100,403,933,100,577,933,100],[491,932,100,405,933,100,578,933,100],[493,932,100,407,933,100,580,933,100],[495,932,100,409,933,100,581,933,100],[496,932,100,410,933,100,583,933,100],[498,932,100,412,933,100,584,933,100],[499,932,100,413,933,100,585,933,100],[499,932,100,414,933,100,585,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]],"hotspot":[14,16],"points":{"32":[7,14],"48":[10,21],"64":[14,28],"96":[21,42]}},{"id":"move","name":"移动","action":"左右踏步","group":"调整","cue":"摆着手，跟着方向走","frames":32,"still":7,"ground":[[500,932,100,431,928,100,564,938,100],[506,932,100,435,928,70,571,938,100],[510,932,100,437,929,40,579,937,100],[513,932,100,436,930,20,587,936,100],[514,932,100,432,931,12,594,935,100],[513,932,100,426,933,19,598,933,100],[510,932,100,419,934,40,599,932,100],[506,932,100,414,935,68,595,931,100],[500,932,100,411,936,100,588,930,100],[494,932,100,409,936,100,579,930,68],[490,932,100,409,936,100,572,930,40],[487,932,100,408,935,100,567,931,19],[486,932,100,406,935,100,568,931,12],[487,932,100,403,934,100,574,932,20],[490,932,100,402,933,100,584,933,40],[494,932,100,402,933,100,593,933,70],[500,932,100,406,933,100,601,933,100],[506,932,100,413,933,70,605,933,100],[510,932,100,422,933,42,605,933,100],[513,932,100,431,934,22,602,932,100],[514,932,100,435,935,15,599,931,100],[513,932,100,435,935,22,596,931,100],[510,932,100,429,936,43,593,930,100],[506,932,100,420,936,71,591,930,100],[500,932,100,410,936,100,589,930,100],[494,932,100,402,935,100,585,931,71],[490,932,100,397,934,100,578,932,43],[487,932,100,397,933,100,571,933,22],[486,932,100,401,931,100,565,935,15],[487,932,100,408,930,100,560,936,22],[490,932,100,416,929,100,558,937,42],[494,932,100,424,928,100,560,938,70]],"hotspot":[14,16],"points":{"32":[7,14],"48":[11,21],"64":[14,28],"96":[22,43]}},{"id":"wait","name":"等待","action":"打个盹","group":"常用","cue":"低头打瞌睡，耳朵跟着一颤","frames":60,"still":19,"ground":[[500,932,100,413,933,100,585,933,94],[500,932,100,413,933,100,585,933,94],[500,932,100,414,933,100,585,933,94],[500,932,100,414,933,100,585,933,94],[500,932,100,414,933,100,584,933,94],[500,932,100,414,933,100,584,933,94],[500,932,100,414,933,100,584,933,94],[500,932,100,414,933,100,584,933,94],[500,932,100,414,933,100,584,933,94],[500,932,100,414,933,100,584,933,94],[500,932,100,414,933,100,584,933,94],[500,932,100,414,933,100,584,933,93],[500,932,100,413,933,100,584,933,93],[500,932,100,413,933,100,584,933,93],[500,932,100,413,933,100,585,933,93],[500,932,100,413,933,100,585,933,93],[500,932,100,413,933,100,585,933,93],[500,932,100,412,933,100,585,933,93],[500,932,100,412,933,100,585,933,93],[500,932,100,412,933,100,585,933,93],[500,932,100,412,933,100,585,933,93],[500,932,100,412,933,100,585,933,93],[500,932,100,412,933,100,585,933,93],[500,932,100,412,933,100,585,933,93],[500,932,100,412,933,100,585,933,93],[500,932,100,412,933,100,585,933,94],[500,932,100,412,933,100,585,933,94],[500,932,100,412,933,100,585,933,94],[500,932,100,412,933,100,585,933,94],[500,932,100,412,933,100,585,933,94],[500,932,100,412,933,100,585,933,94],[500,932,100,412,933,100,585,933,94],[500,932,100,413,933,100,585,933,94],[500,932,100,413,933,100,585,933,95],[500,932,100,413,933,100,585,933,95],[500,932,100,413,933,100,585,933,95],[500,932,100,413,933,100,585,933,95],[500,932,100,413,933,100,585,933,95],[500,932,100,413,933,100,585,933,95],[500,932,100,413,933,100,585,933,95],[500,932,100,413,933,100,585,933,95],[500,932,100,413,933,100,585,933,95],[500,932,100,413,933,100,585,933,95],[500,932,100,413,933,100,585,933,95],[500,932,100,413,933,100,585,933,95],[500,932,100,413,933,100,585,933,96],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,97,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,96],[500,932,100,413,933,100,585,933,95],[500,932,100,413,933,100,585,933,94]],"hotspot":[14,16],"points":{"32":[7,14],"48":[11,21],"64":[14,28],"96":[22,43]}},{"id":"unavailable","name":"不可用","action":"摇头提醒","group":"常用","cue":"举起双爪，轻轻摇头","frames":40,"still":36,"ground":[[500,932,100,416,934,100,586,932,100],[500,932,100,416,934,100,586,932,100],[500,932,100,415,934,100,586,932,100],[500,932,100,415,933,100,586,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,97,585,933,98],[500,932,100,415,933,96,585,933,97],[500,932,100,416,933,95,585,933,97],[500,932,100,415,933,96,585,933,98],[500,932,100,415,933,96,585,933,99],[500,932,100,415,933,98,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,415,933,100,587,933,100],[500,932,100,415,933,100,587,933,100],[500,932,100,415,934,100,587,932,100],[500,932,100,415,934,100,587,932,100],[500,932,100,416,934,100,586,932,100],[500,932,100,416,934,100,586,932,100],[500,932,100,417,934,100,586,932,100],[500,932,100,417,934,100,586,932,100],[500,932,100,417,934,100,586,932,100],[500,932,100,417,934,100,586,932,100],[500,932,100,416,934,100,586,932,100]],"hotspot":[14,16],"points":{"32":[7,14],"48":[11,21],"64":[14,28],"96":[22,43]}},{"id":"help","name":"帮助","action":"歪头想想","group":"常用","cue":"托起下巴，眉毛一高一低","frames":48,"still":22,"ground":[[500,932,100,415,933,94,587,933,100],[500,932,100,415,933,94,587,933,100],[500,932,100,415,933,94,586,933,100],[500,932,100,416,933,94,586,933,100],[500,932,100,416,933,94,586,933,100],[500,932,100,416,933,94,586,933,100],[500,932,100,415,933,95,586,933,100],[500,932,100,415,933,95,586,933,100],[500,932,100,415,933,96,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,100,585,933,98],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,95],[500,932,100,414,933,100,584,933,94],[500,932,100,414,933,100,584,933,92],[500,932,100,413,933,100,584,933,91],[500,932,100,413,933,100,584,933,90],[500,932,100,413,933,100,584,933,89],[500,932,100,413,933,100,583,933,88],[500,932,100,413,933,100,583,933,88],[500,932,100,413,933,100,583,933,88],[500,932,100,413,933,100,583,933,88],[500,932,100,413,933,100,583,933,88],[500,932,100,413,933,100,584,933,88],[500,932,100,413,933,100,584,933,89],[500,932,100,413,933,100,584,933,90],[500,932,100,413,933,100,584,933,91],[500,932,100,413,933,100,584,933,93],[500,932,100,413,933,100,585,933,94],[500,932,100,413,933,100,585,933,96],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,97,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,94,587,933,100],[500,932,100,415,933,94,587,933,100]],"hotspot":[3,3],"points":{"32":[1,8],"48":[2,12],"64":[2,16],"96":[4,24]}},{"id":"ew","name":"水平调整","action":"左右拉伸","group":"调整","cue":"两只爪子一起向外伸","frames":36,"still":9,"ground":[[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100]],"hotspot":[14,16],"points":{"32":[7,14],"48":[11,21],"64":[14,28],"96":[22,43]}},{"id":"ns","name":"垂直调整","action":"向上伸展","group":"调整","cue":"先蹲下，再轻轻跳起","frames":36,"still":17,"ground":[[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,412,933,100,588,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,586,933,100],[500,932,95,415,933,85,585,933,85],[500,932,87,415,933,62,585,933,62],[500,932,80,415,933,42,585,933,43],[500,932,74,415,933,26,585,933,27],[500,932,70,415,933,13,585,933,14],[500,932,66,415,933,4,585,933,5],[500,932,64,415,933,0,585,933,0],[500,932,63,415,933,0,585,933,0],[500,932,63,415,933,0,585,933,0],[500,932,65,415,933,0,585,933,1],[500,932,67,415,933,6,585,933,9],[500,932,71,415,933,16,586,933,19],[500,932,76,415,933,30,586,933,34],[500,932,82,415,933,47,586,933,51],[500,932,89,414,933,69,587,933,73],[500,932,97,413,933,95,587,933,99],[500,932,100,413,933,100,588,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,415,933,99,586,933,100]],"hotspot":[14,16],"points":{"32":[8,15],"48":[12,23],"64":[16,30],"96":[25,46]}},{"id":"nwse","name":"西北东南","action":"左边够一够","group":"调整","cue":"抬起左爪，身体斜向拉长","frames":36,"still":9,"ground":[[519,932,100,433,933,100,604,933,96],[519,932,100,433,933,100,604,933,96],[518,932,100,432,933,100,603,933,96],[518,932,100,432,933,100,603,933,96],[517,932,100,431,933,100,602,933,96],[516,932,100,430,933,100,600,933,97],[514,932,100,428,933,100,599,933,97],[513,932,100,427,933,100,598,933,97],[511,932,100,426,933,100,596,933,98],[509,932,100,424,933,100,595,933,98],[508,932,100,422,933,99,593,933,99],[506,932,100,421,933,99,592,933,99],[505,932,100,420,933,98,590,933,100],[503,932,100,418,933,98,589,933,100],[502,932,100,417,933,98,588,933,100],[501,932,100,416,933,98,587,933,100],[501,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[501,932,100,415,933,98,587,933,100],[501,932,100,416,933,99,587,933,100],[502,932,100,417,933,99,588,933,100],[503,932,100,418,933,99,589,933,100],[505,932,100,419,933,100,591,933,100],[506,932,100,420,933,100,592,933,100],[508,932,100,422,933,100,594,933,100],[509,932,100,423,933,100,595,933,100],[511,932,100,425,933,100,597,933,100],[513,932,100,426,933,100,598,933,99],[514,932,100,428,933,100,600,933,99],[516,932,100,429,933,100,601,933,98],[517,932,100,430,933,100,602,933,98],[518,932,100,431,933,100,603,933,97],[518,932,100,432,933,100,603,933,97],[519,932,100,432,933,100,604,933,97]],"hotspot":[14,16],"points":{"32":[7,14],"48":[11,21],"64":[14,28],"96":[22,43]}},{"id":"nesw","name":"东北西南","action":"右边够一够","group":"调整","cue":"换边侧身，伸出右爪","frames":36,"still":9,"ground":[[481,932,100,396,933,96,567,933,100],[481,932,100,396,933,96,567,933,100],[482,932,100,397,933,96,568,933,100],[482,932,100,397,933,96,568,933,100],[483,932,100,398,933,96,569,933,100],[484,932,100,400,933,97,570,933,100],[486,932,100,401,933,97,572,933,100],[487,932,100,402,933,97,573,933,100],[489,932,100,404,933,98,574,933,100],[491,932,100,405,933,98,576,933,100],[492,932,100,407,933,99,578,933,99],[494,932,100,408,933,99,579,933,99],[495,932,100,410,933,100,580,933,98],[497,932,100,411,933,100,582,933,98],[498,932,100,412,933,100,583,933,98],[499,932,100,413,933,100,584,933,98],[499,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[499,932,100,413,933,100,585,933,98],[499,932,100,413,933,100,584,933,99],[498,932,100,412,933,100,583,933,99],[497,932,100,411,933,100,582,933,99],[495,932,100,409,933,100,581,933,100],[494,932,100,408,933,100,580,933,100],[492,932,100,406,933,100,578,933,100],[491,932,100,405,933,100,577,933,100],[489,932,100,403,933,100,575,933,100],[487,932,100,402,933,99,574,933,100],[486,932,100,400,933,99,572,933,100],[484,932,100,399,933,98,571,933,100],[483,932,100,398,933,98,570,933,100],[482,932,100,397,933,97,569,933,100],[482,932,100,397,933,97,568,933,100],[481,932,100,396,933,97,568,933,100]],"hotspot":[14,16],"points":{"32":[7,14],"48":[11,21],"64":[14,28],"96":[22,43]}},{"id":"grab","name":"抓取","action":"张开双爪","group":"拖放","cue":"准备接住掉下来的草莓","frames":40,"still":10,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,413,933,100,586,933,100],[500,932,100,413,933,100,586,933,100],[500,932,100,413,933,100,586,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100]],"hotspot":[13,15],"points":{"32":[7,14],"48":[10,22],"64":[14,29],"96":[21,44]}},{"id":"grabbing","name":"握紧","action":"抱紧草莓","group":"拖放","cue":"抱住一颗熟透的草莓","frames":40,"still":18,"ground":[[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,98],[500,932,100,415,933,100,585,933,98],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,96,586,933,100],[500,932,100,415,933,96,586,933,100],[500,932,100,415,933,95,586,933,100],[500,932,100,415,933,95,586,933,100],[500,932,100,415,933,95,586,933,100],[500,932,100,415,933,95,586,933,100],[500,932,100,415,933,96,586,933,100],[500,932,100,415,933,96,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,98]],"hotspot":[13,15],"points":{"32":[7,14],"48":[10,22],"64":[14,29],"96":[21,44]}},{"id":"zoom-in","name":"放大","action":"凑近看看","group":"工具","cue":"举起放大镜，向前探头","frames":44,"still":22,"ground":[[500,932,100,414,932,98,585,934,100],[500,932,100,414,932,98,584,934,100],[500,932,100,414,932,98,584,934,100],[500,932,100,414,932,98,584,934,100],[499,932,100,414,932,98,584,934,100],[499,932,100,414,932,97,584,934,100],[499,932,100,414,932,97,583,933,100],[498,932,100,413,932,96,583,933,100],[498,932,100,413,933,96,583,933,100],[497,932,100,413,933,96,582,933,100],[497,932,100,412,933,95,582,933,100],[496,932,100,412,933,95,582,933,100],[496,932,100,411,933,95,581,933,100],[495,932,100,411,933,94,581,933,100],[495,932,100,411,933,94,580,933,100],[495,932,100,410,933,94,580,933,100],[494,932,100,410,933,93,580,933,100],[494,932,100,410,933,93,579,933,100],[493,932,100,409,933,93,579,933,100],[493,932,100,409,933,93,579,933,100],[493,932,100,409,933,93,579,933,100],[493,932,100,409,933,93,579,933,100],[493,932,100,409,933,93,579,933,100],[493,932,100,409,933,93,579,933,100],[493,932,100,409,933,94,579,933,100],[493,932,100,409,933,94,579,933,100],[493,932,100,409,933,94,580,933,100],[494,932,100,409,933,94,580,933,100],[494,932,100,409,933,95,580,933,100],[495,932,100,410,933,95,581,933,100],[495,932,100,410,933,96,581,933,100],[495,932,100,410,933,96,581,933,100],[496,932,100,411,933,96,582,933,100],[496,932,100,411,933,97,582,933,100],[497,932,100,411,933,97,583,933,100],[497,932,100,412,933,97,583,933,100],[498,932,100,412,933,98,583,933,100],[498,932,100,413,932,98,584,933,100],[499,932,100,413,932,98,584,934,100],[499,932,100,413,932,98,584,934,100],[499,932,100,414,932,99,584,934,100],[500,932,100,414,932,99,584,934,100],[500,932,100,414,932,99,585,934,100],[500,932,100,414,932,99,585,934,100]],"hotspot":[11,12],"points":{"32":[5,12],"48":[8,18],"64":[11,24],"96":[16,36]}},{"id":"zoom-out","name":"缩小","action":"拉远看看","group":"工具","cue":"放下放大镜，往后退一小步","frames":44,"still":19,"ground":[[493,932,100,409,933,93,579,933,100],[493,932,100,409,933,93,579,933,100],[493,932,100,409,933,93,579,933,100],[493,932,100,409,933,93,579,933,100],[493,932,100,409,933,93,579,933,100],[494,932,100,410,933,93,579,933,100],[494,932,100,410,933,93,580,933,100],[495,932,100,410,933,94,580,933,100],[495,932,100,411,933,94,580,933,100],[495,932,100,411,933,94,581,933,100],[496,932,100,411,933,95,581,933,100],[496,932,100,412,933,95,582,933,100],[497,932,100,412,933,95,582,933,100],[497,932,100,413,933,96,582,933,100],[498,932,100,413,933,96,583,933,100],[498,932,100,413,932,96,583,933,100],[499,932,100,414,932,97,583,933,100],[499,932,100,414,932,97,584,934,100],[499,932,100,414,932,98,584,934,100],[500,932,100,414,932,98,584,934,100],[500,932,100,414,932,98,584,934,100],[500,932,100,414,932,98,584,934,100],[500,932,100,414,932,98,585,934,100],[500,932,100,414,932,99,585,934,100],[500,932,100,414,932,99,585,934,100],[500,932,100,414,932,99,584,934,100],[499,932,100,414,932,99,584,934,100],[499,932,100,413,932,98,584,934,100],[499,932,100,413,932,98,584,934,100],[498,932,100,413,932,98,584,933,100],[498,932,100,412,933,98,583,933,100],[497,932,100,412,933,97,583,933,100],[497,932,100,411,933,97,583,933,100],[496,932,100,411,933,97,582,933,100],[496,932,100,411,933,96,582,933,100],[495,932,100,410,933,96,581,933,100],[495,932,100,410,933,96,581,933,100],[495,932,100,410,933,95,581,933,100],[494,932,100,409,933,95,580,933,100],[494,932,100,409,933,94,580,933,100],[493,932,100,409,933,94,580,933,100],[493,932,100,409,933,94,579,933,100],[493,932,100,409,933,94,579,933,100],[493,932,100,409,933,93,579,933,100]],"hotspot":[11,12],"points":{"32":[5,12],"48":[8,18],"64":[11,24],"96":[16,36]}},{"id":"progress","name":"后台运行","action":"转动风车","group":"常用","cue":"看着花朵风车慢慢转","frames":40,"still":4,"ground":[[500,932,100,415,933,99,586,933,100],[500,932,100,414,933,100,586,933,92],[500,932,100,414,933,100,585,933,84],[500,932,100,414,933,100,585,933,76],[500,932,100,414,933,100,585,933,69],[500,932,100,414,933,100,585,933,62],[500,932,100,414,933,100,585,933,57],[500,932,100,414,933,100,584,933,52],[500,932,100,414,933,100,584,933,49],[500,932,100,414,933,100,584,933,47],[500,932,100,414,933,100,584,933,46],[500,932,100,414,933,100,584,933,47],[500,932,100,414,933,100,584,933,49],[500,932,100,414,933,100,584,933,52],[500,932,100,414,933,100,585,933,57],[500,932,100,414,933,100,585,933,62],[500,932,100,414,933,100,585,933,69],[500,932,100,414,933,100,585,933,76],[500,932,100,414,933,100,585,933,84],[500,932,100,414,933,100,586,933,92],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100]],"hotspot":[3,3],"points":{"32":[1,6],"48":[2,10],"64":[2,13],"96":[4,20]}},{"id":"pen","name":"手写输入","action":"画小波浪","group":"工具","cue":"握着铅笔，一笔一笔画","frames":44,"still":14,"ground":[[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,96,586,933,100],[500,932,100,415,933,96,586,933,100],[500,932,100,415,933,95,586,933,100],[500,932,100,415,933,95,586,933,100],[500,932,100,415,933,95,586,933,100],[500,932,100,416,933,94,586,933,100],[500,932,100,416,933,94,586,933,100],[500,932,100,416,933,93,586,933,100],[500,932,100,416,933,93,586,933,100],[500,932,100,416,933,93,586,933,100],[500,932,100,416,933,93,587,933,100],[500,932,100,416,933,93,587,933,100],[500,932,100,416,933,93,587,933,100],[500,932,100,416,933,93,587,933,100],[500,932,100,416,933,93,587,933,100],[500,932,100,416,933,93,587,933,100],[500,932,100,416,933,93,587,933,100],[500,932,100,415,933,94,587,933,100],[500,932,100,415,933,94,587,933,100],[500,932,100,415,933,94,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,97,587,933,100],[500,932,100,415,933,97,587,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,415,933,99,586,933,100]],"hotspot":[3,26],"points":{"32":[1,20],"48":[2,31],"64":[3,41],"96":[5,62]}},{"id":"alternate","name":"备用选择","action":"抬头仰望","group":"常用","cue":"踮起脚尖，向上指一指","frames":40,"still":19,"ground":[[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,99],[500,932,100,415,933,97,586,933,97],[500,932,100,415,933,97,586,933,95],[500,932,100,415,933,96,586,932,92],[500,932,100,415,933,96,586,932,88],[500,932,100,415,933,96,585,932,85],[500,932,100,415,933,96,585,932,81],[500,932,100,416,933,96,585,932,77],[500,932,100,416,933,95,585,932,73],[500,932,100,416,933,95,585,931,69],[500,932,100,416,933,95,585,931,66],[500,932,100,416,933,95,585,931,63],[500,932,100,416,933,95,585,931,60],[500,932,100,416,933,95,585,931,57],[500,932,100,416,933,95,585,931,55],[500,932,100,416,933,95,585,931,54],[500,932,100,416,933,95,585,931,53],[500,932,100,416,933,95,585,931,53],[500,932,100,416,933,95,585,931,54],[500,932,100,416,933,96,585,931,55],[500,932,100,415,933,96,586,931,57],[500,932,100,415,933,96,586,931,59],[500,932,100,415,933,96,586,931,62],[500,932,100,415,933,96,586,931,65],[500,932,100,415,933,97,586,931,68],[500,932,100,415,933,97,586,931,72],[500,932,100,415,933,97,586,932,76],[500,932,100,415,933,97,586,932,79],[500,932,100,415,933,98,586,932,83],[500,932,100,415,933,98,586,932,87],[500,932,100,415,933,98,586,932,90],[500,932,100,415,933,98,586,932,93],[500,932,100,415,933,98,586,933,96],[500,932,100,415,933,98,586,933,98],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100]],"hotspot":[13,4],"points":{"32":[8,7],"48":[12,11],"64":[16,15],"96":[24,23]}},{"id":"location","name":"位置选择","action":"找到地点","group":"常用","cue":"四处张望，摇一摇小旗","frames":48,"still":12,"ground":[[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,99,585,933,100],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,100,585,933,99],[500,932,100,415,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100]],"hotspot":[13,27],"points":{"32":[6,20],"48":[10,30],"64":[13,40],"96":[20,60]}},{"id":"person","name":"人员选择","action":"礼貌鞠躬","group":"常用","cue":"把小爪子放在胸前行礼","frames":48,"still":21,"ground":[[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,98,586,933,100],[500,932,100,414,933,98,586,933,100],[500,932,100,414,933,98,586,933,100],[500,932,100,414,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100]],"hotspot":[3,3],"points":{"32":[1,8],"48":[2,12],"64":[2,16],"96":[4,24]}},{"id":"copy","name":"复制","action":"分出一份","group":"拖放","cue":"把两张便签展开给你看","frames":40,"still":20,"ground":[[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,585,933,100],[500,932,100,415,933,99,585,933,100],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,100],[500,932,100,415,933,99,585,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,415,933,99,586,933,100]],"hotspot":[3,3],"points":{"32":[1,8],"48":[2,12],"64":[2,16],"96":[4,24]}},{"id":"alias","name":"快捷方式","action":"轻快转身","group":"拖放","cue":"侧身一跳，指向新方向","frames":36,"still":17,"ground":[[500,932,100,415,933,100,586,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,415,933,99,585,933,99],[500,932,100,414,933,99,585,933,99],[500,932,100,414,933,100,585,933,100],[500,932,100,414,932,100,585,934,100],[500,932,100,413,932,100,584,934,100],[500,932,100,414,932,100,583,934,100],[500,932,100,415,931,100,581,935,100],[500,932,99,416,931,97,579,935,95],[500,932,90,417,931,74,577,935,58],[500,932,83,418,931,56,575,935,28],[500,932,78,419,930,41,573,935,4],[500,932,73,419,930,30,572,936,0],[500,932,71,420,930,23,571,936,0],[500,932,69,420,930,20,570,936,0],[500,932,69,420,930,20,570,936,0],[500,932,71,420,930,24,570,936,0],[500,932,74,420,930,32,571,936,0],[500,932,78,419,930,44,573,936,8],[500,932,84,418,930,59,574,935,33],[500,932,91,417,931,78,576,935,64],[500,932,100,416,931,100,579,935,100],[500,932,100,414,931,100,581,935,100],[500,932,100,414,931,100,582,935,100],[500,932,100,414,932,100,583,934,100],[500,932,100,414,932,100,583,934,100],[500,932,100,414,932,100,584,934,100],[500,932,100,414,933,100,585,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,415,933,100,586,933,100],[500,932,100,415,933,100,586,933,100]],"hotspot":[3,3],"points":{"32":[1,8],"48":[2,12],"64":[2,16],"96":[4,24]}},{"id":"context","name":"右键菜单","action":"看看菜单","group":"工具","cue":"举起菜单，点一点选项","frames":48,"still":12,"ground":[[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100]],"hotspot":[3,3],"points":{"32":[1,8],"48":[2,12],"64":[2,16],"96":[4,24]}},{"id":"vertical-text","name":"竖排文本","action":"竖读信笺","group":"工具","cue":"从上到下，认真读信","frames":44,"still":11,"ground":[[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,96,586,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100]],"hotspot":[14,16],"points":{"32":[7,15],"48":[11,22],"64":[15,30],"96":[23,45]}},{"id":"cell","name":"单元格","action":"数小格子","group":"工具","cue":"依次点过表格上的四个格子","frames":40,"still":7,"ground":[[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,585,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,96,586,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100]],"hotspot":[14,16],"points":{"32":[7,15],"48":[11,22],"64":[15,30],"96":[23,45]}},{"id":"col","name":"列宽调整","action":"左右推推","group":"调整","cue":"侧着身子推一推","frames":40,"still":7,"ground":[[476,932,100,400,930,98,545,936,57],[476,932,100,400,930,98,545,936,57],[477,932,100,401,930,98,546,936,58],[477,932,100,401,930,98,547,936,59],[478,932,100,402,930,98,548,936,60],[480,932,100,403,930,98,550,936,62],[481,932,100,404,930,98,552,936,65],[483,932,100,405,930,98,554,936,67],[484,932,100,406,930,98,556,936,70],[486,932,100,408,930,98,558,936,73],[488,932,100,409,930,98,561,936,77],[490,932,100,410,930,98,563,936,80],[492,932,100,412,930,98,566,936,84],[493,932,100,413,930,99,568,935,87],[495,932,100,414,930,99,570,935,90],[497,932,100,415,931,99,572,935,93],[498,932,100,416,931,99,573,935,95],[499,932,100,417,931,99,575,935,97],[499,932,100,417,931,100,576,935,99],[500,932,100,418,931,100,576,935,100],[500,932,100,418,931,100,576,935,100],[500,932,100,418,931,100,576,935,100],[499,932,100,417,931,100,576,935,99],[499,932,100,417,931,100,575,935,98],[498,932,100,416,931,100,574,935,96],[497,932,100,415,931,100,572,935,94],[495,932,100,414,930,100,570,935,92],[493,932,100,412,930,100,568,935,89],[492,932,100,411,930,100,566,936,86],[490,932,100,410,930,100,564,936,83],[488,932,100,408,930,100,561,936,79],[486,932,100,407,930,100,559,936,76],[484,932,100,406,930,100,557,936,73],[483,932,100,405,930,99,554,936,70],[481,932,100,403,930,99,552,936,67],[480,932,100,402,930,99,550,936,64],[478,932,100,402,930,99,549,936,62],[477,932,100,401,930,99,547,936,60],[477,932,100,401,930,98,546,936,59],[476,932,100,400,930,98,545,936,58]],"hotspot":[14,16],"points":{"32":[7,14],"48":[10,21],"64":[14,28],"96":[21,42]}},{"id":"row","name":"行高调整","action":"托高放低","group":"调整","cue":"两只小爪子一起抬高","frames":40,"still":10,"ground":[[500,932,100,415,933,97,585,933,99],[500,932,100,415,933,97,585,933,99],[500,932,100,415,933,97,585,933,98],[500,932,100,415,933,97,585,933,98],[500,932,100,415,933,98,585,933,98],[500,932,100,415,933,98,585,933,98],[500,932,100,415,933,98,585,933,98],[500,932,100,415,933,98,585,933,98],[500,932,100,415,933,99,585,933,98],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,99,585,933,99],[500,932,100,415,933,100,585,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,97,585,933,100],[500,932,100,415,933,97,585,933,100],[500,932,100,415,933,97,585,933,100],[500,932,100,415,933,97,585,933,99]],"hotspot":[14,16],"points":{"32":[7,15],"48":[11,22],"64":[15,30],"96":[23,45]}},{"id":"scroll","name":"全向滚动","action":"画一个圈","group":"调整","cue":"跟着圆圈转动身体","frames":48,"still":12,"ground":[[500,932,100,415,933,98,585,933,98],[501,932,100,416,933,98,586,933,98],[503,932,100,418,933,98,588,933,98],[504,932,100,419,933,98,589,933,98],[505,932,100,420,933,98,590,933,98],[506,932,100,421,933,98,591,933,99],[507,932,100,422,933,98,592,933,99],[508,932,100,423,933,98,593,933,99],[509,932,100,424,933,98,594,933,99],[509,932,100,424,933,98,594,933,99],[510,932,100,424,933,98,595,933,99],[510,932,100,425,933,98,595,933,100],[510,932,100,425,933,98,595,933,100],[510,932,100,425,933,99,595,933,100],[510,932,100,424,933,99,595,933,100],[509,932,100,424,933,99,595,933,100],[509,932,100,423,933,99,594,933,100],[508,932,100,422,933,100,594,933,100],[507,932,100,421,933,100,593,933,100],[506,932,100,420,933,100,592,933,100],[505,932,100,419,933,100,591,933,100],[504,932,100,418,933,100,590,933,100],[503,932,100,416,933,100,589,933,100],[501,932,100,415,933,100,587,933,100],[500,932,100,414,933,100,586,933,100],[499,932,100,412,933,100,585,933,100],[497,932,100,411,933,100,584,933,100],[496,932,100,410,933,100,582,933,100],[495,932,100,409,933,100,581,933,100],[494,932,100,408,933,100,580,933,100],[493,932,100,407,933,100,579,933,100],[492,932,100,406,933,100,578,933,100],[491,932,100,405,933,100,578,933,100],[491,932,100,405,933,100,577,933,100],[490,932,100,404,933,100,576,933,100],[490,932,100,404,933,100,576,933,100],[490,932,100,404,933,100,576,933,100],[490,932,100,404,933,100,576,933,100],[490,932,100,405,933,100,576,933,100],[491,932,100,405,933,100,576,933,100],[491,932,100,406,933,100,577,933,99],[492,932,100,407,933,100,578,933,99],[493,932,100,407,933,100,578,933,99],[494,932,100,409,933,100,579,933,99],[495,932,100,410,933,99,580,933,99],[496,932,100,411,933,99,581,933,99],[497,932,100,412,933,99,583,933,98],[499,932,100,414,933,99,584,933,98]],"hotspot":[14,16],"points":{"32":[7,14],"48":[11,21],"64":[14,28],"96":[22,43]}},{"id":"no-drop","name":"禁止放置","action":"护住草莓","group":"拖放","cue":"抱着草莓小心后退","frames":40,"still":17,"ground":[[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,89,586,933,100],[500,932,100,415,933,79,586,933,100],[500,932,100,415,933,69,586,933,100],[500,932,100,415,933,60,585,933,100],[500,932,100,415,933,52,586,933,100],[501,932,100,416,933,46,586,933,99],[502,932,100,417,933,40,588,933,99],[504,932,100,419,933,36,590,933,99],[507,932,100,421,933,34,592,933,99],[509,932,100,424,933,33,595,933,99],[512,932,100,427,933,34,597,933,99],[515,932,100,429,933,36,600,933,99],[517,932,100,432,933,40,603,933,99],[519,932,100,434,933,46,605,933,99],[521,932,100,436,933,52,606,933,100],[522,932,100,437,933,60,608,933,100],[523,932,100,437,933,69,608,933,100],[522,932,100,437,933,79,608,933,100],[521,932,100,436,933,89,607,933,100],[520,932,100,434,933,99,606,933,100],[518,932,100,432,933,99,604,933,91],[515,932,100,430,933,99,601,933,81],[513,932,100,427,933,99,599,933,72],[510,932,100,424,933,99,596,933,64],[507,932,100,422,933,99,594,933,56],[505,932,100,419,933,99,591,933,50],[503,932,100,417,933,99,589,933,45],[501,932,100,416,933,99,588,933,41],[500,932,100,415,933,99,587,933,39],[500,932,100,414,933,99,587,933,38],[500,932,100,414,933,99,587,933,39],[500,932,100,414,933,99,586,933,41],[500,932,100,414,933,99,586,933,45],[500,932,100,414,933,99,586,933,50],[500,932,100,414,933,99,586,933,56],[500,932,100,414,933,99,586,933,64],[500,932,100,414,933,99,586,933,72],[500,932,100,414,933,99,586,933,81],[500,932,100,415,933,99,586,933,91]],"hotspot":[13,15],"points":{"32":[7,14],"48":[10,22],"64":[14,29],"96":[21,44]}},{"id":"picker","name":"吸取颜色","action":"试试颜色","group":"工具","cue":"把画笔蘸进莓果红","frames":44,"still":12,"ground":[[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,99,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,96,586,933,100],[500,932,100,415,933,96,586,933,100],[500,932,100,415,933,95,586,933,100],[500,932,100,415,933,95,586,933,100],[500,932,100,415,933,95,586,933,100],[500,932,100,416,933,94,586,933,100],[500,932,100,416,933,94,586,933,100],[500,932,100,416,933,93,586,933,100],[500,932,100,416,933,93,586,933,100],[500,932,100,416,933,93,586,933,100],[500,932,100,416,933,93,587,933,100],[500,932,100,416,933,93,587,933,100],[500,932,100,416,933,93,587,933,100],[500,932,100,416,933,93,587,933,100],[500,932,100,416,933,93,587,933,100],[500,932,100,416,933,93,587,933,100],[500,932,100,416,933,93,587,933,100],[500,932,100,415,933,94,587,933,100],[500,932,100,415,933,94,587,933,100],[500,932,100,415,933,94,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,95,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,96,587,933,100],[500,932,100,415,933,97,587,933,100],[500,932,100,415,933,97,587,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,415,933,99,586,933,100]],"hotspot":[3,26],"points":{"32":[1,21],"48":[2,31],"64":[3,42],"96":[5,63]}},{"id":"erase","name":"橡皮擦","action":"擦掉痕迹","group":"工具","cue":"抱着橡皮来回擦一擦","frames":36,"still":9,"ground":[[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,585,933,98],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,96],[500,932,100,414,933,100,585,933,96],[500,932,100,414,933,100,585,933,96],[500,932,100,414,933,100,585,933,96],[500,932,100,414,933,100,585,933,97],[500,932,100,414,933,100,585,933,99],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,99,586,933,100],[500,932,100,414,933,98,586,933,100],[500,932,100,414,933,98,587,933,100],[500,932,100,414,933,98,587,933,100],[500,932,100,414,933,98,587,933,100],[500,932,100,414,933,99,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,587,933,100],[500,932,100,413,933,100,586,933,100],[500,932,100,413,933,100,586,933,100],[500,932,100,413,933,100,586,933,99],[500,932,100,413,933,100,586,933,99],[500,932,100,413,933,100,586,933,99],[500,932,100,413,933,100,586,933,100],[500,932,100,413,933,100,586,933,100],[500,932,100,414,933,100,586,933,100],[500,932,100,414,933,100,587,933,100],[500,932,100,414,933,99,587,933,100],[500,932,100,414,933,98,587,933,100],[500,932,100,415,933,97,587,933,100],[500,932,100,415,933,97,587,933,100],[500,932,100,415,933,97,586,933,100],[500,932,100,415,933,98,586,933,100],[500,932,100,415,933,99,586,933,100]],"hotspot":[3,22],"points":{"32":[1,18],"48":[2,27],"64":[3,37],"96":[5,55]}}];
/* Snowberry • 20 fps sprite playback and pointer reactions.
 *
 * source(outfit, id) returns {src, frames, cols: 8} for a row-major sheet
 * of square, transparent frames. The canvas width and height attributes set
 * the drawing resolution. Use a fixed, pointer-events:none canvas at (0,0)
 * when passing a follow target. The native cursor is never hidden or moved.
 * Optional still is a zero-based frame for an explicitly paused preview.
 */

const sheets = new Map();
// End times in milliseconds from the stop. The first six seconds are
// quiet. Each subsequent action gets one uncut 20 fps cycle.
const rests = [
  [['curious',8400],['inspect',11200],['sing',14400],['dance',16800]],
  [['curious',8400],['sweep',10800],['water',13200],['snack',15200],['yawn',17600]],
  [['stretch',8400],['clap',10400],['laugh',12400],['love',14400],['sparkle',16400]],
  [['surprise',7600],['shiver',10000],['sneeze',12000],['sigh',14000],['idea',16000]],
];
const heroRests = [
  ['arrow', 'curious', 'arrow', 'inspect', 'arrow', 'sing', 'dance', 'arrow', 'nap'],
  ...rests.slice(1).map(story=>['arrow','arrow',...story.map(([id])=>id),'arrow','nap']),
];
const locomotion = new Set(['walk','run','rise','dive','climb','glide']);
const mirrored = new Set(['walk','run','brake','climb','glide','tug']);
const stride = id => locomotion.has(id);
const clamp = (value, lo, hi) => Math.max(lo,Math.min(hi,value));

// A coarse touch target allows a little more imprecision than a mouse.
function tapAt(last, x, y, touch, count = 1) {
  const time = performance.now();
  const repeat = last && last.touch === touch && time - last.time < (touch ? 460 : 400)
    && Math.hypot(x - last.x, y - last.y) < (touch ? 28 : 12);
  if (count === 1 && repeat) count = last.count + 1;
  count = (count - 1) % 3 + 1;
  return {id: ['joy', 'shy', 'dance'][count - 1], x, y, time, touch, count};
}

// The enlarged idle loop alone costs nearly 50 MiB decoded. In the shared
// 24 MP cache give recent <=128 px clips first claim on 7 MP, enough for
// the eight-way warmup plus four gestures (6.625 MP). A big mirror upgrade
// must not displace the very next step, landing or reversal at the pointer.
function trimSheets() {
  let pixels = 24 * 1024 * 1024, small = 7 * 1024 * 1024, slots = 24;
  const regular = [];
  for (const [key, item] of [...sheets].reverse()) {
    if (!item.pixels) continue;
    if (slots === 24 || (item.compact && item.pixels <= small && slots > 6)) {
      if (item.compact) small -= item.pixels;
      pixels -= item.pixels;
      slots--;
    } else regular.push([key, item]);
  }
  for (const [key, item] of regular) {
    if (!slots || item.pixels > pixels) sheets.delete(key);
    else {
      pixels -= item.pixels;
      slots--;
    }
  }
}

function imageFor(src, secondary = false, cols = 8, urgent = false) {
  const cached = sheets.get(src);
  if (cached) {
    sheets.delete(src);
    sheets.set(src, cached);
    return cached.ready;
  }
  const image = new Image();
  image.decoding = 'async';
  if (urgent) image.fetchPriority = 'high';
  else if (secondary) image.fetchPriority = 'low';
  const entry = { pixels: 0 };
  entry.ready = new Promise((resolve, reject) => {
    image.onload = async () => {
      // Decode off the drawing path when possible. Some browsers reject
      // decode() for a valid, already available image, so retain onload.
      if (image.decode) await image.decode().catch(() => {});
      entry.pixels = image.naturalWidth * image.naturalHeight;
      entry.compact = image.naturalWidth <= cols * 128;
      trimSheets();
      resolve(image);
    };
    image.onerror = () => {
      sheets.delete(src);
      reject(new Error('Could not load ' + src));
    };
    image.src = src;
  });
  sheets.set(src, entry);
  return entry.ready;
}

async function readSheet(source, outfit, id, base, urgent) {
  const {src, frames, cols = 8, fps = 20, still} = source(outfit, id) || {};
  if (base && base.src === src) return base;
  if (!src || !Number.isInteger(frames) || frames < 1 ||
      !Number.isInteger(cols) || cols < 1 || !Number.isFinite(fps) || fps <= 0 ||
      (still != null && !Number.isInteger(still))) {
    throw new Error('Invalid sprite descriptor for ' + id);
  }
  const image = await imageFor(src, !!base, cols, urgent);
  const side = image.naturalWidth / cols;
  if (!side || !Number.isInteger(side) || image.naturalHeight < Math.ceil(frames / cols) * side) {
    throw new Error('Unexpected sprite dimensions for ' + id);
  }
  return {src, image, side, frames, cols, duration: frames * 1000 / fps, still};
}

function paint(ctx, sheet, frame, right) {
  const {image, side, cols} = sheet;
  const {width, height} = ctx.canvas;
  ctx.clearRect(0, 0, width, height);
  ctx.save();
  if (right) {
    ctx.translate(width, 0);
    ctx.scale(-1, 1);
  }
  ctx.imageSmoothingQuality = 'high';
  ctx.drawImage(image, frame % cols * side, Math.floor(frame / cols) * side, side, side,
    0, 0, width, height);
  ctx.restore();
}

// A separate 360° render lets the visitor actually turn the model. A horizontal
// drag has priority over a tap, but never consumes vertical page scrolling.
function turntable(button, canvas, spinButton, {
  source, outfit, available, animated, onChange, onFrame, onError,
}) {
  const context=canvas.getContext('2d');
  let pointer, sequence, spinning, hideTimer, suppressUntil=0;
  let turns=0, visible=false;

  function clearTimers(){
    cancelAnimationFrame(spinning);
    clearTimeout(hideTimer);
  }
  function stop(){
    clearTimers();
    sequence=pointer=null;
    turns=0;
    button.classList.remove('turning');
    spinButton.removeAttribute('aria-busy');
    if(visible){
      visible=false;
      onChange(false);
    }
  }
  function draw(){
    const sheet=sequence?.sheet;
    if(!sheet)return;
    const step=Math.round(turns*sheet.frames);
    const frame=(step%sheet.frames+sheet.frames)%sheet.frames;
    paint(context,sheet,frame,false);
    onFrame?.(frame);
    if(!visible){
      visible=true;
      button.classList.add('turning');
      onChange(true);
    }
  }
  function prepare(){
    clearTimers();
    if(sequence)return sequence;
    const current=sequence={};
    spinButton.setAttribute('aria-busy','true');
    readSheet(source,outfit(),'spin').then(sheet=>{
      if(sequence!==current)return;
      spinButton.removeAttribute('aria-busy');
      current.sheet=sheet;
      draw();
      current.ready?.();
    },()=>{
      if(sequence!==current)return;
      stop();
      onError();
    });
    return current;
  }
  function ready(fn){
    const item=prepare();
    if(item.sheet)fn();
    else item.ready=fn;
  }
  function rotate(to,duration){
    const from=turns, start=performance.now();
    function frame(){
      const fraction=Math.min(1,(performance.now()-start)/duration);
      turns=from+(to-from)*(.5-.5*Math.cos(fraction*Math.PI));
      draw();
      if(fraction<1)spinning=requestAnimationFrame(frame);
      else stop();
    }
    frame();
  }
  function inspect(delta){
    ready(()=>{
      turns+=delta;
      draw();
      hideTimer=setTimeout(stop,2400);
    });
  }
  spinButton.addEventListener('click',()=>{
    if(!available())return;
    if(!animated())return inspect(.25);
    if(visible)return stop();
    ready(()=>rotate(1,2450));
  });
  button.addEventListener('keydown',e=>{
    if(!available() || !['ArrowLeft','ArrowRight'].includes(e.key))return;
    e.preventDefault();
    inspect(e.key==='ArrowLeft'?-.0625:.0625);
  });
  button.addEventListener('pointerdown',e=>{
    if(!available() || !e.isPrimary || e.button!==0)return;
    suppressUntil=0;
    pointer={id:e.pointerId,x:e.clientX,y:e.clientY,from:turns,drag:false};
  });
  button.addEventListener('pointermove',e=>{
    if(!pointer || pointer.id!==e.pointerId || !available())return;
    const dx=e.clientX-pointer.x;
    if(!pointer.drag){
      if(Math.abs(dx)<7 || Math.abs(dx)<Math.abs(e.clientY-pointer.y))return;
      pointer.drag=true;
      button.setPointerCapture?.(e.pointerId);
      prepare().ready=null;
    }
    turns=pointer.from+dx/Math.max(180,button.offsetWidth*1.13);
    draw();
  });
  function finish(e){
    if(!pointer || pointer.id!==e.pointerId)return;
    const wasDrag=pointer.drag;
    pointer=null;
    if(!wasDrag)return;
    suppressUntil=performance.now()+420;
    ready(()=>{
      hideTimer=setTimeout(()=>{
        if(!animated())return stop();
        const front=Math.round(turns);
        rotate(front,180+Math.abs(front-turns)*1350);
      },animated()?550:2200);
    });
  }
  button.addEventListener('pointerup',finish);
  button.addEventListener('lostpointercapture',finish);
  button.addEventListener('pointerleave',()=>{ if(!pointer?.drag)pointer=null; });
  button.addEventListener('pointercancel',stop);
  window.addEventListener('blur',stop);
  window.addEventListener('keydown',e=>{if(e.key==='Escape')stop();});
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
  return {
    stop,
    takeClick(e){
      if(e.detail && performance.now()<suppressUntil)return true;
      stop();
      return false;
    },
  };
}

// Closed-form critically damped spring. Only the companion trails the pointer.
function axis() {
  let x, v = 0;
  return (target, dt, jump) => {
    if (jump) { x = target; v = 0; }
    const decay = Math.exp(-34 * dt);
    const drift = (v + 34 * (x - target)) * dt;
    x = target + (x - target + drift) * decay;
    v = (v - 34 * drift) * decay;
    return Math.round(x * 2) / 2;
  };
}

// Switch sides near the window edge. Different enter and leave thresholds
// prevent chattering while moving along a narrow strip at the screen edge.
function anchor() {
  let flipped = false;
  return (p, size, limit, gap, reverse = false, reserve = 0) => {
    const room = reverse ? p : limit - p;
    flipped = room < size * (flipped ? 1.27 : 1) + gap + reserve && limit-room >= size+gap;
    const value = p + (flipped !== reverse ? -size-gap : gap);
    return Math.max(0, Math.min(limit - size, value));
  };
}

// Offsets from the real hotspot, also used by the desktop-size sample.
// The arrow extends 21 px to the right. A larger transparent canvas already
// gives the shoulder some space. On touch leave room for a fingertip.
const clearance=(touch,pull)=>touch?26:9+12*pull;
function followerOffsets(edge, gap, hanging, touch = false) {
  const side=gap+Math.max(0,21-edge*.20);
  return {side, crown:-edge/2, drop:gap+clearance(touch,hanging?1:0)};
}

// Apply inertia only to the mascot. Keep its entire canvas clear of the
// hotspot, including halfway through a flip near the lower screen edge.
function followerPosition() {
  const springX=axis(), springY=axis(), anchorX=anchor(), anchorY=anchor();
  const ease=v=>{v=clamp(v,0,1);return v*v*(3-2*v);};
  let turn, sideways, held=0, crossRight, lastX, velocity=0;
  return (x,y,edge,gap,hanging,touch,dt,jump) => {
    const w=window.innerWidth, h=window.innerHeight;
    const maxX=Math.max(0,w-edge), maxY=Math.max(0,h-edge);
    const {side:reach,crown,drop}=followerOffsets(edge,gap,hanging,touch);
    const side=anchorX(x,edge,w,reach,false,edge*.3);
    const right=Number(side>=x);
    const center=clamp(x+crown,0,maxX);
    // Allow enough space to swing aside while approaching the edge.
    const reserve=Math.max(40,edge*.56);
    const below=Number(anchorY(y,edge,h,drop,touch,reserve)>=y);
    jump ||= turn===undefined;
    if(jump){
      sideways=right;
      turn=below;
      held=hanging?1:0;
      velocity=0;
      lastX=x;
    }
    velocity+=((x-lastX)/Math.max(dt,.004)-velocity)*(1-Math.exp(-dt/.045));
    lastX=x;
    held=clamp(held+(hanging?1:-1)*dt/.15,0,1);
    sideways+=clamp(right-sideways,-dt/.146,dt/.146);
    const pull=ease(held), swing=.29, travel=.585;
    // Choose one side for the crossing, including a short look ahead.
    // An independent left/right anchor could flip right under the cursor.
    if((turn===1 || turn===0) && turn!==below){
      const forecast=x+velocity*travel*.56;
      const room=right?w-Math.max(x,forecast):Math.min(x,forecast);
      crossRight=!hanging && room>=edge+reach+.5*reserve ? !!right :
        x+clamp(forecast-x,-.42*edge,.42*edge)<w/2;
    }
    // 'turn' is always 0 above and 1 below. Reversing or releasing a
    // drag partway through the arc must continue from the visible pose.
    let phase=below?turn:1-turn;
    if(phase<1){
      phase=Math.min(1,phase+dt/travel);
      // Advance a rapidly approaching boundary, first passing to the
      // side of the pointer, then finishing before the corner closes.
      const vertical=below?y-edge-gap:maxY-gap-y;
      const horizontal=crossRight?maxX-gap-x:x-edge-gap;
      const approach=clamp((crossRight?1:-1)*velocity*.21,1,reserve);
      phase=Math.max(phase,swing*clamp(1-vertical/reserve,0,1),
                     (1-swing)*clamp(1-horizontal/approach,0,1));
    }
    turn=below?phase:1-phase;
    const outside=ease(Math.min(turn,1-turn)/swing);
    const pass=ease((turn-swing)/(1-2*swing));
    const rest=x-edge-reach+(edge+2*reach)*ease(sideways);
    let left=clamp(springX(hanging?center:rest,dt,jump),0,maxX);
    const limit=edge*.28;
    left+=pull*(clamp(left,center-limit,center+limit)-left);
    const across=clamp(crossRight?x+reach:x-edge-reach,0,maxX);
    left+=(across-left)*outside;
    const slack=clearance(touch,pull);
    const drift=springY(y,dt,jump)-y;
    const lag=(drift+pull*(clamp(drift,-edge*.09,edge*.09)-drift))*(1-outside);
    const high=y-edge-gap-slack+Math.min(lag,slack);
    const low=y+gap+slack+Math.max(lag,-slack);
    const top=clamp(high+pass*(low-high),0,maxY);
    // Small viewports, configuration changes and flings can consume a
    // margin in one tick. Correct to the closest available side.
    if(Math.max(left-x,x-left-edge,top-y,y-top-edge)<gap-1e-6){
      const closest=(p,v,max)=>{
        const near=p-edge-gap, far=p+gap;
        if(near>=0 && (far>max || v+edge/2<=p))return near;
        return far<=max?far:Infinity;
      };
      const clearX=closest(x,left,maxX), clearY=closest(y,top,maxY);
      if(Math.abs(clearX-left)<Math.abs(clearY-top))left=clearX;
      else if(Number.isFinite(clearY))return [left,clearY];
    }
    return [left,top];
  };
}

// Classify the *filtered* velocity, with a six-degree dead band on both
// sides of sector edges. Vertical travel stays frontal through small jitters.
function travelBand(x,y,previous) {
  const angle = Math.atan2(Math.abs(y),Math.abs(x)) * 180 / Math.PI;
  const low = 22.5 + (!previous ? 0 : previous === 'across' ? 6 : -6);
  const high = 67.5 + (!previous ? 0 : previous === 'vertical' ? -6 : 6);
  return angle <= low ? 'across' : angle >= high ? 'vertical' : 'diagonal';
}

// Compare one deliberate outline after the pointer settles. Distances are
// measured in the drawing's own bounding box, with positive y downwards.
function drawnPose(trail) {
  if (trail.length<10 || trail.at(-1).time-trail[0].time<180) return null;
  const path=[trail[0]];
  for (const p of trail) {
    const last=path.at(-1);
    if (Math.hypot(p.x-last.x,p.y-last.y)>=3) path.push(p);
  }
  if (path.length<10 || path.at(-1).time-path[0].time<180) return null;
  const xs=path.map(p=>p.x), ys=path.map(p=>p.y);
  const left=Math.min(...xs), top=Math.min(...ys);
  const width=Math.max(...xs)-left, height=Math.max(...ys)-top;
  if (Math.min(width,height)<52 || Math.max(width,height)>620 ||
      width/height<.56 || width/height>1.8) return null;
  const q=path.map(p=>[(p.x-left)/width,(p.y-top)/height]);
  const [x0,y0]=q[0], [x1,y1]=q.at(-1);
  const gap=Math.hypot(x0-x1,y0-y1);
  let length=0, area=0;
  for (let i=0;i<q.length;i++) {
    const [x,y]=q[i], [u,v]=q[(i+1)%q.length];
    if (i<q.length-1) length+=Math.hypot(x-u,y-v);
    area+=x*v-u*y;
  }
  // An open Z must visit the two corners in order and stay near its bars.
  if (x0<.18 && y0<.18 && x1>.82 && y1>.82 && length>=2.85 && length<=4.12) {
    let stage=0, error=0;
    for (const [x,y] of q) {
      if (!stage && x>.80 && y<.195) stage=1;
      else if (stage===1 && x<.20 && y>.805) stage=2;
      error+=Math.min(y,1-y,Math.abs(x+y-1)*Math.SQRT1_2);
    }
    if (stage===2 && error/q.length<.093) return 'yawn';
  }
  if (gap>.23 || length+gap<2.65 || length+gap>4.22) return null;
  area=Math.abs(area)/2;
  // Require a heart's cleft, two lobes and lower tip. A circle may start
  // anywhere or turn in either direction, but must stay round throughout.
  const dip=q.some(([x,y])=>x>.392 && x<.608 && y>.147 && y<.451);
  if (area>.4 && area<.78 && dip &&
      q.some(([x,y])=>x>=.08 && x<=.375 && y<.11) &&
      q.some(([x,y])=>x>=.625 && x<=.92 && y<.11) &&
      q.some(([x,y])=>x>.32 && x<.68 && y>.922)) return 'love';
  if (area>.618 && area<.887 && !dip) {
    const radii=q.map(([x,y])=>Math.hypot(x-.5,y-.5));
    if (Math.min(...radii)>.295 &&
        radii.reduce((sum,r)=>sum+Math.abs(r-.5),0)/q.length<.086) return 'sparkle';
  }
  return null;
}

// Retain only relative movement for the current freehand gesture. No
// pointer events, targets or screen coordinates are stored in this buffer.
function gestureDetector() {
  const trail=[];
  let x=0, y=0, anchor, pen, match, longStroke=false;
  let cooldown=-Infinity, blocked=-Infinity;

  function clear() {
    trail.length=0;
    x=y=0;
    anchor=pen=null;
    longStroke=false;
    match=undefined;
    blocked=-Infinity;
  }
  function move(dx,dy,now) {
    if (now<cooldown) return;
    if (trail.length && now-trail.at(-1).time>250) clear();
    if (now<blocked || Math.hypot(dx,dy)>160) {
      clear();
      blocked=now+130;
      return;
    }
    x+=dx;
    y+=dy;
    // Once qualified, allow tiny hand tremors while she settles. They
    // must not push the first stroke outside the 750 ms window.
    if (anchor && Math.hypot(x-anchor.x,y-anchor.y)<=4) return;
    anchor=null;
    match=undefined;
    if (!trail.length) {
      pen={x:0,y:0,time:now};
      trail.push(pen);
    }
    // Ordinary travel can last longer than a drawing. Discard the outline
    // but keep recognizing a quick shake at the end of such a movement.
    if (now-trail[0].time>2500) longStroke=true;
    if (longStroke) while (trail[0].time<now-750) trail.shift();
    if (trail.length===256) {
      for (let i=1;i<128;i++) trail[i]=trail[2*i];
      trail[128]=trail[255];
      trail.length=129;
    }
    const p={x,y,time:now};
    trail.push(p);
    if (Math.hypot(x-pen.x,y-pen.y)>=3) pen=p;
    if (trail.length>=5 && (alternating('x','y') || alternating('y','x'))) anchor=p;
  }
  // Look back from each possible endpoint to ignore the approach. A turn
  // requires 24 px in the opposite direction and a narrow cross-axis span.
  function alternating(axis,cross) {
    const end=trail.at(-1);
    let lo=end[axis], hi=lo, near=end[cross], far=near;
    let count=0, direction=0, extreme;
    for (let i=trail.length-2;i>=0;i--) {
      const p=trail[i], value=p[axis];
      if (p.time<end.time-750) return false;
      near=Math.min(near,p[cross]);
      far=Math.max(far,p[cross]);
      if (far-near>32) return false;
      lo=Math.min(lo,value);
      hi=Math.max(hi,value);
      if (!direction) {
        if (hi-lo<24) continue;
        direction=value===hi ? 1 : -1;
        extreme=value;
        count=1;
      } else if ((value-extreme)*direction>=0) extreme=value;
      else if ((extreme-value)*direction>=24) {
        extreme=value;
        direction=-direction;
        count++;
      }
      if (count>=4 && far-near <= .7*(hi-lo)) return true;
    }
    return false;
  }
  function stop(now) {
    if (!trail.length) return;
    const quiet=now-trail.at(-1).time;
    if (quiet>250) return clear();
    const still=anchor ? quiet : now-pen.time;
    if (still<86) return;
    // Only a qualified gesture can bridge the interval after the normal
    // skid. Keep walking through this beat to avoid a flash of braking.
    if (match===undefined) match=anchor ? 'shiver' : longStroke ? null : drawnPose(trail);
    // A slowly drawn heart can linger at its tip before turning back.
    // Wait for real stillness. Bound tiny end-of-stroke jitter to 250 ms.
    if (quiet<(anchor?90:130) && still<250) return match ? 'pending' : null;
    const id=match;
    clear();
    if (id) cooldown=now+4000;
    return id;
  }
  return {move, stop, clear};
}

function pointerDriver(canvas, zone, listen, canMove, sync, onHide, tuning) {
  const follow=followerPosition();
  const drawing=gestureDetector();
  let x, y, px, py, jump, active = false, touch, pressed, tap, context;
  let activePointerId = null, trackButtons = false;
  let speed = 0, turn = 0, right = false, lastMove, activity;
  let lastRun = -Infinity, distanceRun = 0;
  let vx=0, vy=0, band, sprint=false, pace=1, downward=false;
  let startX=0, startY=0, anchorX, anchorY;
  let pendingBand=null, turnAt=0;
  let motion, reaction, hideAt = Infinity;
  let restIndex=0, rested=false;

  function wake(now) {
    if (rested) restIndex=(restIndex+1)%rests.length;
    rested=false;
    activity=now;
  }

  function clearMotion() {
    lastRun = -Infinity;
    motion = band = pendingBand = null;
    speed = distanceRun = vx = vy = turn = startX = startY = 0;
    sprint = false;
    pace = 1;
  }

  function hide() {
    if (!active) return;
    active = false;
    activePointerId = null;
    trackButtons = false;
    pressed = motion = reaction = tap = null;
    hideAt = Infinity;
    drawing.clear();
    clearMotion();
    canvas.style.visibility = 'hidden';
    sync();
    onHide();
  }

  function position(e) {
    if (!e.isPrimary || !canMove(e)) return;
    // Mouse, pen and touch each have their own primary pointer. A hover or
    // second device must not move the anchor of a held tap or drag.
    if ((pressed || trackButtons) && activePointerId !== e.pointerId) return;
    const previousContext=context;
    context = e.target.closest?.('[data-snowberry]')?.dataset.snowberry;
    if (context === 'off') {
      // A control owns gestures that begin on it. Moving a held character
      // across that control must not drop her in the middle of a drag.
      if (!pressed || e.type === 'pointerdown') return hide();
      context = undefined;
    }
    const now = performance.now();
    touch = e.pointerType === 'touch';
    const changed = x !== e.clientX || y !== e.clientY;
    if (!active || activePointerId!==e.pointerId || touch || pressed ||
        trackButtons || e.buttons || e.type==='pointerdown') {
      drawing.clear();
      if (reaction?.drawn) reaction=null;
    } else if (changed) drawing.move(e.clientX-x,e.clientY-y,now);
    activePointerId = e.pointerId;
    x = e.clientX;
    y = e.clientY;
    if (!active) {
      active = jump = true;
      px = anchorX = x;
      py = anchorY = y;
      lastMove = now;
      wake(now);
      sync();
    }
    if (changed) {
      hideAt = Infinity;
      // Sensor jitter after a real movement must not make the feet keep
      // walking on the spot. The first event after a pause still wakes her
      // immediately, even a tiny nudge within a hovered link.
      // Measure actual travel so a slow diagonal counts as much as a
      // horizontal stroke. A pen wavering from -2 px to +2 px can rest.
      if (context!==previousContext || now-lastMove>=86 ||
          Math.hypot(x-anchorX,y-anchorY)>4) {
        anchorX=x;
        anchorY=y;
        wake(now);
      }
      lastMove = now;
      if (reaction) {
        const drift=Math.hypot(x-reaction.x,y-reaction.y);
        if (reaction.drawn) {
          if (drift>=12) {
            // The last few pixels may have been sub-threshold nudges.
            // Count the full displacement for the very first new step.
            px=reaction.x;
            py=reaction.y;
            reaction=null;
          }
        } else if (drift>9) reaction=null;
      }
      if (pressed) {
        const distance = Math.hypot(x - pressed.x, y - pressed.y);
        if (distance > (touch ? 9 : 5)) pressed.drag = true;
        if (distance >= 24) pressed.lift = true;
      }
    }
    return true;
  }

  function press(secondary = false) {
    reaction = null;
    clearMotion();
    hideAt = Infinity;
    wake(performance.now());
    if (secondary) {
      pressed = tap = null;
      reaction = {id: 'context', x, y};
    } else pressed = {x, y, time: activity};
  }

  function release() {
    const now = performance.now();
    wake(now);
    if (pressed.drag) {
      tap = null;
      reaction = {id: pressed.lift ? 'land' : 'person', released: !!pressed.lift, x, y};
    } else if (now - pressed.time < 430) {
      reaction = tap = tapAt(tap, x, y, touch);
    } else tap = null;
    if (touch) hideAt = now + (reaction ? 3200 : 350);
    pressed = null;
    clearMotion();
  }

  const hasButtonMask = e => (e.pointerType === 'mouse' || e.pointerType === 'pen')
    && Number.isInteger(e.buttons);

  listen(zone, 'pointerover', position);
  listen(zone, 'contextmenu', drawing.clear);
  listen(zone, 'pointerdown', e => {
    if (!position(e)) return;
    trackButtons = hasButtonMask(e) && e.buttons !== 0;
    if (e.button === 0) press();
    else if (e.button === 2 && !pressed) press(true);
  });
  listen(zone, 'pointermove', e => {
    if (!position(e) || !hasButtonMask(e)) return;
    // Only the first button generates pointerdown and the last generates
    // pointerup. Follow bit 0 in between, once a nonzero mask is observed
    // for a press begun here. Synthetic events may omit buttons or keep it 0.
    if (!trackButtons && !(pressed && e.buttons)) return;
    trackButtons = e.buttons !== 0;
    if (e.buttons & 1) {
      if (!pressed) press();
    } else if (pressed) release();
  });
  listen(zone, 'pointerup', e => {
    if (!e.isPrimary || activePointerId !== e.pointerId) return;
    trackButtons = false;
    if (!pressed || (e.button !== 0 && !(hasButtonMask(e) && e.buttons === 0))) return;
    if (position(e)) release();
  });
  listen(zone, 'pointercancel', e => {
    if (e.isPrimary && activePointerId === e.pointerId && canMove(e)) hide();
  });
  listen(zone, 'pointerout', e => {
    if (!e.isPrimary || activePointerId !== e.pointerId || zone.contains(e.relatedTarget)) return;
    // Touch synthesizes pointerout immediately after pointerup. Let the tap
    // or landing finish, but discard a press if the owner leaves mid-drag.
    if (e.pointerType !== 'touch' || pressed) hide();
  });
  listen(window, 'blur', hide);
  listen(window, 'keydown', e => { if (e.key === 'Escape' || e.key === 'Tab') hide(); });

  function step(now, dt) {
    if (now >= hideAt) return hide();
    const gap = tuning.gap ?? 8;
    const hanging = pressed?.lift || reaction?.released;
    const edge = canvas.offsetWidth;
    const [left,top]=follow(x,y,edge,gap,hanging,touch,dt,jump);
    const transform = 'translate3d(' + left + 'px, ' + top + 'px, 0px)';
    if (canvas.style.transform !== transform) canvas.style.transform = transform;
    jump = false;
    const dx = x - px, dy = y - py;
    px = x;
    py = y;
    const gesture=drawing.stop(now);
    if (gesture==='pending') return motion;
    if (gesture) {
      clearMotion();
      reaction={id:gesture,drawn:true,x,y};
    }
    if (reaction) return reaction.id;
    // Filter distance per second to behave similarly on 60 and 120 Hz screens.
    const d = Math.max(.004, dt);
    const distance = Math.hypot(dx, dy);
    const instant = distance / d;
    const smooth = 1 - Math.exp(-d / .042);
    speed += (Math.min(3600, instant) - speed) * smooth;
    // Average tiny direction changes over a longer window. A one-pixel
    // wobble can otherwise look like diagonal travel at 120 Hz.
    const precise = Math.max(Math.abs(dx),Math.abs(dy))<=4 && Math.hypot(vx,vy)<155;
    const heading = precise ? 1-Math.exp(-d/.115) : smooth;
    vx += (dx/d-vx)*heading;
    vy += (dy/d-vy)*heading;
    if (!band) {
      startX+=dx;
      startY+=dy;
    }
    if (distance && (band || Math.max(Math.abs(startX), Math.abs(startY)) >= 5)) {
      const fresh = !band || band === 'vertical';
      const next = band ? travelBand(vx,vy,band) : travelBand(startX,startY);
      if (next === band) pendingBand=null;
      else {
        if (pendingBand !== next) { pendingBand=next; turnAt=now; }
        // On a sharp direction change, a brief deceleration can look like
        // one frame of slow walking. Let the next sector settle first.
        if (!band || now-turnAt >= 25 || instant >= 1080 || speed >= 700) {
          band=next;
          pendingBand=null;
        }
      }
      if (Math.abs(vy)>12) downward=vy>0;
      if (band !== 'vertical') {
        // Commit the facing with the first step. Keep the four-pixel
        // deadband for reversals while already walking.
        turn = clamp((turn*dx < 0 ? 0 : turn) + dx,-4,4);
        if (fresh) right = vx > 0;
        else if (Math.abs(turn) === 4 && (pressed || band==='across' ||
            (dy && (dy>0)===downward && !pendingBand))) right = turn > 0;
      }
    }
    if (pressed) {
      const held = now - pressed.time;
      if (pressed.lift) return 'tug';
      if (pressed.drag || held > 320) return 'grabbing';
      return held > 120 ? 'grab' : (context || 'arrow');
    }
    const sensitivity = tuning.threshold ?? 1;
    const sudden = distance > 12 && instant > 1080*sensitivity;
    const recent = now-lastMove < 86 && now-activity < 200;
    // The speed of a trembling pen can be high with very little progress.
    // Keep the pace tied to net movement during fine pointing.
    const paceSpeed = precise ? Math.min(speed, Math.hypot(vx,vy)+14) : speed;
    if (band && recent && (paceSpeed > (motion ? 20 : 44) || sudden || (motion && !distance))) {
      // Avoid inserting a single walk frame between a sprint and its skid.
      if (distance) {
        sprint = sudden || paceSpeed > (sprint ? 445 : 700)*sensitivity;
        motion = band === 'vertical' ? (downward ? 'dive' : 'rise') :
          band === 'diagonal' ? (downward ? 'glide' : 'climb') : sprint ? 'run' : 'walk';
        const rate = sprint ? .90 + .36 * clamp((paceSpeed-445)/1205,0,1)
                            : .78 + .42 * clamp((paceSpeed-45)/515,0,1);
        pace += (rate-pace)*(1-Math.exp(-d/.088));
        if (sprint) {
          distanceRun = distance + (now - lastRun < 175 ? distanceRun : 0);
          lastRun = now;
        }
      }
      return motion;
    }
    if (motion) {
      const skid = now - lastRun < 175 && distanceRun > 38;
      const vertical = band === 'vertical';
      clearMotion();
      if (skid) {
        reaction = {id: vertical ? 'land' : 'brake', x, y};
        return reaction.id;
      }
    } else if (now-lastMove >= 86 && (startX || startY || band)) clearMotion();
    // A link or text selection earns a short reaction, then the same quiet
    // idle cycle as the desktop app, even if the pointer stays on the link.
    rested=now-activity>=6000;
    return rested ? null : (context || null);
  }
  return {
    get active() { return active; },
    get right() { return right; },
    get pace() { return pace; },
    get vx() { return vx; },
    get vy() { return vy; },
    get reaction() { return reaction; },
    step, hide,
    idle(now) {
      const rest = now - activity;
      // Also used to prefetch the next sheet. Looking ahead must never
      // advance the sequence or count as another stop.
      if (rest<6000) return 'arrow';
      if (rest>=19800) return 'nap';
      for (const [id,end] of rests[restIndex]) if (rest<end) return id;
      return 'arrow';
    },
    finish(id) {
      if (reaction?.id === id) {
        reaction = null;
        if (touch && !pressed) hide();
      }
    },
  };
}

/**
 * A stationary hero by default. Set follow to document or an element for a
 * pointer companion. Use data-snowberry="text" etc. on contextual targets,
 * or data-snowberry="off" to keep a control clear. No input is consumed.
 * A follower responds to mouse and pen. Pass touch:true for a touch demo.
 * exclude skips listed automatic reactions. Explicit play(id) still works.
 * mirror:{canvas, source} enlarges a follower with an optional sharper atlas.
 * onHide fires once per departure. Re-entering triggers onChange again.
 */
function createMascot(canvas, {
  source, outfit = 'berry', follow, interaction, autoIdle = true, initial = 'arrow',
  touch = false, exclude = [], mirror, poster, rig, tuning = {}, onHide = () => {},
  enabled, onChange = () => {}, onFrame, onError = () => {},
} = {}) {
  const ctx = canvas.getContext('2d');
  const large = follow && mirror?.canvas && mirror.canvas !== canvas
    ? mirror.canvas.getContext('2d') : null;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const events = new AbortController();
  const listen = (element, type, handler) => element.addEventListener(type, handler,
    {signal: events.signal, passive: true});
  const failures = new Set();
  const excluded = new Set(exclude);
  excluded.delete('arrow');
  let previous, playing, request, manual, pointer, observer, frameRequest, hinted;
  let shown = true, mirrorVisible = true, dead = false, index = 0, phase = 0, firstPaint = 0, stamp;
  let paused = enabled === false, speed = 1;
  let restIndex=0, idle=heroRests[0];
  enabled ??= !reduced.matches;

  function draw(upgrade = false) {
    if (pointer && !pointer.active) return;
    if (!playing || playing.outfit !== outfit) {
      // A visible pointer should not have to wait for an entire atlas.
      // Reuse the cover but never count it as the start of a gesture.
      if (pointer && poster && canvas.style.visibility !== 'visible') {
        const image = poster(outfit);
        if (image?.complete && image.naturalWidth) {
          paint(ctx, {image, side:image.naturalWidth, cols:1}, 0, false);
          canvas.style.visibility = 'visible';
        }
      }
      return;
    }
    if (pointer && request !== playing) return;
    const {sheet, id} = playing;
    let frame = Math.min(sheet.frames - 1, Math.floor(phase * sheet.frames / sheet.duration));
    const right = mirrored.has(id) && pointer?.right;
    // The opposite half of the swing mirrors the body about the crown.
    // On a reversal keep her feet on the same arc, without resetting time.
    if (id==='tug' && right!==playing.firstRight) {
      frame=(frame+Math.floor(sheet.frames/2))%sheet.frames;
    }
    const key = frame * 2 + (right ? 1 : 0);
    if (sheet.live) {
      let rendered;
      try {
        rendered=rig.draw(ctx,mirrorVisible && large,{id,right:!!right,
          vx:pointer.vx,vy:pointer.vy,frame:phase*sheet.frames/sheet.duration});
      } catch {
        rig.release();
      }
      if (rendered==null) {
        // Go straight back to the matching atlas, retaining the clip clock.
        request=null;
        select(id);
        return;
      }
      frame=rendered;
    } else {
      if (stamp === key && !upgrade) return;
      if (stamp !== key) paint(ctx, sheet, frame, right);
      if (large && mirrorVisible) paint(large, playing.detail || sheet, frame, right);
    }
    if (pointer && canvas.style.visibility !== 'visible') canvas.style.visibility = 'visible';
    if (large && large.canvas.style.visibility !== 'visible') large.canvas.style.visibility = 'visible';
    if (sheet.live || stamp !== key) onFrame?.(frame, sheet.frames, id, !!right);
    stamp = key;
  }

  // The small sheet owns the clock. Upgrade only the enlarged image, in place,
  // after its matching low-resolution frame has already been presented.
  async function sharpen(take) {
    if (take.sheet.live || !mirrorVisible || take.upgrading || take.detail || !mirror.source ||
        mirror.source === source || navigator.connection?.saveData) return;
    take.upgrading = true;
    let detail;
    try {
      detail = await readSheet(mirror.source, take.outfit, take.id, take.sheet);
    } catch {
      return; // The enlarged view can keep playing from the original sheet.
    } finally {
      take.upgrading = false;
    }
    if (request !== take || detail === take.sheet || detail.frames !== take.sheet.frames) return;
    take.detail = detail;
    draw(true);
  }

  function select(id, restart = false) {
    if (dead) return;
    if (failures.has(id) || (!manual && excluded.has(id))) {
      pointer?.finish(id);
      if (manual?.id === id) manual = null;
      id = 'arrow';
    }
    if (pointer && !pointer.active) return;
    const gesture = manual ? null : pointer?.reaction;
    if(pointer)rig?.prepare(outfit);
    const live=!!(pointer && !manual && rig?.ready(outfit));
    if (!restart && request?.id === id && request.outfit === outfit &&
        request.live===live && request.gesture === gesture) return;
    const next = request = {id, outfit, gesture, live};
    const descriptor=live && source(outfit,id);
    const job=live ? Promise.resolve({live,frames:descriptor.frames,
      duration:descriptor.frames*1000/(descriptor.fps||20)}) :
      readSheet(source, outfit, id, null, !!pointer);
    job.then(sheet => {
      if (dead || request !== next) return;
      // Walk and run use the same footfall cycle at different clip lengths.
      const related = playing?.id === id || (stride(playing?.id) && stride(id));
      next.firstRight = pointer?.right;
      if (next.frame != null) {
        phase = Math.min(sheet.frames-1,next.frame) * sheet.duration / sheet.frames;
      } else if (related && !restart && playing.gesture === gesture) {
        phase = phase / playing.sheet.duration * sheet.duration;
        if (id==='tug') next.firstRight=playing.firstRight;
      } else if (manual && !enabled) {
        // When motion is paused, a deliberate preview still shows the action.
        const still = sheet.still ?? Math.floor(.4 * sheet.frames);
        phase = Math.max(0, Math.min(sheet.frames - 1, still)) * sheet.duration / sheet.frames;
      } else phase = 0;
      next.sheet = sheet;
      playing = next;
      stamp = undefined;
      draw();
      firstPaint = performance.now();
      onChange(id);
      if (large && request === next) sharpen(next);
    }, error => {
      if (dead || request !== next) return;
      failures.add(id);
      pointer?.finish(id);
      if (manual?.id === id) manual = null;
      if (id !== 'arrow') select('arrow');
      else if (playing || poster) pointer?.hide(); // avoid retaining the wrong outfit if fallback fails
      onError(id, error);
    });
  }

  function tick() {
    frameRequest = null;
    const now = performance.now();
    const delta = now - (previous ?? now);
    previous = now;
    // A cold decode can take longer than one tick. Do not spend the first
    // beats of a new gesture while its sheet is still being prepared.
    const tempo = pointer && !manual && stride(playing?.id) ? pointer.pace : 1;
    phase += Math.min(delta, now - firstPaint) * tempo * speed;
    if (playing && phase >= playing.sheet.duration) {
      phase %= playing.sheet.duration;
      if (request === playing) {
        if (manual) {
          if (!manual.loop) manual = null;
        } else if (pointer) {
          if (playing.gesture === pointer.reaction) pointer.finish(playing.id);
        } else if (autoIdle) index = Math.min(index+1,idle.length-1);
      }
    }
    if (pointer && !pointer.active) return;
    const action = pointer?.step(now, Math.min(.1, delta / 1000));
    if (pointer && !pointer.active) return;
    const rest = pointer ? (autoIdle ? pointer.idle(now) : 'arrow') : idle[index];
    select(manual?.id || action || rest);
    draw();
    // Decode the next idle sheet just before it will be visible. Interaction
    // stays on demand and a data-saver connection never prefetches anything.
    if (playing && !playing.sheet.live && autoIdle && !manual && !action && !navigator.connection?.saveData) {
      const next = pointer ? pointer.idle(now + 500) :
        phase + 500 >= playing.sheet.duration ? idle[Math.min(index+1,idle.length-1)] : rest;
      if (next !== rest && hinted !== next && !failures.has(next) && !excluded.has(next)) {
        hinted = next;
        readSheet(source, outfit, next).catch(() => {});
      }
    }
    sync();
  }

  function sync() {
    if (!dead && enabled && !document.hidden && shown && (!pointer || pointer.active)) {
      frameRequest ??= requestAnimationFrame(tick);
    } else {
      if (frameRequest != null) cancelAnimationFrame(frameRequest);
      previous = frameRequest = null;
    }
  }

  function enable(value = true) {
    paused = !value;
    enabled = !!value;
    if (!enabled) pointer?.hide();
    sync();
  }

  function restartIdle() {
    if (index>0) {
      restIndex=(restIndex+1)%heroRests.length;
      idle=heroRests[restIndex];
    }
    index=0;
  }

  function play(id, {loop = false} = {}) {
    manual = {id, loop};
    failures.delete(id);
    restartIdle();
    select(id, true);
  }

  if (follow) {
    canvas.style.visibility = 'hidden';
    if (large) large.canvas.style.visibility = 'hidden';
    const accepts = e => enabled && !document.hidden && (touch || e.pointerType !== 'touch');
    pointer = pointerDriver(canvas, follow, listen, accepts, sync, () => {
      // Invalidate both pending decodes, even if the same clip is next.
      request = playing = null;
      rig?.reset();
      if (large) large.canvas.style.visibility = 'hidden';
      onHide();
    }, tuning);
    if (large && 'IntersectionObserver' in window) {
      // Keep the small canvas and its clock running below the fold. On
      // re-entry show this exact frame, even if its large sheet is still cold.
      observer = new IntersectionObserver(([entry]) => {
        const wasVisible = mirrorVisible;
        mirrorVisible = entry.isIntersecting;
        if (dead || wasVisible || !mirrorVisible || !pointer.active ||
            !playing || request !== playing) return;
        draw(true);
        sharpen(playing);
      });
      observer.observe(large.canvas);
    }
  } else {
    if ('IntersectionObserver' in window) {
      observer = new IntersectionObserver(([entry]) => {
        shown = entry.isIntersecting;
        sync();
      });
      observer.observe(canvas);
    }
    select(initial);
  }
  if (interaction) {
    let last;
    listen(interaction, 'click', e => {
      if (follow && !touch && e.pointerType === 'touch') return;
      last = e.detail ? tapAt(last, e.clientX, e.clientY, e.pointerType === 'touch', e.detail) : null;
      const id = last?.id ?? 'joy';
      if (!excluded.has(id)) play(id);
    });
  }
  listen(reduced, 'change', () => {
    enabled = !paused && !reduced.matches;
    if (!enabled) pointer?.hide();
    sync();
  });
  listen(document, 'visibilitychange', () => {
    if (document.hidden) pointer?.hide();
    sync();
  });
  sync();
  return {
    get current() { return playing?.id ?? null; },
    get enabled() { return enabled; },
    enable, play,
    setRate(rate) {
      if (!pointer && Number.isFinite(rate)) speed = clamp(rate, .25, 2);
    },
    seek(frame) {
      // Pause the stationary preview. While decoding, attach a seek to the
      // matching request only so rapid outfit/clip switches cannot replay it.
      if (pointer || !request || dead || !Number.isInteger(frame)) return;
      enable(false);
      request.frame = Math.max(0,frame);
      if (request === playing) {
        const {duration,frames} = playing.sheet;
        phase = Math.min(frames-1,request.frame) * duration / frames;
        draw();
      }
    },
    idle() {
      manual = null;
      restartIdle();
      if (!pointer || pointer.active) select('arrow', true);
    },
    setOutfit(next) {
      if (outfit === next) return;
      outfit = next;
      hinted = null;
      failures.clear();
      if (pointer?.active && poster) {
        canvas.style.visibility = 'hidden';
        if (large) large.canvas.style.visibility = 'hidden';
        onHide();
      }
      if (!pointer || pointer.active) {
        const pending=request!==playing ? request?.frame : null;
        select(request?.id ?? 'arrow');
        // A seek issued before the old outfit decoded has no playing phase
        // to inherit. Carry that seek across to the same clip on the new sheet.
        if (pending!=null && request) request.frame=pending;
      }
    },
    warm(ids) {
      if(pointer && enabled)rig?.prepare(outfit);
      if(rig?.ready(outfit))return Promise.resolve(ids.map(()=>true));
      return Promise.all(ids.map(id => readSheet(source, outfit, id).then(() => true,
        err => { if (!dead) onError(id, err); return false; })));
    },
    destroy() {
      dead = true;
      pointer?.hide();
      rig?.release();
      events.abort();
      observer?.disconnect();
      playing = request = null;
      sync();
    },
  };
}


const $ = id => document.getElementById(id);
const all = query => [...document.querySelectorAll(query)];
const root = document.documentElement;
const mediaQuery = root.dataset.media ? '?v='+root.dataset.media : '';
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
const touch = matchMedia('(hover: none) and (pointer: coarse)');
const byId = Object.fromEntries(clips.map((clip, i) => [clip.id, {...clip,index:i}]));
const dl = 'https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/';
// A private preview opts in through the HTML, never a URL parameter.
// Only the all-in-one archive has desktop packages beside Snowberry-Preview.
const localPreview = root.hasAttribute('data-local');
const bundled = root.dataset.local==='../';
// One package per OS. Keep its link, requirements and walkthrough in sync.
const data = {
  Windows: {
    extension:'zip',
    needs:'Windows 10 / 11 · x64 · 未签名',
  },
  macOS: {
    extension:'zip',
    needs:'macOS 12+ 实验版 · 换箭头需另装 Mousecape',
  },
  Linux: {
    extension:'tar.gz',
    needs:'X11 可跟随 · Wayland 仅支持系统指针',
  },
};
const platform = navigator.userAgentData?.platform || navigator.platform || '';
const deepLink=new URLSearchParams(globalThis.location?.search || '');
const platformLink=Object.keys(data).find(name=>name.toLowerCase()===deepLink.get('os')?.toLowerCase());
let os = platformLink || (/Mac|iPhone|iPad/i.test(platform) ? 'macOS'
  : /Linux/i.test(platform) && !/Android/i.test(navigator.userAgent) ? 'Linux' : 'Windows');
// A follower action has no native pointer field on the homepage. Retain the
// last workshop pixel size without changing the separate follow canvas size.
const makerEdge=['32','48','64','96'].includes(deepLink.get('px'))?Number(deepLink.get('px')):0;
const wardrobe=all('[data-outfit]');
const looks=wardrobe.map(b=>b.dataset.outfit);
let outfit = looks.includes(deepLink.get('outfit')) ? deepLink.get('outfit') : looks[0];
let animated = !reduce.matches;
let following = false, turning = false;
let player, current, subset;
let edge=0, hitTimer;
const defaults = {size:64,gap:8,threshold:1};
const tuning = {...defaults};
let detailsPlaying = animated;
let rate = readRate(deepLink.get('rate')), noticeTimer;
const lastChoice = {follow:'run',emote:'shiver',cursor:'arrow'};
const gestures = {
  walk:'慢移', run:'快移', brake:'快移后停住', joy:'单击', shy:'双击', dance:'三击',
  rise:'↑ 上移', dive:'↓ 下移', climb:'↗ 斜上移', glide:'↘ 斜下移',
  tug:'按住拖动', land:'松开', curious:'静置 6 秒', inspect:'静置 8 秒',
  sing:'静置 11 秒', nap:'静置 20 秒', shiver:'来回晃一晃',
  sparkle:'画个圆', love:'画颗心', yawn:'写个 Z',
};
const emotes = {
  shiver:'好冷呀', sneeze:'阿嚏！', yawn:'困啦', stretch:'伸懒腰',
  clap:'好棒呀', laugh:'哈哈哈', surprise:'咦！', idea:'有啦！',
  cry:'呜呜呜', pout:'哼！', sigh:'唉…', love:'啾！',
  sparkle:'星星眼', sweep:'扫一扫', water:'浇点水', snack:'好甜呀',
};
const galleryOf = clip => clip.group!=='跟随' ? 'cursor' : Object.hasOwn(emotes,clip.id) ? 'emote' : 'follow';
const heldPoses = new Map();
function readRate(value) {
  return ['0.25','0.5','1','1.5','2'].includes(value) ? Number(value) : 1;
}
const icon = id => '<svg class="icon" aria-hidden="true"><use href="#'+id+'"/></svg>';
const src = (look,id) => ({...byId[id],src:'media/'+look+'/'+id+'.webp'+mediaQuery});
const smallClips = new Set(['arrow','context','grab','grabbing','person','text','link','help',...clips.filter(c=>c.group==='跟随').map(c=>c.id)]);
const petSrc = (look,id) => smallClips.has(id)
  ? {...byId[id],src:'media/'+look+'/'+id+'-pet.webp'+mediaQuery} : src(look,id);
const thumbRows = Math.ceil(clips.length/8);
root.style.setProperty('--thumb-height',thumbRows*100+'%');
function thumbPosition(id) {
  const i=byId[id].index;
  return (i%8)*100/7+'% '+Math.floor(i/8)*100/(thumbRows-1)+'%';
}
function thumb(id) {
  return '<span aria-hidden="true" class="thumb" style="background-position:'+thumbPosition(id)+'"></span>';
}
function fail(){
  $('note').textContent='动作没能加载，请检查网络后重试。';
  clearTimeout(noticeTimer);
  noticeTimer=setTimeout(()=>{ $('note').textContent=''; },6500);
}

// Stationary actions use the same context as the cursor drawn by the browser.
for(const el of all('header a,footer a,[data-download],[data-platform],.links a,#video-link')) el.dataset.snowberry='link';
for(const el of all('[data-pose]')) el.style.backgroundPosition=thumbPosition(el.dataset.pose);
for(const el of all('[data-install]')) el.dataset.snowberry='help';
if (localPreview) {
  for (const el of all('[data-public]')) {
    el.hidden=true;
    el.removeAttribute('href');
  }
  for (const el of all('[data-install]')) el.textContent=bundled?'桌面包':'用法';
  document.querySelector('.systems[role=group]').setAttribute('aria-label','按系统查看用法');
  $('steps-title').textContent='桌面版怎么用？';
  for (const label of all('[data-folder]')) {
    const verb=label.closest('[data-guide]').dataset.guide==='macOS'?'双击':'找到';
    label.textContent=bundled?'在 Snowberry-Preview 旁'+verb:verb+'单独保存的';
  }
  if (!bundled) {
    $('package-title').textContent='请使用另存的桌面包';
    for (const el of all('[data-download] use,#package-link use')) el.setAttribute('href','#chevron');
  }
}
for(const [key,css] of [['arrow','--berry-cursor'],['link','--berry-link'],['text','--berry-text']]){
  root.style.setProperty(css,'url("media/tools/'+key+'.png") '+byId[key].hotspot.join(' ')+', pointer');
}
// Position translucent spots under her hips and feet. The floor is separate
// from the image so an exported pointer always stays fully transparent.
function projectFloor(floor,spots,flip=false){
  if(!spots)return;
  for (let i=0;i<3;i++){
    const spot=floor.children[i], offset=3*i;
    spot.setAttribute('cx',String(flip ? 1000-spots[offset] : spots[offset]));
    spot.setAttribute('cy',String(spots[offset+1]));
    spot.setAttribute('opacity',String(spots[offset+2]/100));
  }
}
const floor=$('floor');
let restingFloor;
const hero = createMascot($('mascot'),{
  source:src, outfit, autoIdle:true,
  onFrame:(frame,_,id)=>{
    restingFloor=byId[id].ground?.[frame];
    if (!turning && !$('pet').classList.contains('mirroring')) projectFloor(floor,restingFloor);
  },
  onChange:()=> $('pet').classList.add('ready'),
  onError:fail,
});
const hint = $('hello').querySelector('span');
const prompts = {
  ...emotes,
  arrow:'跟上啦', run:'跑起来', brake:'刹住啦', walk:'小碎步', joy:'送给你',
  shy:'害羞啦', dance:'跳个舞', nap:'呼噜噜', inspect:'好香呀', sing:'啦啦啦',
  curious:'蝴蝶！', person:'谢谢你', context:'看这里', grab:'伸伸手', grabbing:'抱紧啦',
  help:'想一想', text:'读图鉴', link:'比个心',
  rise:'往上看', dive:'低头啦', climb:'够一够', glide:'飞起来', tug:'抓紧我', land:'站稳啦',
};
function restHint(){
  $('pet').classList.remove('mirroring');
  projectFloor(floor,restingFloor);
  hint.textContent = following ? (touch.matches?'摸摸我':'动一动') : '点点我';
}
const pet = createMascot($('follower'),{
  source:petSrc, outfit, follow:document, enabled:false, touch:true, tuning,
  rig:window.Snowberry?.followerRig?.(),
  poster:look=>{
    const image=$('pet').querySelector('img');
    return look===outfit && image.currentSrc===image.src ? image : null;
  },
  mirror:{canvas:$('mirror'),source:src},
  onFrame:(frame,_,id,flip)=>projectFloor(floor,byId[id].ground?.[frame],flip),
  onChange:id=>{
    if(!following || $('follower').style.visibility!=='visible')return;
    $('pet').classList.add('mirroring');
    hint.textContent=prompts[id] || byId[id].action;
  },
  onHide:restHint,
  onError:fail,
});
const turn=turntable($('pet'),$('turntable'),$('rotate'),{
  source:look=>({src:'media/'+look+'/spin.webp'+mediaQuery,frames:48}),
  outfit:()=>outfit,
  available:()=>!following,
  animated:()=>animated,
  onFrame:frame=>projectFloor(floor,byId.arrow.spinGround?.[frame]),
  onChange:show=>{
    turning=show;
    if(!show) projectFloor(floor,restingFloor);
    $('rotate').setAttribute('aria-pressed',String(show));
    hint.textContent=show?'转一转':'点点我';
    coordinate();
  },
  onError:fail,
});
function playback(){
  $('playback').setAttribute('aria-pressed',String(!animated));
  $('playback').setAttribute('aria-label',animated?'暂停动画':'播放动画');
  $('playback').innerHTML = icon(animated?'pause':'play');
  root.classList.toggle('paused',!animated);
}
function coordinate() {
  hero.enable(animated && !following && !turning);
  pet.enable(animated && following);
  playback();
}
let warmSequence=0;
async function warmFollower() {
  const token=++warmSequence;
  // A cold link competes with the gallery. Always leave bandwidth for a
  // live gesture and stop queueing sheets the moment the user switches.
  const ids=['arrow','walk','run','brake','joy','tug','land','rise','dive','climb','glide'];
  if (!touch.matches) ids.push('shiver','sparkle','love','yawn');
  for (let i=0;i<ids.length;i+=2) {
    if (!following || token!==warmSequence || navigator.connection?.saveData) return;
    await pet.warm(ids.slice(i,i+2));
  }
}
function follow(flag) {
  turn.stop();
  following = flag;
  if (flag) animated=true;
  root.classList.toggle('following',flag);
  $('fit-try').setAttribute('aria-pressed',String(flag));
  $('fit-try').textContent=flag?'结束跟随':'试试跟随';
  $('try').setAttribute('aria-pressed',String(flag));
  $('try').querySelector('span').textContent=flag?'结束跟随':'试试跟随';
  const tryTip=touch.matches?'轻点或拖动雪美':'按住拖动，松开后试试晃动、画圈、画爱心或写 Z';
  $('pet').setAttribute('aria-label', flag?'跟随试用区，'+tryTip:'摸摸雪美，单击送心、双击害羞、三击跳舞。左右拖动或按方向键转身');
  $('hello').setAttribute('aria-label',flag?'结束跟随':'让雪美送一颗心');
  $('hello').title=flag?'结束跟随':'送一颗心';
  $('pet').title=flag?tryTip+'。按 Esc 退出':'点一下送心，点两下害羞，左右拖动转身';
  restHint();
  coordinate();
  if (flag){
    warmFollower();
  } else {
    hero.idle();
    if (deepLink.has('follow')) remember();
  }
}
$('try').addEventListener('click',()=>follow(!following));
$('playback').addEventListener('click',()=>{
  turn.stop();
  if (following) follow(false);
  animated=!animated;
  coordinate();
});
reduce.addEventListener('change',()=>{
  turn.stop();
  animated=!reduce.matches;
  if (!animated && following) follow(false);
  playDetail(animated);
  coordinate();
});
document.addEventListener('keydown',event=>{
  if(event.key==='Escape' && following)follow(false);
});
let tapped = 0, taps=0;
$('pet').addEventListener('click',e=>{
  if (following || turn.takeClick(e)) return;
  const now=performance.now();
  taps=e.detail && now-tapped<480 ? taps%3+1 : 1;
  tapped=now;
  hero.play(['joy','shy','dance'][taps-1]);
});
$('hello').addEventListener('click',()=>{
  if (following) return follow(false);
  turn.stop();
  hero.play('joy');
});

// Use only the live, validated settings. A gallery or studio link may keep
// the fit without turning on a follower on the recipient's device.
function includeFit(params){
  for (const [key,value] of Object.entries(tuning)){
    if (value!==defaults[key] || params.get('follow')==='1') params.set(key,String(value));
    else params.delete(key);
  }
}
// Keep an action bookmarkable under both the repository subpath and a
// standalone host. Editing never puts a local file name on the clipboard.
function remember(action=false, downloads=false) {
  const here=globalThis.location;
  if (!here?.href || !/^https?:$/.test(here.protocol) || !globalThis.history?.replaceState) return;
  const url=new URL(here.href);
  url.searchParams.set('outfit',outfit);
  if (current && (action || url.searchParams.has('clip'))) url.searchParams.set('clip',current);
  // A bookmark made after scrolling away from the downloads section must
  // reopen the gallery. Keep the settings anchor only while it is visible.
  if (action && (url.hash!=='#fit' || $('fit').hidden)) url.hash='#actions';
  if (downloads) {
    url.searchParams.set('os',os);
    url.hash='#get';
  }
  if (current && byId[current].points && edge) url.searchParams.set('px',edge);
  else url.searchParams.delete('px');
  if (!detailsPlaying && url.searchParams.has('clip')) url.searchParams.set('frame',scrub.value);
  else url.searchParams.delete('frame');
  if (rate!==1) url.searchParams.set('rate',String(rate));
  else url.searchParams.delete('rate');
  if (!following) url.searchParams.delete('follow');
  includeFit(url.searchParams);
  if (current!==deepLink.get('clip')) url.searchParams.delete('tool');
  try { history.replaceState(history.state,'',url.href); }
  catch { /* An embedded preview may disallow updating the address. */ }
}
function switchLook(look) {
  turn.stop();
  outfit=look;
  studioLink();
  root.style.setProperty('--thumbs','url("media/'+look+'/thumbs.webp'+mediaQuery+'")');
  root.style.setProperty('--portrait','url("media/'+look+'/cover.webp'+mediaQuery+'")');
  $('pet').classList.remove('ready');
  $('pet').querySelector('img').src='media/'+look+'/cover.webp'+mediaQuery;
  restingFloor=byId.arrow.ground[byId.arrow.still];
  if (!$('pet').classList.contains('mirroring')) projectFloor(floor,restingFloor);
  for(const el of wardrobe) el.setAttribute('aria-pressed',String(el.dataset.outfit===look));
  const next=wardrobe[(looks.indexOf(look)+1)%looks.length];
  const toggle=$('toggle-look');
  toggle.querySelector('img').src=next.querySelector('img').src;
  toggle.querySelector('span').textContent='换'+next.title;
  toggle.title='换'+next.title;
  toggle.setAttribute('aria-label',toggle.title);
  hero.setOutfit(look);
  pet.setOutfit(look);
  warmFollower();
  if (current && player) previewPending();
  else if (current) present(Number(scrub.value)-1);
  player?.setOutfit(look);
  updateFit();
  if (current) remember();
}
for(const el of wardrobe) el.addEventListener('click',()=>{
  turn.stop();
  if(el.dataset.outfit!==outfit)switchLook(el.dataset.outfit);
  else hero.play('arrow');
});
$('toggle-look').onclick=()=>switchLook(looks[(looks.indexOf(outfit)+1)%looks.length]);
// Render the resting desktop geometry, including the transparent margins of
// both canvases. During a long drag the crown sits directly below the tip.
function positionPair(){
  const {size,gap}=tuning;
  const held=current==='tug' || current==='land';
  const [hx,hy]=byId.arrow.hotspot;
  const {side,crown,drop}=followerOffsets(size,gap,held);
  const x=(held?crown:side)+hx, y=drop+hy;
  const pair=fitting.parentElement;
  pair.style.width=Math.max(32,x+size)-Math.min(0,x)+'px';
  pair.style.height=Math.max(32,y+size)+'px';
  pair.firstElementChild.style.left=Math.max(0,-x)+'px';
  fitting.style.left=Math.max(0,x)+'px';
  fitting.style.top=y+'px';
}
function updateFit() {
  if (current) studioLink();
  $('fit-url').hidden=true;
  shareStatus(false);
  root.style.setProperty('--pet-edge',tuning.size+'px');
  positionPair();
  $('current-size').textContent=$('fit-size').textContent=tuning.size+' px';
  for(const key of Object.keys(defaults)) {
    for(const button of all('#fit [data-'+key+']')){
      button.setAttribute('aria-pressed',String(Number(button.dataset[key])===tuning[key]));
    }
  }
}
for(const key of Object.keys(defaults)){
  for(const button of all('#fit [data-'+key+']')){
    if (deepLink.get(key)===button.dataset[key]) tuning[key]=Number(button.dataset[key]);
    button.onclick=()=>{tuning[key]=Number(button.dataset[key]);updateFit();remember();};
  }
}
$('fit-try').onclick=()=>{
  follow(!following);
  if (following && touch.matches) $('hero').scrollIntoView({block:'center'});
};
$('tune').onclick=()=>{
  if (byId[current].group!=='跟随') choose(lastChoice.follow);
};
window.addEventListener('hashchange',()=>{
  if (location.hash==='#fit' && $('fit').hidden) {
    choose(lastChoice.follow);
    $('fit').scrollIntoView({block:'start'});
  }
});
$('fit-reset').onclick=()=>{Object.assign(tuning,defaults);updateFit();remember();};
function trialLink(){
  // Never copy a local file path, an incoming query string or a fragment.
  const here=globalThis.location;
  const publicImage=document.querySelector('meta[property="og:image"]').getAttribute('content');
  const url=here?.protocol==='https:' && here.href
    ? new URL('./',here.href) : new URL('../',publicImage);
  url.searchParams.set('follow','1');
  url.searchParams.set('outfit',outfit);
  for (const key of Object.keys(defaults)) url.searchParams.set(key,String(tuning[key]));
  return url.href;
}
let shareTimer;
function shareStatus(copied,manual=false) {
  clearTimeout(shareTimer);
  const button=$('fit-share');
  button.querySelector('use').setAttribute('href',copied?'#check':'#chain');
  button.classList.toggle('copied',copied);
  button.querySelector('span').textContent=copied?'链接已复制':manual?'手动复制链接':'复制跟随链接';
  if (copied) shareTimer=setTimeout(()=>shareStatus(false),1800);
}
$('fit-share').onclick=async()=>{
  if (localPreview) return;
  const link=trialLink();
  let copied=false;
  try {
    await navigator.clipboard.writeText(link);
    copied=true;
  } catch { /* Some browsers block the clipboard for local files. */ }
  if ($('fit').hidden || trialLink()!==link)return;
  const field=$('fit-url');
  field.hidden=copied;
  shareStatus(copied,!copied);
  if (!copied) {
    field.value=link;
    field.focus();
    field.select();
  }
};
const recording=$('recording');
const video=recording.querySelector('video');
if (typeof IntersectionObserver!=='undefined') {
  const videos=new IntersectionObserver(([entry])=>{ if (!entry.isIntersecting) video.pause(); });
  videos.observe(video);
}
document.addEventListener('visibilitychange',()=>{ if (document.hidden) video.pause(); });

function download(name) {
  os=name;
  if (current) studioLink();
  for (const b of all('[data-os]')) b.setAttribute('aria-pressed',String(b.dataset.os===name));
  for (const group of all('[data-guide]')) group.hidden=group.dataset.guide!==name;
  const {extension,needs}=data[name];
  $('install-doc').textContent=name+' 详细图解 →';
  $('install-doc').href='guide-'+name+'.html';
  $('requirements').textContent=needs;
  const link=$('package-link'), label=link.querySelector('span');
  const file='Snowberry-Companion-'+name+'.'+extension;
  if (bundled) {
    link.href='../'+file;
    link.setAttribute('download',file);
    label.textContent=name+' 桌面包';
  } else if (localPreview) {
    link.href='#steps';
    label.textContent='看 '+name+' 用法';
  } else {
    link.href=dl+file;
    label.textContent='下载 '+name+' 版';
  }
}
let commandTimer;
$('copy-command').onclick=async()=>{
  const button=$('copy-command'), code=button.querySelector('code');
  try {
    await navigator.clipboard.writeText(code.textContent);
    $('command-status').textContent='命令已复制';
    button.querySelector('use').setAttribute('href','#check');
    clearTimeout(commandTimer);
    commandTimer=setTimeout(()=>{
      button.querySelector('use').setAttribute('href','#copy-icon');
      $('command-status').textContent='';
    },1800);
  } catch {
    // file:// previews and restrictive clipboard settings still allow selecting text.
    if (os!=='Linux')return;
    const range=document.createRange(), selection=window.getSelection();
    range.selectNodeContents(code);
    selection.removeAllRanges();
    selection.addRange(range);
    $('command-status').textContent='命令已选中，请手动复制';
  }
};
for (const b of all('[data-platform]')) b.onclick=e=>{
  // Keep real links for copy, long press and opening on another device.
  if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
  e.preventDefault();
  download(b.dataset.platform);
  remember(false,true);
  $('get').scrollIntoView({block:'start'});
  $('get').querySelector('[aria-pressed=true]').focus({preventScroll:true});
};
for (const b of all('[data-os]')) b.onclick=()=>{
  download(b.dataset.os);
  remember(false,true);
};

function studioLink(){
  const params=new URLSearchParams({outfit,clip:current||'arrow',os});
  const pixels=byId[current]?.points ? edge : (edge||makerEdge);
  if (pixels) params.set('px',pixels);
  if (!detailsPlaying && current) params.set('frame',scrub.value);
  if (rate!==1) params.set('rate',rate);
  includeFit(params);
  // Bring a previously inspected angle and export settings back to the
  // workshop. The workshop validates these against its own control values.
  for (const key of ['yaw','pitch','zoom','figure','glyph','fps','mac','pt']){
    const value=deepLink.get(key);
    if (value && /^-?\d{1,3}(?:\.\d{1,8})?$/.test(value)) params.set(key,value);
  }
  const tool=deepLink.get('tool');
  if (current===deepLink.get('clip') && byId[tool]?.points) params.set('tool',tool);
  const paper=deepLink.get('paper');
  if (['peach','night','milk'].includes(paper)) params.set('paper',paper);
  if (deepLink.get('clay')==='1') params.set('clay','1');
  const url='studio.html?'+params;
  $('atelier').href=url;
  $('custom').href=url+'#maker';
}

// The gallery and its settings share a single stage. Selecting a new
// category keeps the last action and the cursor's actual pixel size.
const field=$('field'), sample=$('sample'), scrub=$('scrub');
const detail=$('detail'), fitting=$('fit-pet');
const pad=n=>String(n).padStart(2,'0');
function frameLabel(frame,count,id) {
  if (current!==id) return;
  scrub.value=String(frame+1);
  scrub.setAttribute('aria-valuetext','第 '+(frame+1)+' 帧，共 '+count+' 帧');
  $('count').textContent=pad(frame+1)+' / '+pad(count);
  if (field.hidden) projectFloor($('gallery-floor'),byId[id].ground?.[frame]);
  if (!detailsPlaying) studioLink();
  if (byId[id].group==='跟随') {
    const ctx=fitting.getContext('2d');
    ctx.clearRect(0,0,fitting.width,fitting.height);
    ctx.drawImage(detail,0,0,fitting.width,fitting.height);
  }
}
function choose(id, keepAddress=false, startFrame=null) {
  // A paused comparison can go back and forth between categories
  // and individual clips. Restore the inspected pose until playback resumes.
  if (current && !detailsPlaying) {
    heldPoses.set(current, Number(scrub.value)-1);
    startFrame ??= heldPoses.get(id) ?? null;
  }
  const item=byId[id];
  const reaction=item.group==='跟随';
  const key=galleryOf(item);
  if (!subset?.includes(id)) {
    subset=clips.filter(c=>galleryOf(c)===key).map(c=>c.id);
    $('list').innerHTML=subset.map(k=>
      '<button class="tile" type="button" data-id="'+k+'"><span class="tile-art">'+
      (reaction?thumb(k):'<img width="42" height="42" alt="" src="media/tools/'+k+'.svg">')+
      '</span><span>'+byId[k].name+'</span></button>').join('');
    for (const el of all('[data-tab]')) el.setAttribute('aria-pressed',String(el.dataset.tab===key));
  }
  current=lastChoice[key]=id;
  studioLink();
  for (const el of all('.tile')) {
    const active=el.dataset.id===id;
    el.setAttribute('aria-pressed',String(active));
    el.tabIndex=active?0:-1;
  }
  $('resolution').hidden=reaction;
  $('fit').hidden=!reaction;
  if(reaction) positionPair();
  $('now').textContent=item.action;
  present(startFrame);
  if (!keepAddress) remember(true);
}

// Read literal pixels decoded from the Windows package. Hide the system
// cursor inside the two-tone field only after the first successful paint.
function centerSample(){
  sample.style.left=sample.style.top='50%';
  sample.style.transform='';
  $('hit').hidden=true;
}
// The thumbnail sheet is already used for the action buttons. Keep the
// matching still in place until the first frame arrives, even on a cold link.
// Never show an approximate image inside the actual-size hotspot tester.
function previewPending(){
  $('stage').setAttribute('aria-busy','true');
  field.classList.remove('loaded');
  $('hit').hidden=true;
  if (!field.hidden) return;
  const item=byId[current];
  projectFloor($('gallery-floor'),item.ground[item.still]);
  for (const canvas of [detail,fitting]){
    canvas.getContext('2d').clearRect(0,0,canvas.width,canvas.height);
    canvas.style.backgroundPosition=thumbPosition(current);
    canvas.classList.add('thumb');
  }
}
function previewReady(id){
  if(id!==current)return;
  $('stage').setAttribute('aria-busy','false');
  if (!field.hidden) field.classList.add('loaded');
  detail.classList.remove('thumb');
  fitting.classList.remove('thumb');
}
function present(startFrame=null) {
  const item=byId[current], cursor=item.group!=='跟随';
  const px=cursor?edge:0;
  // Set the representative frame before decoding, so copying the address
  // of a newly selected, paused action reopens the exact pose on screen.
  const oldFrame=startFrame ?? (player?.current===current?Number(scrub.value)-1:
    detailsPlaying?null:item.still);
  player?.destroy();
  $('note').textContent='';
  field.hidden=!px;
  previewPending();
  $('tool').hidden=!cursor || !!px;
  if (!$('tool').hidden) $('tool').src='media/tools/'+current+'.svg';
  $('stage').classList.toggle('combined',cursor);
  $('stage').classList.toggle('native',!!px);
  $('gesture').textContent=px?'点按试用':gestures[current] || item.name;
  $('cue').textContent=px?'在双色背景上移动，点一下看实际落点。':item.cue;
  for (const b of all('[data-edge]')) b.setAttribute('aria-pressed',String(Number(b.dataset.edge)===px));
  if (px) {
    centerSample();
    sample.width=sample.height=px;
  }
  scrub.max=String(item.frames);
  scrub.value=String((oldFrame??0)+1);
  $('count').textContent=pad(Number(scrub.value))+' / '+pad(item.frames);
  const render=px?(look,id)=>({...byId[id],src:'media/'+look+'/native/'+id+'-'+px+'.webp'+mediaQuery}):src;
  const target=px?sample:detail;
  player=createMascot(target,{outfit,source:render,initial:current,autoIdle:false,
    enabled:detailsPlaying, onFrame:frameLabel,
    onChange:previewReady,
    onError:()=>{
      if(px){edge=0;present();remember();}
      else {
        // Never substitute the idle clip under another action's name.
        // Keep the still and preserve the chosen frame for a retry.
        player.destroy();
        player=null;
        playDetail(false);
        $('stage').setAttribute('aria-busy','false');
      }
      fail();
    },
  });
  player.play(current,{loop:true});
  player.setRate(rate);
  if (oldFrame!=null) player.seek(oldFrame);
  playDetail(detailsPlaying);
}
for (const b of all('[data-edge]')) b.onclick=()=>{
  if(edge===Number(b.dataset.edge))return;
  edge=Number(b.dataset.edge);
  present();
  remember(true);
};
function locate(e){
  if(!field.classList.contains('loaded') || field.hidden || !edge)return;
  const rect=field.getBoundingClientRect();
  const [hx,hy]=byId[current].points[edge];
  const x=Math.round(e.clientX-rect.left), y=Math.round(e.clientY-rect.top);
  sample.style.transform='none';
  sample.style.left=x-hx+'px';
  sample.style.top=y-hy+'px';
  if(e.type==='pointerdown'){
    $('hit').style.left=x+'px';
    $('hit').style.top=y+'px';
    $('hit').hidden=false;
    clearTimeout(hitTimer);
    hitTimer=setTimeout(()=>{$('hit').hidden=true;},550);
  }
}
field.onpointermove=field.onpointerdown=locate;
field.onpointercancel=centerSample;
field.onpointerleave=e=>{
  // Touch synthesizes pointerleave immediately after a tap. Retain the
  // preview and its short flash so the landing point stays readable.
  if (e.pointerType!=='touch') centerSample();
};
function playDetail(on) {
  detailsPlaying=on;
  if (on) heldPoses.clear();
  if (on && !player && current) return present(Number(scrub.value)-1);
  player?.enable(on);
  $('toggle-clip').innerHTML=icon(on?'pause':'play');
  $('toggle-clip').setAttribute('aria-label',on?'暂停动作':'播放动作');
  studioLink();
}
scrub.oninput=()=>{
  playDetail(false);
  if (!player) return present(Number(scrub.value)-1);
  player.seek(Number(scrub.value)-1);
};
scrub.onchange=()=>remember(true);
function rateLabel(){
  $('rate').textContent=rate+'×';
  $('rate').setAttribute('aria-label','当前 '+rate+' 倍速，切换播放速度');
}
$('rate').onclick=()=>{
  rate=rate===1 ? .5 : rate===.5 ? 1.5 : 1;
  player?.setRate(rate);
  rateLabel();
  studioLink();
  remember(true);
};
function next(dir) {
  choose(subset[(subset.indexOf(current)+dir+subset.length)%subset.length]);
}
$('previous').onclick=()=>next(-1);
$('next').onclick=()=>next(1);
// The gallery is outside the follower's gesture surface, so one-finger
// swipes here still work during a trial. Leave the hotspot tester alone.
const stage=$('stage');
let swipe;
stage.onpointerdown=e=>{
  swipe=null;
  if (e.pointerType!=='touch' || !e.isPrimary || !field.hidden ||
      e.target.closest('button')) return;
  swipe={x:e.clientX,y:e.clientY,id:e.pointerId,clip:current};
};
stage.onpointercancel=()=>{swipe=null;};
stage.onpointerup=e=>{
  const start=swipe;
  swipe=null;
  if (!start || start.id!==e.pointerId || start.clip!==current || !field.hidden) return;
  const dx=e.clientX-start.x, dy=e.clientY-start.y;
  if (Math.abs(dx)>=Math.max(38,stage.clientWidth*.13,Math.abs(dy)*1.65)) next(dx<0?1:-1);
};
$('toggle-clip').onclick=()=>{ playDetail(!detailsPlaying);remember(true); };
$('list').onclick=e=>{
  const b=e.target.closest('button');
  if (b) {
    choose(b.dataset.id);
    // The preview stays visible on phones. On short screens bring just it
    // back into view when the entire stage is above the current viewport.
    if ($('stage').getBoundingClientRect().bottom<48) $('actions').scrollIntoView({block:'start'});
  }
};
for (const b of all('[data-tab]')) b.onclick=()=>choose(lastChoice[b.dataset.tab]);
$('list').addEventListener('keydown',e=>{
  if (e.key==='Home') choose(subset[0]);
  else if (e.key==='End') choose(subset.at(-1));
  else if (e.key==='ArrowLeft' || e.key==='ArrowRight') next(e.key==='ArrowRight'?1:-1);
  else if (e.key==='ArrowUp' || e.key==='ArrowDown') {
    // Use the actual column, including an incomplete last row. Estimating
    // a stride from button width also counts the gaps between grid cells.
    const active=$('list').querySelector('[aria-pressed=true]');
    const column=all('.tile').filter(el=>el.offsetLeft===active.offsetLeft);
    const row=column.indexOf(active)+(e.key==='ArrowDown'?1:-1);
    choose(column[(row+column.length)%column.length].dataset.id);
  }
  else return;
  e.preventDefault();
  const selected=$('list').querySelector('[aria-pressed=true]');
  selected.focus({preventScroll:true});
  selected.scrollIntoView({block:'nearest'});
});

// On a phone the preview sticks only while browsing the action tiles. Its
// actual height also reserves the upper part of the screen for keyboard focus.
if (typeof ResizeObserver!=='undefined') {
  const syncHeight=new ResizeObserver(([entry])=>{
    $('list').style.setProperty('--preview-height',(entry.target.offsetHeight+5)+'px');
  });
  syncHeight.observe(document.querySelector('.selected'));
}

switchLook(outfit);
download(os);
playback();
const requestedClip=deepLink.get('clip');
const wantsFit=globalThis.location?.hash==='#fit';
const usableClip=Object.hasOwn(byId,requestedClip) && (!wantsFit || byId[requestedClip].group==='跟随');
const firstClip=usableClip?requestedClip:lastChoice.follow;
// Human-facing frame numbers start at 1, including links back from the studio.
const frameNumber=Number(deepLink.get('frame'));
const restore=usableClip && Number.isInteger(frameNumber) && frameNumber>=1 && frameNumber<=byId[firstClip].frames;
if (restore) detailsPlaying=false;
rateLabel();
if (byId[firstClip].points) edge=makerEdge;
choose(firstClip,!(wantsFit && requestedClip && !usableClip),restore?frameNumber-1:null);
if (deepLink.get('follow')==='1' && animated) follow(true);
else if (usableClip && !globalThis.location?.hash) {
  $('actions').scrollIntoView({block:'start'});
}

})();
