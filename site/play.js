// Sample only the new gestures. All poses and thumbnails live in this file.
const $=id=>document.getElementById(id);
const app=window.Snowberry, poses=app.reactions.slice(16);
const prefs=matchMedia('(prefers-reduced-motion: reduce)');
const stage=$('stage'), figure=$('figure'), ink=$('ink'), ctx=ink.getContext('2d');
const toggle=$('toggle'), advance=$('advance'), range=$('seek'), speed=$('speed');
const looks=[...document.querySelectorAll('[data-look]')];
const num=i=>String(i).padStart(2,'0');
const tile=i=>[(i%4)*100/3,Math.floor(i/4)*100/3].map(x=>x+'%').join(' ');
const cards=poses.map((p,i)=>{
  const button=document.createElement('button');
  button.dataset.pose=p.id;
  button.title=p.action;
  const icon=document.createElement('i');
  icon.setAttribute('aria-hidden','true');
  icon.style.setProperty('--position',tile(i));
  button.append(icon,p.name);
  button.onclick=()=>choose(i,true);
  $('poses').append(button);
  return button;
});
const turns=[0,-Math.PI/3,-Math.PI/2,-Math.PI,-Math.PI*1.5,-Math.PI*5/3];
let index=0, playing=!prefs.matches, auto=playing, frame=0, rate=1, turn=0;
let camera=0, target=0, last=0, tickId, loaded=false, epoch=0, folder;
let mesh, view, lost=false, currentRoot, labelTimer, repeatTimer;
advance.setAttribute('aria-pressed',auto);
function run(){
  if(!tickId && !document.hidden && loaded && !lost) tickId=requestAnimationFrame(step);
}
function controls(){
  toggle.setAttribute('aria-label',playing?'暂停':'播放');
  toggle.querySelector('use').setAttribute('href',playing?'#pause':'#play');
  advance.setAttribute('aria-pressed',auto);
  advance.title=auto?'停止连播，循环当前表情':'依次播放 16 个表情';
}
function highlight(){
  const {id,action,name,frames}=poses[index];
  stage.dataset.pose=id;
  $('number').textContent=num(index+1);
  $('title').textContent=name;
  figure.setAttribute('aria-label',action);
  $('still').setAttribute('aria-label',action);
  $('still').style.setProperty('--position',tile(index));
  cards.forEach((c,i)=>c.setAttribute('aria-pressed',i===index));
  range.max=frames-1;
  controls();
}
function choose(i,replay){
  index=(i+poses.length)%poses.length;
  if(replay) {
    playing=true;
    last=0;
  }
  frame=0;
  highlight();
  run();
  if(!loaded && $('still').hidden===false) showAlbum();
}
function paint(){
  const pose=poses[index];
  const f=Math.min(frame,pose.frames-1);
  range.value=Math.floor(f);
  range.style.setProperty('--t',(100*f/(pose.frames-1))+'%');
  $('count').textContent=num(Math.floor(f)+1)+' / '+num(pose.frames);
  range.setAttribute('aria-valuetext','第 '+(Math.floor(f)+1)+' 帧，共 '+pose.frames+' 帧');
  view.draw(pose.id,f,camera,.072,1);
  const h=Math.max(0,currentRoot?.translation[2] || 0);
  $('shadow').style.transform='scale('+(1-h*.46)+')';
  $('shadow').style.opacity=Math.max(.38,1-h*1.14);
}
function step(now){
  tickId=0;
  if(lost || !loaded || document.hidden)return;
  const delta=last?Math.min(.1,Math.max(0,(now-last)/1000)):0;
  last=now;
  if(playing) {
    frame+=delta*20*rate;
    // Leave a short natural hold on the neutral last frame of each shot.
    const end=poses[index].frames+4;
    if(frame>=end) {
      frame-=end;
      if(auto) {
        index=(index+1)%poses.length;
        highlight();
      }
    }
  }
  if(Math.abs(target-camera)<.001 || prefs.matches)camera=target;
  else camera+=(target-camera)*(1-Math.exp(-delta*13));
  if(camera===target && turn===0)target=camera=0;
  paint();
  if(playing || camera!==target)run();
  else last=0;
}
function pause(){
  playing=false;
  controls();
  last=0;
}
function showAlbum(){
  $('still').hidden=false;
  figure.hidden=true;
  $('notice').hidden=true;
  $('turn').hidden=true;
  document.querySelector('.scrub').hidden=true;
  document.querySelector('.hint').textContent='当前显示动作选帧。用支持 WebGL 2 的浏览器看动画。';
  clearTimeout(repeatTimer);
  if(playing&&auto&&!document.hidden) repeatTimer=setTimeout(()=>choose(index+1,false),3000);
}
async function dress(look){
  const id=++epoch;
  loaded=false;
  folder=look;
  stage.dataset.ready='no';
  stage.dataset.look=look;
  clearTimeout(repeatTimer);
  document.body.style.setProperty('--album','url("'+app.albums[look]+'")');
  for(const b of looks)b.setAttribute('aria-pressed',b.dataset.look===look);
  if (!view || !window.DecompressionStream || lost) {
    stage.dataset.ready='album';
    return showAlbum();
  }
  try {
    const data=await app.geometry.load(look);
    if (id!==epoch || lost)return;
    view.upload(data);
    mesh=data;
    currentRoot=mesh.order.find(n=>n.name==='雪美 · Flurry');
    loaded=true;
    last=0;
    $('notice').hidden=true;
    $('still').hidden=true;
    $('turn').hidden=false;
    figure.hidden=false;
    document.querySelector('.scrub').hidden=false;
    document.querySelector('.hint').innerHTML='试试在草地上晃两下，或画 <b>♡</b><b>○</b><b>Z</b>';
    paint();
    stage.dataset.ready='yes';
    run();
  } catch(e) {
    if(id!==epoch)return;
    console.error(e);
    loaded=false;
    stage.dataset.ready='album';
    showAlbum();
  }
}
toggle.onclick=()=>{
  if(playing)pause();
  else {
    if(frame>=poses[index].frames-1)frame=0;
    last=0;
    playing=true;
    controls();
    run();
  }
};
advance.onclick=()=>{
  auto=!auto;
  if(auto && !playing) {playing=true;last=0;run();}
  controls();
  if(!loaded)showAlbum();
};
speed.onclick=()=>{
  rate=rate===1 ? .5 : rate===.5 ? 1.5 : 1;
  speed.textContent=rate+'×';
  speed.setAttribute('aria-label','播放速度 '+rate+' 倍');
};
range.oninput=()=>{
  pause();
  frame=Number(range.value);
  run();
};
$('turn').onclick=()=>{
  turn=(turn+1)%turns.length;
  target=turn?turns[turn]:-2*Math.PI;
  run();
};
for (const b of looks)b.onclick=()=>dress(b.dataset.look);
$('poses').onkeydown=e=>{
  const i=cards.indexOf(e.target);
  const delta={ArrowLeft:-1,ArrowRight:1,ArrowUp:-4,ArrowDown:4}[e.key];
  if(i<0||!delta)return;
  e.preventDefault();
  cards[(i+delta+cards.length)%cards.length].focus();
};
prefs.onchange=()=>{if(prefs.matches){auto=false;pause();clearTimeout(repeatTimer);run();}};
figure.addEventListener('webglcontextlost',e=>{
  e.preventDefault();
  lost=true;
  loaded=false;
  stage.dataset.ready='album';
  showAlbum();
});
figure.addEventListener('webglcontextrestored',()=>{
  lost=false;
  view=app.geometry.viewer(figure);
  dress(folder);
});

// Show the user's line on the meadow, then discard it. Each new deliberate
// stroke can be tried immediately here. Desktop gestures have a cooldown.
let stroke=gestureDetector(), lastPoint=null, settleTimer, fading, owner;
function resetInk(){
  clearTimeout(settleTimer);
  clearTimeout(fading);
  stroke=gestureDetector();
  lastPoint=owner=null;
  ctx.clearRect(0,0,ink.width,ink.height);
}
function resize(){
  const dpr=Math.min(2,window.devicePixelRatio||1);
  const w=stage.clientWidth,h=stage.clientHeight;
  ink.width=Math.round(w*dpr);
  ink.height=Math.round(h*dpr);
  ctx.setTransform(dpr,0,0,dpr,0,0);
  const side=Math.max(256,Math.min(1024,Math.round(.92*h*dpr)));
  if(!figure.hidden && figure.width!==side) {
    figure.width=figure.height=side;
    run();
  }
  resetInk();
}
function settle(){
  if(!lastPoint)return;
  const name=stroke.stop(lastPoint.time+138);
  const targetIndex=poses.findIndex(p=>p.id===name);
  if(targetIndex>=0) {
    choose(targetIndex,true);
    clearTimeout(labelTimer);
    $('result').textContent=poses[index].action;
    $('result').hidden=false;
    labelTimer=setTimeout(()=>$('result').hidden=true,1050);
  }
  lastPoint=owner=null;
  stroke=gestureDetector();
  fading=setTimeout(resetInk,380);
}
function trace(e){
  const rect=stage.getBoundingClientRect();
  const point={x:e.clientX-rect.left,y:e.clientY-rect.top,time:e.timeStamp};
  if(!lastPoint||point.time-lastPoint.time>250||e.pointerId!==owner) {
    resetInk();
    owner=e.pointerId;
  } else {
    const dx=point.x-lastPoint.x,dy=point.y-lastPoint.y;
    if(!dx&&!dy)return;
    stroke.move(dx,dy,point.time);
    // The path is visual feedback, stored only in the overlay canvas.
    ctx.beginPath();
    ctx.moveTo(lastPoint.x,lastPoint.y);
    ctx.lineTo(point.x,point.y);
    ctx.lineCap='round';
    ctx.lineWidth=6;
    ctx.strokeStyle='#fff9e9';
    ctx.stroke();
    ctx.lineWidth=3;
    ctx.strokeStyle='#df5067';
    ctx.stroke();
  }
  lastPoint=point;
  clearTimeout(settleTimer);
  settleTimer=setTimeout(settle,141);
}
stage.onpointerdown=e=>{
  if(e.target.closest('button') || !e.isPrimary || e.button!==0)return;
  stage.setPointerCapture(e.pointerId);
  resetInk();
  trace(e);
};
stage.onpointermove=e=>{
  if(e.target.closest('button') || !e.isPrimary || e.buttons>1)return;
  const pts=e.getCoalescedEvents?.();
  if(pts?.length)for(const sample of pts)trace(sample);
  else trace(e);
};
stage.onpointerup=()=>{if(lastPoint)settle();};
stage.onpointercancel=resetInk;
stage.onpointerleave=e=>{if(e.pointerType==='mouse'&&lastPoint)settle();};
document.addEventListener('visibilitychange',()=>{
  resetInk();
  last=0;
  clearTimeout(repeatTimer);
  if(!document.hidden) {
    if(loaded)run();
    else if(stage.dataset.ready==='album')showAlbum();
  }
});
new ResizeObserver(resize).observe(stage);
window.addEventListener('resize',resize);
index=0;
frame=prefs.matches?11:0;
highlight();
resize();
if(window.WebGL2RenderingContext) {
  try {view=app.geometry.viewer(figure);} catch(e) {view=null;}
}
dress(app.outfits[0]);
