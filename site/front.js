// Reuse the gallery's same-origin pose sheets in the online 3D studio.
// For a local file, export directly from WebGL so a file:// image cannot
// taint the cursor or camera canvas.
(() => {
  'use strict';
  const app=window.Snowberry;
  if (location.protocol==='file:') return;
  // Start fetching the one shared grid before WebGL context setup blocks
  // layout. The preview and the gallery use this very same URL.
  const requested=new URLSearchParams(location.search).get('outfit');
  const outfit=app.outfits.includes(requested)?requested:app.outfits[0];
  const grid=document.createElement('link');
  grid.rel='preload';
  grid.as='image';
  grid.fetchPriority='high';
  grid.href='media/'+outfit+'/thumbs.webp'+app.mediaQuery;
  document.head.append(grid);
  const clips=new Set([...app.states,...app.reactions]);
  const decoded=new Map(), pending=new Map();
  async function decode(key,clip){
    const image=new Image();
    image.decoding='async';
    image.fetchPriority='high';
    image.src='media/'+key+'.webp'+app.mediaQuery;
    await image.decode();
    const side=image.naturalWidth/app.columns;
    if (!side || !Number.isInteger(side) || image.naturalHeight!==side*Math.ceil(clip.frames/app.columns))
      throw new Error('Incomplete pose sheet');
    return {side, draw(ctx,index,edge=side) {
      const cell=index%clip.frames;
      ctx.clearRect(0,0,edge,edge);
      ctx.imageSmoothingQuality='high';
      ctx.drawImage(image,(cell%app.columns)*side,Math.floor(cell/app.columns)*side,side,side,0,0,edge,edge);
    }};
  }
  async function load(outfit,clip,preview=false){
    if (!app.outfits.includes(outfit)||!clips.has(clip)) throw new Error('Invalid pose');
    let key=outfit+'/'+clip.id;
    // Reuse a full sheet already requested by the maker. A preview sheet
    // always has its own key and can never become an export source.
    if (preview && !decoded.has(key) && !pending.has(key) && app.petClips.includes(clip.id)) key+='-pet';
    if (decoded.has(key)) return decoded.get(key);
    if (pending.has(key)) return pending.get(key);
    const request=decode(key,clip).finally(()=>pending.delete(key));
    pending.set(key,request);
    const record=await request;
    decoded.set(key,record);
    while(decoded.size>2) decoded.delete(decoded.keys().next().value);
    return record;
  }
  app.front={load,preview:(outfit,clip)=>load(outfit,clip,true)};
})();
