/* All inputs to scripts are fixed at build time. The editable data consists
   solely of positions in the state catalog, plus one bit per costume. */
(() => {
  'use strict';
  const app=window.Snowberry;
  const {states,sizes,fps,front,native,compositor}=app;
  const $=id=>document.getElementById(id);
  const all=s=>Array.from(document.querySelectorAll(s));
  const roles=states.filter(s=>s.role);
  const byId=id=>states.find(s=>s.id===id);
  const costumes=['berry','daisy'];
  const title={berry:'草莓装',daisy:'雏菊毛衣'};
  const stamp={berry:'berry-hat.svg',daisy:'daisy-coat.svg'};
  const pressed=(b,v)=>b.setAttribute('aria-pressed',String(v));
  const args=new URLSearchParams(location.search);
  const initial=args.get('outfit')==='daisy'?'daisy':'berry';
  const defaults=()=>roles.map(tool=>({tool,clip:tool,outfit:initial}));
  const alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
  const makeCode=entries=>entries.map(({clip,outfit})=>
    alphabet[states.indexOf(clip)+32*costumes.indexOf(outfit)]).join('');
  const fromCode=code=>roles.map((tool,j)=>{
    const value=alphabet.indexOf(code.charAt(j));
    return {tool,clip:states[value%32],outfit:costumes[value>>5]};
  });
  const source=location.hash.match(/^#v2-([A-Za-z0-9_-]{17})$/);
  let setup=source?fromCode(source[1]):defaults();
  let selected=Math.max(0,roles.indexOf(byId(args.get('role'))));
  let group='全部';
  const baseline=makeCode(defaults());
  const historyStack=[];
  let noteId=0;
  function notice(message) {
    clearTimeout(noteId);
    $('toast').textContent=message;
    $('toast').hidden=false;
    noteId=setTimeout(()=>{ $('toast').hidden=true; },3300);
  }
  function record() {
    historyStack.push({code:makeCode(setup),selected});
    if (historyStack.length>64) historyStack.shift();
  }
  function reveal(parent,child) {
    if (!child || child.hidden) return;
    const inside=parent.getBoundingClientRect(), area=child.getBoundingClientRect();
    if (area.bottom>inside.bottom) parent.scrollTop+=area.bottom-inside.bottom+4;
    if (area.top<inside.top) parent.scrollTop-=inside.top-area.top+4;
    if (area.right>inside.right) parent.scrollLeft+=area.right-inside.right+5;
    if (area.left<inside.left) parent.scrollLeft-=inside.left-area.left+5;
  }
  function select(i) {
    selected=(i+roles.length)%roles.length;
    if (group!=='全部' && setup[selected].clip.group!==group) group='全部';
    refresh();
  }
  function change(part) {
    const old=setup[selected];
    if (Object.keys(part).every(k=>old[k]===part[k])) return;
    record();
    setup[selected]={...old,...part};
    refresh();
  }
  function replace(entries,confirmation) {
    if (makeCode(setup)!==makeCode(entries)) record();
    setup=entries;
    group='全部';
    refresh();
    notice(confirmation);
  }
  $('undo-change').onclick=()=>{
    const saved=historyStack.pop();
    if (!saved) return;
    setup=fromCode(saved.code);
    select(saved.selected);
  };
  $('reset').onclick=()=>replace(defaults(),'已还原默认搭配');
  $('restore-one').onclick=()=>{
    group='全部';
    change({clip:setup[selected].tool,outfit:initial});
  };
  $('shuffle').onclick=()=>{
    // Mix in the extension gestures without duplicating an action.
    const clips=states.slice();
    const one=()=>clips.splice(Math.floor(Math.random()*clips.length),1)[0];
    const entries=roles.map(tool=>({tool,clip:one(),outfit:Math.random()>.5?'berry':'daisy'}));
    replace(entries,'已换一组搭配，可以点“撤销”返回');
  };
  $('all-costumes').onclick=()=>{
    const outfit=setup[selected].outfit;
    replace(setup.map(row=>({...row,outfit})),'已为全部用途换上'+title[outfit]);
  };
  for (const b of all('[data-outfit]')) b.onclick=()=>change({outfit:b.dataset.outfit});
  $('prev').onclick=()=>select(selected-1);
  $('next').onclick=()=>select(selected+1);
  for (const b of all('#swatches button')) b.onclick=()=>{
    $('stage').dataset.paper=b.dataset.paper;
    for (const item of all('#swatches button')) pressed(item,item===b);
  };
  const tools=new Image();
  tools.src=app.toolAtlas;
  const slots=roles.map((tool,i)=>{
    const b=document.createElement('button');
    b.dataset.id=tool.id;
    b.onclick=()=>select(i);
    const icon=document.createElement('canvas');
    icon.width=icon.height=96;
    tools.decode().then(()=>{
      const index=states.indexOf(tool);
      icon.getContext('2d').drawImage(tools,index%8*192,Math.floor(index/8)*192+32,96,112,7,0,82,96);
    });
    b.innerHTML='<span class="details"><strong></strong><small></small></span><span class="badge"><img alt=""></span>';
    b.querySelector('strong').textContent=tool.name;
    b.prepend(icon);
    $('slots').append(b);
    return b;
  });
  const motions=states.map((clip,i)=>{
    const b=document.createElement('button');
    b.dataset.clip=clip.id;
    b.title=clip.action+' · '+clip.cue;
    b.innerHTML='<i aria-hidden="true"></i><svg aria-hidden="true"><use href="#ok"/></svg>';
    b.querySelector('i').style.backgroundPosition=(i%8*100/7)+'% '+Math.floor(i/8)*100/3+'%';
    b.append(clip.action);
    b.onclick=()=>change({clip});
    $('motions').append(b);
    return b;
  });
  function filter() {
    let n=0;
    states.forEach((s,i)=>{
      const on=group==='全部'||s.group===group;
      motions[i].hidden=!on;
      if (on) n++;
    });
    $('group-count').textContent=n+' 款';
    for (const b of all('#tabs button')) pressed(b,b.dataset.group===group);
  }
  for (const name of ['全部',...new Set(states.map(s=>s.group))]) {
    const b=document.createElement('button');
    b.textContent=b.dataset.group=name;
    b.onclick=()=>{group=name;filter();$('motions').scrollTop=0;};
    $('tabs').append(b);
  }
  const cursor=compositor.create();
  const large=compositor.context($('large')),tiny=compositor.context($('tiny'));
  let motion=!matchMedia('(prefers-reduced-motion:reduce)').matches;
  let pix=48, current=null, request=0, phase=0, last=-1, start=performance.now();
  // The pointer on the live pad is a copy of the exact selected-size bitmap.
  // Keep pointer events on the pad, even when the click is on a transparent pixel.
  const trial=$('trial'),pad=$('artwork'),echo=$('echo'),trail=trial.getContext('2d');
  const coarse=matchMedia('(pointer:coarse)');
  let echoTimer=0;
  function stopTrial() {
    pad.classList.remove('trying');
    trial.hidden=true;
  }
  function copyPointer() {
    trail.clearRect(0,0,pix,pix);
    trail.drawImage($('tiny'),0,0);
  }
  function follow(e) {
    if (!e.isPrimary || !current || last<0 || e.target.closest('button') ||
        (e.pointerType==='touch'&&!e.buttons)) return stopTrial();
    const box=pad.getBoundingClientRect();
    if (e.clientX<box.left||e.clientX>=box.right||e.clientY<box.top||e.clientY>=box.bottom) {
      stopTrial();
      return;
    }
    const [x,y]=current.tool.hotspots[pix];
    trial.style.transform='translate3d('+(e.clientX-x)+'px,'+(e.clientY-y)+'px,0)';
    if (trial.hidden) {
      copyPointer();
      trial.hidden=false;
      if (e.pointerType!=='touch') pad.classList.add('trying');
    }
    if (e.type==='pointerdown'&&e.button===0) {
      echo.style.left=(e.clientX-box.left)+'px';
      echo.style.top=(e.clientY-box.top)+'px';
      echo.hidden=false;
      clearTimeout(echoTimer);
      echoTimer=setTimeout(()=>{echo.hidden=true;},780);
    }
  }
  pad.onpointerdown=pad.onpointermove=follow;
  pad.onpointerup=e=>{ if (e.pointerType==='touch') stopTrial(); };
  pad.onpointercancel=pad.onpointerleave=stopTrial;
  window.addEventListener('blur',stopTrial);
  window.addEventListener('scroll',stopTrial,{passive:true});
  window.addEventListener('resize',stopTrial);
  function resize(n) {
    stopTrial();
    echo.hidden=true;
    pix=n;
    trial.width=trial.height=pix;
    $('try-note').textContent=(coarse.matches||navigator.maxTouchPoints?'按住试用':'移入试用')+' · '+n+' px';
    $('tiny').width=$('tiny').height=pix;
    delete $('tiny').dataset.source;
    $('actual').style.height=Math.max(71,pix)+'px';
    for (const b of all('#size button')) pressed(b,+b.dataset.px===pix);
    const {tool,clip}=setup[selected];
    $('point').textContent='落点 ('+tool.hotspots[pix].join(', ')+') · '+clip.frames+' 帧';
    last=-1;
  }
  for (const n of sizes) {
    const b=document.createElement('button');
    b.dataset.px=n;
    b.textContent=n+' px';
    b.onclick=()=>resize(n);
    $('size').append(b);
  }
  function playback(enabled) {
    motion=enabled;
    $('toggle').setAttribute('aria-label',motion?'暂停':'播放');
    $('toggle').querySelector('use').setAttribute('href',motion?'#pause':'#play');
    start=performance.now()-phase*1000/fps;
  }
  $('toggle').onclick=()=>playback(!motion);
  function frame(t) {
    if (current) {
      const {tool,clip,base,packet,planes}=current;
      if (motion && !$('progress').open) phase=Math.floor(Math.max(0,t-start)*fps/1000)%clip.frames;
      if (phase!==last) {
        cursor.compose(large,base[phase],tool,phase/clip.frames,current.scale);
        if (packet) packet.draw($('tiny'),pix,phase);
        else tiny.putImageData(planes[phase][sizes.indexOf(pix)],0,0);
        if (!trial.hidden) copyPointer();
        last=phase;
      }
    }
    requestAnimationFrame(frame);
  }
  function sequence(row,composer,cancelled,progress) {
    const {clip,outfit}=row;
    return composer.render({
      clip,yieldEvery:10,cancelled,progress,
      source:async()=>{
        const book=await front.load(outfit,clip);
        return (ctx,i,w)=>book.draw(ctx,i,w);
      }
    });
  }
  async function preview(row) {
    const key=++request;
    const stale=()=>key!==request;
    current=null;
    $('one-ani').disabled=$('one-cur').disabled=true;
    large.clearRect(0,0,288,288);
    tiny.clearRect(0,0,pix,pix);
    $('busy').hidden=true;
    const pending=setTimeout(()=>{ if (!stale()) $('busy').hidden=false; },300);
    try {
      const {clip,tool,outfit}=row;
      const [base,packet]=await Promise.all([
        sequence(row,cursor,stale),clip===tool?native.get(tool,outfit):null
      ]);
      if (stale()) return;
      const scale=cursor.layout(base,tool);
      current={...row,base,packet,scale,planes:packet?null:cursor.sizesFor(base,tool,scale)};
      $('one-ani').disabled=$('one-cur').disabled=false;
      phase=0;last=-1;
      start=performance.now();
    } catch {
      if (!stale()) notice('这个动作载入失败。请检查网络或本地 media 文件夹。');
    } finally {
      clearTimeout(pending);
      if (!stale()) $('busy').hidden=true;
    }
  }
  function encodePair(tool,packet,planes) {
    if (packet) return {ani:packet.bytes('ani'),cur:packet.bytes('cur')};
    const frames=compositor.encode(tool,planes);
    return {ani:CursorEncoder.ani(frames,60/fps),cur:frames[0]};
  }
  for (const ext of ['ani','cur']) $('one-'+ext).onclick=()=>{
    if (!current) return;
    const {outfit,tool,clip,packet,planes}=current;
    const bytes=encodePair(tool,packet,planes)[ext];
    const uri=URL.createObjectURL(new Blob([bytes],{type:'application/octet-stream'}));
    const link=document.createElement('a');
    link.href=uri;
    link.download=['Snowberry',outfit,tool.id,clip.id].join('-')+'.'+ext;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(()=>URL.revokeObjectURL(uri),20000);
  };
  function refresh() {
    const {outfit,clip,tool}=setup[selected];
    const code=makeCode(setup);
    $('reset').disabled=code===baseline;
    $('undo-change').disabled=!historyStack.length;
    $('restore-one').disabled=code[selected]===baseline[selected];
    $('counter').textContent=(selected+1)+' / '+roles.length;
    $('return').href=$('home').href='index.html?outfit='+outfit;
    $('name').textContent=tool.name+' · '+clip.action;
    $('large').setAttribute('aria-label',title[outfit]+' · '+tool.name+' · '+clip.action);
    $('all-costumes').textContent='全部换成'+title[outfit];
    $('all-costumes').disabled=setup.every(s=>s.outfit===outfit);
    $('motions').style.setProperty('--moves','url("media/'+outfit+'/moves.webp")');
    for (const b of all('[data-outfit]')) pressed(b,b.dataset.outfit===outfit);
    slots.forEach((b,i)=>{
      const s=setup[i];
      pressed(b,i===selected);
      b.dataset.edited=String(code[i]!==baseline[i]);
      b.querySelector('small').textContent=s.clip.action;
      b.querySelector('img').src=stamp[s.outfit];
      b.setAttribute('aria-label',s.tool.name+'，'+title[s.outfit]+'，'+s.clip.action);
    });
    motions.forEach((b,i)=>pressed(b,clip===states[i]));
    filter();
    resize(pix);
    try {
      const url=new URL(location.href);
      url.searchParams.set('role',tool.id);
      url.hash='v2-'+code;
      history.replaceState(null,'',url);
    } catch { /* A file URL may have an opaque origin. */ }
    reveal($('slots'),slots[selected]);
    reveal($('motions'),motions[states.indexOf(clip)]);
    preview(setup[selected]);
  }
  $('import').onclick=()=>$('recipe').click();
  $('recipe').onchange=async()=>{
    const file=$('recipe').files[0];
    if (!file) return;
    $('recipe').value='';
    try {
      if (file.size>256*1024) throw new Error();
      const data=JSON.parse(await file.text());
      if (data.layout!=='windows-17'||data.states?.length!==roles.length) throw new Error();
      const clean=roles.map(tool=>{
        const spec=data.states.find(s=>s.id===tool.id);
        const clip=byId(spec.clip);
        if (!clip||!costumes.includes(spec.outfit)) throw new Error();
        return {tool,clip,outfit:spec.outfit};
      });
      replace(clean,'已导入 17 款搭配');
    } catch { notice('请选用自选方案压缩包里的 catalog.json'); }
  };

  // Windows packages are assembled in memory, one role at a time. When a
  // default gesture is selected the matching prebuilt ANI is reused verbatim.
  const progress=$('progress'), meter=$('meter'), backup=$('backup');
  const encoder=new TextEncoder();
  let job=0,url='';
  function stop() {
    job++;
    $('export').disabled=false;
    if (progress.open) progress.close();
    if (url) {
      const old=url;url='';
      setTimeout(()=>URL.revokeObjectURL(old),20000);
      backup.removeAttribute('href');
    }
    playback(motion);
  }
  progress.addEventListener('cancel',e=>{e.preventDefault();stop();});
  $('cancel').onclick=stop;
  async function build() {
    if (progress.open) return;
    stopTrial();
    const id=++job;
    const cancel=()=>id!==job;
    $('export').disabled=true;
    const entries=setup.slice();
    $('caption').textContent='正在制作指针';
    $('message').textContent='正在准备 17 个系统位置…';
    $('cancel').textContent='取消';
    meter.hidden=false;
    backup.hidden=true;
    meter.value=0;
    progress.showModal();
    const zip=new LocalZip();
    const builder=compositor.create();
    const hashes=[];
    const details=[];
    async function add(path,bytes) {
      const [digest]=await Promise.all([
        crypto.subtle.digest('SHA-256',bytes),zip.add('Snowberry-Windows/'+path,bytes)
      ]);
      const hex=Array.from(new Uint8Array(digest),n=>n.toString(16).padStart(2,'0')).join('');
      hashes.push(hex+'  '+path);
    }
    try {
      if (!globalThis.crypto?.subtle) throw new Error('insecure');
      for (const [index,row] of entries.entries()) {
        if (cancel()) return;
        const {tool,clip,outfit}=row;
        $('message').textContent=(index+1)+' / 17　'+tool.name+' · '+clip.action;
        const packet=clip===tool?await native.get(tool,outfit):null;
        if (cancel()) return;
        let planes;
        if (!packet) {
          const base=await sequence(row,builder,cancel,n=>{if (!cancel()) meter.value=index+.72*n;});
          if (cancel()) return;
          planes=builder.sizesFor(base,tool);
        }
        const {ani,cur}=encodePair(tool,packet,planes);
        if (cancel()) return;
        meter.value=index+.78;
        await add('animated/'+tool.id+'.ani',ani);
        await add('static/'+tool.id+'.cur',cur);
        const {still,...state}=tool;
        details.push({...state,clip:clip.id,frames:clip.frames,action:clip.action,cue:clip.cue,outfit});
        if (cancel()) return;
        meter.value=index+1;
        await compositor.next();
      }
      if (cancel()) return;
      $('message').textContent='正在写入校验清单…';
      for (const [name,b64] of Object.entries(app.schemeFiles)) {
        await add(name,Uint8Array.from(atob(b64),c=>c.charCodeAt(0)));
      }
      const manifest={layout:'windows-17',fps,sizes,states:details};
      await add('catalog.json',encoder.encode(JSON.stringify(manifest,null,2)));
      hashes.sort((a,b)=>a.slice(66)<b.slice(66)?-1:1);
      await zip.add('Snowberry-Windows/SHA256SUMS.txt',encoder.encode(hashes.join('\r\n')+'\r\n'));
      if (cancel()) return;
      const result=zip.finish();
      url=URL.createObjectURL(result);
      backup.href=url;
      meter.hidden=true;
      backup.hidden=false;
      $('caption').textContent='自选方案已生成';
      $('message').textContent='解压后双击 Install.cmd 并按 Y，在“鼠标属性”选择 FlurryMix 后应用。保留 catalog.json 可继续编辑。';
      $('cancel').textContent='完成';
      backup.click();
    } catch (error) {
      if (cancel()) return;
      meter.hidden=true;
      $('caption').textContent='暂时无法生成';
      $('message').textContent=error.message==='insecure'?
        '请用新版浏览器打开 HTTPS 页面，或解压离线网页后从本地打开。':
        '请确保网页资源已完整解压，或检查网络后重试。已选搭配会保留。';
      $('cancel').textContent='回到搭配';
    }
  }
  $('export').onclick=build;
  playback(motion);
  refresh();
  requestAnimationFrame(frame);
})();
