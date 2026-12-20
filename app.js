import {createMascot, turntable} from './motion.js';
import clips from './media/actions.js';

const $ = id => document.getElementById(id);
const all = query => [...document.querySelectorAll(query)];
const root = document.documentElement;
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
const touch = matchMedia('(hover: none) and (pointer: coarse)');
const byId = Object.fromEntries(clips.map((clip, i) => [clip.id, {...clip,index:i}]));
const repo = 'https://github.com/taekchef/snowberry';
const dl = 'https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.0.0/';
const data = {
  Windows: {
    extension:'zip',
    pet:'跟着鼠标跑，点击会回应。Windows 10 / 11，x64 免安装。',
    cursor:'17 个系统位置，另有 15 款可选。含动态和静态版。',
    first:'解压后打开 Snowberry-Companion.exe。从任务栏通知区域的雪美头像换装或退出。程序未签名，请核对版本和校验值。',
    second:'打开 Berry 或 Daisy，双击 Install.cmd，按 Y 添加方案。在「鼠标属性 → 指针」里选 Snowberry 并应用。切回原方案后，运行 Uninstall.cmd 可移除。',
    guide:'docs/INSTALL.txt',
  },
  macOS: {
    extension:'zip',
    pet:'实验版，macOS 12 及以上。需要 Apple 命令行工具在本机编译。',
    cursor:'用 Mousecape 导入。24 组动作，支持 Retina。',
    first:'需要 Xcode 或 Command Line Tools。解压后双击 Snowberry.command，阅读提示并按 Y，在本机生成 Snowberry.app。可从菜单栏退出。尚未在 Mac 桌面实测。',
    second:'按系统版本选择一个 .cape 文件，在 <a href="https://github.com/alexzielenski/Mousecape/releases" target="_blank" rel="noopener">Mousecape</a> 中按 ⌘O 导入，再选 Apply Cape。按 ⌘R 可恢复默认指针。新版系统需确认 Mousecape 兼容性。',
    guide:'docs/MACOS.md',
  },
  Linux: {
    extension:'tar.gz',
    pet:'仅限 X11 桌面。需要 Python 3、GTK 3 和 PyGObject。',
    cursor:'32 种图案，4 档尺寸。支持使用 Xcursor 的 X11 / Wayland 桌面。',
    first:'在解压出的文件夹里运行 sh ./Snowberry.sh，关闭控制窗口即可退出。Wayland 桌面请选择系统指针包。',
    second:'进入解压后的 Snowberry-Linux，运行 python3 install.py，在桌面设置中选择主题。建议从 48 像素开始。先切回原主题，再按说明卸载。',
    guide:'docs/LINUX.md',
  },
};
const platform = navigator.userAgentData?.platform || navigator.platform || '';
let os = /Mac|iPhone|iPad/i.test(platform) ? 'macOS'
  : /Linux/i.test(platform) && !/Android/i.test(navigator.userAgent) ? 'Linux' : 'Windows';
const deepLink=new URLSearchParams(globalThis.location?.search || '');
let outfit = deepLink.get('outfit')==='daisy'?'daisy':'berry';
let animated = !reduce.matches;
let following = false, turning = false;
let dialogClip, current, subset, preview, activePreview;
let edge=0, hitTimer;
const defaults = {size:64,gap:8,threshold:1};
const tuning = {...defaults};
let fitting = null;
let detailsPlaying = animated;
let toastId;
const icon = id => '<svg class="icon" aria-hidden="true"><use href="#'+id+'"/></svg>';
const src = (look,id) => ({...byId[id],src:'media/'+look+'/'+id+'.webp'});
const smallClips = new Set(['arrow','context','grab','grabbing','person','text','link','help',...clips.filter(c=>c.group==='跟随').map(c=>c.id)]);
const petSrc = (look,id) => smallClips.has(id)
  ? {...byId[id],src:'media/'+look+'/'+id+'-pet.webp'} : src(look,id);
function thumb(id) {
  const i=byId[id].index;
  return '<span aria-hidden="true" class="thumb" style="background-position:'+
         (i%8)*100/7+'% '+Math.floor(i/8)*20+'%"></span>';
}
function message(str,delay=3300){
  clearTimeout(toastId);
  $('toast').textContent = str;
  $('toast').hidden = false;
  toastId = setTimeout(() => { $('toast').hidden = true; },delay);
}
function fail(){
  message('动作没有加载成功，请检查网络后再试。');
}
// Stationary actions use the same context as the cursor drawn by the browser.
for(const el of all('header a,footer a,[data-download],[data-platform]')) el.dataset.snowberry='link';
for(const el of all('[data-install]')) el.dataset.snowberry='help';
for(const [key,css] of [['arrow','--berry-cursor'],['link','--berry-link'],['text','--berry-text']]){
  root.style.setProperty(css,'url("media/tools/'+key+'.png") '+byId[key].hotspot.join(' ')+', pointer');
}
const hero = createMascot($('mascot'),{
  source:src, autoIdle:true,
  onChange:()=> $('pet').classList.add('ready'),
  onError:fail,
});
const hint = $('hello').querySelector('span');
const prompts = {
  arrow:'跟上啦', run:'跑起来', brake:'刹住啦', walk:'小碎步', joy:'送给你',
  shy:'害羞啦', dance:'跳个舞', nap:'呼噜噜', inspect:'好香呀', sing:'啦啦啦',
  curious:'蝴蝶！', person:'谢谢你', context:'看这里', grab:'伸伸手', grabbing:'抱紧啦',
  help:'想一想', text:'读图鉴', link:'比个心',
  rise:'往上看', dive:'低头啦', climb:'够一够', glide:'飞起来', tug:'抓紧我', land:'站稳啦',
};
function restHint(){
  $('pet').classList.remove('mirroring');
  hint.textContent = following ? (touch.matches?'摸摸我':'动一动') : '点点我';
}
const pet = createMascot($('follower'),{
  source:petSrc, follow:document, enabled:false, touch:true, tuning,
  mirror:{canvas:$('mirror'),source:src},
  onChange:id=>{
    if(!following || $('follower').style.visibility!=='visible')return;
    $('pet').classList.add('mirroring');
    hint.textContent=prompts[id] || byId[id].action;
  },
  onHide:restHint,
  onError:fail,
});
const turn=turntable($('pet'),$('turntable'),$('rotate'),{
  source:look=>({src:'media/'+look+'/spin.webp',frames:48}),
  outfit:()=>outfit,
  available:()=>!following && !document.querySelector('dialog[open]'),
  animated:()=>animated,
  onChange:show=>{
    turning=show;
    $('rotate').setAttribute('aria-pressed',String(show));
    hint.textContent=show?'转一转':'点点我';
    coordinate();
  },
  onError:fail,
});
function playback(){
  $('playback').setAttribute('aria-pressed',String(!animated));
  $('playback').setAttribute('aria-label',animated?'暂停动画':'播放动画');
  $('playback').innerHTML = icon(animated?'pause':'play');
  root.classList.toggle('paused',!animated);
}
function coordinate() {
  const dialogOpen = !!document.querySelector('dialog[open]');
  hero.enable(animated && !following && !turning && !dialogOpen);
  pet.enable(animated && following && !dialogOpen);
  playback();
}
function follow(flag) {
  turn.stop();
  following = flag;
  if (flag) animated=true;
  root.classList.toggle('following',flag);
  $('try').setAttribute('aria-pressed',String(flag));
  $('try').querySelector('span').textContent=flag?'结束跟随':'试试跟随';
  $('pet').setAttribute('aria-label', flag?'跟随试用区，可移动或点击':'摸摸雪美，单击送心、双击害羞、三击跳舞。左右拖动或按方向键转身');
  $('hello').setAttribute('aria-label',flag?'结束跟随':'让雪美送一颗心');
  $('pet').title=flag?'移动、急停、点击或拖动':'点一下送心，点两下害羞，左右拖动转身';
  restHint();
  coordinate();
  if (flag){
    if (!navigator.connection?.saveData) pet.warm(['arrow','walk','run','brake','joy','tug','land','rise','dive','climb','glide']);
    message(touch.matches?'在舞台上斜着滑、轻点，或按住拖一拖。':'斜着移、按住拖动，松开看她落地。按 Esc 结束跟随。',4100);
  } else {
    $('toast').hidden=true;
    hero.idle();
  }
}
$('try').addEventListener('click',()=>follow(!following));
$('playback').addEventListener('click',()=>{
  turn.stop();
  if (following) follow(false);
  animated=!animated;
  coordinate();
});
reduce.addEventListener('change',()=>{
  turn.stop();
  animated=!reduce.matches;
  if (!animated && following) follow(false);
  if (dialogClip) playDetail(animated);
  coordinate();
});
document.addEventListener('keydown',event=>{
  if(event.key==='Escape' && following && !document.querySelector('dialog[open]'))follow(false);
});
let tapped = 0, taps=0;
$('pet').addEventListener('click',e=>{
  if (following || turn.takeClick(e)) return;
  const now=performance.now();
  taps=e.detail && now-tapped<480 ? taps%3+1 : 1;
  tapped=now;
  hero.play(['joy','shy','dance'][taps-1]);
});
$('hello').addEventListener('click',()=>{
  if (following) return follow(false);
  turn.stop();
  hero.play('joy');
});
function switchLook(look) {
  turn.stop();
  outfit=look;
  studioLink();
  root.style.setProperty('--thumbs','url("media/'+look+'/thumbs.webp")');
  $('pet').classList.remove('ready');
  $('pet').querySelector('img').src='media/'+look+'/cover.webp';
  for(const el of all('[data-outfit]')) el.setAttribute('aria-pressed',String(el.dataset.outfit===look));
  $('toggle-look').querySelector('img').src='media/'+(look==='berry'?'daisy-coat':'berry-hat')+'.svg';
  $('toggle-look').querySelector('span').textContent=look==='berry'?'换雏菊毛衣':'换草莓装';
  hero.setOutfit(look);
  pet.setOutfit(look);
  dialogClip?.setOutfit(look);
  preview?.setOutfit(look);
}
for(const el of all('[data-outfit]')) el.addEventListener('click',()=>{
  turn.stop();
  if(el.dataset.outfit!==outfit)switchLook(el.dataset.outfit);
  else hero.play('arrow');
});
$('toggle-look').onclick=()=>switchLook(outfit==='berry'?'daisy':'berry');
switchLook(outfit);
playback();

function modal(id){
  turn.stop();
  stopPeek();
  $('toast').hidden=true;
  $(id).showModal();
  $(id).scrollTop=0;
  coordinate();
}
function updateFit() {
  $('fit-url').hidden=true;
  $('fit-share').querySelector('span').textContent='复制试用链接';
  root.style.setProperty('--pet-edge',tuning.size+'px');
  root.style.setProperty('--pet-gap',tuning.gap+'px');
  $('current-size').textContent=tuning.size+' px';
  for(const key of Object.keys(defaults)) {
    for(const button of all('#fit [data-'+key+']')){
      button.setAttribute('aria-pressed',String(Number(button.dataset[key])===tuning[key]));
    }
  }
  $('fit-hint').textContent=tuning.threshold===1?'滑得快时，她会从碎步变成小跑。':
    tuning.threshold>1?'她会多走几步，用力甩动时才跑。':'轻轻一滑，她就会跑起来。';
}
for(const key of Object.keys(defaults)){
  for(const button of all('#fit [data-'+key+']')){
    if (deepLink.get(key)===button.dataset[key]) tuning[key]=Number(button.dataset[key]);
    button.onclick=()=>{tuning[key]=Number(button.dataset[key]);updateFit();};
  }
}
$('tune').onclick=()=>{
  updateFit();
  modal('fit');
  fitting=createMascot($('fit-pet'),{source:petSrc,outfit,autoIdle:false,enabled:animated,initial:'arrow',onError:fail});
  fitting.play('arrow',{loop:true});
};
$('fit-reset').onclick=()=>{Object.assign(tuning,defaults);updateFit();};
$('fit-done').onclick=()=>$('fit').close();
function trialLink(){
  // Never copy a local file path, an incoming query string or a fragment.
  const here=globalThis.location;
  const publicImage=document.querySelector('meta[property="og:image"]').getAttribute('content');
  const url=here?.protocol==='https:' ? new URL('./',here.href) : new URL('../',publicImage);
  if (here?.protocol==='https:') url.pathname=here.pathname;
  url.searchParams.set('follow','1');
  url.searchParams.set('outfit',outfit);
  for (const key of Object.keys(defaults)) url.searchParams.set(key,String(tuning[key]));
  return url.href;
}
$('fit-share').onclick=async()=>{
  const link=trialLink(), label=$('fit-share').querySelector('span');
  let copied=false;
  try {
    await navigator.clipboard.writeText(link);
    copied=true;
  } catch { /* Some browsers block the clipboard for local files. */ }
  if (!$('fit').open || trialLink()!==link)return;
  const field=$('fit-url');
  field.hidden=copied;
  label.textContent=copied?'链接已复制':'手动复制链接';
  if (!copied) {
    field.value=link;
    field.focus();
    field.select();
  }
};
updateFit();
const recording=$('recording');
const video=recording.querySelector('video');
const reels={
  flight:[1080,1350,$('video-caption').textContent],
  wine:[960,540,'Windows 跟随版在 Wine 虚拟桌面运行。模拟鼠标输入，试试斜向移动、提起和松手。'],
  x11:[1460,1120,'Linux X11 虚拟桌面录屏，使用模拟鼠标输入。还有单击送心、双击害羞和三击跳舞。']
};
for(const button of all('[data-video]')){
  button.onclick=()=>{
    if(button.getAttribute('aria-pressed')==='true')return;
    for(const option of all('[data-video]')) option.setAttribute('aria-pressed',String(button===option));
    const name=button.dataset.video;
    const [w,h,caption]=reels[name];
    video.pause();
    video.setAttribute('width',w);
    video.setAttribute('height',h);
    video.setAttribute('aria-label',button.textContent+' 跟随演示');
    video.setAttribute('src','media/'+name+'.mp4');
    $('video-caption').textContent=caption;
    if(animated && recording.open && $('get').open)video.play().catch(()=>{});
    video.scrollIntoView({block:'nearest'});
  };
}
recording.addEventListener('toggle',()=>{
  if(recording.open && $('get').open){
    if(animated)video.play().catch(()=>{});
    recording.scrollIntoView({block:'nearest'});
  } else video.pause();
});
for(const dlg of all('dialog')) {
  dlg.querySelector('[data-close]').onclick=()=>dlg.close();
  dlg.addEventListener('click',e=>{
    if(e.target!==dlg)return;
    const {left,top,right,bottom}=dlg.getBoundingClientRect();
    if(e.clientX<left||e.clientX>right||e.clientY<top||e.clientY>bottom)dlg.close();
  });
  dlg.addEventListener('close',()=>{
    if(dlg===$('album')){
      dialogClip?.destroy();
      dialogClip=null;
    } else if(dlg===$('fit')){
      fitting?.destroy();
      fitting=null;
    } else {
      video.pause();
      recording.open=false;
    }
    coordinate();
  });
}
function download(name,guide=false) {
  os=name;
  for(const b of all('[data-os]'))b.setAttribute('aria-pressed',String(b.dataset.os===name));
  const {extension,pet:petAbout,cursor,first,second,guide:how}=data[name];
  $('choices').innerHTML=[['Companion-','桌面跟随版',petAbout,'run'],['','系统指针包',cursor,'arrow']].map(
    ([part,label,about,id])=>'<a class="choice" href="'+dl+'Snowberry-'+part+name+'.'+extension+
    '" aria-label="下载 '+name+' '+label+'"><span class="art">'+thumb(id)+'</span><span><b>'+label+
    '</b><small>'+about+'</small></span><span class="dlicon">'+icon('download')+'</span></a>').join('');
  $('steps').innerHTML='<p><b>跟随版</b>　'+first+'</p><p><b>指针包</b>　'+second+
    ' <a href="'+repo+'/blob/main/'+how+'" target="_blank" rel="noopener">详细说明</a></p>';
  $('guide').open=guide;
  if (!$('get').open) modal('get');
  $('get').scrollTop=0;
}
for(const b of all('[data-platform]'))b.onclick=()=>download(b.dataset.platform);
for(const b of all('[data-os]')) b.onclick=()=>download(b.dataset.os,$('guide').open);
for(const b of all('[data-install]'))b.onclick=()=>download(os,true);
for(const b of all('[data-download]'))b.onclick=()=>download(os);

function choose(id) {
  const item=byId[id];
  const reaction=item.group==='跟随';
  const key=reaction?'follow':'cursor';
  if (!current || (byId[current].group==='跟随') !== reaction || !$('list').childElementCount){
    subset = clips.filter(clip=>(clip.group==='跟随')===reaction).map(clip=>clip.id);
    const cell=(k)=>'<button class="tile" type="button" data-id="'+k+'" aria-pressed="false"><span class="tile-art">'+
      (reaction?thumb(k):'<img width="42" height="42" alt="" src="media/tools/'+k+'.svg">')+
      '</span><span>'+byId[k].name+'</span></button>';
    $('list').innerHTML=subset.map(cell).join('');
    $('list').scrollTop=0;
    for(const el of all('[data-tab]'))el.setAttribute('aria-pressed',String(el.dataset.tab===key));
  }
  current=id;
  studioLink();
  for (const el of all('.tile')) {
    const active=el.dataset.id===id;
    el.setAttribute('aria-pressed',String(active));
    if(active){
      const rect=el.getBoundingClientRect();
      const list=$('list').getBoundingClientRect();
      if(rect.top<list.top || rect.bottom>list.bottom) $('list').scrollTop+=rect.top-list.top-2;
    }
  }
  $('resolution').hidden=reaction;
  $('now').textContent=item.action;
  present();
}

function studioLink(){
  const base='studio.html?outfit='+outfit;
  $('atelier').href=base;
  $('custom').href=base+'&clip='+(current||'arrow');
}

// The native tab uses the literal frames decoded from the Windows package.
// Only the test surface hides the system cursor, after the first good paint.
const sample=$('sample'), field=$('field');
function centerSample(){
  sample.style.left=sample.style.top='50%';
  sample.style.transform='';
}
function present(){
  const item=byId[current];
  const cursor=item.group!=='跟随';
  const px=cursor?edge:0;
  dialogClip?.destroy();
  field.classList.remove('loaded');
  field.hidden=!px;
  $('hit').hidden=true;
  $('tool').hidden=!cursor || !!px;
  if(!$('tool').hidden)$('tool').src='media/tools/'+current+'.svg';
  const frame=$('tool').parentElement;
  frame.classList.toggle('combined',cursor);
  frame.classList.toggle('native',!!px);
  $('cue').textContent=px?'在双色区域移动指针，点一下看落点。':item.cue;
  for(const b of all('[data-edge]'))b.setAttribute('aria-pressed',String(Number(b.dataset.edge)===px));
  if(px){
    centerSample();
    sample.width=sample.height=px;
  }
  const render=px?(look,id)=>({...byId[id],src:'media/'+look+'/native/'+id+'-'+px+'.webp'}):src;
  const target=px?sample:$('detail');
  target.getContext('2d').clearRect(0,0,target.width,target.height);
  dialogClip=createMascot(target,{outfit,source:render,initial:current,autoIdle:false,
    enabled:detailsPlaying,
    onChange:id=>{if(px && id===current)field.classList.add('loaded');},
    onError:()=>{
      if(px){edge=0;present();}
      fail();
    },
  });
  dialogClip.play(current,{loop:true});
}
for(const b of all('[data-edge]')) b.onclick=()=>{
  if(edge===Number(b.dataset.edge))return;
  edge=Number(b.dataset.edge);
  present();
};
function locate(e){
  if(!field.classList.contains('loaded') || field.hidden || !edge)return;
  const rect=field.getBoundingClientRect();
  const [hx,hy]=byId[current].points[edge];
  const x=Math.round(e.clientX-rect.left), y=Math.round(e.clientY-rect.top);
  sample.style.transform='none';
  sample.style.left=x-hx+'px';
  sample.style.top=y-hy+'px';
  if(e.type==='pointerdown'){
    $('hit').style.left=x+'px';
    $('hit').style.top=y+'px';
    $('hit').hidden=false;
    clearTimeout(hitTimer);
    hitTimer=setTimeout(()=>{$('hit').hidden=true;},550);
  }
}
field.onpointermove=field.onpointerdown=locate;
field.onpointerleave=field.onpointercancel=centerSample;
function playDetail(on){
  detailsPlaying=on;
  dialogClip.enable(on);
  $('toggle-clip').innerHTML=icon(on?'pause':'play')+'<span>'+(on?'暂停':'播放')+'</span>';
}
function album(id) {
  modal('album');
  edge=0;
  detailsPlaying=animated;
  current=null;
  choose(id);
  playDetail(animated);
}
function next(dir) {
  const idx=subset.indexOf(current);
  choose(subset[(idx+dir+subset.length)%subset.length]);
}
$('browse').onclick=()=>album('walk');
$('toggle-clip').onclick=()=>playDetail(!detailsPlaying);
$('list').onclick=e=>{
  const b=e.target.closest('button');
  if (b) choose(b.dataset.id);
};
$('previous').onclick=()=>next(-1);
$('next').onclick=()=>next(1);
for(const b of all('[data-tab]')) b.onclick=()=>choose(b.dataset.tab==='follow'?'walk':'arrow');
$('album').addEventListener('keydown',e=>{
  if(e.key!=='ArrowRight' && e.key!=='ArrowLeft') return;
  e.preventDefault();
  next(e.key==='ArrowRight'?1:-1);
  if(document.activeElement?.classList.contains('tile'))$('list').querySelector('[aria-pressed=true]').focus();
});

function stopPeek(){
  activePreview?.classList.remove('live');
  activePreview=null;
  preview?.destroy();
  preview=null;
}
for(const [id,title] of [['run','快步跑'],['tug','悬空踢腿'],['joy','送爱心'],['text','读图鉴'],['curious','追蝴蝶'],['nap','打瞌睡']]){
  const b=document.createElement('button');
  b.className='postcard';
  b.setAttribute('aria-haspopup','dialog');
  b.dataset.snowberry=id;
  const tool=byId[id].group!=='跟随';
  b.innerHTML='<span class="pose'+(tool?' paired':'')+'">'+thumb(id)+
    '<canvas width="192" height="192" aria-hidden="true"></canvas>'+
    (tool?'<img class="tool-sm" src="media/tools/'+id+'.svg" alt="">':'')+'</span><small>'+title+'</small>';
  function peek(){
    if(!animated||following||document.querySelector('dialog[open]')||activePreview===b)return;
    stopPeek();
    activePreview=b;
    preview=createMascot(b.querySelector('canvas'),{outfit,source:petSrc,initial:id,autoIdle:false,enabled:animated,
       onChange:()=>b.classList.add('live')});
    preview.play(id,{loop:true});
  }
  b.onpointerenter=e=>{if(e.pointerType!=='touch')peek();};
  b.onfocus=()=>{if(b.matches(':focus-visible'))peek();};
  b.onblur=b.onpointerleave=()=>{if(activePreview===b)stopPeek();};
  b.onclick=()=>album(id);
  $('strip').appendChild(b);
}
const requestedClip=deepLink.get('clip');
if(Object.hasOwn(byId,requestedClip))album(requestedClip);
else if (deepLink.get('follow')==='1' && animated) follow(true);
