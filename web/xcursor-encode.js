/* One Xcursor role per .tar.gz, generated locally without a server.
   Requires CompressionStream('gzip'), Blob.stream() and Response.arrayBuffer().
   Input is straight RGBA, top to bottom. Each frame contains all four sizes. */
(function (root) {
  'use strict';
  const folder='Snowberry-Workshop';
  const sizes=[32,48,64,96];
  // Match src/linux.py, including older toolkit aliases and X11 bitmap hashes.
  // This finite list is also the allowlist for all names written to the tar.
  const aliases=Object.freeze({
    'arrow': 'default left_ptr top_left_arrow center_ptr right_ptr X_cursor x-cursor wayland-cursor',
    'link': 'pointer pointing_hand hand1 hand2 9d800788f1b08800ae810202380a0822 e29285e634086352946a0e7090d73106',
    'text': 'xterm ibeam',
    'precision': 'crosshair cross tcross cross_reverse diamond_cross',
    'move': 'dnd-move fleur all-resize size_all 4498f0e0c1937ffe01fd06f973665830 9081237383d90e509aa00f00170e968f fcf21c00b30f7e3f83fe0dfd12e71cff',
    'wait': 'watch',
    'unavailable': 'not-allowed forbidden crossed_circle circle 03b6e0fcb3499374a867c041f52298f0',
    'help': 'question_arrow left_ptr_help whats_this dnd-ask 5c6cd98b3f3ebcb1f9c7f1c204630408 d9ce0ab605698f320427677b458ad60b',
    'ew': 'ew-resize w-resize e-resize left_side right_side size_hor size-hor h_double_arrow sb_h_double_arrow sb_left_arrow sb_right_arrow left-arrow right-arrow',
    'ns': 'ns-resize n-resize s-resize top_side bottom_side size_ver size-ver v_double_arrow sb_v_double_arrow sb_up_arrow sb_down_arrow down-arrow 00008160000006810000408080010102',
    'nwse': 'nwse-resize nw-resize se-resize top_left_corner bottom_right_corner size_fdiag size-fdiag bd_double_arrow',
    'nesw': 'nesw-resize ne-resize sw-resize top_right_corner bottom_left_corner size_bdiag size-bdiag fd_double_arrow',
    'grab': 'openhand open_hand',
    'grabbing': 'closedhand closed_hand',
    'zoom-in': '',
    'zoom-out': '',
    'progress': 'left_ptr_watch half-busy 00000000000000020006000e7e9ffc3f 08e8e1c95fe2fc01f976f1e063a24ccd 3ecb610c1bf2410f44200f48c40d3599',
    'pen': 'pencil draft',
    'alternate': 'up-arrow based_arrow_up',
    'location': 'pin',
    'person': '',
    'copy': 'dnd-copy 1081e37283d90000800003c07f3ef6bf 6407b0e94181790501fd1e167b474872 b66166c04f8c3109214a4fbd64a50fc8',
    'alias': 'dnd-link 3085a0e285430894940527032f8b26df 640fb0e74195791501fd1ed57b41487f a2a266d0498c3104214a47bd64ab0fc8',
    'context': 'context-menu',
    'vertical-text': '',
    'cell': 'plus',
    'col': 'col-resize split_h',
    'row': 'row-resize split_v',
    'scroll': 'all-scroll',
    'no-drop': 'dnd-no-drop dnd-none',
    'picker': 'color-picker eyedropper',
    'erase': 'eraser',
  });
  const index=new TextEncoder().encode(
    '[Icon Theme]\nName=Snowberry Workshop\nComment=Custom Snowberry cursors\nInherits=Adwaita\n'
  );

  function requireValue(test,message) {
    if (!test) throw new RangeError(message);
  }

  function cursor(frames,jiffies) {
    requireValue(Array.isArray(frames) && frames.length>0,'Expected at least one frame');
    requireValue([2,3,4,6].includes(jiffies),'Unsupported frame rate');
    const length=frames.length;
    const bytes=16+length*sizes.reduce((sum,n)=>sum+12+36+n*n*4,0);
    requireValue(bytes<=0xffffffff,'Xcursor file too large');

    const tracks=new Map(sizes.map(n=>[n,[]]));
    for (let i=0;i<length;i++) {
      const frame=frames[i];
      requireValue(Array.isArray(frame) && frame.length===sizes.length,'Expected four cursor sizes');
      for (const image of frame) {
        const {size:n,x,y,data}=image || {};
        const track=tracks.get(n);
        requireValue(track && track.length===i,'Unsupported or repeated size');
        requireValue(Number.isInteger(x) && Number.isInteger(y) &&
          x>=0 && y>=0 && x<n && y<n,'Hotspot outside cursor');
        requireValue(!i || (track[0].x===x && track[0].y===y),'Moving hotspot');
        requireValue(ArrayBuffer.isView(data) && data.length===n*n*4 &&
          ['[object Uint8ClampedArray]','[object Uint8Array]'].includes(Object.prototype.toString.call(data)),
          'Expected RGBA8 pixels');
        track.push({x,y,data});
      }
    }

    // Xcursor header, table of contents and image chunks are little-endian.
    const out=new Uint8Array(bytes);
    const view=new DataView(out.buffer);
    const imageType=0xfffd0002, entries=length*sizes.length;
    function words(at,values) {
      for (const value of values) {
        view.setUint32(at,value,true);
        at+=4;
      }
      return at;
    }
    let toc=words(0,[0x72756358,16,0x00010000,entries]); // Xcur
    let pos=toc+12*entries;
    // Round cumulative time, so 30 fps uses 33,34,33 ms and 15 fps uses
    // 67,66,67 ms. Every prefix stays within half a millisecond of its target.
    const time=i=>Math.round(i*jiffies*1000/60);
    for (const [n,track] of tracks) {
      for (let i=0;i<length;i++) {
        const {x,y,data}=track[i];
        const delay=length===1?0:time(i+1)-time(i);
        toc=words(toc,[imageType,n,pos]);
        pos=words(pos,[36,imageType,n,1,n,n,x,y,delay]);
        // Premultiplied ARGB stored in little-endian byte order.
        for (let p=0;p<data.length;p+=4) {
          const a=data[p+3];
          out[pos++]=Math.floor((data[p+2]*a+127)/255);
          out[pos++]=Math.floor((data[p+1]*a+127)/255);
          out[pos++]=Math.floor((data[p]*a+127)/255);
          out[pos++]=a;
        }
      }
    }
    requireValue(pos===bytes,'Unexpected Xcursor length');
    return out;
  }

  function header(name,type,size=0,target='') {
    // POSIX ustar. Fixed ASCII names, zero timestamps and no executable files.
    const block=new Uint8Array(512);
    function write(at,s) {
      for (let i=0;i<s.length;i++) block[at+i]=s.charCodeAt(i);
    }
    function octal(at,width,value) {
      write(at,value.toString(8).padStart(width-1,'0'));
    }
    requireValue(name.length<100 && target.length<100,'Tar name too long');
    write(0,name);
    octal(100,8,type==='5'?0o755:type==='2'?0o777:0o644);
    octal(108,8,0);
    octal(116,8,0);
    octal(124,12,size);
    octal(136,12,0);
    block.fill(32,148,156);
    write(156,type);
    write(157,target);
    write(257,'ustar\0'+'00');
    const sum=block.reduce((a,b)=>a+b,0);
    write(148,sum.toString(8).padStart(6,'0')+'\0 ');
    return block;
  }

  async function encode({frames,role,jiffies=3}) {
    requireValue(typeof role==='string' && Object.prototype.hasOwnProperty.call(aliases,role),
                 'Unknown cursor role');
    if (typeof CompressionStream!=='function' || typeof Blob!=='function' ||
        typeof Blob.prototype.stream!=='function' || typeof Response!=='function') {
      throw new Error('请使用支持 CompressionStream (gzip) 的浏览器导出 Linux 主题。');
    }
    const data=cursor(frames,jiffies);
    const base=folder+'/', directory=base+'cursors/';
    const parts=[header(base,'5')];
    function file(name,bytes) {
      parts.push(header(name,'0',bytes.length),bytes,new Uint8Array((-bytes.length)&511));
    }
    file(base+'index.theme',index);
    parts.push(header(directory,'5'));
    file(directory+role,data);
    for (const name of aliases[role].split(' ')) {
      if (name) parts.push(header(directory+name,'2',0,role));
    }
    parts.push(new Uint8Array(1024));
    const stream=new Blob(parts).stream().pipeThrough(new CompressionStream('gzip'));
    return new Uint8Array(await new Response(stream).arrayBuffer());
  }

  const api=Object.freeze({encode});
  const app=root.Snowberry || (root.Snowberry={});
  app.xcursor=api;
  if (typeof module==='object' && module.exports) module.exports=api;
})(globalThis);
