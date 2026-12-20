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
  const snapTitle=$('snap').title;
  const stage=document.querySelector('.stage');
  const loading=$('loading');
  let outfit=params.get('outfit')==='daisy'?'daisy':'berry';
  let current=clips.find(s=>s.id===params.get('clip'))||clips[0];
  let group='全部', list=clips, model=null, renderer=null;
  let previewFps=fps*Number(rate.value);
  let frame=0, origin=0, play=!matchMedia('(prefers-reduced-motion:reduce)').matches;
  let yaw=0, pitch=.069, zoom=1, changed=true, request=0;
  if (matchMedia('(pointer:coarse)').matches) $('tip').lastChild.textContent='拖动旋转 · 双指缩放';
  const originalTip=$('tip').innerHTML;
  document.documentElement.style.setProperty('--pose-grid',columns*100+'% '+rows*100+'%');
  $('total').textContent=clips.length+' 段';
  if (app.scenes) $('back').hidden=true;
  try {
    const saved=localStorage.getItem('sb.motion');
    if (saved!==null) play=saved==='true';
  } catch { /* A private file can run with local storage disabled. */ }

  function clock() { origin=performance.now()-frame*1000/previewFps; }
  function seekTo(n) {
    frame=(n+current.frames)%current.frames;
    seek.value=frame;
    seek.setAttribute('aria-valuetext','第 '+(frame+1)+' 帧，共 '+current.frames+' 帧');
    $('frame').textContent=label(frame+1)+' / '+current.frames;
    changed=true;
  }
  function playback(enabled) {
    play=enabled;
    $('toggle').querySelector('use').setAttribute('href',play?'#pause':'#resume');
    $('toggle').setAttribute('aria-label',play?'暂停':'播放');
    clock();
  }
  function updateLinks() {
    const pair='outfit='+outfit+'&clip='+current.id;
    $('back').href=app.homepage?'index.html?'+pair+'#actions':'index.html?outfit='+outfit+'#collection';
    if (!app.scenes) {
      try { history.replaceState(null,'','?'+pair); } catch { /* file permission */ }
    }
  }
  function pos(i) {
    // The homepage puts the six rows of thumbnails in reaction-first
    // order. Its 3D page reuses them instead of fetching an extra sheet.
    if (app.homepage) i=(i+reactions.length)%clips.length;
    return [(i%columns)*100/(columns-1)+'%',Math.floor(i/columns)*100/(rows-1)+'%'];
  }
  function choose(item, center=true) {
    current=item;
    const i=list.indexOf(item);
    $('current').textContent=item.action;
    $('meaning').textContent=item.name;
    $('count').textContent=label(i+1)+' / '+list.length;
    const coord=pos(clips.indexOf(item));
    $('fallback').style.backgroundPosition=coord.join(' ');
    for (const b of all('.pose')) {
      const yes=b.dataset.clip===current.id;
      pressed(b,yes);
      if (yes && center) {
        const holder=$('actions');
        const r=b.getBoundingClientRect(), area=holder.getBoundingClientRect();
        if (r.top<area.top || r.bottom>area.bottom) {
          holder.scrollTop+=r.top-area.top+(.5*r.height-.5*area.height);
        }
      }
    }
    seek.max=item.frames-1;
    seekTo(0);
    clock();
    updateLinks();
    if (useFlat) frontView();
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
      for (const k of all('#groups button')) pressed(k,k===b);
      for (const k of all('.pose')) k.hidden=!list.some(s=>s.id===k.dataset.clip);
      $('actions').scrollTop=0;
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
    b.onclick=()=>{
      choose(s,false);
      if (stage.getBoundingClientRect().bottom<innerHeight*.32) {
        document.querySelector('.player').scrollIntoView({block:'start',behavior:'instant'});
      }
    };
    $('actions').append(b);
  });

  function staticView(message) {
    $('fallback').hidden=false;
    flat.hidden=true;
    canvas.hidden=true;
    $('full-snap').disabled=$('snap').disabled=$('make').disabled=true;
    $('toggle').disabled=true;
    rate.disabled=seek.disabled=true;
    document.querySelector('.camera-actions').hidden=true;
    document.querySelector('.tools').hidden=true;
    document.querySelector('.shadow').hidden=true;
    $('tip').textContent=message;
    loading.hidden=true;
  }
  async function frontView() {
    const stamp=++frontRevision;
    front=null;
    loading.hidden=false;
    $('make').disabled=$('snap').disabled=true;
    flat.hidden=true;
    try {
      const data=await app.front.load(outfit,current);
      if (!useFlat || stamp!==frontRevision) return;
      front=data;
      $('fallback').hidden=true;
      $('toggle').disabled=rate.disabled=seek.disabled=false;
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
    } catch {
      if (useFlat && stamp===frontRevision) staticView('未能载入动画，当前显示姿势缩略图');
    }
  }
  function fallback(message) {
    staticView(message);
    useFlat=!!app.front;
    if (useFlat) frontView();
  }
  async function wear(next) {
    outfit=next;
    useFlat=false;
    frontRevision++;
    front=null;
    flat.hidden=true;
    const seq=++request;
    loading.hidden=false;
    $('get').disabled=$('full-snap').disabled=$('snap').disabled=$('make').disabled=true;
    model=null;
    canvas.style.visibility='hidden';
    for (const b of all('[data-costume]')) pressed(b,b.dataset.costume===outfit);
    const thumb=app.thumbnails?.[outfit]||'media/'+outfit+'/'+(app.homepage?'thumbs.webp':'poses.webp');
    document.documentElement.style.setProperty('--thumbnails','url("'+thumb+'")');
    updateLinks();
    try {
      const data=await geometry.load(next);
      if (seq!==request) return;
      if (clips.some(clip=>data.clips.get(clip.id)?.count!==clip.frames)) {
        throw new Error('Mismatched animation catalog');
      }
      model=data;
      $('get').disabled=false;
      if (!renderer) renderer=geometry.viewer(canvas);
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
      $('tip').innerHTML=originalTip;
      document.querySelector('.tools').hidden=false;
      document.querySelector('.shadow').hidden=false;
      resize();
      canvas.style.visibility='visible';
      loading.hidden=true;
      canvas.dataset.outfit=outfit;
      changed=true;
      clock();
    } catch (e) {
      if (seq!==request) return;
      renderer=null;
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
    canvas.dataset.clip=current.id;
    canvas.dataset.frame=frame;
  }
  function animate(now) {
    if (((renderer && model && !canvas.hidden) || (useFlat && front)) && !document.hidden) {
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
    yaw=y%(Math.PI*2);
    pitch=clamp(p,-1.39,1.39);
    zoom=clamp(z,.67,2.45);
    changed=true;
    document.querySelector('.shadow').style.opacity=String(clamp(1-Math.abs(pitch-.069)*1.5-Math.abs(zoom-1)*3,0,1));
    canvas.setAttribute('aria-label','雪美，水平 '+Math.round(yaw*180/Math.PI)+' 度，俯仰 '+Math.round(pitch*180/Math.PI)+' 度，缩放 '+Math.round(zoom*100)+'%。方向键旋转，加减键缩放，零键回正');
  }
  $('get').onclick=()=>{
    if (model) save(new Blob([model.bytes],{type:'model/gltf-binary'}),outfit==='berry'?'Snowberry.glb':'Snowberry-Daisy.glb');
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
  $('make').onclick=()=>{
    if (!app.workshop || (!(model && renderer) && !front)) return;
    const resume=play;
    playback(false);
    const clip=current, data=model||{outfit}, flatOnly=useFlat;
    const y=flatOnly ? 0 : yaw,p=flatOnly ? .069 : pitch;
    const name=outfit==='berry'?'草莓装':'雏菊毛衣';
    const degree=r=>Math.round(r*180/Math.PI)+'°';
    const title=name+' · '+clip.action+' · 水平 '+degree(y)+' / 俯仰 '+degree(p);
    app.workshop.show({clip,purpose:states.includes(clip)?clip.id:'arrow',
      frame,play:resume,save,title,prefix:'Snowberry-'+outfit,
      source:()=>cursorSource(clip,data,y,p,flatOnly),
      yieldEvery:app.front && !y && p===.069 ? 8 : 2,
      error:'当前视角无法完整绘制。请回到正面或换一个角度再试。',
      closed(){changed=true;playback(resume);}});
  };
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
  seek.oninput=()=>{playback(false);seekTo(Number(seek.value));};
  rate.onchange=()=>{previewFps=fps*Number(rate.value);clock();};
  $('toggle').onclick=()=>playback(!play);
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
    else if (e.key===' ') playback(!play);
    else return;
    e.preventDefault();
  };
  canvas.addEventListener('wheel',e=>{
    if (e.ctrlKey) return;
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
    renderer=null;
    fallback('3D 视图暂停，请刷新页面重新载入');
  });
  canvas.addEventListener('webglcontextrestored',()=>wear(outfit));
  document.addEventListener('visibilitychange',clock);
  new ResizeObserver(resize).observe($('pad'));
  resize();
  choose(current);
  playback(play);
  adjust(0,.069,1);
  wear(outfit);
  requestAnimationFrame(animate);
})();
