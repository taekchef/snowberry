/* Standalone CUR / RIFF ACON encoder. Input is straight RGBA, top to bottom.
   No DOM, file system or third-party dependencies. Also usable from Node. */
(function (root) {
  'use strict';
  function requireValue(test, message) {
    if (!test) throw new RangeError(message);
  }
  const int = Number.isInteger;
  function writer(size) {
    const out=new Uint8Array(size);
    const view=new DataView(out.buffer);
    let at=0;
    return {
      byte(v){out[at++]=v;},
      word(v){view.setUint16(at,v,true);at+=2;},
      long(v){view.setUint32(at,v,true);at+=4;},
      code(s){for (let i=0;i<s.length;i++) out[at++]=s.charCodeAt(i);},
      copy(a){out.set(a,at);at+=a.length;},
      zero(n){at+=n;},
      get pos(){return at;},
      out,
      done(){requireValue(at===size,'Unexpected cursor length');return out;}
    };
  }
  function cur(images) {
    requireValue(images.length>0 && images.length<=256,'Missing sizes');
    const seen=new Set();
    const start=6+16*images.length;
    let offset=start;
    const entries=images.map(({size:n,x,y,data})=>{
      requireValue(int(n) && n>=1 && n<=256 && !seen.has(n),'Invalid or duplicate size');
      seen.add(n);
      requireValue(int(x) && int(y) && x>=0 && y>=0 && x<n && y<n,'Hotspot outside image');
      requireValue(data && data.BYTES_PER_ELEMENT===1 && data.length===n*n*4,'Invalid RGBA');
      const stride=Math.ceil(n/32)*4;
      const length=40+n*n*4+stride*n;
      const e={n,x,y,data,stride,length,offset};
      offset+=length;
      return e;
    });
    const w=writer(offset);
    w.word(0); w.word(2); w.word(images.length);
    for (const {n,x,y,length,offset:where} of entries) {
      w.byte(n%256); w.byte(n%256); w.word(0);
      w.word(x); w.word(y); w.long(length); w.long(where);
    }
    for (const {n,data,stride} of entries) {
      w.long(40); w.long(n); w.long(n*2); w.word(1); w.word(32);
      w.long(0); w.long(4*n*n); w.zero(16);
      const p=w.pos, mask=p+n*n*4;
      for (let row=0;row<n;row++) {
        let dst=p+row*4*n, src=(n-1-row)*4*n;
        for (let x=0;x<n;x++,src+=4) {
          w.out[dst++]=data[src+2];
          w.out[dst++]=data[src+1];
          w.out[dst++]=data[src];
          w.out[dst++]=data[src+3];
          if (!data[src+3]) w.out[mask+row*stride+(x>>3)] |= 128>>(x&7);
        }
      }
      w.zero(n*n*4+stride*n);
    }
    return w.done();
  }

  function ani(frames,jiffies=3) {
    const n=frames.length;
    requireValue(n>=2 && n<=65535 && int(jiffies) && jiffies>=1 && jiffies<=3600,'Invalid timing');
    let content=4;
    for (const f of frames) {
      requireValue(f instanceof Uint8Array && f.length>=22 && f[2]===2,'Expected CUR frame');
      content+=8+f.length+(f.length&1);
    }
    const length=12+44+8+n*4+8+content;
    requireValue(length<0x100000000,'Animation too large');
    const w=writer(length);
    w.code('RIFF'); w.long(length-8); w.code('ACON');
    w.code('anih'); w.long(36);
    for (const v of [36,n,n,0,0,0,0,jiffies,1]) w.long(v);
    w.code('rate'); w.long(n*4);
    for (let i=0;i<n;i++) w.long(jiffies);
    w.code('LIST'); w.long(content); w.code('fram');
    for (const f of frames) {
      w.code('icon'); w.long(f.length);
      w.copy(f); if (f.length&1) w.byte(0);
    }
    return w.done();
  }
  const api=Object.freeze({cur,ani});
  if (typeof module==='object' && module.exports) module.exports=api;
  else root.CursorEncoder=api;
})(globalThis);
