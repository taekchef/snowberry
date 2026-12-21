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
    center:2.02, edge:4.66, exportZoom:.76,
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
    function update(id, frame) {
      const clip=clips.get(id);
      if (last!==clip) {
        for (let i=0; i<nodes.length; i++) {
          const init=doc.nodes[i], node=nodes[i];
          if (init.translation) node.translation=init.translation;
          if (init.rotation) node.rotation=init.rotation;
          if (init.scale) node.scale=init.scale;
        }
        last=clip;
      }
      if (clip) {
        const t=frame%clip.count, i=Math.floor(t), u=t-i;
        for (const track of clip.tracks) {
          const a=track.frames[i], b=track.frames[i+1];
          track.node[track.key]=!u || track.step || a.byteOffset===b.byteOffset
            ? a : between(track.sample,a,b,u);
        }
      }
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
    uniform mat4 world, bones[3], head, coat, hat;
    uniform bool hasHat;
    uniform int kind;
    uniform mat3 camera;
    uniform vec3 lens;
    uniform bool skin, garment;
    out vec3 normal, albedo, uvw, jawSpace, coatSpace, hatSpace;
    out float height;
    void main() {
      mat4 transform = world;
      if (skin) {
        transform = bones[int(joints.x)]*weights.x+bones[int(joints.y)]*weights.y
                  + bones[int(joints.z)]*weights.z;
      }
      vec3 p=(transform*vec4(pos,1.)).xyz;
      // Local coordinates keep soft contact attached to the head, collar
      // and hat through turns and non-uniform squashes.
      jawSpace=garment ? (inverse(head)*vec4(p,1.)).xyz : vec3(0.);
      bool velvet=kind==2 || kind>=6;
      coatSpace=velvet ? (inverse(coat)*vec4(p,1.)).xyz : vec3(0.);
      hatSpace=hasHat && velvet ? (inverse(hat)*vec4(p,1.)).xyz : vec3(0.,0.,2.);
      normal=normalize(camera*transpose(inverse(mat3(transform)))*nrm);
      albedo=pigment.rgb;
      uvw=kind==5 ? (inverse(head)*vec4(p,1.)).xyz : pos;
      height=p.y;
      vec3 pt=camera*(p-vec3(0.,lens.z,0.));
      gl_Position=vec4(pt.x*lens.x,pt.y*lens.y,-pt.z*.156,1.);
    }`;
  const fragment = `#version 300 es
    precision highp float;
    uniform highp int kind;
    uniform highp sampler3D fleece;
    uniform bool garment, clay;
    uniform vec4 capSize;
    in vec3 albedo, normal, uvw, jawSpace, coatSpace, hatSpace;
    in float height;
    out vec4 color;
    vec3 srgb(vec3 c) {
      c=max(vec3(0),c);
      return mix(12.92*c,1.055*pow(c,vec3(.416667))-.055,step(.0031308,c));
    }
    float collarLight(vec3 q) {
      // Approximate the six lower rings of art/face.py in terms of r².
      // The muzzle extends forward. The back of the head is shallower.
      float y=(q.y+.118*exp(-4.7*q.x*q.x)*smoothstep(0.,.4,-q.y))/(q.y<0.?.894:.856);
      float r2=q.x*q.x+y*y;
      float underside=-.974+r2*(.1923+r2*(.0394+.1157*r2));
      return mix(.64,1.,smoothstep(-.025,.18,underside-q.z));
    }
    // A matching soft shadow on the lower jaw, paws and belly.
    // The hem is a rounded truncated cone with an elliptical section.
    float coatLight(vec3 p) {
      float r=length(p.xy*vec2(1.,1./.846));
      float z=clamp((p.z+.56)/.79,0.,1.);
      float side=r-(.917-.169*z*z);
      float cap=max(p.z-.223,-.557-p.z);
      float d=length(max(vec2(side,cap),vec2(0.)));
      return mix(.83,1.,smoothstep(-.02,.135,d));
    }
    float hatLight(vec3 p) {
      if (capSize.w>0.) {
        float r=length(p/capSize.xyz);
        return mix(1.-capSize.w,1.,smoothstep(.57,1.54,r));
      }
      float rim=max(length(p.xy)-capSize.x,abs(p.z-capSize.y)-capSize.z);
      return mix(.78,1.,smoothstep(-.02,.145,rim));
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
        vec3 light=normalize(vec3(.64,.56,.63));
        vec3 key=vec3(.352,.371,.404)*max(0.,dot(n,light));
        vec3 fill=vec3(.246,.19,.149)*max(0.,dot(n,normalize(vec3(-.7,.54,.8))));
        vec3 bounce=vec3(.154,.099,.094)*max(0.,-n.y);
        vec3 rim=vec3(.235,.206,.195)*max(0.,dot(n,normalize(vec3(.2,1.,-.7))));
        c*=vec3(.644,.62,.63)+key+fill+bounce+rim;
        if (kind==2 || kind>=5) {
          // Let the white fleece turn away from the light before lifting
          // just the tips along the silhouette.
          c=albedo*(vec3(.493,.463,.49)+key*1.46+fill*1.01+1.25*bounce+1.22*rim);
          c*=.93+.07*smoothstep(.1,1.7,height);
          float edge=1.-abs(n.z);
          c+=.078*vec3(1.,.924,.84)*edge*edge;
          // Two scales of local, filtered nap. They travel with the fur
          // and average to a solid tone at cursor scale.
          float down=texture(fleece,uvw*vec3(1.86,1.86,1.59)).r-.5;
          float tip=texture(fleece,uvw.zxy*vec3(3.34,3.88,3.88)).r-.5;
          c*=1.+(.168*down+.201*tip)*(kind==2 ? 1. : .58);
          if (kind==2 || kind>=6) {
            // Let the cast shadow move with the cap.
            c*=coatLight(coatSpace)*hatLight(hatSpace);
          }
          if (kind==5 || kind==6) {
            // Soften the overhead key. Restore warm bounce lost where
            // art/face.py paints beyond the normalized GLB colour range.
            float sky=smoothstep(.08,.81,n.y)*(1.-.9*smoothstep(.02,.48,n.x));
            c*=1.-sky*vec3(.086,.168,.204);
            float cheek=smoothstep(.06,.69,-uvw.z), chin=smoothstep(.69,.94,-uvw.z);
            float side=smoothstep(.35,.94,abs(uvw.x));
            float peach=smoothstep(.15,.4,albedo.r-albedo.g);
            vec3 warm=cheek*vec3(.114,.092,.067)+chin*vec3(.142,-.047,-.074);
            warm.r+=.036+.105*side+.183*cheek*peach;
            warm.gb*=1.-.52*peach;
            c+=albedo*warm*smoothstep(.63,.96,albedo.r);
          }
          if (kind==7) {
            // Warm the lining without tinting the cream rim.
            float pink=smoothstep(.15,.50,albedo.r-albedo.g);
            c.r=mix(c.r,1.13,.39*pink);
            c.gb*=1.+pink*(.045-.24*smoothstep(-.03,.17,-uvw.y));
          }
          vec3 high=max(vec3(0.),c-.85);
          c-=.70*high*high/(high+.18);
          // Preserve the plum eyelashes. Shade the peach or mint paint
          // around them, including the feathered white borders.
          if (kind==5) {
            float coverage=.68*smoothstep(.18,.54,albedo.r)+.32*smoothstep(.1,.26,albedo.g);
            c=mix(albedo,c,coverage);
            // Tint the mint centres only after feathering into the fleece.
            float mint=smoothstep(.32,.5,albedo.g-albedo.r);
            c*=1.+mint*mix(-.13,.025,smoothstep(-.24,.24,n.x));
          }
        }
        if (kind==0 || kind==3) {
          float cotton=texture(fleece,uvw*2.62).r-.5;
          c*=.98+.16*cotton;
          c*=.88+.12*smoothstep(-.62,.46,n.y+.22*n.x);
          c+=.028*vec3(1.,.814,.756)*pow(max(0.,dot(n,normalize(light+vec3(0.,0.,1.)))),12.);
        }
        if (kind==3) {
          float wale=atan(uvw.x,uvw.y)*47.;
          float col=cos(wale);
          float row=130.*uvw.z+1.3*col;
          c*=1.+(.053*cos(row)+.031*col)*(1.-smoothstep(1.,3.2,fwidth(row)+fwidth(wale)));
        }
        if (kind==4) {
          float spec=pow(max(0.,dot(n,normalize(light+vec3(0,0,1)))),38.);
          c+=vec3(.33,.27,.22)*spec;
        }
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
  function viewer(canvas) {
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
    const uni=Object.fromEntries(['world','bones[0]','skin','lens','camera','kind','head','coat','garment','hasHat','hat','capSize','clay']
        .map(k=>[k,gl.getUniformLocation(program,k)]));
    // Five GLB materials with separate shading for the face, paint and ears.
    const kinds=['Cotton','Ink','Velvet','Knit','Polish'];
    const channels=['POSITION','NORMAL','COLOR_0','JOINTS_0','WEIGHTS_0'];
    let model=null, head=null, coat=null, hat=null, vbo=null, ebo=null, commands=[];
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
      for (const c of commands) gl.deleteVertexArray(c.vao);
      if (vbo) gl.deleteBuffer(vbo);
      if (ebo) gl.deleteBuffer(ebo);
      model=null;
      head=coat=hat=null;
      commands=[];
    }
    function upload(data) {
      if (model===data) return;
      release();
      model=data;
      head=data.order.find(node=>node.name==='CTRL · head');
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
          commands.push({vao,node,kind,garment,stencil,index:model.records[primitive.indices],
                         offset:triangles.get(primitive.indices)});
        }
      }
      gl.bindVertexArray(null);
    }
    function draw(id,frame,yaw=0,pitch=.069,zoom=1,clay=false) {
      if (!model) return;
      model.update(id,frame);
      const w=canvas.width, h=canvas.height;
      const cw=Math.cos(yaw), sw=Math.sin(yaw), cu=Math.cos(pitch), su=Math.sin(pitch);
      gl.viewport(0,0,w,h);
      gl.clearColor(0,0,0,0);
      gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT|gl.STENCIL_BUFFER_BIT);
      const mat=new Float32Array([cw,su*sw,-cu*sw,0,cu,su,sw,-su*cw,cu*cw]);
      gl.uniformMatrix3fv(uni.camera,false,mat);
      gl.uniform1i(uni.clay,clay?1:0);
      const k=zoom*2/framing.edge;
      gl.uniform3f(uni.lens,k*h/w,k,framing.center+.49*Math.max(0,Math.min(1,zoom-1)));
      gl.uniformMatrix4fv(uni['bones[0]'],false,model.palette);
      if (head) gl.uniformMatrix4fv(uni.head,false,head.world);
      if (coat) gl.uniformMatrix4fv(uni.coat,false,coat.world);
      if (hat) gl.uniformMatrix4fv(uni.hat,false,hat.world);
      let garment=null, stencil=0;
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
        gl.uniformMatrix4fv(uni.world,false,c.node.world);
        gl.uniform1i(uni.skin,c.node.skin===undefined?0:1);
        gl.uniform1i(uni.kind,c.kind);
        gl.bindVertexArray(c.vao);
        gl.drawElements(gl.TRIANGLES,c.index.count,c.index.type,c.offset);
      }
      if (stencil) gl.disable(gl.STENCIL_TEST);
      gl.bindVertexArray(null);
    }
    return {upload,draw,release};
  }
  app.geometry={load,viewer,framing};
})();
