/* ZIP32 writer for small local packages. Append files sequentially. Each file
   is compressed before the next one is requested to limit peak memory. */
(function (root) {
  'use strict';
  const encoder=new TextEncoder();
  const table=Uint32Array.from({length:256},(_,n)=>{
    for (let j=0;j<8;j++) n=(n>>>1)^(n&1?0xedb88320:0);
    return n>>>0;
  });
  function crc32(data) {
    let c=-1;
    for (let i=0;i<data.length;i++) c=table[(c^data[i])&255]^(c>>>8);
    return (c^-1)>>>0;
  }
  function block(n) {
    const bytes=new Uint8Array(n);
    const view=new DataView(bytes.buffer);
    return {bytes,u16:(i,v)=>view.setUint16(i,v,true),u32:(i,v)=>view.setUint32(i,v,true)};
  }
  async function compress(bytes) {
    let transform;
    try { transform=new CompressionStream('deflate-raw'); }
    catch { return null; }
    const out=new Blob([bytes]).stream().pipeThrough(transform);
    return new Uint8Array(await new Response(out).arrayBuffer());
  }
  class LocalZip {
    constructor() {
      this.parts=[];
      this.directory=[];
      this.names=new Set();
      this.offset=0;
      this.length=0;
    }
    async add(path,data) {
      const name=encoder.encode(path);
      if (name.length>65535 || this.names.has(path) || /[\\:\0-\x1f]/.test(path) ||
          path.split('/').some(part=>!part || part==='.' || part==='..')) {
        throw new RangeError('Invalid or duplicate ZIP name');
      }
      if (!(data instanceof Uint8Array)||data.length>0xffffffff) throw new TypeError('Expected file bytes');
      this.names.add(path);
      const crc=crc32(data);
      const deflated=await compress(data);
      const method=deflated && deflated.length<data.length?8:0;
      const packed=method?deflated:data;
      const local=block(30);
      local.u32(0,0x04034b50);
      local.u16(4,20);
      local.u16(6,0x0800); // UTF-8 names
      local.u16(8,method);
      local.u16(12,((2026-1980)<<9)|(1<<5)|1);
      local.u32(14,crc);
      local.u32(18,packed.length);
      local.u32(22,data.length);
      local.u16(26,name.length);
      const central=block(46);
      central.u32(0,0x02014b50);
      central.u16(4,20);
      central.bytes.set(local.bytes.subarray(4),6);
      central.u32(42,this.offset);
      this.parts.push(local.bytes,name,new Blob([packed]));
      this.directory.push(central.bytes,name);
      this.offset+=30+name.length+packed.length;
      this.length+=46+name.length;
      if (this.offset+this.length+22>0xffffffff || this.names.size>=65535) {
        throw new RangeError('ZIP32 limit reached');
      }
    }
    finish() {
      const end=block(22);
      end.u32(0,0x06054b50);
      end.u16(8,this.names.size);
      end.u16(10,this.names.size);
      end.u32(12,this.length);
      end.u32(16,this.offset);
      return new Blob([...this.parts,...this.directory,end.bytes],{type:'application/zip'});
    }
  }
  if (typeof module==='object' && module.exports) module.exports=LocalZip;
  else root.LocalZip=LocalZip;
})(globalThis);
