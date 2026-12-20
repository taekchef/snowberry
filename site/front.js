// Reuse the gallery's same-origin pose sheets in the online 3D studio.
// For a local file, export directly from WebGL so a file:// image cannot
// taint the cursor or camera canvas.
(() => {
  'use strict';
  const app=window.Snowberry;
  if (location.protocol==='file:') return;
  const clips=new Set([...app.states,...app.reactions]);
  const decoded=new Map();
  async function load(outfit,clip){
    if (!['berry','daisy'].includes(outfit)||!clips.has(clip)) throw new Error('Invalid pose');
    const key=outfit+'/'+clip.id;
    if (decoded.has(key)) return decoded.get(key);
    const image=new Image();
    image.decoding='async';
    image.src='media/'+key+'.webp'+app.mediaQuery;
    await image.decode();
    const side=image.naturalWidth/app.columns;
    if (!side || !Number.isInteger(side) || image.naturalHeight!==side*Math.ceil(clip.frames/app.columns))
      throw new Error('Incomplete pose sheet');
    const record={side, draw(ctx,index,edge=side) {
      const cell=index%clip.frames;
      ctx.clearRect(0,0,edge,edge);
      ctx.imageSmoothingQuality='high';
      ctx.drawImage(image,(cell%app.columns)*side,Math.floor(cell/app.columns)*side,side,side,0,0,edge,edge);
    }};
    decoded.set(key,record);
    while(decoded.size>2) decoded.delete(decoded.keys().next().value);
    return record;
  }
  app.front={load};
})();
