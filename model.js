/* Free view of the same scene used by the Windows companion. */
(() => {
  'use strict';
  const app=window.Snowberry;
  const {states,reactions=[],geometry,fps,columns}=app;
  // Keep the tool catalog separate. A reaction can use any of the 32 tools.
  const clips=[...states,...reactions];
  const rows=Math.ceil(clips.length/columns);
  // First 16 reactions are directional transitions, taps and idle loops.
  // The standalone and public players both use the same clip ordering.
  const emotions=new Set(reactions.slice(16));
  const categoryOf=clip=>clip.group || (emotions.has(clip)?'表情':'跟随');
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
  // Bookmark sizes in percent and angles in degrees. Only allow entries
  // supported by the actual buttons. Unknown options keep their defaults.
  function number(key,min,max,otherwise) {
    const raw=params.get(key), n=Number(raw);
    return raw && /^-?\d{1,3}(?:\.\d{1,8})?$/.test(raw) && n>=min && n<=max ? n : otherwise;
  }
  const systems={win:'Windows',mac:'macOS',mac26:'macOS',linux:'Linux'};
  const platform=$('target-os');
  const requestedOS=Object.keys(systems).find(key=>systems[key].toLowerCase()===params.get('os')?.toLowerCase());
  if (requestedOS) platform.value=requestedOS==='mac' && params.get('mac')==='26'?'mac26':requestedOS;
  if (params.get('pt')==='48') $('pt-size').value='48';
  const options=[
    ['figure-scale','figure',100,v=>Math.round(100*v)],
    ['glyph-scale','glyph',100,v=>Math.round(100*v)],
    ['speed','fps',20,v=>60/v]
  ];
  for (const [group,key,,format] of options) {
    const choice=all('#'+group+' input').find(el=>String(format(el.value))===params.get(key));
    if (choice) choice.checked=true;
  }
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
  const loadingText=loading.textContent, thumbnail=$('fallback');
  let preview=null, previewTimer=0, previewRevision=0;
  const toolsURL=document.currentScript?.dataset.tools;
  let toolsPending=!!toolsURL,toolsRequested=false;
  const requestedOutfit=params.get('outfit');
  let outfit=app.outfits.includes(requestedOutfit)?requestedOutfit:app.outfits[0];
  const wardrobe=all('[data-costume]');
  const clothing=Object.fromEntries(wardrobe.map(b=>[b.dataset.costume,b.title]));
  let current=clips.find(s=>s.id===params.get('clip'))||clips[0];
  let group='全部', list=clips, model=null, renderer=null;
  let previewFps=fps*Number(rate.value);
  let frame=0, origin=0, play=!matchMedia('(prefers-reduced-motion:reduce)').matches;
  const radians=Math.PI/180;
  let yaw=number('yaw',-360,360,0)*radians;
  let pitch=number('pitch',-80,80,.069/radians)*radians;
  let zoom=number('zoom',.67,2.45,1), changed=true, request=0;
  let clay=params.get('clay')==='1';
  let stageVisible=true,proofVisible=false,controlsVisible=false,pending=0,job=null,assigned=null;
  const touch=matchMedia('(pointer:coarse)').matches;
  if (touch) $('tip').lastChild.textContent='拖动旋转 · 双指缩放';
  const originalTip=$('tip').innerHTML;
  function surface() {
    pressed($('clay'),clay);
    if (clay) $('tip').textContent='白模预览 · 指针保留原色';
    else $('tip').innerHTML=originalTip;
    changed=true;
  }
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
    // Pausing always lands on the exact numbered pose used by the maker.
    changed=true;
    $('toggle').querySelector('use').setAttribute('href',play?'#pause':'#resume');
    $('toggle').setAttribute('aria-label',play?'暂停':'播放');
    clock();
    if (job && syncProof) app.workshop.sync(frame,play);
  }
  const toolFor=clip=>states.includes(clip)?clip.id:'arrow';
  function choices(pinFrame) {
    const pair=new URLSearchParams({outfit,clip:current.id});
    if (pixels!==null) pair.set('px',pixels);
    if (pinFrame) pair.set('frame',frame+1);
    if (rate.value!=='1') pair.set('rate',rate.value);
    if (stage.dataset.paper!=='mint') pair.set('paper',stage.dataset.paper);
    if (clay && !useFlat) pair.set('clay','1');
    if (requestedOS || platform.value!=='win') pair.set('os',systems[platform.value]);
    if (platform.value==='mac26') pair.set('mac','26');
    if (platform.value.startsWith('mac') && $('pt-size').value==='48') pair.set('pt','48');
    if ($('pick').value!==toolFor(current)) pair.set('tool',$('pick').value);
    for (const [group,key,standard,format] of options) {
      const v=format($(group).querySelector(':checked').value);
      if (v!==standard) pair.set(key,v);
    }
    for (const [key,value,standard] of [['yaw',yaw/radians,0],['pitch',pitch/radians,.069/radians],['zoom',zoom,1]]) {
      if (Math.abs(value-standard)>1e-7) pair.set(key,Number(value.toFixed(6)));
    }
    if (app.homepage) {
      for (const [key,values] of [['size',['40','48','64','80','96']],['gap',['4','8','16']],['threshold',['0.8','1','1.25']]]) {
        if (values.includes(params.get(key))) pair.set(key,params.get(key));
      }
    }
    return pair;
  }
  let linkTimer;
  function updateLinks(hash=location.hash) {
    clearTimeout(linkTimer);
    const pair=choices(!play);
    $('back').href=app.homepage?'index.html?'+pair+'#actions':'index.html?outfit='+outfit+'#collection';
    if (!app.scenes) {
      const suffix='?'+pair+(hash==='#maker'?hash:'');
      if (suffix!==location.search+location.hash) {
        try { history.replaceState(null,'',suffix); } catch { /* file permission */ }
      }
    }
  }
  // Share the numbered pose, including during playback or a camera drag.
  // A file path, a preview hostname and unknown query keys must stay local.
  if (app.publicURL) {
    const copy=$('copy-pose'), icon=copy.querySelector('use');
    const field=$('pose-url'), note=$('copy-note');
    let reset, attempt=0;
    copy.hidden=false;
    function clearNote() {
      clearTimeout(reset);
      icon.setAttribute('href','#chain');
      note.textContent='';
    }
    field.onblur=()=>{field.hidden=true;};
    field.onkeydown=e=>{if (e.key==='Escape') copy.focus();};
    copy.onclick=async()=>{
      const serial=++attempt;
      const url=new URL('studio.html',app.publicURL);
      const pose=choices(true);
      if (useFlat) for (const key of ['yaw','pitch','zoom']) pose.delete(key);
      url.search=pose;
      clearNote();
      field.hidden=true;
      try {
        await navigator.clipboard.writeText(url.href);
        if (serial!==attempt) return;
        icon.setAttribute('href','#check');
        note.textContent='已复制第 '+pose.get('frame')+' 帧的链接';
        reset=setTimeout(clearNote,2400);
      } catch {
        if (serial!==attempt) return;
        field.value=url.href;
        field.hidden=false;
        field.focus({preventScroll:true});
        field.select();
      }
    };
  }
  function pos(i) {
    // The homepage puts its rows of thumbnails in reaction-first
    // order. Its 3D page reuses them instead of fetching an extra sheet.
    if (app.homepage) i=(i+reactions.length)%clips.length;
    return [(i%columns)*100/(columns-1)+'%',Math.floor(i/columns)*100/(rows-1)+'%'];
  }
  const rail=$('actions');
  function reveal(button, center=true) {
    const tile=button.getBoundingClientRect(), area=rail.getBoundingClientRect();
    // Highlight the same pose when the grid turns into a horizontal strip.
    // Scroll only the strip itself, never the whole page or timeline.
    if (rail.scrollWidth>rail.clientWidth+1 && (tile.left<area.left+10 || tile.right>area.right-10))
      rail.scrollLeft+=tile.left-area.left+.5*(tile.width-area.width);
    if (rail.scrollHeight>rail.clientHeight+1) {
      const above=tile.top-area.top-10, below=tile.bottom-area.bottom+14;
      if (above<0 || below>0)
        rail.scrollTop+=center?tile.top-area.top+.5*(tile.height-area.height):above<0?above:below;
    }
  }
  new ResizeObserver(()=>{
    const selected=rail.querySelector('[aria-pressed=true]');
    if (selected) reveal(selected);
  }).observe(rail);
  function choose(item, center=true, first) {
    const kept=item===current && first==null;
    current=item;
    if (assigned!==item) {
      const requestedTool=!assigned && params.get('clip')===item.id && states.find(s=>s.id===params.get('tool'));
      $('pick').value=requestedTool?requestedTool.id:toolFor(item);
      assigned=item;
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
      if (yes) reveal(b,center);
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
    else {
      clearPreview();
      schedulePreview();
      refreshProof();
    }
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

  // Use the existing thumbnail until a slow scene merits an animated
  // preview. Its clock and controls belong to the 3D stage, while #flat
  // is reserved for a browser that cannot display the model at all.
  function clearPreview() {
    ++previewRevision;
    clearTimeout(previewTimer);
    previewTimer=0;
    if (!preview) return;
    preview.ctx.canvas.remove();
    preview=null;
    loading.textContent=loadingText;
  }
  function paintPreview() {
    const {book,ctx}=preview;
    book.draw(ctx,frame);
    ctx.canvas.dataset.frame=frame;
  }
  function schedulePreview(delay=300) {
    if (!app.front?.preview || previewTimer || preview || !renderer || model || useFlat ||
        !stageVisible || document.hidden || navigator.connection?.saveData ||
        matchMedia('(prefers-reduced-data: reduce)').matches) return;
    const revision=previewRevision;
    previewTimer=setTimeout(async()=>{
      if (!stageVisible || document.hidden) { previewTimer=0; return; }
      try {
        const book=await app.front.preview(outfit,current);
        if (revision!==previewRevision) return;
        const sheet=document.createElement('canvas');
        sheet.width=sheet.height=book.side;
        sheet.dataset.clip=current.id;
        sheet.dataset.outfit=outfit;
        const ctx=sheet.getContext('2d');
        if (!ctx) return;
        preview={book,ctx};
        paintPreview();
        thumbnail.append(sheet);
        loading.textContent='正面预览 · 3D 加载中';
        $('toggle').disabled=rate.disabled=seek.disabled=false;
        timeline.hidden=false;
        clock();
      } catch {
        // The scene request continues independently of the optional sheet.
        if (revision===previewRevision) clearPreview();
      } finally {
        loadTools();
      }
    },delay);
  }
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
      flat.width=flat.height=data.side;
      $('fallback').hidden=true;
      $('toggle').disabled=rate.disabled=seek.disabled=false;
      timeline.hidden=false;
      document.querySelector('.camera-actions').hidden=false;
      $('full-snap').hidden=true;
      $('snap').disabled=false;
      $('snap').title='保存当前正面姿势，'+data.side+' × '+data.side+' 透明 PNG';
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
    clearPreview();
    loadTools();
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
    const started=performance.now();
    clearPreview();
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
    shadow.hidden=true;
    $('fallback').hidden=false;
    for (const b of wardrobe) pressed(b,b.dataset.costume===outfit);
    const thumb=app.thumbnails?.[outfit]||'media/'+outfit+'/'+(app.homepage?'thumbs.webp':'poses.webp')+app.mediaQuery;
    document.documentElement.style.setProperty('--thumbnails','url("'+thumb+'")');
    updateLinks();
    refreshProof();
    if (location.hash==='#maker') loadTools();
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
    // The same-origin gallery already has the exact front frames. A link
    // to the maker can start drawing before the GLB has finished loading.
    if (location.hash==='#maker') prepareProof();
    schedulePreview(Math.max(0,300-(performance.now()-started)));
    try {
      const data=await loadModel(next);
      if (seq!==request) return;
      model=data;
      loadTools();
      $('get').disabled=false;
      renderer.upload(model);
      canvas.hidden=false;
      $('full-snap').disabled=$('snap').disabled=false;
      document.querySelector('.camera-actions').hidden=false;
      $('full-snap').hidden=false;
      $('snap').title=snapTitle;
      $('snap').setAttribute('aria-label',snapTitle);
      $('make').disabled=!app.workshop || !app.toolAtlas;
      $('toggle').disabled=rate.disabled=seek.disabled=false;
      timeline.hidden=false;
      surface();
      document.querySelector('.tools').hidden=false;
      supports=['hips','foot L','foot R'].map(part=>model.order.find(node=>node.name==='CTRL · '+part));
      shadow.hidden=supports.some(node=>!node);
      resize();
      // Paint the last numbered pose with the requested camera before
      // removing its placeholder, even if uploading the rig took a while.
      if (preview) draw();
      clearPreview();
      thumbnail.hidden=true;
      canvas.style.visibility='visible';
      loading.hidden=true;
      canvas.dataset.outfit=outfit;
      changed=true;
      clock();
      // Preserve a front export (and any manually chosen frame) when the
      // 3D model arrives. A change of angle, outfit or clip always resets it.
      if (!job) refreshProof();
    } catch (e) {
      if (seq!==request) return;
      renderer=null;
      $('get').disabled=typeof DecompressionStream==='undefined';
      fallback(model?'WebGL 2 不可用，当前显示姿势缩略图':'未能载入模型，当前显示姿势缩略图');
    }
  }
  for (const b of wardrobe) b.onclick=()=>{ if (b.dataset.costume!==outfit) wear(b.dataset.costume); };
  function paper(b) {
    stage.dataset.paper=b.dataset.paper;
    for (const k of all('#papers button')) pressed(k,k===b);
  }
  for (const b of all('#papers button')) {
    if (b.dataset.paper===params.get('paper')) paper(b);
    b.onclick=()=>{paper(b);updateLinks();};
  }

  function resize() {
    if (!canvas.clientWidth||!canvas.clientHeight) return;
    const k=Math.min(2,devicePixelRatio||1,1500/Math.max(canvas.clientWidth,canvas.clientHeight));
    canvas.width=Math.round(canvas.clientWidth*k);
    canvas.height=Math.round(canvas.clientHeight*k);
    changed=true;
  }
  function draw(sample=frame) {
    const fit=Math.min(1,geometry.framing.width(current.id)*canvas.width/canvas.height);
    renderer.draw(current.id,sample,yaw,pitch,zoom*fit,clay);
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
  let lastPaint=-Infinity;
  function animate(now) {
    if ((stageVisible||changed) && (preview || (renderer && model && !canvas.hidden) || (useFlat && front)) && !document.hidden) {
      const sample=play?Math.max(0,now-origin)*previewFps/1000%current.frames:frame;
      const next=Math.floor(sample);
      if (next!==frame) seekTo(next);
      // Animate the rig between keys even at quarter speed. Atlas playback,
      // paused poses, snapshots and cursor exports use the original frames.
      if (changed || (!preview && !useFlat && play && now-lastPaint>=1000/60-1)) {
        if (preview) paintPreview();
        else if (useFlat) {
          front.draw(flatCtx,frame);
          flat.dataset.clip=current.id;
          flat.dataset.frame=frame;
        } else draw(sample);
        lastPaint=now;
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
    // A mouse drag can produce hundreds of events. Publish the final view
    // without flooding history or interrupting pointer rendering.
    clearTimeout(linkTimer);
    linkTimer=setTimeout(()=>updateLinks(),120);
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
    const suffix=outfit==='berry'?'':'-'+outfit[0].toUpperCase()+outfit.slice(1);
    save(new Blob([model.bytes],{type:'model/gltf-binary'}),'Snowberry'+suffix+'.glb');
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
    const backLabel=useFlat?'调整动作':'调整视角';
    const back=$('return-view').querySelector('span');
    if (back.textContent!==backLabel) back.textContent=backLabel;
    const name=clothing[outfit];
    const degree=r=>Math.round(r*180/Math.PI)+'°';
    const angle=useFlat || (!yaw && pitch===.069)?'正面':'水平 '+degree(yaw)+' / 俯仰 '+degree(pitch);
    const spec=name+' · '+current.action+' · '+angle;
    if ($('make-spec').textContent!==spec) $('make-spec').textContent=spec;
    // A drag emits many pointermove events. Clear canvases, controls and
    // live status once, then defer the new render until the camera rests.
    if (!rotating || job) {
      job=null;
      const unavailable=$('make').disabled && loading.hidden && !toolsPending;
      // A standalone file on a machine without WebGL has no front sheets.
      // Keep its pose browser and GLB download, without an empty editor.
      $('make').hidden=$('maker').hidden=unavailable;
      app.workshop.reset(unavailable?'当前仅能查看缩略图':'正在准备动作…');
    }
    if ((proofVisible || controlsVisible) && (!$('make').disabled || earlyProof())) pending=setTimeout(prepareProof,180);
  }
  function earlyProof() {
    return !!(app.front && app.workshop && app.toolAtlas && renderer && !model &&
      !useFlat && yaw===0 && Math.abs(pitch-.069)<1e-7);
  }
  // Keep the tool atlas off the critical path for the gallery and the
  // first pose. Direct maker links and scrolling into the editor request
  // it immediately, independently of the scene.
  function loadTools() {
    if (!toolsPending || toolsRequested) return;
    toolsRequested=true;
    const source=document.createElement('script');
    source.src=toolsURL;
    source.onload=source.onerror=()=>{
      toolsPending=false;
      if (front || (renderer && model)) $('make').disabled=!app.workshop || !app.toolAtlas;
      if (!job) refreshProof();
      if (location.hash==='#maker') prepareProof();
    };
    document.head.append(source);
  }
  function prepareProof() {
    clearTimeout(pending);
    if (toolsPending) { loadTools(); return; }
    const early=earlyProof();
    if (job || (!early && ($('make').disabled || (!(model && renderer) && !front)))) return;
    const clip=current,data=model||{outfit},flatOnly=useFlat || early;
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
      failed(){
        if(job!==this)return;
        job=null;
        // An incomplete sheet may fail after the GLB has already arrived.
        // Retry through the normal model-backed path exactly once.
        if (early && model && renderer) refreshProof();
        else if (early) app.workshop.reset('正在载入三维模型…');
      }};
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
        if (stageVisible) { clock(); schedulePreview(); }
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
    const name=base+(clay?'-clay':'')+(whole?'-full':'')+'.png';
    const w=canvas.width,h=canvas.height;
    const k=1600/Math.max(w,h);
    canvas.width=whole?1600:Math.round(w*k);
    canvas.height=whole?1600:Math.round(h*k);
    try {
      // The default square lens is bounded over all poses and angles. Do
      // not touch the interactive zoom, animation clock or camera controls.
      if (whole) renderer.draw(current.id,frame,yaw,pitch,1,clay);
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
  $('maker').addEventListener('change',e=>{
    if (e.target.matches('select,input[type=radio]')) updateLinks();
  });
  $('prev-action').onclick=()=>cycle(-1);
  $('next-action').onclick=()=>cycle(1);
  // Keep the inspection surface local to the stage and the PNG camera.
  // The pointer maker renders the same pose with the original palette.
  $('clay').onclick=()=>{
    if (!model || !renderer || useFlat) return;
    clay=!clay;
    surface();
    updateLinks();
  };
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
  document.addEventListener('visibilitychange',()=>{clock();schedulePreview();});
  new ResizeObserver(resize).observe($('pad'));
  resize();
  choose(current,true,restore?requestedFrame-1:0);
  playback(play);
  adjust(yaw,pitch,zoom);
  wear(outfit);
  requestAnimationFrame(animate);
})();
