(() => {
  'use strict';
  const app=window.Snowberry;
  const $=id=>document.getElementById(id);
  const purpose=$('pick'), upload=$('files'), note=$('source-note');
  const defaultNote=note.textContent;
  let play=!matchMedia('(prefers-reduced-motion:reduce)').matches;

  function save(data,name) {
    const a=document.createElement('a');
    const url=URL.createObjectURL(data);
    a.href=url;
    a.download=name;
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),20000);
  }
  function mark() {
    for (const b of document.querySelectorAll('[data-symbol]')) {
      b.setAttribute('aria-pressed',String(b.dataset.symbol===purpose.value));
    }
  }
  async function icons() {
    const image=new Image();
    image.src=app.toolAtlas;
    await image.decode();
    app.states.forEach((state,i)=>{
      const b=document.createElement('button');
      b.title=state.name;
      b.dataset.symbol=state.id;
      b.setAttribute('aria-label',state.name);
      const icon=document.createElement('canvas');
      icon.width=icon.height=108;
      const ctx=icon.getContext('2d');
      ctx.imageSmoothingQuality='high';
      ctx.drawImage(image,(i%8)*192,Math.floor(i/8)*192+32,96,112,8,0,92,108);
      b.append(icon);
      b.onclick=()=>{
        purpose.value=state.id;
        purpose.dispatchEvent(new Event('change'));
      };
      $('tool-grid').append(b);
    });
    mark();
  }
  purpose.addEventListener('change',mark);
  const demo=new Image();
  demo.src=app.demo;

  function start() {
    note.textContent=defaultNote;
    $('speed').value='3';
    $('figure-scale').value=$('glyph-scale').value='1';
    app.workshop.show({
      title:'小草莓 · 示例动画',clip:{id:'berry',frames:40},purpose:'arrow',frame:0,
      play,save,prefix:'CursorKit',useCurrent:true,yieldEvery:8,
      async source(){
        await demo.decode();
        return (ctx,i,w)=>{
          ctx.clearRect(0,0,w,w);
          ctx.drawImage(demo,(i%8)*260,Math.floor(i/8)*260,260,260,0,0,w,w);
        };
      }
    });
    mark();
  }
  function useFiles(selected) {
    const files=Array.from(selected).filter(f=>/\.(png|webp)$/i.test(f.name));
    if (!files.length) {
      note.textContent='未找到 PNG 或 WebP 图片，请重新选择。';
      return;
    }
    if (files.length>240) {
      note.textContent='这组图片会占用较多浏览器内存。请每次选择 240 帧以内，长动画可用 Python 工具。';
      return;
    }
    const order=new Intl.Collator(undefined,{numeric:true,sensitivity:'base'});
    files.sort((a,b)=>order.compare(a.name,b.name));
    const name=files[0].name;
    const ending=files.length===1?'单张图片':'至 '+files.at(-1).name;
    note.textContent=name+' · '+ending;
    const key=name.replace(/\.(png|webp)$/i,'').replace(/\d+$/,'').replace(/[^A-Za-z0-9_-]/g,'').slice(0,40)||'frames';
    const title=files.length+' 张 · '+name;
    app.workshop.show({
      title,clip:{id:key,frames:files.length},purpose:purpose.value,frame:0,play:play&&files.length>1,
      save,prefix:'CursorKit',useCurrent:true,
      error:'图片损坏或完全透明，请换一组图片。',
      source:()=>async (ctx,i,w)=>{
        const file=files[i];
        const bmp=await createImageBitmap(file);
        try {
          const scale=(w-12)/Math.max(bmp.width,bmp.height);
          const width=Math.round(bmp.width*scale),height=Math.round(bmp.height*scale);
          ctx.clearRect(0,0,w,w);
          ctx.imageSmoothingQuality='high';
          ctx.drawImage(bmp,(w-width)/2,(w-height)/2,width,height);
        } finally {
          bmp.close();
        }
      }
    });
  }
  $('reset').onclick=start;
  $('open-files').onclick=()=>upload.click();
  upload.onchange=()=>{if (upload.files.length) useFiles(upload.files);upload.value='';};
  window.addEventListener('dragover',e=>{
    e.preventDefault();
    document.body.classList.add('dragging');
  });
  window.addEventListener('dragleave',e=>{
    if (!e.relatedTarget) document.body.classList.remove('dragging');
  });
  window.addEventListener('drop',e=>{
    e.preventDefault();
    document.body.classList.remove('dragging');
    useFiles(e.dataTransfer.files);
  });
  const tones=document.querySelectorAll('.swatches button');
  for (const b of tones) b.onclick=()=>{
    $('demo').dataset.tone=b.dataset.tone;
    for (const k of tones) k.setAttribute('aria-pressed',String(k===b));
  };
  $('make-play').addEventListener('click',()=>{
    play=$('make-play').getAttribute('aria-label')==='暂停预览';
  });
  icons();
  start();
})();
