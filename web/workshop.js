/* Prepare an entire sequence on a shared canvas before placing a tool.
   Pass an in-memory source, a save callback, and the initial frame. */
(() => {
  'use strict';
  const app=window.Snowberry;
  const {states,sizes}=app;
  const $=id=>document.getElementById(id);
  const maker=$('maker');
  const modal=maker.tagName==='DIALOG';
  const purpose=$('pick'), pace=$('speed');
  const {context,next,size,encode}=app.compositor;
  const {compose,sizesFor,render}=app.compositor.create();
  const big=context($('big')), tiny=context($('tiny'));
  const output=[$('motion-file'),$('still-file')];
  const progress=$('make-progress'), meter=progress.querySelector('i');
  let active=null, px=64, playing=false, start=0, index=0, last=-1;
  let iFrame=0;
  const tell=message=>{ $('make-state').textContent=message; };
  function lock(value) {
    for (const button of [...output,$('make-play')]) button.disabled=value;
    if ($('work-seek')) $('work-seek').disabled=value;
  }
  function percent(ratio) {
    progress.hidden=false;
    meter.style.width=Math.min(100,100*ratio)+'%';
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
  }
  function playback(enabled) {
    playing=enabled;
    $('make-play').setAttribute('aria-label',enabled?'暂停预览':'播放预览');
    $('make-play').querySelector('use').setAttribute('href',enabled?'#pause':'#resume');
    start=performance.now()-index*Number(pace.value)*1000/60;
  }
  function loop(now) {
    if (!active || (modal && !maker.open)) return;
    const {clip,base,tool,planes}=active;
    if (planes) {
      if (playing) index=Math.floor(Math.max(0,now-start)*.06/Number(pace.value))%clip.frames;
      if (last!==index) {
        if ($('work-seek')) $('work-seek').value=index;
        compose(big,base[index],tool,index/clip.frames);
        tiny.putImageData(planes[index][sizes.indexOf(px)],0,0);
        last=index;
      }
    }
    iFrame=requestAnimationFrame(loop);
  }
  function prepare(job) {
    if (job!==active || !job.ready) return;
    job.planes=null;
    const tool=states.find(s=>s.id===purpose.value);
    job.tool=tool;
    const count=job.clip.frames;
    job.planes=sizesFor(job.base,tool);
    pixels(px);
    if (!job.useCurrent) index=0;
    playback(playing);
    progress.hidden=true;
    const still=job.useCurrent && !playing ? index : job.frame;
    tell('含四档尺寸 · 动态共 '+count+' 帧 · 静态取第 '+(still+1)+' 帧');
    lock(false);
    if (count===1) {
      output[0].disabled=$('make-play').disabled=true;
      if ($('work-seek')) $('work-seek').disabled=true;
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
        tell(i?'正在绘制  '+i+' / '+clip.frames:'描边并生成四种尺寸…');
      }
    });
    if (job!==active||!job.base) return;
    job.ready=true;
    prepare(job);
  }
  function download(animated) {
    const job=active;
    if (!job?.planes) return;
    const {tool,clip,frame,planes}=job;
    const offset=job.useCurrent && !playing ? index : 0;
    const ordered=offset ? planes.slice(offset).concat(planes.slice(0,offset)) : planes;
    const file=animated?CursorEncoder.ani(encode(tool,ordered),+pace.value):encode(tool,[ordered[0]])[0];
    const label=animated?(60/Number(pace.value))+'fps.ani':String((frame+offset)%planes.length+1)+'.cur';
    const name=[job.prefix,tool.id,clip.id,label].join('-');
    job.save(new Blob([file],{type:'application/octet-stream'}),name);
  }
  function close() {
    const job=active;
    active=null;
    cancelAnimationFrame(iFrame);
    job?.closed?.();
  }
  function show(job) {
    if (active) close();
    active=job;
    job.base=[];
    job.ready=false;
    purpose.value=job.purpose||job.clip.id;
    if ($('work-seek')) {
      $('work-seek').max=job.clip.frames-1;
      $('work-seek').value=0;
    }
    index=0;
    playback(job.play);
    $('make-spec').textContent=job.title;
    big.clearRect(0,0,size,size);
    pixels(px);
    tell('正在准备动作…');
    percent(0);
    lock(true);
    if (modal) {
      maker.showModal();
      maker.scrollTop=0;
      maker.querySelector('details').open=false;
    }
    iFrame=requestAnimationFrame(loop);
    next().then(()=>make(job)).catch(error=>{
      if (job!==active) return;
      console.warn('Could not generate cursor',error);
      progress.hidden=true;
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
  for (const s of states) {
    const item=document.createElement('option');
    item.value=s.id;
    item.textContent=s.name;
    purpose.append(item);
  }
  output[0].onclick=()=>download(true);
  output[1].onclick=()=>download(false);
  purpose.onchange=()=>{pixels(px);if (active) prepare(active);};
  pace.onchange=()=>playback(playing);
  $('make-play').onclick=()=>{
    playback(!playing);
    if (active?.useCurrent) tell(playing?'动画会从第一帧开始，暂停可以选择起点。':
        '已选第 '+(index+1)+' 帧。它会作为静态图和动画的起点。');
  };
  if ($('work-seek')) $('work-seek').oninput=()=>{
    if (!active?.planes) return;
    index=Number($('work-seek').value);
    playback(false);
    tell('已选第 '+(index+1)+' 帧。它会作为静态图和动画的起点。');
  };
  if (modal) {
    $('close-maker').onclick=()=>maker.close();
    maker.onclose=close;
    maker.onclick=e=>{
      if (e.target!==maker) return;
      const r=maker.getBoundingClientRect();
      if (e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom) maker.close();
    };
  }
  app.workshop={show};
})();
