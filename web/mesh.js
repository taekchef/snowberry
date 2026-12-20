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
  // Upper bounds on the horizontal reach of each animated prop are checked
  // against every pose in tests/check_pose_bounds.js, at all camera angles.
  const framing=Object.freeze({
    center:2.02, edge:4.66, exportZoom:.76,
    width(id) {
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
      job.resolve(scene);
    } catch (e) { job.reject(e); }
  };
  function load(name) {
    if (ready.has(name)) return Promise.resolve(ready.get(name));
    if (jobs.has(name)) return jobs.get(name).promise;
    if (!['berry','daisy'].includes(name)) return Promise.reject(new Error('Unknown outfit'));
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
        get(24+len)!==0x004e4942 || doc.animations.length!==48)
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
        let k=0;
        // The extra terminal sample closes loops, or holds the last pose of
        // a one-shot. The exporter only prunes keys in constant intervals.
        for (let j=0; j<=count; j++) {
          while (k+1<input.length && input[k+1]<=j/20+.00001) k++;
          frames.push(out.data.subarray(k*out.size,(k+1)*out.size));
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
    uniform mat4 world, bones[3], head;
    uniform mat3 camera;
    uniform vec3 lens;
    uniform bool skin, garment;
    out vec3 normal, albedo, uvw, jawSpace;
    out float height;
    void main() {
      mat4 transform = world;
      if (skin) {
        transform = bones[int(joints.x)]*weights.x+bones[int(joints.y)]*weights.y
                  + bones[int(joints.z)]*weights.z;
      }
      vec3 p=(transform*vec4(pos,1.)).xyz;
      // The receiver is in the moving head's coordinates. This keeps the
      // soft contact attached through turns and through non-uniform squashes.
      jawSpace=garment ? (inverse(head)*vec4(p,1.)).xyz : vec3(0.);
      normal=normalize(camera*transpose(inverse(mat3(transform)))*nrm);
      albedo=pigment.rgb;
      uvw=pos;
      height=p.y;
      vec3 pt=camera*(p-vec3(0.,lens.z,0.));
      gl_Position=vec4(pt.x*lens.x,pt.y*lens.y,-pt.z*.156,1.);
    }`;
  const fragment = `#version 300 es
    precision highp float;
    uniform int kind;
    uniform bool garment;
    in vec3 albedo, normal, uvw, jawSpace;
    in float height;
    out vec4 color;
    float grain(vec3 p) {
      p=fract(p*vec3(.1031,.1099,.1423));
      p+=dot(p,p.yxz+33.33);
      return fract((p.x+p.y)*p.z)-.5;
    }
    vec3 srgb(vec3 c) {
      c=max(vec3(0),c);
      return mix(12.92*c,1.055*pow(c,vec3(.416667))-.055,step(.0031308,c));
    }
    float collarLight(vec3 q) {
      // Approximate the six lower rings of art/face.py in terms of r².
      // The muzzle extends forward. The back of the head is shallower.
      float y=(q.y+.074*exp(-4.*q.x*q.x)*smoothstep(0.,.4,-q.y))/(q.y<0.?.894:.856);
      float r2=q.x*q.x+y*y;
      float underside=-.974+r2*(.1923+r2*(.0394+.1157*r2));
      return mix(.84,1.,smoothstep(-.006,.091,underside-q.z));
    }
    void main() {
      vec3 n=normalize(normal);
      vec3 c=albedo;
      if (kind!=1) {
        vec3 light=normalize(vec3(.64,.56,.63));
        vec3 key=vec3(.352,.371,.404)*max(0.,dot(n,light));
        vec3 fill=vec3(.246,.19,.149)*max(0.,dot(n,normalize(vec3(-.7,.54,.8))));
        vec3 bounce=vec3(.154,.099,.094)*max(0.,-n.y);
        vec3 rim=vec3(.235,.206,.195)*max(0.,dot(n,normalize(vec3(.2,1.,-.7))));
        c*=vec3(.644,.62,.63)+key+fill+bounce+rim;
        if (kind==2) {
          c*=1.+.084*grain(floor(uvw*160.));
          c*=.93+.07*smoothstep(.1,1.7,height);
          c+=.014*vec3(1.,.94,.899)*pow(1.-abs(n.z),2.);
        }
        if (kind==3) {
          float col=cos(atan(uvw.x,uvw.y)*47.);
          c*=1.+.035*cos(130.*uvw.z+1.3*col)+.02*col;
        }
        if (kind==4) {
          float spec=pow(max(0.,dot(n,normalize(light+vec3(0,0,1)))),38.);
          c+=vec3(.33,.27,.22)*spec;
        }
      }
      if (garment) c*=collarLight(jawSpace);
      color=vec4(srgb(c),1.);
    }`;

  function viewer(canvas) {
    const gl=canvas.getContext('webgl2',{antialias:true,alpha:true,preserveDrawingBuffer:true});
    if (!gl) throw new Error('WebGL 2');
    function compile(type,text) {
      const handle=gl.createShader(type);
      gl.shaderSource(handle,text);
      gl.compileShader(handle);
      if (!gl.getShaderParameter(handle,gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(handle));
      return handle;
    }
    const program=gl.createProgram();
    gl.attachShader(program,compile(gl.VERTEX_SHADER,vertex));
    gl.attachShader(program,compile(gl.FRAGMENT_SHADER,fragment));
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);
    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LEQUAL);
    const uni=Object.fromEntries(['world','bones[0]','skin','lens','camera','kind','head','garment']
        .map(k=>[k,gl.getUniformLocation(program,k)]));
    const kinds=['Cotton','Ink','Velvet','Knit','Polish'];
    const channels=['POSITION','NORMAL','COLOR_0','JOINTS_0','WEIGHTS_0'];
    let model=null, head=null, vbo=null, ebo=null, commands=[];
    function release() {
      for (const c of commands) gl.deleteVertexArray(c.vao);
      if (vbo) gl.deleteBuffer(vbo);
      if (ebo) gl.deleteBuffer(ebo);
      model=null;
      head=null;
      commands=[];
    }
    function upload(data) {
      if (model===data) return;
      release();
      model=data;
      head=data.order.find(node=>node.name==='CTRL · head');
      vbo=gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER,vbo);
      gl.bufferData(gl.ARRAY_BUFFER,data.binary,gl.STATIC_DRAW);
      ebo=gl.createBuffer();
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ebo);
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,data.binary,gl.STATIC_DRAW);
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
            gl.vertexAttribPointer(loc,r.size,r.type,r.normalized,0,r.start);
          }
          const kind=kinds.indexOf(model.doc.materials[primitive.material].name);
          const garment=!!head && (node.name==='CTRL · hem' || node.name==='CTRL · collar');
          commands.push({vao,node,kind,garment,index:model.records[primitive.indices]});
        }
      }
      gl.bindVertexArray(null);
    }
    function draw(id,frame,yaw=0,pitch=.069,zoom=1) {
      if (!model) return;
      model.update(id,frame);
      const w=canvas.width, h=canvas.height;
      const cw=Math.cos(yaw), sw=Math.sin(yaw), cu=Math.cos(pitch), su=Math.sin(pitch);
      gl.viewport(0,0,w,h);
      gl.clearColor(0,0,0,0);
      gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
      const mat=new Float32Array([cw,su*sw,-cu*sw,0,cu,su,sw,-su*cw,cu*cw]);
      gl.uniformMatrix3fv(uni.camera,false,mat);
      const k=zoom*2/framing.edge;
      gl.uniform3f(uni.lens,k*h/w,k,framing.center+.49*Math.max(0,Math.min(1,zoom-1)));
      gl.uniformMatrix4fv(uni['bones[0]'],false,model.palette);
      if (head) gl.uniformMatrix4fv(uni.head,false,head.world);
      let garment=null;
      for (const c of commands) {
        if (c.node.hidden) continue;
        if (garment!==c.garment) {
          garment=c.garment;
          gl.uniform1i(uni.garment,garment?1:0);
        }
        gl.uniformMatrix4fv(uni.world,false,c.node.world);
        gl.uniform1i(uni.skin,c.node.skin===undefined?0:1);
        gl.uniform1i(uni.kind,c.kind);
        gl.bindVertexArray(c.vao);
        gl.drawElements(gl.TRIANGLES,c.index.count,c.index.type,c.index.start);
      }
      gl.bindVertexArray(null);
    }
    return {upload,draw,release};
  }
  app.geometry={load,viewer,framing};
})();
