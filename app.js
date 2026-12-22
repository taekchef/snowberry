import {createMascot, turntable, followerOffsets} from './motion.js?v=98a0ab246e77';
import clips from './media/actions.js?v=7e835f9f1ea5';

const $ = id => document.getElementById(id);
const all = query => [...document.querySelectorAll(query)];
const root = document.documentElement;
const mediaQuery = root.dataset.media ? '?v='+root.dataset.media : '';
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
const touch = matchMedia('(hover: none) and (pointer: coarse)');
const byId = Object.fromEntries(clips.map((clip, i) => [clip.id, {...clip,index:i}]));
const dl = 'https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/';
// A private preview opts in through the HTML, never a URL parameter.
// Only the all-in-one archive has desktop packages beside Snowberry-Preview.
const localPreview = root.hasAttribute('data-local');
const bundled = root.dataset.local==='../';
// One package per OS. Keep its link, requirements and walkthrough in sync.
const data = {
  Windows: {
    extension:'zip',
    needs:'Windows 10 / 11 · x64 · 未签名',
  },
  macOS: {
    extension:'zip',
    needs:'macOS 12+ 实验版 · 换箭头需另装 Mousecape',
  },
  Linux: {
    extension:'tar.gz',
    needs:'X11 可跟随 · Wayland 仅支持系统指针',
  },
};
const platform = navigator.userAgentData?.platform || navigator.platform || '';
const deepLink=new URLSearchParams(globalThis.location?.search || '');
const platformLink=Object.keys(data).find(name=>name.toLowerCase()===deepLink.get('os')?.toLowerCase());
let os = platformLink || (/Mac|iPhone|iPad/i.test(platform) ? 'macOS'
  : /Linux/i.test(platform) && !/Android/i.test(navigator.userAgent) ? 'Linux' : 'Windows');
// A follower action has no native pointer field on the homepage. Retain the
// last workshop pixel size without changing the separate follow canvas size.
const makerEdge=['32','48','64','96'].includes(deepLink.get('px'))?Number(deepLink.get('px')):0;
const wardrobe=all('[data-outfit]');
const looks=wardrobe.map(b=>b.dataset.outfit);
let outfit = looks.includes(deepLink.get('outfit')) ? deepLink.get('outfit') : looks[0];
let animated = !reduce.matches;
let following = false, turning = false;
let player, current, subset;
let edge=0, hitTimer;
const defaults = {size:64,gap:8,threshold:1};
const tuning = {...defaults};
let detailsPlaying = animated;
let rate = readRate(deepLink.get('rate')), noticeTimer;
const lastChoice = {follow:'run',emote:'shiver',cursor:'arrow'};
const gestures = {
  walk:'慢移', run:'快移', brake:'快移后停住', joy:'单击', shy:'双击', dance:'三击',
  rise:'↑ 上移', dive:'↓ 下移', climb:'↗ 斜上移', glide:'↘ 斜下移',
  tug:'按住拖动', land:'松开', curious:'静置 6 秒', inspect:'静置 8 秒',
  sing:'静置 11 秒', nap:'静置 20 秒', shiver:'来回晃一晃',
  sparkle:'画个圆', love:'画颗心', yawn:'写个 Z',
};
const emotes = {
  shiver:'好冷呀', sneeze:'阿嚏！', yawn:'困啦', stretch:'伸懒腰',
  clap:'好棒呀', laugh:'哈哈哈', surprise:'咦！', idea:'有啦！',
  cry:'呜呜呜', pout:'哼！', sigh:'唉…', love:'啾！',
  sparkle:'星星眼', sweep:'扫一扫', water:'浇点水', snack:'好甜呀',
};
const galleryOf = clip => clip.group!=='跟随' ? 'cursor' : Object.hasOwn(emotes,clip.id) ? 'emote' : 'follow';
const heldPoses = new Map();
function readRate(value) {
  return ['0.25','0.5','1','1.5','2'].includes(value) ? Number(value) : 1;
}
const icon = id => '<svg class="icon" aria-hidden="true"><use href="#'+id+'"/></svg>';
const src = (look,id) => ({...byId[id],src:'media/'+look+'/'+id+'.webp'+mediaQuery});
const smallClips = new Set(['arrow','context','grab','grabbing','person','text','link','help',...clips.filter(c=>c.group==='跟随').map(c=>c.id)]);
const petSrc = (look,id) => smallClips.has(id)
  ? {...byId[id],src:'media/'+look+'/'+id+'-pet.webp'+mediaQuery} : src(look,id);
const thumbRows = Math.ceil(clips.length/8);
root.style.setProperty('--thumb-height',thumbRows*100+'%');
function thumbPosition(id) {
  const i=byId[id].index;
  return (i%8)*100/7+'% '+Math.floor(i/8)*100/(thumbRows-1)+'%';
}
function thumb(id) {
  return '<span aria-hidden="true" class="thumb" style="background-position:'+thumbPosition(id)+'"></span>';
}
function fail(){
  $('note').textContent='动作没能加载，请检查网络后重试。';
  clearTimeout(noticeTimer);
  noticeTimer=setTimeout(()=>{ $('note').textContent=''; },6500);
}

// Stationary actions use the same context as the cursor drawn by the browser.
for(const el of all('header a,footer a,[data-download],[data-platform],.links a,#video-link')) el.dataset.snowberry='link';
for(const el of all('[data-pose]')) el.style.backgroundPosition=thumbPosition(el.dataset.pose);
for(const el of all('[data-install]')) el.dataset.snowberry='help';
if (localPreview) {
  for (const el of all('[data-public]')) {
    el.hidden=true;
    el.removeAttribute('href');
  }
  for (const el of all('[data-install]')) el.textContent=bundled?'桌面包':'用法';
  document.querySelector('.systems[role=group]').setAttribute('aria-label','按系统查看用法');
  $('steps-title').textContent='桌面版怎么用？';
  for (const label of all('[data-folder]')) {
    const verb=label.closest('[data-guide]').dataset.guide==='macOS'?'双击':'找到';
    label.textContent=bundled?'在 Snowberry-Preview 旁'+verb:verb+'单独保存的';
  }
  if (!bundled) {
    $('package-title').textContent='请使用另存的桌面包';
    for (const el of all('[data-download] use,#package-link use')) el.setAttribute('href','#chevron');
  }
}
for(const [key,css] of [['arrow','--berry-cursor'],['link','--berry-link'],['text','--berry-text']]){
  root.style.setProperty(css,'url("media/tools/'+key+'.png") '+byId[key].hotspot.join(' ')+', pointer');
}
// Position translucent spots under her hips and feet. The floor is separate
// from the image so an exported pointer always stays fully transparent.
function projectFloor(floor,spots,flip=false){
  if(!spots)return;
  for (let i=0;i<3;i++){
    const spot=floor.children[i], offset=3*i;
    spot.setAttribute('cx',String(flip ? 1000-spots[offset] : spots[offset]));
    spot.setAttribute('cy',String(spots[offset+1]));
    spot.setAttribute('opacity',String(spots[offset+2]/100));
  }
}
const floor=$('floor');
let restingFloor;
const hero = createMascot($('mascot'),{
  source:src, outfit, autoIdle:true,
  onFrame:(frame,_,id)=>{
    restingFloor=byId[id].ground?.[frame];
    if (!turning && !$('pet').classList.contains('mirroring')) projectFloor(floor,restingFloor);
  },
  onChange:()=> $('pet').classList.add('ready'),
  onError:fail,
});
const hint = $('hello').querySelector('span');
const prompts = {
  ...emotes,
  arrow:'跟上啦', run:'跑起来', brake:'刹住啦', walk:'小碎步', joy:'送给你',
  shy:'害羞啦', dance:'跳个舞', nap:'呼噜噜', inspect:'好香呀', sing:'啦啦啦',
  curious:'蝴蝶！', person:'谢谢你', context:'看这里', grab:'伸伸手', grabbing:'抱紧啦',
  help:'想一想', text:'读图鉴', link:'比个心',
  rise:'往上看', dive:'低头啦', climb:'够一够', glide:'飞起来', tug:'抓紧我', land:'站稳啦',
};
function restHint(){
  $('pet').classList.remove('mirroring');
  projectFloor(floor,restingFloor);
  hint.textContent = following ? (touch.matches?'摸摸我':'动一动') : '点点我';
}
const pet = createMascot($('follower'),{
  source:petSrc, outfit, follow:document, enabled:false, touch:true, tuning,
  rig:window.Snowberry?.followerRig?.(),
  poster:look=>{
    const image=$('pet').querySelector('img');
    return look===outfit && image.currentSrc===image.src ? image : null;
  },
  mirror:{canvas:$('mirror'),source:src},
  onFrame:(frame,_,id,flip)=>projectFloor(floor,byId[id].ground?.[frame],flip),
  onChange:id=>{
    if(!following || $('follower').style.visibility!=='visible')return;
    $('pet').classList.add('mirroring');
    hint.textContent=prompts[id] || byId[id].action;
  },
  onHide:restHint,
  onError:fail,
});
const turn=turntable($('pet'),$('turntable'),$('rotate'),{
  source:look=>({src:'media/'+look+'/spin.webp'+mediaQuery,frames:48}),
  outfit:()=>outfit,
  available:()=>!following,
  animated:()=>animated,
  onFrame:frame=>projectFloor(floor,byId.arrow.spinGround?.[frame]),
  onChange:show=>{
    turning=show;
    if(!show) projectFloor(floor,restingFloor);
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
  hero.enable(animated && !following && !turning);
  pet.enable(animated && following);
  playback();
}
let warmSequence=0;
async function warmFollower() {
  const token=++warmSequence;
  // A cold link competes with the gallery. Always leave bandwidth for a
  // live gesture and stop queueing sheets the moment the user switches.
  const ids=['arrow','walk','run','brake','joy','tug','land','rise','dive','climb','glide'];
  if (!touch.matches) ids.push('shiver','sparkle','love','yawn');
  for (let i=0;i<ids.length;i+=2) {
    if (!following || token!==warmSequence || navigator.connection?.saveData) return;
    await pet.warm(ids.slice(i,i+2));
  }
}
function follow(flag) {
  turn.stop();
  following = flag;
  if (flag) animated=true;
  root.classList.toggle('following',flag);
  $('fit-try').setAttribute('aria-pressed',String(flag));
  $('fit-try').textContent=flag?'结束跟随':'试试跟随';
  $('try').setAttribute('aria-pressed',String(flag));
  $('try').querySelector('span').textContent=flag?'结束跟随':'试试跟随';
  const tryTip=touch.matches?'轻点或拖动雪美':'按住拖动，松开后试试晃动、画圈、画爱心或写 Z';
  $('pet').setAttribute('aria-label', flag?'跟随试用区，'+tryTip:'摸摸雪美，单击送心、双击害羞、三击跳舞。左右拖动或按方向键转身');
  $('hello').setAttribute('aria-label',flag?'结束跟随':'让雪美送一颗心');
  $('hello').title=flag?'结束跟随':'送一颗心';
  $('pet').title=flag?tryTip+'。按 Esc 退出':'点一下送心，点两下害羞，左右拖动转身';
  restHint();
  coordinate();
  if (flag){
    warmFollower();
  } else {
    hero.idle();
    if (deepLink.has('follow')) remember();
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
  playDetail(animated);
  coordinate();
});
document.addEventListener('keydown',event=>{
  if(event.key==='Escape' && following)follow(false);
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

// Use only the live, validated settings. A gallery or studio link may keep
// the fit without turning on a follower on the recipient's device.
function includeFit(params){
  for (const [key,value] of Object.entries(tuning)){
    if (value!==defaults[key] || params.get('follow')==='1') params.set(key,String(value));
    else params.delete(key);
  }
}
// Keep an action bookmarkable under both the repository subpath and a
// standalone host. Editing never puts a local file name on the clipboard.
function remember(action=false, downloads=false) {
  const here=globalThis.location;
  if (!here?.href || !/^https?:$/.test(here.protocol) || !globalThis.history?.replaceState) return;
  const url=new URL(here.href);
  url.searchParams.set('outfit',outfit);
  if (current && (action || url.searchParams.has('clip'))) url.searchParams.set('clip',current);
  // A bookmark made after scrolling away from the downloads section must
  // reopen the gallery. Keep the settings anchor only while it is visible.
  if (action && (url.hash!=='#fit' || $('fit').hidden)) url.hash='#actions';
  if (downloads) {
    url.searchParams.set('os',os);
    url.hash='#get';
  }
  if (current && byId[current].points && edge) url.searchParams.set('px',edge);
  else url.searchParams.delete('px');
  if (!detailsPlaying && url.searchParams.has('clip')) url.searchParams.set('frame',scrub.value);
  else url.searchParams.delete('frame');
  if (rate!==1) url.searchParams.set('rate',String(rate));
  else url.searchParams.delete('rate');
  if (!following) url.searchParams.delete('follow');
  includeFit(url.searchParams);
  if (current!==deepLink.get('clip')) url.searchParams.delete('tool');
  try { history.replaceState(history.state,'',url.href); }
  catch { /* An embedded preview may disallow updating the address. */ }
}
function switchLook(look) {
  turn.stop();
  outfit=look;
  studioLink();
  root.style.setProperty('--thumbs','url("media/'+look+'/thumbs.webp'+mediaQuery+'")');
  root.style.setProperty('--portrait','url("media/'+look+'/cover.webp'+mediaQuery+'")');
  $('pet').classList.remove('ready');
  $('pet').querySelector('img').src='media/'+look+'/cover.webp'+mediaQuery;
  restingFloor=byId.arrow.ground[byId.arrow.still];
  if (!$('pet').classList.contains('mirroring')) projectFloor(floor,restingFloor);
  for(const el of wardrobe) el.setAttribute('aria-pressed',String(el.dataset.outfit===look));
  const next=wardrobe[(looks.indexOf(look)+1)%looks.length];
  const toggle=$('toggle-look');
  toggle.querySelector('img').src=next.querySelector('img').src;
  toggle.querySelector('span').textContent='换'+next.title;
  toggle.title='换'+next.title;
  toggle.setAttribute('aria-label',toggle.title);
  hero.setOutfit(look);
  pet.setOutfit(look);
  warmFollower();
  if (current && player) previewPending();
  else if (current) present(Number(scrub.value)-1);
  player?.setOutfit(look);
  updateFit();
  if (current) remember();
}
for(const el of wardrobe) el.addEventListener('click',()=>{
  turn.stop();
  if(el.dataset.outfit!==outfit)switchLook(el.dataset.outfit);
  else hero.play('arrow');
});
$('toggle-look').onclick=()=>switchLook(looks[(looks.indexOf(outfit)+1)%looks.length]);
// Render the resting desktop geometry, including the transparent margins of
// both canvases. During a long drag the crown sits directly below the tip.
function positionPair(){
  const {size,gap}=tuning;
  const held=current==='tug' || current==='land';
  const [hx,hy]=byId.arrow.hotspot;
  const {side,crown,drop}=followerOffsets(size,gap,held);
  const x=(held?crown:side)+hx, y=drop+hy;
  const pair=fitting.parentElement;
  pair.style.width=Math.max(32,x+size)-Math.min(0,x)+'px';
  pair.style.height=Math.max(32,y+size)+'px';
  pair.firstElementChild.style.left=Math.max(0,-x)+'px';
  fitting.style.left=Math.max(0,x)+'px';
  fitting.style.top=y+'px';
}
function updateFit() {
  if (current) studioLink();
  $('fit-url').hidden=true;
  shareStatus(false);
  root.style.setProperty('--pet-edge',tuning.size+'px');
  positionPair();
  $('current-size').textContent=$('fit-size').textContent=tuning.size+' px';
  for(const key of Object.keys(defaults)) {
    for(const button of all('#fit [data-'+key+']')){
      button.setAttribute('aria-pressed',String(Number(button.dataset[key])===tuning[key]));
    }
  }
}
for(const key of Object.keys(defaults)){
  for(const button of all('#fit [data-'+key+']')){
    if (deepLink.get(key)===button.dataset[key]) tuning[key]=Number(button.dataset[key]);
    button.onclick=()=>{tuning[key]=Number(button.dataset[key]);updateFit();remember();};
  }
}
$('fit-try').onclick=()=>{
  follow(!following);
  if (following && touch.matches) $('hero').scrollIntoView({block:'center'});
};
$('tune').onclick=()=>{
  if (byId[current].group!=='跟随') choose(lastChoice.follow);
};
window.addEventListener('hashchange',()=>{
  if (location.hash==='#fit' && $('fit').hidden) {
    choose(lastChoice.follow);
    $('fit').scrollIntoView({block:'start'});
  }
});
$('fit-reset').onclick=()=>{Object.assign(tuning,defaults);updateFit();remember();};
function trialLink(){
  // Never copy a local file path, an incoming query string or a fragment.
  const here=globalThis.location;
  const publicImage=document.querySelector('meta[property="og:image"]').getAttribute('content');
  const url=here?.protocol==='https:' && here.href
    ? new URL('./',here.href) : new URL('../',publicImage);
  url.searchParams.set('follow','1');
  url.searchParams.set('outfit',outfit);
  for (const key of Object.keys(defaults)) url.searchParams.set(key,String(tuning[key]));
  return url.href;
}
let shareTimer;
function shareStatus(copied,manual=false) {
  clearTimeout(shareTimer);
  const button=$('fit-share');
  button.querySelector('use').setAttribute('href',copied?'#check':'#chain');
  button.classList.toggle('copied',copied);
  button.querySelector('span').textContent=copied?'链接已复制':manual?'手动复制链接':'复制跟随链接';
  if (copied) shareTimer=setTimeout(()=>shareStatus(false),1800);
}
$('fit-share').onclick=async()=>{
  if (localPreview) return;
  const link=trialLink();
  let copied=false;
  try {
    await navigator.clipboard.writeText(link);
    copied=true;
  } catch { /* Some browsers block the clipboard for local files. */ }
  if ($('fit').hidden || trialLink()!==link)return;
  const field=$('fit-url');
  field.hidden=copied;
  shareStatus(copied,!copied);
  if (!copied) {
    field.value=link;
    field.focus();
    field.select();
  }
};
const recording=$('recording');
const video=recording.querySelector('video');
if (typeof IntersectionObserver!=='undefined') {
  const videos=new IntersectionObserver(([entry])=>{ if (!entry.isIntersecting) video.pause(); });
  videos.observe(video);
}
document.addEventListener('visibilitychange',()=>{ if (document.hidden) video.pause(); });

function download(name) {
  os=name;
  if (current) studioLink();
  for (const b of all('[data-os]')) b.setAttribute('aria-pressed',String(b.dataset.os===name));
  for (const group of all('[data-guide]')) group.hidden=group.dataset.guide!==name;
  const {extension,needs}=data[name];
  $('install-doc').textContent=name+' 详细图解 →';
  $('install-doc').href='guide-'+name+'.html';
  $('requirements').textContent=needs;
  const link=$('package-link'), label=link.querySelector('span');
  const file='Snowberry-Companion-'+name+'.'+extension;
  if (bundled) {
    link.href='../'+file;
    link.setAttribute('download',file);
    label.textContent=name+' 桌面包';
  } else if (localPreview) {
    link.href='#steps';
    label.textContent='看 '+name+' 用法';
  } else {
    link.href=dl+file;
    label.textContent='下载 '+name+' 版';
  }
}
let commandTimer;
$('copy-command').onclick=async()=>{
  const button=$('copy-command'), code=button.querySelector('code');
  try {
    await navigator.clipboard.writeText(code.textContent);
    $('command-status').textContent='命令已复制';
    button.querySelector('use').setAttribute('href','#check');
    clearTimeout(commandTimer);
    commandTimer=setTimeout(()=>{
      button.querySelector('use').setAttribute('href','#copy-icon');
      $('command-status').textContent='';
    },1800);
  } catch {
    // file:// previews and restrictive clipboard settings still allow selecting text.
    if (os!=='Linux')return;
    const range=document.createRange(), selection=window.getSelection();
    range.selectNodeContents(code);
    selection.removeAllRanges();
    selection.addRange(range);
    $('command-status').textContent='命令已选中，请手动复制';
  }
};
for (const b of all('[data-platform]')) b.onclick=e=>{
  // Keep real links for copy, long press and opening on another device.
  if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
  e.preventDefault();
  download(b.dataset.platform);
  remember(false,true);
  $('get').scrollIntoView({block:'start'});
  $('get').querySelector('[aria-pressed=true]').focus({preventScroll:true});
};
for (const b of all('[data-os]')) b.onclick=()=>{
  download(b.dataset.os);
  remember(false,true);
};

function studioLink(){
  const params=new URLSearchParams({outfit,clip:current||'arrow',os});
  const pixels=byId[current]?.points ? edge : (edge||makerEdge);
  if (pixels) params.set('px',pixels);
  if (!detailsPlaying && current) params.set('frame',scrub.value);
  if (rate!==1) params.set('rate',rate);
  includeFit(params);
  // Bring a previously inspected angle and export settings back to the
  // workshop. The workshop validates these against its own control values.
  for (const key of ['yaw','pitch','zoom','figure','glyph','fps','mac','pt']){
    const value=deepLink.get(key);
    if (value && /^-?\d{1,3}(?:\.\d{1,8})?$/.test(value)) params.set(key,value);
  }
  const tool=deepLink.get('tool');
  if (current===deepLink.get('clip') && byId[tool]?.points) params.set('tool',tool);
  const paper=deepLink.get('paper');
  if (['peach','night','milk'].includes(paper)) params.set('paper',paper);
  if (deepLink.get('clay')==='1') params.set('clay','1');
  const url='studio.html?'+params;
  $('atelier').href=url;
  $('custom').href=url+'#maker';
}

// The gallery and its settings share a single stage. Selecting a new
// category keeps the last action and the cursor's actual pixel size.
const field=$('field'), sample=$('sample'), scrub=$('scrub');
const detail=$('detail'), fitting=$('fit-pet');
const pad=n=>String(n).padStart(2,'0');
function frameLabel(frame,count,id) {
  if (current!==id) return;
  scrub.value=String(frame+1);
  scrub.setAttribute('aria-valuetext','第 '+(frame+1)+' 帧，共 '+count+' 帧');
  $('count').textContent=pad(frame+1)+' / '+pad(count);
  if (field.hidden) projectFloor($('gallery-floor'),byId[id].ground?.[frame]);
  if (!detailsPlaying) studioLink();
  if (byId[id].group==='跟随') {
    const ctx=fitting.getContext('2d');
    ctx.clearRect(0,0,fitting.width,fitting.height);
    ctx.drawImage(detail,0,0,fitting.width,fitting.height);
  }
}
function choose(id, keepAddress=false, startFrame=null) {
  // A paused comparison can go back and forth between categories
  // and individual clips. Restore the inspected pose until playback resumes.
  if (current && !detailsPlaying) {
    heldPoses.set(current, Number(scrub.value)-1);
    startFrame ??= heldPoses.get(id) ?? null;
  }
  const item=byId[id];
  const reaction=item.group==='跟随';
  const key=galleryOf(item);
  if (!subset?.includes(id)) {
    subset=clips.filter(c=>galleryOf(c)===key).map(c=>c.id);
    $('list').innerHTML=subset.map(k=>
      '<button class="tile" type="button" data-id="'+k+'"><span class="tile-art">'+
      (reaction?thumb(k):'<img width="42" height="42" alt="" src="media/tools/'+k+'.svg">')+
      '</span><span>'+byId[k].name+'</span></button>').join('');
    for (const el of all('[data-tab]')) el.setAttribute('aria-pressed',String(el.dataset.tab===key));
  }
  current=lastChoice[key]=id;
  studioLink();
  for (const el of all('.tile')) {
    const active=el.dataset.id===id;
    el.setAttribute('aria-pressed',String(active));
    el.tabIndex=active?0:-1;
  }
  $('resolution').hidden=reaction;
  $('fit').hidden=!reaction;
  if(reaction) positionPair();
  $('now').textContent=item.action;
  present(startFrame);
  if (!keepAddress) remember(true);
}

// Read literal pixels decoded from the Windows package. Hide the system
// cursor inside the two-tone field only after the first successful paint.
function centerSample(){
  sample.style.left=sample.style.top='50%';
  sample.style.transform='';
  $('hit').hidden=true;
}
// The thumbnail sheet is already used for the action buttons. Keep the
// matching still in place until the first frame arrives, even on a cold link.
// Never show an approximate image inside the actual-size hotspot tester.
function previewPending(){
  $('stage').setAttribute('aria-busy','true');
  field.classList.remove('loaded');
  $('hit').hidden=true;
  if (!field.hidden) return;
  const item=byId[current];
  projectFloor($('gallery-floor'),item.ground[item.still]);
  for (const canvas of [detail,fitting]){
    canvas.getContext('2d').clearRect(0,0,canvas.width,canvas.height);
    canvas.style.backgroundPosition=thumbPosition(current);
    canvas.classList.add('thumb');
  }
}
function previewReady(id){
  if(id!==current)return;
  $('stage').setAttribute('aria-busy','false');
  if (!field.hidden) field.classList.add('loaded');
  detail.classList.remove('thumb');
  fitting.classList.remove('thumb');
}
function present(startFrame=null) {
  const item=byId[current], cursor=item.group!=='跟随';
  const px=cursor?edge:0;
  // Set the representative frame before decoding, so copying the address
  // of a newly selected, paused action reopens the exact pose on screen.
  const oldFrame=startFrame ?? (player?.current===current?Number(scrub.value)-1:
    detailsPlaying?null:item.still);
  player?.destroy();
  $('note').textContent='';
  field.hidden=!px;
  previewPending();
  $('tool').hidden=!cursor || !!px;
  if (!$('tool').hidden) $('tool').src='media/tools/'+current+'.svg';
  $('stage').classList.toggle('combined',cursor);
  $('stage').classList.toggle('native',!!px);
  $('gesture').textContent=px?'点按试用':gestures[current] || item.name;
  $('cue').textContent=px?'在双色背景上移动，点一下看实际落点。':item.cue;
  for (const b of all('[data-edge]')) b.setAttribute('aria-pressed',String(Number(b.dataset.edge)===px));
  if (px) {
    centerSample();
    sample.width=sample.height=px;
  }
  scrub.max=String(item.frames);
  scrub.value=String((oldFrame??0)+1);
  $('count').textContent=pad(Number(scrub.value))+' / '+pad(item.frames);
  const render=px?(look,id)=>({...byId[id],src:'media/'+look+'/native/'+id+'-'+px+'.webp'+mediaQuery}):src;
  const target=px?sample:detail;
  player=createMascot(target,{outfit,source:render,initial:current,autoIdle:false,
    enabled:detailsPlaying, onFrame:frameLabel,
    onChange:previewReady,
    onError:()=>{
      if(px){edge=0;present();remember();}
      else {
        // Never substitute the idle clip under another action's name.
        // Keep the still and preserve the chosen frame for a retry.
        player.destroy();
        player=null;
        playDetail(false);
        $('stage').setAttribute('aria-busy','false');
      }
      fail();
    },
  });
  player.play(current,{loop:true});
  player.setRate(rate);
  if (oldFrame!=null) player.seek(oldFrame);
  playDetail(detailsPlaying);
}
for (const b of all('[data-edge]')) b.onclick=()=>{
  if(edge===Number(b.dataset.edge))return;
  edge=Number(b.dataset.edge);
  present();
  remember(true);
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
field.onpointercancel=centerSample;
field.onpointerleave=e=>{
  // Touch synthesizes pointerleave immediately after a tap. Retain the
  // preview and its short flash so the landing point stays readable.
  if (e.pointerType!=='touch') centerSample();
};
function playDetail(on) {
  detailsPlaying=on;
  if (on) heldPoses.clear();
  if (on && !player && current) return present(Number(scrub.value)-1);
  player?.enable(on);
  $('toggle-clip').innerHTML=icon(on?'pause':'play');
  $('toggle-clip').setAttribute('aria-label',on?'暂停动作':'播放动作');
  studioLink();
}
scrub.oninput=()=>{
  playDetail(false);
  if (!player) return present(Number(scrub.value)-1);
  player.seek(Number(scrub.value)-1);
};
scrub.onchange=()=>remember(true);
function rateLabel(){
  $('rate').textContent=rate+'×';
  $('rate').setAttribute('aria-label','当前 '+rate+' 倍速，切换播放速度');
}
$('rate').onclick=()=>{
  rate=rate===1 ? .5 : rate===.5 ? 1.5 : 1;
  player?.setRate(rate);
  rateLabel();
  studioLink();
  remember(true);
};
function next(dir) {
  choose(subset[(subset.indexOf(current)+dir+subset.length)%subset.length]);
}
$('previous').onclick=()=>next(-1);
$('next').onclick=()=>next(1);
// The gallery is outside the follower's gesture surface, so one-finger
// swipes here still work during a trial. Leave the hotspot tester alone.
const stage=$('stage');
let swipe;
stage.onpointerdown=e=>{
  swipe=null;
  if (e.pointerType!=='touch' || !e.isPrimary || !field.hidden ||
      e.target.closest('button')) return;
  swipe={x:e.clientX,y:e.clientY,id:e.pointerId,clip:current};
};
stage.onpointercancel=()=>{swipe=null;};
stage.onpointerup=e=>{
  const start=swipe;
  swipe=null;
  if (!start || start.id!==e.pointerId || start.clip!==current || !field.hidden) return;
  const dx=e.clientX-start.x, dy=e.clientY-start.y;
  if (Math.abs(dx)>=Math.max(38,stage.clientWidth*.13,Math.abs(dy)*1.65)) next(dx<0?1:-1);
};
$('toggle-clip').onclick=()=>{ playDetail(!detailsPlaying);remember(true); };
$('list').onclick=e=>{
  const b=e.target.closest('button');
  if (b) {
    choose(b.dataset.id);
    // The preview stays visible on phones. On short screens bring just it
    // back into view when the entire stage is above the current viewport.
    if ($('stage').getBoundingClientRect().bottom<48) $('actions').scrollIntoView({block:'start'});
  }
};
for (const b of all('[data-tab]')) b.onclick=()=>choose(lastChoice[b.dataset.tab]);
$('list').addEventListener('keydown',e=>{
  if (e.key==='Home') choose(subset[0]);
  else if (e.key==='End') choose(subset.at(-1));
  else if (e.key==='ArrowLeft' || e.key==='ArrowRight') next(e.key==='ArrowRight'?1:-1);
  else if (e.key==='ArrowUp' || e.key==='ArrowDown') {
    // Use the actual column, including an incomplete last row. Estimating
    // a stride from button width also counts the gaps between grid cells.
    const active=$('list').querySelector('[aria-pressed=true]');
    const column=all('.tile').filter(el=>el.offsetLeft===active.offsetLeft);
    const row=column.indexOf(active)+(e.key==='ArrowDown'?1:-1);
    choose(column[(row+column.length)%column.length].dataset.id);
  }
  else return;
  e.preventDefault();
  const selected=$('list').querySelector('[aria-pressed=true]');
  selected.focus({preventScroll:true});
  selected.scrollIntoView({block:'nearest'});
});

// On a phone the preview sticks only while browsing the action tiles. Its
// actual height also reserves the upper part of the screen for keyboard focus.
if (typeof ResizeObserver!=='undefined') {
  const syncHeight=new ResizeObserver(([entry])=>{
    $('list').style.setProperty('--preview-height',(entry.target.offsetHeight+5)+'px');
  });
  syncHeight.observe(document.querySelector('.selected'));
}

switchLook(outfit);
download(os);
playback();
const requestedClip=deepLink.get('clip');
const wantsFit=globalThis.location?.hash==='#fit';
const usableClip=Object.hasOwn(byId,requestedClip) && (!wantsFit || byId[requestedClip].group==='跟随');
const firstClip=usableClip?requestedClip:lastChoice.follow;
// Human-facing frame numbers start at 1, including links back from the studio.
const frameNumber=Number(deepLink.get('frame'));
const restore=usableClip && Number.isInteger(frameNumber) && frameNumber>=1 && frameNumber<=byId[firstClip].frames;
if (restore) detailsPlaying=false;
rateLabel();
if (byId[firstClip].points) edge=makerEdge;
choose(firstClip,!(wantsFit && requestedClip && !usableClip),restore?frameNumber-1:null);
if (deepLink.get('follow')==='1' && animated) follow(true);
else if (usableClip && !globalThis.location?.hash) {
  $('actions').scrollIntoView({block:'start'});
}
