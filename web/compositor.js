/* Prepare camera-stable, outlined figures, then combine them with a fixed
   tool at Windows pixel sizes. Use one instance per concurrent operation. */
(() => {
  'use strict';
  const app=window.Snowberry;
  const {states,sizes}=app;
  const canvas=edge=>{
    const element=document.createElement('canvas');
    element.width=element.height=edge;
    return element;
  };
  const context=element=>element.getContext('2d',{willReadFrequently:true});
  const next=()=>new Promise(resolve=>requestAnimationFrame(resolve));
  const size=288;
  // Two concentric round strokes separate white cheeks from light and dark papers.
  const brush=[];
  for (let y=-5;y<=5;y++) for (let x=-5;x<=5;x++) {
    const r=Math.hypot(x,y);
    if (r<=5.1) brush.push([4*(y*size+x),Math.min(255,Math.round(255*(5.15-r))),
                           Math.min(255,Math.max(0,Math.round(255*(2.26-r))))]);
  }
  function outline(image) {
    const d=image.data;
    const white=new Uint8Array(size*size), brown=new Uint8Array(size*size);
    for (let y=5;y<size-5;y++) for (let x=5;x<size-5;x++) {
      const i=(y*size+x)*4+3;
      if (d[i]<108 || (d[i-4]>110 && d[i+4]>110 && d[i-size*4]>110 && d[i+size*4]>110)) continue;
      for (const [step,a,b] of brush) {
        const k=(i+step)>>2;
        if (white[k]<a) white[k]=a;
        if (brown[k]<b) brown[k]=b;
      }
    }
    for (let k=0;k<white.length;k++) {
      const i=k*4;
      if (!white[k]||d[i+3]===255) continue;
      const fg=d[i+3]/255;
      const bg=(1-fg)*white[k]/255;
      const a=fg+bg;
      const ink=brown[k]/255;
      d[i]=(d[i]*fg+bg*(255-83*ink))/a;
      d[i+1]=(d[i+1]*fg+bg*(254-159*ink))/a;
      d[i+2]=(d[i+2]*fg+bg*(249-150*ink))/a;
      d[i+3]=255*a;
    }
    return image;
  }
  function bounds(image,box) {
    const {width:w,height:h,data}=image;
    for (let y=0;y<h;y++) {
      let lo=w,hi=-1;
      for (let x=0,i=y*w*4+3;x<w;x++,i+=4) if (data[i]>10) {
        if (x<lo) lo=x;
        hi=x;
      }
      if (hi<0) continue;
      box.x=Math.min(box.x,lo);
      box.y=Math.min(box.y,y);
      box.r=Math.max(box.r,hi+1);
      box.b=Math.max(box.b,y+1);
    }
  }

  function createComposer() {
    const work=context(canvas(336));
    const layer=context(canvas(size)), combo=context(canvas(size));
    const surfaces=sizes.map(n=>context(canvas(n)));
    const atlas=new Image();
    function compose(ctx,base,tool,phase) {
      const tick=Math.floor(phase*48)%48;
      const j=tool.id==='wait'?32+tick:tool.id==='progress'?80+tick:states.indexOf(tool);
      ctx.putImageData(base,0,0);
      const side=atlas.naturalWidth/8;
      ctx.imageSmoothingQuality='high';
      ctx.drawImage(atlas,j%8*side,Math.floor(j/8)*side,side,side,0,0,size,size);
    }
    async function render({clip,frame=0,source,cancelled=()=>false,
                           progress=()=>{},first,yieldEvery=6}) {
      if (!atlas.src) atlas.src=app.toolAtlas;
      await atlas.decode();
      if (cancelled()) return null;
      const draw=await source();
      if (cancelled()) return null;
      const w=work.canvas.width;
      const box={x:w,y:w,r:0,b:0};
      const frames=[];
      // Use the union of ALL silhouettes, including props and moving hands.
      // Auto-fitting each frame separately would move the character as it blinks.
      for (let i=0;i<clip.frames;i++) {
        if (cancelled()) return null;
        await draw(work,(frame+i)%clip.frames,w);
        if (cancelled()) return null;
        const raw=work.getImageData(0,0,w,w);
        frames.push(raw);
        bounds(raw,box);
        if (i===0) first?.(work.canvas);
        progress(.77*(i+1)/clip.frames,i+1);
        if (i%yieldEvery===0) await next();
      }
      if (cancelled()) return null;
      if (box.x<=0||box.y<=0||box.r>=w||box.b>=w||box.r<box.x) throw new Error('Camera bounds');
      const wide=box.r-box.x, high=box.b-box.y;
      const factor=Math.min(size*.543/wide,size*.894/high);
      const cx=.695*size, cy=.491*size;
      const dx=cx-(box.x+wide/2)*factor, dy=cy-(box.y+high/2)*factor;
      for (let i=0;i<frames.length;i++) {
        if (cancelled()) return null;
        work.putImageData(frames[i],0,0);
        layer.clearRect(0,0,size,size);
        layer.imageSmoothingQuality='high';
        layer.drawImage(work.canvas,dx,dy,w*factor,w*factor);
        frames[i]=outline(layer.getImageData(0,0,size,size));
        progress(.77+.22*(i+1)/frames.length,0);
        if (i%6===0) await next();
      }
      return cancelled()?null:frames;
    }
    function sizesFor(base,tool) {
      const planes=[];
      const count=base.length;
      for (let i=0;i<count;i++) {
        compose(combo,base[i],tool,i/count);
        planes.push(surfaces.map(dst=>{
          const n=dst.canvas.width;
          dst.clearRect(0,0,n,n);
          dst.imageSmoothingEnabled=true;
          dst.imageSmoothingQuality='high';
          dst.drawImage(combo.canvas,0,0,n,n);
          return dst.getImageData(0,0,n,n);
        }));
      }
      return planes;
    }
    return {render,sizesFor,compose};
  }
  function encode(tool,planes) {
    const convert=planes=>CursorEncoder.cur(planes.map(({data,width:n})=>{
      const [x,y]=tool.hotspots[n];
      return {size:n,x,y,data};
    }));
    return planes.map(convert);
  }
  app.compositor={create:createComposer,encode,context,next,size};
})();
