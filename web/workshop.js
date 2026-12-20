/* Prepare an entire sequence on a shared canvas before placing a tool.
   Pass an in-memory source, a save callback, and the initial frame. */
(() => {
  'use strict';
  const app=window.Snowberry;
  const {states,sizes}=app;
  const $=id=>document.getElementById(id);
  const purpose=$('pick'), pace=$('speed');
  const figure=$('figure-scale'),glyph=$('glyph-scale');
  const platform=$('target-os'),points=$('pt-size');
  // The independent image maker uses native selects. The 3D page shows
  // the same options inline so sizing never covers the pixel preview.
  const value=control=>Number(control.tagName==='FIELDSET'?control.querySelector(':checked').value:control.value);
  const seek=$('work-seek'),counter=$('work-frame'),drawing=$('draw-state');
  const {context,next,size,encode}=app.compositor;
  const {compose,sizesFor,render,layout}=app.compositor.create();
  const big=context($('big')), tiny=context($('tiny'));
  const output=[$('motion-file'),$('still-file')];
  const progress=$('make-progress'), meter=progress.querySelector('i');
  let active=null, px=64, playing=false, start=0, index=0, last=-1;
  const requestedSize=Number(new URLSearchParams(location.search).get('px'));
  if (sizes.includes(requestedSize)) px=requestedSize;
  let iFrame=0,visible=true;
  const tell=message=>{ $('make-state').textContent=message; };
  const offset=()=>active.useCurrent&&!playing?index:active.start;
  const absolute=i=>(active.frame+i)%active.clip.frames;
  const pad=n=>String(n).padStart(2,'0');
  function lock(value) {
    for (const button of [...output,$('make-play')]) button.disabled=value;
    if (seek) seek.disabled=value;
  }
  function formatOptions(){
    const mac=platform.value.startsWith('mac'),linux=platform.value==='linux';
    const missing=mac&&!app.cape.supports(purpose.value);
    const oldBrowser=linux && (typeof CompressionStream==='undefined'||!Blob.prototype.stream);
    const warning=$('target-warn');
    warning.hidden=!missing&&!oldBrowser;
    warning.textContent=missing?'Mousecape 没有对应的系统位置。换一种指针用途，动作会保留。':
      oldBrowser?'浏览器不支持本地压缩。请换用新版 Chrome、Edge、Firefox 或 Safari。':'';
    $('pt-label').hidden=!mac;
    const title=mac?'macOS':linux?'Linux':'Windows';
    $('target-help').textContent='怎么在 '+title+' 里用？';
    $('install-tip').textContent=mac?
      '在 Mousecape 按 ⌘O 导入下载的 .cape，再选 Apply Cape。按 ⌘R 恢复系统指针。macOS 26 选 26 版，较早系统选经典版。':
      linux?'用 tar -xzf 解压，保留符号链接。将 Snowberry-Workshop 文件夹放进 ~/.icons/ 或 ~/.local/share/icons/，在桌面设置里选 Snowberry Workshop。':
      '把文件留在固定位置。按 Win + R，输入 main.cpl，在「指针」页选中要替换的位置，再点「浏览」，选择下载的文件并应用。';
    $('format-tip').textContent=mac?
      '单项方案只替换所选用途。每个尺寸包含 1× 和 2× 图像。超过 24 帧时均匀抽取，保留整段时长。使用前请确认 Mousecape 的系统兼容性。':
      linux?'每个主题只定制一种用途，包含四档尺寸。其他指针沿用 Adwaita。同一用途再次解压到这个目录前，请保留旧文件的备份。':
      '每个文件都含 32、48、64、96 像素四档图像。底色只影响预览。';
    for(const [index,button] of output.entries()){
      const label=(index?'静态':'动态')+(mac?' .cape':linux?'主题':index?' .cur':' .ani');
      button.lastChild.textContent=label;
      button.disabled=missing||oldBrowser||!active?.planes||!!active.saving||
        (index===0&&active.clip.frames===1);
    }
    describe();
  }
  function describe() {
    if(active?.planes && active.clip.frames>1){
      const mac=platform.value.startsWith('mac');
      const frame=absolute(offset());
      const count=active.clip.frames;
      const summary=mac?points.value+' pt · '+Math.min(24,count)+' 帧'+(count>24?'（保留时长）':''):
        '含四档尺寸 · 动态共 '+count+' 帧';
      tell(summary+(active.captureLive && playing?' · 静态保存当前帧':' · 静态取第 '+(frame+1)+' 帧'));
    }
  }
  function percent(ratio) {
    progress.hidden=false;
    meter.style.width=Math.min(100,100*ratio)+'%';
    progress.setAttribute('aria-valuenow',Math.round(ratio*100));
  }

  function pixels(n) {
    px=n;
    tiny.canvas.width=tiny.canvas.height=n;
    for (const b of document.querySelectorAll('#pixel-tabs button')) {
      b.setAttribute('aria-pressed',String(+b.dataset.size===px));
    }
    $('pixel-label').textContent='原尺寸 · '+n+' px';
    if (active) {
      const tool=states.find(s=>s.id===purpose.value);
      $('make-hot').textContent='落点 ('+tool.hotspots[n].join(', ')+')';
    }
    last=-1;
    if (visible) paint();
  }
  function playback(enabled) {
    playing=enabled;
    $('make-play').setAttribute('aria-label',enabled?'暂停预览':'播放预览');
    $('make-play').querySelector('use').setAttribute('href',enabled?'#pause':'#resume');
    start=performance.now()-index*value(pace)*1000/60;
    if (visible) paint();
    cancelAnimationFrame(iFrame);
    if (visible && playing && active?.planes) iFrame=requestAnimationFrame(loop);
  }
  function paint() {
    if (!active?.planes || last===index) return;
    const {clip,base,tool,planes}=active;
    const position=absolute(index);
    if (seek) {
      seek.value=position;
      seek.setAttribute('aria-valuetext','第 '+(position+1)+' 帧，共 '+clip.frames+' 帧');
    }
    if (counter) counter.textContent=pad(position+1)+' / '+clip.frames;
    compose(big,base[index],tool,position/clip.frames,active.scale);
    tiny.putImageData(planes[index][sizes.indexOf(px)],0,0);
    last=index;
  }
  function loop(now) {
    if (!active?.planes || !playing || !visible) return;
    index=Math.floor(Math.max(0,now-start)*.06/value(pace))%active.clip.frames;
    paint();
    iFrame=requestAnimationFrame(loop);
  }
  // The user can set a new starting frame without repainting the entire
  // animation. Array index zero is the frame when rendering first began.
  function sync(frame,enabled) {
    if (!active) return;
    const count=active.clip.frames;
    active.start=index=(frame-active.frame+count)%count;
    playback(enabled);
    describe();
  }
  function pin(position) {
    if (!active?.planes) return;
    sync(position,false);
    active.onPick?.(position);
  }
  function setVisible(value) {
    visible=value;
    if (active?.planes) playback(playing);
  }
  function prepare(job) {
    if (job!==active || !job.ready) return;
    job.planes=null;
    const tool=states.find(s=>s.id===purpose.value);
    job.tool=tool;
    const count=job.clip.frames;
    job.scale={...layout(job.base,tool),figure:value(figure),glyph:value(glyph)};
    job.planes=sizesFor(job.base,tool,job.scale,job.frame);
    pixels(px);
    if (!job.useCurrent) index=0;
    playback(playing);
    progress.hidden=true;
    if (drawing) drawing.hidden=true;
    lock(false);
    formatOptions();
    if (count===1) {
      output[0].disabled=$('make-play').disabled=true;
      if (seek) seek.disabled=true;
      tell('单张图片可导出静态指针。多选几张图片可制作动画。');
    }
    job.completed?.();
  }
  async function make(job) {
    const {clip,frame}=job;
    job.base=await render({
      clip,frame,source:job.source,yieldEvery:job.yieldEvery,
      cancelled:()=>job!==active,
      first:canvas=>{
        big.clearRect(0,0,size,size);
        big.drawImage(canvas,0,0,size,size);
      },
      progress:(n,i)=>{
        percent(n);
        const status=i?'正在绘制 '+i+' / '+clip.frames:'描边并生成四种尺寸…';
        if (drawing) drawing.textContent=status;
        else tell(status);
      }
    });
    if (job!==active||!job.base) return;
    job.ready=true;
    prepare(job);
  }
  async function download(animated) {
    const job=active;
    if (!job?.planes || job.saving || output[animated?0:1].disabled) return;
    // The frame the user sees is the one they just clicked to save.
    if (job.captureLive && !animated && playing) pin(absolute(index));
    const {tool,clip,frame,planes}=job;
    const startAt=offset();
    const ordered=startAt ? planes.slice(startAt).concat(planes.slice(0,startAt)) : planes;
    const selected=animated?ordered:[ordered[0]],jiffies=value(pace);
    const system=platform.value,pt=+points.value;
    const label=animated?(60/jiffies)+'fps':String((frame+startAt)%planes.length+1);
    const {figure,glyph}=job.scale;
    const sizing=figure===1&&glyph===1 ? [] : [Math.round(figure*100)+'x'+Math.round(glyph*100)];
    const name=[job.prefix,tool.id,clip.id,...sizing,label].join('-');
    job.saving=true;
    for(const b of output)b.disabled=true;
    let problem;
    try{
      let file,ext;
      if(system==='win'){
        const cursors=encode(tool,selected);
        file=animated?CursorEncoder.ani(cursors,jiffies):cursors[0];
        ext=animated?'.ani':'.cur';
      }else{
        const frames=selected.map(row=>row.map(({data,width:size})=>{
          const [x,y]=tool.hotspots[size];
          return {data,size,x,y};
        }));
        if(system==='linux'){
          file=await app.xcursor.encode({frames,role:tool.id,jiffies});
          ext='.tar.gz';
        }else{
          file=app.cape.encode({frames,role:tool.id,jiffies,points:pt,tahoe:system==='mac26'});
          ext='-'+system+'-'+pt+'pt.cape';
        }
      }
      // The click captured the frames and filename. Finish that download even
      // if a new preview replaced the old one while gzip was running.
      job.save(new Blob([file],{type:'application/octet-stream'}),name+ext);
    }catch(error){
      console.warn('Cursor export failed',error);
      problem='没有生成文件。请确认所选系统和工具可用，或换用新版浏览器。';
    }finally{
      job.saving=false;
      if(job===active){
        formatOptions();
        if(problem)tell(problem);
      }
    }
  }
  function reset(message='正在准备动作…') {
    active=null;
    cancelAnimationFrame(iFrame);
    lock(true);
    progress.hidden=true;
    big.clearRect(0,0,size,size);
    tiny.clearRect(0,0,px,px);
    $('make-hot').textContent='';
    if (counter) counter.textContent='— / —';
    if (drawing) {
      drawing.hidden=false;
      drawing.textContent=message;
      tell(message);
    } else tell(message);
    formatOptions();
  }
  function show(job) {
    reset();
    active=job;
    job.start=0;
    job.base=[];
    job.ready=false;
    purpose.value=job.purpose||job.clip.id;
    formatOptions();
    if (seek) {
      seek.max=job.clip.frames-1;
      seek.value=job.frame;
    }
    index=0;
    playback(job.play);
    $('make-spec').textContent=job.title;
    pixels(px);
    percent(0);
    next().then(()=>make(job)).catch(error=>{
      if (job!==active) return;
      console.warn('Could not generate cursor',error);
      progress.hidden=true;
      if (drawing) drawing.textContent='无法生成指针';
      tell(job.error||'无法读取素材，请使用带有内容的透明图片。');
      job.failed?.(error);
    });
  }
  for (const n of sizes) {
    const b=document.createElement('button');
    b.textContent=n+' px';
    b.dataset.size=n;
    b.onclick=()=>pixels(n);
    $('pixel-tabs').append(b);
  }
  pixels(px);
  for (const s of states) {
    const item=document.createElement('option');
    item.value=s.id;
    item.textContent=s.name;
    purpose.append(item);
  }
  output[0].onclick=()=>download(true);
  output[1].onclick=()=>download(false);
  platform.onchange=points.onchange=formatOptions;
  purpose.onchange=()=>{if (active?.ready) prepare(active);else formatOptions();};
  figure.onchange=glyph.onchange=()=>{if(active)prepare(active);};
  pace.onchange=()=>playback(playing);
  $('make-play').onclick=()=>{
    if (active?.useCurrent && playing) return pin(absolute(index));
    if (active?.useCurrent && !playing) active.start=index;
    playback(!playing);
    if (active?.useCurrent) describe();
  };
  if (seek) seek.oninput=()=>pin(Number(seek.value));
  app.workshop={show,reset,sync,setVisible};
})();
