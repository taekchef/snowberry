/* Free view of the same scene used by the Windows companion. */
(() => {
  'use strict';
  const app=window.Snowberry;
  const {states,reactions=[],geometry,fps,columns}=app;
  // Keep the tool catalog separate. A reaction can use any of the 32 tools.
  const clips=[...states,...reactions];
  const rows=Math.ceil(clips.length/columns);
  const categoryOf=clip=>clip.group||'跟随';
  const $=id=>document.getElementById(id);
  const all=s=>Array.from(document.querySelectorAll(s));
  const pressed=(button,flag)=>button.setAttribute('aria-pressed',String(flag));
  const clamp=(v,low,high)=>Math.max(low,Math.min(high,v));
  const label=n=>String(n).padStart(2,'0');
  const save=(bytes,name)=>{
    const url=URL.createObjectURL(bytes);
    const link=document.createElement('a');
    link.href=url;
    link.download=name;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(()=>URL.revokeObjectURL(url),20000);
  };
  const params=new URLSearchParams(location.search);
  const canvas=$('doll');
  const flat=$('flat');
  const flatCtx=flat.getContext('2d');
  let useFlat=false,front=null,frontRevision=0;
  const seek=$('seek'),rate=$('rate');
  if (Array.from(rate.options).some(opt=>opt.value===params.get('rate'))) rate.value=params.get('rate');
  const snapTitle=$('snap').title;
  const stage=document.querySelector('.stage');
  const shadow=document.querySelector('.shadow');
  const timeline=document.querySelector('.player .timeline');
  let supports=[];
  const loading=$('loading');
  let outfit=params.get('outfit')==='daisy'?'daisy':'berry';
  let current=clips.find(s=>s.id===params.get('clip'))||clips[0];
  let group='全部', list=clips, model=null, renderer=null;
  let previewFps=fps*Number(rate.value);
  let frame=0, origin=0, play=!matchMedia('(prefers-reduced-motion:reduce)').matches;
  let yaw=0, pitch=.069, zoom=1, changed=true, request=0;
  let stageVisible=true,proofVisible=false,controlsVisible=false,pending=0,job=null,assigned=null;
  const touch=matchMedia('(pointer:coarse)').matches;
  if (touch) $('tip').lastChild.textContent='拖动旋转 · 双指缩放';
  const originalTip=$('tip').innerHTML;
  document.documentElement.style.setProperty('--pose-grid',columns*100+'% '+rows*100+'%');
  $('total').textContent=clips.length+' 段';
  if (app.scenes) $('back').hidden=true;
  try {
    const saved=localStorage.getItem('sb.motion');
    if (saved!==null) play=play && saved==='true';
  } catch { /* A private file can run with local storage disabled. */ }
  const requestedFrame=Number(params.get('frame'));
  const restore=Number.isInteger(requestedFrame) && requestedFrame>=1 && requestedFrame<=current.frames;
  if (restore) play=false;
  let pixels=app.sizes.includes(Number(params.get('px'))) ? Number(params.get('px')) : null;

  function clock() { origin=performance.now()-frame*1000/previewFps; }
  function seekTo(n) {
    frame=(n+current.frames)%current.frames;
    seek.value=frame;
    seek.setAttribute('aria-valuetext','第 '+(frame+1)+' 帧，共 '+current.frames+' 帧');
    $('frame').textContent=label(frame+1)+' / '+current.frames;
    changed=true;
  }
  function playback(enabled, syncProof=true) {
    play=enabled;
    $('toggle').querySelector('use').setAttribute('href',play?'#pause':'#resume');
    $('toggle').setAttribute('aria-label',play?'暂停':'播放');
    clock();
    if (job && syncProof) app.workshop.sync(frame,play);
  }
  function updateLinks(hash=location.hash) {
    let pair='outfit='+outfit+'&clip='+current.id;
    if (pixels!==null) pair+='&px='+pixels;
    if (!play) pair+='&frame='+(frame+1);
    if (rate.value!=='1') pair+='&rate='+rate.value;
    $('back').href=app.homepage?'index.html?'+pair+'#actions':'index.html?outfit='+outfit+'#collection';
    if (!app.scenes) {
      try { history.replaceState(null,'','?'+pair+(hash==='#maker'?hash:'')); } catch { /* file permission */ }
    }
  }
  function pos(i) {
    // The homepage puts the six rows of thumbnails in reaction-first
    // order. Its 3D page reuses them instead of fetching an extra sheet.
    if (app.homepage) i=(i+reactions.length)%clips.length;
    return [(i%columns)*100/(columns-1)+'%',Math.floor(i/columns)*100/(rows-1)+'%'];
  }
  function choose(item, center=true, first) {
    const kept=item===current && first==null;
    current=item;
    if (assigned!==item) {
      assigned=item;
      $('pick').value=states.includes(item)?item.id:'arrow';
    }
    const i=list.indexOf(item);
    $('current').textContent=item.action;
    $('meaning').textContent=item.name;
    $('count').textContent=label(i+1)+' / '+list.length;
    const coord=pos(clips.indexOf(item));
    $('fallback').style.backgroundPosition=coord.join(' ');
    for (const b of all('.pose')) {
      const yes=b.dataset.clip===current.id;
      pressed(b,yes);
      b.tabIndex=yes?0:-1;
      if (yes) {
        const holder=$('actions');
        const r=b.getBoundingClientRect(), area=holder.getBoundingClientRect();
        if (r.left<area.left || r.right>area.right) {
          holder.scrollLeft+=r.left-area.left+(.5*r.width-.5*area.width);
        }
        if (center && (r.top<area.top || r.bottom>area.bottom)) {
          holder.scrollTop+=r.top-area.top+(.5*r.height-.5*area.height);
        }
      }
    }
    // Refiltering or tapping the current tile only changes list position.
    // In particular it must not jump either paused playhead to frame 1.
    if (kept) {
      if (useFlat && !front && loading.hidden) frontView();
      return;
    }
    seek.max=item.frames-1;
    seekTo(first??0);
    clock();
    updateLinks();
    if (useFlat) frontView();
    else refreshProof();
  }
  function cycle(dir) {
    choose(list[(list.indexOf(current)+dir+list.length)%list.length]);
  }
  for (const category of ['全部',...new Set([...reactions,...states].map(categoryOf))]) {
    const b=document.createElement('button');
    b.dataset.group=category;
    b.textContent=category;
    pressed(b,category===group);
    b.onclick=()=>{
      group=category;
      list=group==='全部'?clips:clips.filter(s=>categoryOf(s)===group);
      $('total').textContent=list.length+' 段';
      for (const k of all('#groups button')) pressed(k,k===b);
      for (const k of all('.pose')) k.hidden=!list.some(s=>s.id===k.dataset.clip);
      $('actions').scrollTo(0,0);
      choose(list.includes(current)?current:list[0]);
    };
    $('groups').append(b);
  }
  clips.forEach((s,i)=>{
    const b=document.createElement('button');
    b.dataset.clip=s.id;
    b.title=s.cue||s.name+' · '+s.action;
    b.className='pose';
    const [x,y]=pos(i);
    b.style.setProperty('--x',x);
    b.style.setProperty('--y',y);
    b.innerHTML='<i aria-hidden="true"></i><span></span><svg aria-hidden="true"><use href="#check"/></svg>';
    b.querySelector('span').textContent=s.action;
    b.onclick=()=>choose(s,false);
    $('actions').append(b);
  });
  $('actions').onkeydown=e=>{
    const row=matchMedia('(max-width:925px)').matches?1:4;
    if (e.key==='Home') choose(list[0]);
    else if (e.key==='End') choose(list.at(-1));
    else if (e.key==='ArrowLeft') cycle(-1);
    else if (e.key==='ArrowRight') cycle(1);
    else if (e.key==='ArrowUp') cycle(-row);
    else if (e.key==='ArrowDown') cycle(row);
    else return;
    e.preventDefault();
    $('actions').querySelector('[aria-pressed=true]').focus({preventScroll:true});
  };

  function staticView(message) {
    $('fallback').hidden=false;
    flat.hidden=true;
    canvas.hidden=true;
    $('full-snap').disabled=$('snap').disabled=$('make').disabled=true;
    $('toggle').disabled=true;
    timeline.hidden=true;
    rate.disabled=seek.disabled=true;
    document.querySelector('.camera-actions').hidden=true;
    document.querySelector('.tools').hidden=true;
    shadow.hidden=true;
    $('tip').textContent=message;
    loading.hidden=true;
    refreshProof();
  }
  async function frontView() {
    const stamp=++frontRevision;
    front=null;
    loading.hidden=false;
    $('make').disabled=$('snap').disabled=true;
    flat.hidden=true;
    refreshProof();
    try {
      const data=await app.front.load(outfit,current);
      if (!useFlat || stamp!==frontRevision) return;
      front=data;
      $('fallback').hidden=true;
      $('toggle').disabled=rate.disabled=seek.disabled=false;
      timeline.hidden=false;
      document.querySelector('.camera-actions').hidden=false;
      $('full-snap').hidden=true;
      $('snap').disabled=false;
      $('snap').title='保存当前正面姿势，240 × 240 透明 PNG';
      $('snap').setAttribute('aria-label',$('snap').title);
      $('make').disabled=!app.workshop || !app.toolAtlas;
      $('tip').textContent='3D 不可用，已切换到正面动画';
      loading.hidden=true;
      flat.hidden=false;
      flat.dataset.outfit=outfit;
      changed=true;
      clock();
      refreshProof();
    } catch {
      if (useFlat && stamp===frontRevision) staticView('未能载入动画，当前显示姿势缩略图');
    }
  }
  function fallback(message) {
    staticView(message);
    useFlat=!!app.front;
    if (useFlat) frontView();
  }
  async function loadModel(name) {
    const data=await geometry.load(name);
    if (clips.some(clip=>data.clips.get(clip.id)?.count!==clip.frames)) {
      throw new Error('Mismatched animation catalog');
    }
    return data;
  }
  function downloadLabel(busy=false) {
    const button=$('get');
    button.querySelector('span').textContent=busy?'正在读取':'下载模型';
    button.setAttribute('aria-label',busy?'正在读取模型':'下载当前模型 .glb');
    button.setAttribute('aria-busy',String(busy));
  }
  async function wear(next) {
    outfit=next;
    useFlat=false;
    frontRevision++;
    front=null;
    flat.hidden=true;
    const seq=++request;
    loading.hidden=false;
    downloadLabel();
    $('get').disabled=$('full-snap').disabled=$('snap').disabled=$('make').disabled=true;
    model=null;
    canvas.style.visibility='hidden';
    for (const b of all('[data-costume]')) pressed(b,b.dataset.costume===outfit);
    const thumb=app.thumbnails?.[outfit]||'media/'+outfit+'/'+(app.homepage?'thumbs.webp':'poses.webp');
    document.documentElement.style.setProperty('--thumbnails','url("'+thumb+'")');
    updateLinks();
    refreshProof();
    // If the browser cannot create a 3D context, fetch the small front atlas
    // immediately. The full scene is still available on explicit download.
    if (!renderer) {
      try {
        renderer=geometry.viewer(canvas);
      } catch {
        $('get').disabled=typeof DecompressionStream==='undefined';
        fallback('WebGL 2 不可用，当前显示姿势缩略图');
        return;
      }
    }
    try {
      const data=await loadModel(next);
      if (seq!==request) return;
      model=data;
      $('get').disabled=false;
      renderer.upload(model);
      canvas.hidden=false;
      $('fallback').hidden=true;
      $('full-snap').disabled=$('snap').disabled=false;
      document.querySelector('.camera-actions').hidden=false;
      $('full-snap').hidden=false;
      $('snap').title=snapTitle;
      $('snap').setAttribute('aria-label',snapTitle);
      $('make').disabled=!app.workshop || !app.toolAtlas;
      $('toggle').disabled=rate.disabled=seek.disabled=false;
      timeline.hidden=false;
      $('tip').innerHTML=originalTip;
      document.querySelector('.tools').hidden=false;
      supports=['hips','foot L','foot R'].map(part=>model.order.find(node=>node.name==='CTRL · '+part));
      shadow.hidden=supports.some(node=>!node);
      resize();
      canvas.style.visibility='visible';
      loading.hidden=true;
      canvas.dataset.outfit=outfit;
      changed=true;
      clock();
      refreshProof();
    } catch (e) {
      if (seq!==request) return;
      renderer=null;
      $('get').disabled=typeof DecompressionStream==='undefined';
      fallback(model?'WebGL 2 不可用，当前显示姿势缩略图':'未能载入模型，当前显示姿势缩略图');
    }
  }
  for (const b of all('[data-costume]')) b.onclick=()=>{ if (b.dataset.costume!==outfit) wear(b.dataset.costume); };
  for (const b of all('#papers button')) b.onclick=()=>{
    stage.dataset.paper=b.dataset.paper;
    for (const k of all('#papers button')) pressed(k,k===b);
  };

  function resize() {
    if (!canvas.clientWidth||!canvas.clientHeight) return;
    const k=Math.min(2,devicePixelRatio||1,1500/Math.max(canvas.clientWidth,canvas.clientHeight));
    canvas.width=Math.round(canvas.clientWidth*k);
    canvas.height=Math.round(canvas.clientHeight*k);
    changed=true;
  }
  function draw() {
    const fit=Math.min(1,geometry.framing.width(current.id)*canvas.width/canvas.height);
    renderer.draw(current.id,frame,yaw,pitch,zoom*fit);
    if (!shadow.hidden) ground(zoom*fit);
    canvas.dataset.clip=current.id;
    canvas.dataset.frame=frame;
  }
  // Match the orthographic lens in mesh.js. Project the hips and each
  // ankle onto the floor, fading contact when a foot leaves the ground.
  // This layer is separate so the cursor and camera PNG stay transparent.
  function ground(scale) {
    const cw=Math.cos(yaw),sw=Math.sin(yaw),cu=Math.cos(pitch),su=Math.sin(pitch);
    const {center,edge}=geometry.framing;
    const sy=100*scale/edge,sx=sy*canvas.height/canvas.width;
    const visible=clamp(1+5*su,0,1)*clamp((1.12-scale)*9,0,1);
    shadow.style.opacity=visible;
    if (!visible) return;
    supports.forEach(({world},i)=>{
      const x=world[12],z=world[14];
      const lift=Math.max(0,world[13]-(i ? .156 : 0));
      const spot=shadow.children[i].style;
      spot.left=50+sx*(cw*x+sw*z)+'%';
      spot.top=50+sy*(cu*center+su*(cw*z-sw*x))+'%';
      spot.width=sx*(i ? .80 : 3.45)+'%';
      spot.height=sy*((i ? .12 : .38)+(i ? .55 : 1.6)*Math.max(0,su))+'%';
      spot.opacity=clamp(1-lift*(i?5:1.8),0,1);
    });
  }
  function animate(now) {
    if ((stageVisible||changed) && ((renderer && model && !canvas.hidden) || (useFlat && front)) && !document.hidden) {
      const next=play?Math.floor(Math.max(0,now-origin)*previewFps/1000)%current.frames:frame;
      if (next!==frame) seekTo(next);
      if (changed) {
        if (useFlat) {
          front.draw(flatCtx,frame);
          flat.dataset.clip=current.id;
          flat.dataset.frame=frame;
        } else draw();
        changed=false;
      }
    }
    requestAnimationFrame(animate);
  }
  function adjust(y,p,z=zoom) {
    const oldYaw=yaw,oldPitch=pitch;
    yaw=y%(Math.PI*2);
    pitch=clamp(p,-1.39,1.39);
    zoom=clamp(z,.67,2.45);
    if (oldYaw!==yaw || oldPitch!==pitch) refreshProof(true);
    changed=true;
    canvas.setAttribute('aria-label','雪美，水平 '+Math.round(yaw*180/Math.PI)+' 度，俯仰 '+Math.round(pitch*180/Math.PI)+' 度，缩放 '+Math.round(zoom*100)+'%。方向键旋转，加减键缩放，零键回正');
  }
  $('get').onclick=async()=>{
    const seq=request;
    if (!model) {
      $('get').disabled=true;
      downloadLabel(true);
      try {
        const data=await loadModel(outfit);
        if (seq!==request) return;
        model=data;
      } catch {
        if (seq===request) $('tip').textContent='未能下载模型，请检查网络后重试。';
        return;
      } finally {
        if (seq===request) {
          downloadLabel();
          $('get').disabled=false;
        }
      }
    }
    save(new Blob([model.bytes],{type:'model/gltf-binary'}),outfit==='berry'?'Snowberry.glb':'Snowberry-Daisy.glb');
  };
  let studio=null;
  async function cursorSource(clip,data,y,p,flatOnly) {
    if (app.front && Math.abs(y)<.0001 && Math.abs(p-.069)<.0001) {
      try {
        const book=await app.front.load(data.outfit,clip);
        return (dst,index,w)=>book.draw(dst,index,w);
      } catch (e) { if (flatOnly) throw e; }
    }
    if (!studio) {
      const stage=document.createElement('canvas');
      stage.width=stage.height=336;
      studio={stage,render:app.geometry.viewer(stage)};
      stage.addEventListener('webglcontextlost',()=>{studio=null;});
    }
    const {stage,render}=studio;
    render.upload(data);
    return (dst,index,w)=>{
      render.draw(clip.id,index,y,p,geometry.framing.exportZoom);
      dst.clearRect(0,0,w,w);
      dst.drawImage(stage,0,0,w,w);
    };
  }
  // Zoom and background are for the stage only. A new clip, costume or
  // angle immediately invalidates exports, even if the next job is deferred.
  function refreshProof(rotating=false) {
    clearTimeout(pending);
    const backLabel=useFlat?'调整动作':'调整动作与角度';
    const back=$('return-view').querySelector('span');
    if (back.textContent!==backLabel) back.textContent=backLabel;
    const name=outfit==='berry'?'草莓装':'雏菊毛衣';
    const degree=r=>Math.round(r*180/Math.PI)+'°';
    const angle=useFlat || (!yaw && pitch===.069)?'正面':'水平 '+degree(yaw)+' / 俯仰 '+degree(pitch);
    const spec=name+' · '+current.action+' · '+angle;
    if ($('make-spec').textContent!==spec) $('make-spec').textContent=spec;
    // A drag emits many pointermove events. Clear canvases, controls and
    // live status once, then defer the new render until the camera rests.
    if (!rotating || job) {
      job=null;
      const unavailable=$('make').disabled && loading.hidden;
      // A standalone file on a machine without WebGL has no front sheets.
      // Keep its pose browser and GLB download, without an empty editor.
      $('make').hidden=$('maker').hidden=unavailable;
      app.workshop.reset(unavailable?'当前仅能查看缩略图':'正在准备动作…');
    }
    if ((proofVisible || controlsVisible) && !$('make').disabled) pending=setTimeout(prepareProof,180);
  }
  function prepareProof() {
    clearTimeout(pending);
    if (job || $('make').disabled || (!(model && renderer) && !front)) return;
    const clip=current,data=model||{outfit},flatOnly=useFlat;
    const y=flatOnly ? 0 : yaw,p=flatOnly ? .069 : pitch;
    job={clip,purpose:$('pick').value,useCurrent:true,captureLive:true,
      frame,play,save,title:$('make-spec').textContent,prefix:'Snowberry-'+outfit,
      source:()=>cursorSource(clip,data,y,p,flatOnly),
      // The live model and the export can run at different rates. Explicit
      // frame choices are shared so rotating or changing outfits keeps one pose.
      onPick(position) {
        if (job!==this) return;
        seekTo(position);
        playback(false,false);
        updateLinks();
      },
      yieldEvery:app.front && !y && p===.069 ? 8 : 2,
      error:'当前视角无法完整绘制。请回到正面或换一个角度再试。',
      failed(){job=null;}};
    app.workshop.show(job);
  }
  $('make').onclick=()=>{
    prepareProof();
    updateLinks('#maker');
    $('make-title').focus({preventScroll:true});
    $('maker').scrollIntoView({block:'start'});
  };
  $('return-view').onclick=()=>{
    updateLinks('');
    $('viewer').focus({preventScroll:true});
    window.scrollTo(0,0);
  };
  const proof=document.querySelector('.proof');
  const observer=new IntersectionObserver(entries=>{
    for (const entry of entries) {
      if (entry.target===proof) {
        proofVisible=entry.isIntersecting;
        app.workshop.setVisible(proofVisible);
      } else if (entry.target===stage) {
        stageVisible=entry.isIntersecting;
        if (stageVisible) clock();
      } else controlsVisible=entry.isIntersecting;
    }
    // A jump to the very end on a short screen can skip the proof entirely.
    if (proofVisible || controlsVisible) prepareProof();
    else clearTimeout(pending);
  });
  observer.observe(proof);
  observer.observe(document.querySelector('.maker-body'));
  observer.observe(stage);
  function snapshot(whole) {
    const base='Snowberry-'+outfit+'-'+current.id+'-'+label(frame+1);
    if (useFlat && front && !whole) {
      front.draw(flatCtx,frame);
      flat.toBlob(blob=>{if (blob) save(blob,base+'-front.png');},'image/png');
      return;
    }
    if (!model || !renderer) return;
    const name=base+(whole?'-full':'')+'.png';
    const w=canvas.width,h=canvas.height;
    const k=1600/Math.max(w,h);
    canvas.width=whole?1600:Math.round(w*k);
    canvas.height=whole?1600:Math.round(h*k);
    try {
      // The default square lens is bounded over all poses and angles. Do
      // not touch the interactive zoom, animation clock or camera controls.
      if (whole) renderer.draw(current.id,frame,yaw,pitch,1);
      else draw();
      canvas.toBlob(blob=>{if (blob) save(blob,name);},'image/png');
    } finally {
      canvas.width=w;
      canvas.height=h;
      draw();
    }
  }
  $('snap').onclick=()=>snapshot(false);
  $('full-snap').onclick=()=>snapshot(true);
  seek.oninput=()=>{seekTo(Number(seek.value));playback(false);};
  seek.onchange=()=>updateLinks();
  rate.onchange=()=>{previewFps=fps*Number(rate.value);clock();updateLinks();};
  $('toggle').onclick=()=>{playback(!play);updateLinks();};
  $('pixel-tabs').addEventListener('click',e=>{
    const n=Number(e.target.closest('[data-size]')?.dataset.size);
    if (app.sizes.includes(n)) { pixels=n;updateLinks(); }
  });
  $('prev-action').onclick=()=>cycle(-1);
  $('next-action').onclick=()=>cycle(1);
  $('closer').onclick=()=>adjust(yaw,pitch,zoom+.16);
  $('further').onclick=()=>adjust(yaw,pitch,zoom-.16);
  $('reset-view').onclick=()=>adjust(0,.069,1);
  canvas.ondblclick=()=>adjust(0,.069,1);
  canvas.onkeydown=e=>{
    if (e.key==='ArrowLeft') adjust(yaw-Math.PI/12,pitch);
    else if (e.key==='ArrowRight') adjust(yaw+Math.PI/12,pitch);
    else if (e.key==='ArrowUp') adjust(yaw,pitch+.11);
    else if (e.key==='ArrowDown') adjust(yaw,pitch-.11);
    else if (e.key==='+'||e.key==='=') $('closer').click();
    else if (e.key==='-') $('further').click();
    else if (e.key==='0') $('reset-view').click();
    else if (e.key===' ') { playback(!play);updateLinks(); }
    else return;
    e.preventDefault();
  };
  canvas.addEventListener('wheel',e=>{
    // Passing over the model on the way to the workshop should still
    // scroll the page. After an explicit click, the wheel moves the lens.
    if (e.ctrlKey || document.activeElement!==canvas) return;
    if ((zoom>=2.45 && e.deltaY<0) || (zoom<=.67 && e.deltaY>0)) return;
    e.preventDefault();
    adjust(yaw,pitch,zoom*Math.exp(-e.deltaY*.0012));
  },{passive:false});
  const contacts=new Map();
  const dist=()=>{
    const [a,b]=contacts.values();
    return Math.max(1,Math.hypot(a.x-b.x,a.y-b.y));
  };
  canvas.onpointerdown=e=>{
    if (e.button!==0) return;
    canvas.setPointerCapture(e.pointerId);
    contacts.set(e.pointerId,{x:e.clientX,y:e.clientY});
  };
  canvas.onpointermove=e=>{
    const p=contacts.get(e.pointerId);
    if (!p) return;
    const old=contacts.size===2?dist():null;
    const dx=e.clientX-p.x,dy=e.clientY-p.y;
    p.x=e.clientX;p.y=e.clientY;
    if (old) adjust(yaw,pitch,zoom*dist()/old);
    else adjust(yaw+dx*5/canvas.clientWidth,pitch+dy*3.5/canvas.clientHeight);
  };
  canvas.onpointercancel=canvas.onlostpointercapture=canvas.onpointerup=e=>contacts.delete(e.pointerId);
  canvas.addEventListener('webglcontextlost',e=>{
    e.preventDefault();
    ++request;
    downloadLabel();
    $('get').disabled=!model && typeof DecompressionStream==='undefined';
    renderer=null;
    fallback('3D 视图暂停，请刷新页面重新载入');
  });
  canvas.addEventListener('webglcontextrestored',()=>wear(outfit));
  document.addEventListener('visibilitychange',clock);
  new ResizeObserver(resize).observe($('pad'));
  resize();
  choose(current,true,restore?requestedFrame-1:0);
  playback(play);
  adjust(0,.069,1);
  wear(outfit);
  requestAnimationFrame(animate);
})();
