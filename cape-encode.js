/* One Mousecape 2.0 cursor, including its macOS aliases. The input is
   straight, top-down RGBA8. No DOM, asynchronous codecs or remote assets. */
(function (root) {
  'use strict';
  // Kept in sync with src/macos.py by tests/test_web_cape.py.
  const slots={
    arrow:['Arrow'], link:[13], text:['IBeam','IBeamXOR'], precision:[7,8],
    move:['Move'], wait:[4], unavailable:[3], help:[40], ew:[27,28,38],
    ns:[31,32,36], nwse:[33,34,35], nesw:[29,30,37], grab:[12], grabbing:[11],
    'zoom-in':[42], 'zoom-out':[43], copy:['Copy',5], alias:['Alias',2],
    context:['ArrowCtx',24], 'vertical-text':[26], cell:[41],
    col:[17,18,19], row:[21,22,23], erase:[25]
  };
  function supports(role) {
    return typeof role==='string' && Object.prototype.hasOwnProperty.call(slots,role);
  }
  function identifiers(role,tahoe) {
    const ids=slots[role].slice();
    if (role===(tahoe?'precision':'cell')) ids.push(20);
    if (tahoe && role==='arrow') ids.push('ArrowS');
    if (tahoe && role==='text') ids.push('IBeamS');
    return ids.map(key=>(typeof key==='number'?'com.apple.cursor.':'com.apple.coregraphics.')+key);
  }
  function check(ok,message) {
    if (!ok) throw new RangeError(message);
  }
  function join(...parts) {
    const out=new Uint8Array(parts.reduce((total,part)=>total+part.length,0));
    let offset=0;
    for (const part of parts) {
      out.set(part,offset);
      offset+=part.length;
    }
    return out;
  }
  const ascii=s=>Uint8Array.from(s,ch=>ch.charCodeAt(0));
  const word=v=>Uint8Array.of(v>>>24,v>>>16,v>>>8,v);
  const crcTable=Uint32Array.from({length:256},(_,c)=>{
    for (let i=0;i<8;i++) c=(c>>>1)^((c&1)?0xedb88320:0);
    return c;
  });
  function crc32(...parts) {
    let crc=-1;
    for (const bytes of parts) {
      for (let i=0;i<bytes.length;i++) crc=(crc>>>8)^crcTable[(crc^bytes[i])&255];
    }
    return (~crc)>>>0;
  }

  // RFC 1950/1951. Use one fixed-Huffman block with a 32 KiB window.
  // Matching only the last candidate for each triple bounds work per pixel.
  const lengths=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,
                 67,83,99,115,131,163,195,227,258];
  const distances=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,
                   769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
  function reverse(code,len) {
    let result=0;
    for (let i=0;i<len;i++) result=(result<<1)|((code>>>i)&1);
    return result;
  }
  const widths=Uint8Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8);
  const symbols=Uint16Array.from(widths,(width,i)=>
    reverse(i<144?48+i:i<256?400+i-144:i<280?i-256:192+i-280,width));
  function deflate(raw) {
    // Literals take at most nine bits. No match costs more than 9 bits/byte.
    const out=new Uint8Array(Math.ceil(raw.length*9/8)+8);
    let pos=0, bits=0, used=0;
    function put(value,width) {
      bits|=value<<used;
      used+=width;
      while (used>=8) {
        out[pos++]=bits;
        bits>>>=8;
        used-=8;
      }
    }
    const symbol=i=>put(symbols[i],widths[i]);
    put(3,3); // BFINAL=1, BTYPE=01
    const last=new Int32Array(65536).fill(-1);
    for (let i=0;i<raw.length;) {
      let n=0, distance=0;
      if (i+2<raw.length) {
        const hash=((raw[i]*251+raw[i+1])*251+raw[i+2])&65535;
        const prev=last[hash];
        last[hash]=i;
        distance=i-prev;
        if (prev>=0 && distance<=32768) {
          const limit=Math.min(258,raw.length-i);
          while (n<limit && raw[prev+n]===raw[i+n]) n++;
        }
      }
      if (n<3) {
        symbol(raw[i++]);
        continue;
      }
      let l=0,d=0;
      while (lengths[l+1]<=n) l++;
      while (distances[d+1]<=distance) d++;
      symbol(257+l);
      if (l>=8 && l<28) put(n-lengths[l],(l>>2)-1);
      put(reverse(d,5),5);
      if (d>=4) put(distance-distances[d],(d>>1)-1);
      i+=n;
    }
    symbol(256);
    if (used) out[pos++]=bits;
    let a=1,b=0;
    for (let i=0;i<raw.length;i++) {
      a=(a+raw[i])%65521;
      b=(b+a)%65521;
    }
    return join([0x78,0x01],out.subarray(0,pos),word((b<<16)|a));
  }

  // Encode the original bytes directly. A canvas round trip could change
  // nearly transparent pixels through alpha premultiplication.
  function chunk(type,data) {
    const name=ascii(type);
    return join(word(data.length),name,data,word(crc32(name,data)));
  }
  function strip(track,indices,n) {
    const width=4*n, height=n*indices.length;
    const raw=new Uint8Array((width+1)*height);
    const sub=new Uint8Array(width), up=new Uint8Array(width);
    let prior=new Uint8Array(width), at=0;
    const cost=b=>b<128?b:256-b;
    for (const frame of indices) {
      const rgba=track[frame].data;
      for (let y=0;y<n;y++) {
        const row=rgba.subarray(y*width,(y+1)*width);
        // Choose None, Sub or Up by the sum of absolute signed residuals.
        let s0=0,s1=0,s2=0;
        for (let i=0;i<width;i++) {
          sub[i]=row[i]-(i>=4?row[i-4]:0);
          up[i]=row[i]-prior[i];
          s0+=cost(row[i]);
          s1+=cost(sub[i]);
          s2+=cost(up[i]);
        }
        const filter=s0<=s1 && s0<=s2 ? 0 : s1<=s2 ? 1 : 2;
        raw[at++]=filter;
        raw.set(filter===0?row:filter===1?sub:up,at);
        at+=width;
        prior=row;
      }
    }
    return join([137,80,78,71,13,10,26,10],
      chunk('IHDR',join(word(n),word(height),[8,6,0,0,0])),
      chunk('IDAT',deflate(raw)),chunk('IEND',[]));
  }

  // Small binary plist writer for this fixed schema. Dictionary values are
  // object references, so all aliases share the exact same pair of strips.
  function plist() {
    const objects=[];
    const add=bytes=>objects.push(bytes)-1;
    function record(type,bytes,count=bytes.length) {
      const header=count<15 ? [type+count] : join([type+15,0x12],word(count));
      return add(join(header,bytes));
    }
    const text=s=>record(0x50,ascii(s));
    function real(n) {
      const bytes=new Uint8Array(9);
      bytes[0]=0x23;
      new DataView(bytes.buffer).setFloat64(1,n);
      return add(bytes);
    }
    function dict(entries) {
      const keys=Object.keys(entries);
      return record(0xd0,[...keys.map(text),...keys.map(k=>entries[k])],keys.length);
    }
    function finish(top) {
      check(objects.length<256,'Too many plist objects');
      const parts=[ascii('bplist00'),...objects];
      const offsets=new Uint8Array(4*objects.length), table=new DataView(offsets.buffer);
      let end=8;
      for (let i=0;i<objects.length;i++) {
        table.setUint32(i*4,end);
        end+=objects[i].length;
      }
      const trailer=new Uint8Array(32), view=new DataView(trailer.buffer);
      trailer[6]=4; // offset size
      trailer[7]=1; // object reference size
      view.setUint32(12,objects.length);
      view.setUint32(20,top);
      view.setUint32(28,end);
      return join(...parts,offsets,trailer);
    }
    return {dict,text,real,finish,integer:i=>add([0x10,i]),flag:b=>add([b?9:8]),
            images:pngs=>record(0xa0,pngs.map(png=>record(0x40,png)))};
  }

  function encode({frames,role,jiffies=3,points=32,tahoe=false}) {
    check(supports(role),'Unsupported Mousecape role');
    check([2,3,4,6].includes(jiffies),'Unsupported frame rate');
    check((points===32 || points===48) && typeof tahoe==='boolean','Invalid Mousecape target');
    check(Array.isArray(frames) && frames.length,'Expected one or more frames');
    const tracks=new Map([32,48,64,96].map(n=>[n,[]]));
    for (let i=0;i<frames.length;i++) {
      const frame=frames[i];
      check(Array.isArray(frame) && frame.length===4,'Expected four sizes per frame');
      for (const image of frame) {
        const {size,x,y,data}=image || {};
        const track=tracks.get(size);
        check(track && track.length===i,'Unsupported or duplicate size');
        check(Number.isInteger(x) && x>=0 && x<size &&
              Number.isInteger(y) && y>=0 && y<size,'Hotspot outside cursor');
        check(!i || (track[0].x===x && track[0].y===y),'Moving hotspot');
        check(ArrayBuffer.isView(data) && data.length===4*size*size &&
          ['[object Uint8ClampedArray]','[object Uint8Array]'].includes(Object.prototype.toString.call(data)),
          'Invalid RGBA8 pixels');
        track.push(image);
      }
    }
    const small=tracks.get(points), retina=tracks.get(2*points);
    const x=retina[0].x/2, y=retina[0].y/2;
    check(Math.floor(x)===small[0].x && Math.floor(y)===small[0].y,'Inconsistent Retina hotspot');

    // Mousecape accepts at most 24 frames. Keep frame zero and the full
    // duration of the selected sequence, as in src/macos.py.
    const length=frames.length,count=Math.min(24,length);
    const indices=Array.from({length:count},(_,i)=>Math.floor((2*i*length+count)/(2*count)));
    const duration=length===1?1:length*jiffies/(60*count);
    const images=[strip(small,indices,points),strip(retina,indices,points*2)];
    const p=plist();
    const cursor=p.dict({
      FrameCount:p.integer(count),FrameDuration:p.real(duration),
      HotSpotX:p.real(x),HotSpotY:p.real(y),
      PointsWide:p.real(points),PointsHigh:p.real(points),
      Representations:p.images(images)
    });
    const cursors={};
    for (const id of identifiers(role,tahoe)) cursors[id]=cursor;
    const platform=tahoe?'Tahoe':'Classic', motion=length===1?'Static':'Animated';
    // Distinct customizations should not replace one another at import.
    const tag=crc32(...images,ascii([x,y,duration].join(','))).toString(16).padStart(8,'0');
    const label=['Snowberry Workshop',role,points+' pt',motion,platform,tag].join(' - ');
    const id=['io.github.taekchef.snowberry.workshop',role,'p'+points,platform,tag].join('.');
    return p.finish(p.dict({
      Author:p.text('Snowberry Workshop'), CapeName:p.text(label), CapeVersion:p.real(1),
      Identifier:p.text(id.toLowerCase()), Cloud:p.flag(false), HiDPI:p.flag(true),
      MinimumVersion:p.real(2), Version:p.real(2), Cursors:p.dict(cursors)
    }));
  }
  const app=root.Snowberry || (root.Snowberry={});
  app.cape=Object.freeze({encode,supports});
})(globalThis);
