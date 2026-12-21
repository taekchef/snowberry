/* Read our own fixed-format ANI files. No file upload or browser extensions.
 * Lossless frame deltas are restored before display and single-file downloads.
 * Only the selected action and two recent actions stay in the cache. */
(() => {
  'use strict';
  const app = window.Snowberry;
  const cache = new Map();
  const awaiting = new Map();
  const available = 'DecompressionStream' in window && 'stream' in Blob.prototype;

  const displayed = new WeakMap();
  function unpack(buffer, state) {
    const bytes = new Uint8Array(buffer);
    const view = new DataView(buffer);
    const u16 = at => view.getUint16(at, true);
    const u32 = at => view.getUint32(at, true);
    const tag = at => String.fromCharCode(...bytes.subarray(at, at+4));
    function check(ok) { if (!ok) throw new Error('Invalid cursor packet for ' + state.id); }
    check(tag(0)==='RIFF' && tag(8)==='ACON' && u32(4)+8===bytes.length);
    check(tag(12)==='anih' && u32(16)===36 && u32(24)===state.frames && u32(28)===state.frames);
    check(u32(48)*app.fps===60 && u32(52)===1 && tag(56)==='rate');
    const list = 64+u32(60);
    check(tag(list)==='LIST' && tag(list+8)==='fram');
    const start = list+12;
    const stride = 8+u32(start+4);
    check(tag(start)==='icon' && start+stride*state.frames===bytes.length);
    // In-place prefix sum modulo 256, one byte stream per frame position.
    for (let i=start+stride; i<bytes.length; i++) bytes[i] += bytes[i-stride];
    const first = start+8;
    const positions = new Map();
    for (let i=0; i<state.frames; i++) {
      const image = first+i*stride;
      check(tag(image-8)==='icon' && u32(image-4)===stride-8 && u16(image+2)===2);
      check(u16(image+4)===app.sizes.length);
      app.sizes.forEach((n,index) => {
        const e = image+6+index*16;
        const [x,y] = state.hotspots[n];
        check(bytes[e]===n && bytes[e+1]===n && u16(e+4)===x && u16(e+6)===y);
        const pos = u32(e+12);
        const dib = image+pos;
        check(u32(dib)===40 && u32(dib+4)===n && u32(dib+8)===n*2 && u16(dib+14)===32);
        check(pos+40+4*n*n<=stride-8);
        if (i===0) positions.set(n,first+pos+40);
        else check(positions.get(n)===first+pos+40);
      });
    }
    const scratch = new Map();
    const owner = Symbol();
    function draw(canvas,n,frame) {
      const previous = displayed.get(canvas);
      if (previous?.owner===owner && previous.frame===frame && previous.size===n &&
          canvas.width===n && canvas.dataset.source===state.id) return;
      if (canvas.width!==n || canvas.height!==n) canvas.width=canvas.height=n;
      if (!scratch.has(n)) scratch.set(n, new ImageData(n,n));
      const image = scratch.get(n);
      const rgba = image.data;
      const pos = positions.get(n)+stride*frame;
      // 32-bit DIBs are bottom-up BGRA. Convert exactly once per painted frame.
      for (let y=0,i=0; y<n; y++) {
        let src = pos+(n-1-y)*n*4;
        for (let x=0; x<n; x++, i+=4, src+=4) {
          rgba[i]=bytes[src+2];
          rgba[i+1]=bytes[src+1];
          rgba[i+2]=bytes[src];
          rgba[i+3]=bytes[src+3];
        }
      }
      canvas.getContext('2d').putImageData(image,0,0);
      canvas.dataset.source=state.id;
      displayed.set(canvas,{frame,size:n,owner});
    }
    return {
      draw,
      bytes: ext => ext==='cur' ? bytes.subarray(first,start+stride) : bytes
    };
  }

  async function decode(encoded,state) {
    const str = atob(encoded);
    const compressed = new Uint8Array(str.length);
    for (let i=0; i<str.length; i++) compressed[i]=str.charCodeAt(i);
    const stream = new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip'));
    return unpack(await new Response(stream).arrayBuffer(),state);
  }
  app.loadPacket = (id,encoded) => {
    const entry = awaiting.get(id);
    if (entry) {
      entry.received = true;
      decode(encoded,entry.state).then(entry.resolve,entry.reject);
    }
  };

  const key = (id,outfit=app.outfit) => outfit ? outfit + '/' + id : id;
  function get(state,outfit=app.outfit) {
    if ((outfit && !app.outfits.includes(outfit)) || !app.states.includes(state))
      return Promise.reject(new Error('Invalid cursor'));
    const id = key(state.id,outfit);
    if (!available) return Promise.resolve(null);
    if (cache.has(id)) {
      const packet = cache.get(id);
      cache.delete(id);
      cache.set(id,packet);
      return Promise.resolve(packet);
    }
    if (awaiting.has(id)) return awaiting.get(id).promise;
    const script = document.createElement('script');
    const entry = {state,received:false};
    entry.promise = new Promise((resolve,reject) => {
      entry.resolve = resolve;
      entry.reject = reject;
    }).then(packet => {
      cache.set(id,packet);
      while (cache.size>3) cache.delete(cache.keys().next().value);
      return packet;
    }).catch(() => null).finally(() => {
      awaiting.delete(id);
      script.remove();
    });
    awaiting.set(id,entry);
    script.src = 'media/' + (outfit ? outfit+'/' : '') + 'native/'+state.id+'.js';
    script.onerror = () => entry.reject(new Error('Missing packet'));
    script.onload = () => { if (!entry.received) entry.reject(new Error('No data')); };
    document.head.appendChild(script);
    return entry.promise;
  }
  app.native = {available, get, peek:id => cache.get(key(id))};
})();
