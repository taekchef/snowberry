// Two independent renderers receive the same pointer and time samples.
// The 3.2 compatibility path uses its original discrete, reflected poses.
const $=id=>document.getElementById(id);
const app=window.Snowberry, prior=window.baseline;
const scene=$('stage'), g=scene.getContext('2d',{alpha:false});
const old=document.createElement('canvas'), fresh=document.createElement('canvas');
const buffer=document.createElement('canvas'), field=buffer.getContext('2d');
const berry=new Image();
berry.src=app.arrow;
const portraitPixels=672;
old.width=old.height=fresh.width=fresh.height=portraitPixels;
buffer.width=1280; buffer.height=720;
const names=new Map([...app.states,...app.reactions].map(a=>[a.id,a]));
const demo=[
  [1.05,'arrow','你好呀'],[2.48,'walk','小碎步'],[3.35,'run','加速'],
  [4.35,'run','转个身'],[5.38,'run','冲刺'],[6.08,'brake','刹车'],
  [7.91,'arrow','歇口气'],[8.64,'climb','斜着向上'],[9.26,'rise','抬头'],
  [9.99,'glide','滑下来'],[10.65,'dive','俯身'],[11.45,'land','轻轻落地'],
  [13.88,'tug','拎起来晃晃'],[14.68,'land','松手'],[15.78,'joy','送你一颗心'],
  [18.18,'shiver','冷得发抖'],[20.18,'love','飞吻']
];
const duration=demo[demo.length-1][0];
const ctx=$('tiny').getContext('2d');
const previousLabel=prior.version;
const portraitTip=$('tip').textContent;
const portraitLabel=$('area').getAttribute('aria-label');
const angleButtons=document.querySelectorAll('#angles [data-angle]');
let oldView,view,model,before,player,oldPlayer,lastKey,mode='face',time=0,last=0,playing=false;
const isPortrait=()=>mode==='face'||mode==='clay';
const normalPitch=.043, radians=Math.PI/180;
let pitch=normalPitch,explicitYaw=0,shownAngle=0,portraitPose='';
let layers;
// Matching head attitudes for the two reference frames. The neck stays
// attached to the same pivot when the body rotates under the camera.
const studies={
  oblique:{yaw:45,tilt:7,head:[42.82,5.81,2.76]},
  bow:{yaw:14,tilt:20,head:[16.78,23.93,-4.07],startled:true}
};
function studyLayer(scene,{yaw,tilt,head,startled}) {
  const map=new Map(scene.order.map(n=>[n.name,n]));
  const joint=name=>map.get('CTRL · '+name);
  const skull=joint('head');
  if(!skull)return;
  function axisRotation(i,degrees) {
    const a=degrees*radians/2;
    const q=[0,0,0,Math.cos(a)];
    q[i]=Math.sin(a);
    return q;
  }
  function product([x,y,z,w],[a,b,c,d]) {
    return [w*a+x*d+y*c-z*b,w*b-x*c+y*d+z*a,w*c+x*b-y*a+z*d,w*d-x*a-y*b-z*c];
  }
  const [pan,nod,roll]=head;
  const q=[axisRotation(2,-yaw),axisRotation(0,-tilt),axisRotation(1,roll),
           axisRotation(0,nod),axisRotation(2,pan)].reduce(product);
  // A cached outfit can still carry the preceding animation's joint values.
  const [x,y,z,w]=q,h=scene.doc.nodes.find(n=>n.name===skull.name).translation[2];
  const pivot=[2*h*(x*z+w*y),2*h*(y*z-w*x),h*(1-2*(x*x+y*y))];
  const changes=[];
  if(startled){
    for(const [from,to] of [['open eye','startled eye'],['open eye.001','startled eye.001'],['smile','gasp']]){
      const a=joint(from),b=joint(to);
      if(a&&b)changes.push([a,b]);
    }
  }
  const hide=[.00001,.00001,.00001],show=[1,1,1];
  return ()=>{
    skull.rotation=q;
    skull.translation=pivot;
    for(const [a,b] of changes){a.scale=hide;b.scale=show;}
  };
}
let frozen=false,ready=false,speed=1,epoch=0,phase=0,clip,poseTime=0,firstRight=false;
let request;
const easing=t=>.5-.5*Math.cos(Math.PI*clamp(t,0,1));
function pill(c,x,y,w,h,fill,r=h/2) {
  c.fillStyle=fill;
  c.beginPath();
  c.roundRect(x,y,w,h,r);
  c.fill();
}
function oval(c,x,y,w,h,color,angle=0) {
  c.beginPath();
  c.ellipse(x,y,w,h,angle,0,2*Math.PI);
  c.fillStyle=color;
  c.fill();
}
function flower(c,x,y,r,tint) {
  for(let i=0;i<5;i++) {
    const a=i*2*Math.PI/5-.96;
    oval(c,x+r*.57*Math.cos(a),y+r*.57*Math.sin(a),r*.57,r*.405,tint,a);
  }
  oval(c,x,y,r*.38,r*.38,'#ffbd4e');
}
function background() {
  const c=field;
  const sky=c.createLinearGradient(0,0,0,480);
  sky.addColorStop(0,'#a0e2e9');
  sky.addColorStop(.69,'#e2f7e9');
  sky.addColorStop(1,'#fff6ce');
  c.fillStyle=sky;c.fillRect(0,0,1280,720);
  for(const [x,y,s] of [[-24,206,1.3],[1130,132,1.4],[609,158,.64],[203,147,.5],[870,241,.43]]) {
    c.save();c.translate(x,y);c.scale(s,s);
    c.fillStyle='#fffef49e';c.beginPath();c.moveTo(-42,0);
    c.bezierCurveTo(-49,-9,-37,-23,-20,-21);
    c.bezierCurveTo(-18,-58,44,-61,46,-24);
    c.bezierCurveTo(73,-32,90,-11,86,0);
    c.closePath();c.fill();c.restore();
  }
  for(let i=-1;i<8;i++){
    const x=i*206+36,h=140+64*Math.sin(1.97*i+3);
    oval(c,x,508,220,h,'#a3dfc2');
    oval(c,x+85,514,224,h*.68,'#8dd9ac');
  }
  const grass=c.createLinearGradient(0,440,0,720);
  grass.addColorStop(0,'#b6e29a');grass.addColorStop(.36,'#daec9e');
  grass.addColorStop(1,'#b7df85');c.fillStyle=grass;c.fillRect(0,439,1280,285);
  for(let i=-1;i<25;i++){
    const x=i*54+26;
    oval(c,x,438,45,25+13*Math.sin(i),'#96ce82');
  }
  for(const x of [-144,1074]){
    for(const y of [421,456]) pill(c,x,y,356,14,'#f8dfa7',2);
    for(let j=0;j<6;j++){
      const q=x+j*69;
      pill(c,q,399,30,84,'#eabc80',10);pill(c,q+2,399,27,80,'#fff2c5',10);
      oval(c,q+15,426,3,3,'#d9946d');
    }
  }
  for(let j=0;j<3;j++) {
    oval(c,640,551+j*6,740-j*11,87,'#e9d7a1');
  }
  oval(c,640,552,760,92,'#ffe7bc');
  for(let k=0;k<145;k++){
    const x=(k*993.47)%1280,y=486+((k*583.18)%247);
    if(y>505&&y<640)continue;
    const r=1.4+(k*13%9);
    oval(c,x,y,r,r*.41,k%2?'#f6f8c19a':'#99ca7190',.32*Math.sin(x));
  }
  for(const side of [-1,1]) {
    c.save();c.translate(side<0?0:1280,0);c.scale(-side,1);
    for(const [x,y,r] of [[9,666,69],[76,708,61],[151,733,57],[231,746,45]]) {
      oval(c,x,y,r*1.24,r,'#67b981'); oval(c,x-10,y-9,r,r*.89,'#8dd583');
    }
    for(const [x,y,r] of [[33,630,23],[67,671,16],[132,690,18],[193,673,10],[71,495,9],[123,506,6]]) {
      oval(c,x-6,y+12,13,6,'#63b16a',.68);
      oval(c,x+8,y+11,13,6,'#63b16a',-.68);
      flower(c,x,y,r,r===16?'#ff9a9d':'#fffef2');
    }
    c.restore();
  }
}
function lettering(c,text,x,y,size,color) {
  c.font='800 '+size+'px "PingFang SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif';
  c.fillStyle=color;c.textAlign='center';c.textBaseline='middle';c.fillText(text,x,y);
}
function caption(text) {
  pill(g,640-125,32,250,60,'#6287832b');
  pill(g,640-125,28,250,60,'#fffdf4');
  lettering(g,text,640,56,30,'#543a34');
  for(const [x,tag,ink] of [[328,previousLabel,'#715552'],[952,app.version,'#c93857']]) {
    pill(g,x-84,620,168,54,'#71995438');
    pill(g,x-84,616,168,54,'#fffdf5');
    lettering(g,tag,x,640,29,ink);
  }
}
function traceAt(t) {
  const i=demo.findIndex(([end])=>t<end);
  const [,id,tag]=demo[i];
  const age=t-(i?demo[i-1][0]:0);
  let vx=0,vy=0,right=false;
  if(id==='walk')vx=-(96+355*easing(age/1.44));
  if(id==='run')vx=i===2?-920-805*easing(age/.56):i===3?1620:-1820;
  if(id==='climb') {vx=610;vy=-670;}
  if(id==='glide') {vx=-650;vy=540;}
  if(id==='rise')vy=-660;
  if(id==='dive')vy=790;
  if(id==='tug') {vx=910*Math.cos(age*5.9);vy=710*Math.sin(age*4.9);}
  right=vx>0;
  return {id,tag,age,vx,vy,right};
}
function shadow(x,y,jump) {
  g.save();
  g.translate(x,y);g.scale(1-.35*jump,.17);
  const grad=g.createRadialGradient(0,0,0,0,0,135);
  grad.addColorStop(0,'#89573354');grad.addColorStop(.52,'#89573329');grad.addColorStop(1,'#af915200');
  g.fillStyle=grad;g.fillRect(-135,-135,270,270);g.restore();
}
function portrait(canvas,x,yaw) {
  // Leave room for the near ear and chin at the extremes of pitch.
  pill(g,x-248,105,496,496,'#59786335',84);
  pill(g,x-248,98,496,496,'#fffef2',84);
  g.save();
  g.beginPath();g.roundRect(x-241,105,482,482,77);g.clip();
  const paper=g.createLinearGradient(0,103,0,583);
  paper.addColorStop(0,'#c1e7e2');paper.addColorStop(1,'#fff1cd');
  g.fillStyle=paper;g.fillRect(x-242,104,484,484);
  g.drawImage(canvas,x-346-8*Math.sin(yaw),81,692,692);
  g.restore();
}
function render(t,dt,action) {
  const face=isPortrait();
  // Keep the close-up crisp without supersampling both smaller action views.
  const size=face?portraitPixels:448;
  if(old.width!==size){
    old.width=old.height=fresh.width=fresh.height=size;
    lastKey=null;
  }
  // Integrate from the last chosen angle, including after a drag or a
  // mode change. One full orbit in 12 seconds, with no jump at the seam.
  if(face && playing)explicitYaw=(explicitYaw-30*radians*dt)%(2*Math.PI);
  shownAngle=explicitYaw;
  const a=action||traceAt(t%duration), id=a.id;
  const changed=id!==clip;
  if(changed) {
    if(!(stride(clip)&&stride(id)))phase=0;
    firstRight=a.right;
    poseTime=0;
    clip=id;
  } else poseTime+=dt;
  const n=names.get(id).frames;
  const s=Math.hypot(a.vx,a.vy);
  const tempo=stride(id)?(id==='run' ? .90+.36*clamp((s-445)/1205,0,1):.78+.42*clamp((s-45)/515,0,1)):1;
  phase=(phase+dt*20*tempo/n)%1;
  const f=face?0:phase*n;
  const right=mirrored.has(id)&&a.right;
  let oldFrame=Math.floor(f);
  if (id==='tug' && firstRight!==right) oldFrame=(oldFrame+n/2)%n;
  const oldKey=id+oldFrame;
  let info;
  if(face) {
    const pair=layers[portraitPose];
    oldView.draw('',0,shownAngle,pitch,1.12,mode==='clay',pair?.[0]);
    view.draw('',0,shownAngle,pitch,1.12,mode==='clay',pair?.[1]);
    lastKey=null;
  } else {
    const input={id,frame:f,right,dt,vx:a.vx,vy:a.vy};
    if(oldPlayer)oldPlayer.draw(oldView,input);
    else if(oldKey!==lastKey) {
      oldView.draw(id,oldFrame,0,.069,1,false);
      lastKey=oldKey;
    }
    info=player.draw(view,input);
  }
  g.drawImage(buffer,0,0);
  if(face) {
    // Show the camera bearing so a dragged view can be revisited.
    const degrees=Math.round(Math.acos(Math.cos(shownAngle))/radians);
    const label=mode==='clay'?'灰模':portraitPose==='bow'?'低头':'视角';
    caption(label+'  '+degrees+'°');
  } else caption(a.tag);
  for (const [x,c,m] of [[328,old,!oldPlayer&&right],[952,fresh,false]]) {
    if(face) {portrait(c,x,shownAngle);continue;}
    const pivot=(c===old?before:model).order[1];
    shadow(x,569,pivot.translation[2]);
    (c===fresh?player:oldPlayer)?.trail(g,x-247,109,494);
    g.save();g.translate(x,0);if(m)g.scale(-1,1);
    g.drawImage(c,-247,109,494,494);g.restore();
    if (stride(id) || id==='tug') {
      const px=id==='tug'?x-6+limitX(a.vx)*62:x+limitX(a.vx)*164;
      const py=id==='tug'?79+14*limitX(a.vy):133+limitX(a.vy)*69;
      g.drawImage(berry,px-39,py-24,104,104);
    }
  }
  if(mode==='follow' && pointer.active) {
    ctx.clearRect(0,0,168,168);player.trail(ctx,0,0,168);ctx.drawImage(fresh,0,0,168,168);
    $('tiny').style.visibility='visible';
  }
  return info;
}
function limitX(v){return clamp(v/645,-1,1);}
const listen=(el,type,fn)=>el.addEventListener(type,fn,{passive:true});
const pointer=pointerDriver($('tiny'),$('area'),listen,()=>mode==='follow'&&ready,()=>{},()=>{}, {});
function tick(now) {
  request=0;
  if(!ready||frozen||document.hidden)return;
  const actual=last?Math.min(.1,(now-last)/1000):0;
  last=now;
  const dt=actual*(mode==='follow'?1:speed);
  let action;
  if(mode==='follow') {
    const id=pointer.active ? (pointer.step(now,actual)||pointer.idle(now)) : 'arrow';
    if(clip===id && poseTime>=names.get(id).frames/20)pointer.finish(id);
    action={id,tag:names.get(id).action,vx:pointer.vx,vy:pointer.vy,right:pointer.right};
  }
  render(time,dt,action);
  if(playing||mode==='follow') {
    time+=dt;
    request=requestAnimationFrame(tick);
  }
}
function loop() {
  if (request)cancelAnimationFrame(request);
  last=0;request=requestAnimationFrame(tick);
}
function markAngle() {
  const degrees=Math.acos(Math.cos(explicitYaw))/radians;
  for(const b of angleButtons){
    const pose=b.dataset.pose||'';
    const study=studies[pose];
    const matched=study ? Math.cos(explicitYaw-study.yaw*radians)>Math.cos(.001) :
                          Math.abs(+b.dataset.angle-degrees)<.1;
    const active=!playing && portraitPose===pose && matched &&
                 Math.abs(pitch-(study?study.tilt*radians:normalPitch))<.001;
    if(b.getAttribute('aria-pressed')!==String(active))b.setAttribute('aria-pressed',active);
  }
}
function restart(resetView=true) {
  time=phase=poseTime=0;
  if(resetView){pitch=normalPitch;explicitYaw=0;portraitPose='';}
  markAngle();
  lastKey=clip=null;
  player?.reset();oldPlayer?.reset();loop();
}
function error(e) {
  ready=false;
  $('loading').hidden=false;
  $('loading').textContent='请用支持 WebGL 2 的新版 Safari、Chrome 或 Edge 打开。';
  console.error(e);
}
async function dress(name) {
  const current=++epoch;
  ready=false;
  $('loading').hidden=false;
  for(const b of $('looks').children)b.setAttribute('aria-pressed',name===b.dataset.look);
  await berry.decode();
  background();
  const [prev,next]=await Promise.all([prior.geometry.load(name),app.geometry.load(name)]);
  if (current!==epoch)return;
  before=prev;model=next;
  oldView??=prior.geometry.viewer(old);
  view??=app.geometry.viewer(fresh);
  oldView.upload(before);view.upload(model);
  layers=Object.fromEntries(Object.entries(studies).map(([name,study])=>
    [name,[before,model].map(s=>studyLayer(s,study))]));
  player=app.motionPlayer(model);oldPlayer=prior.motionPlayer?.(before);ready=true;
  $('loading').hidden=true;restart(false);
}
function setMode(next) {
  if(next===mode)return;
  const portraitBefore=isPortrait();
  pointer.hide();mode=next;
  for(const b of document.querySelectorAll('[data-mode]'))b.setAttribute('aria-pressed',b.dataset.mode===mode);
  $('area').classList.toggle('follow',mode==='follow');
  $('tip').textContent=mode==='reel'?'同一条轨迹，左边是 '+previousLabel+'，右边是 '+app.version+'。':
    mode==='follow'?'在草地上移动、按住拖动，再松开。试试突然掉头。':portraitTip;
  $('area').tabIndex=isPortrait()?0:-1;
  $('area').setAttribute('aria-label',isPortrait()?portraitLabel:mode==='reel'?'动作对照':'鼠标跟随');
  $('transport').hidden=mode==='follow';
  $('angles').hidden=!isPortrait();
  if(portraitBefore && isPortrait()) {loop();return;}
  pause(mode!=='reel'||matchMedia('(prefers-reduced-motion: reduce)').matches);
  restart(false);
}
function pause(p) {
  playing=!p;
  const label=playing?'暂停':'播放';
  if($('pause').textContent!==label)$('pause').textContent=label;
  markAngle();
  if(p && ready) { cancelAnimationFrame(request);request=0;last=0; }
  else loop();
}
function inspect(yaw,tilt=normalPitch,pose=portraitPose) {
  portraitPose=pose;
  explicitYaw=yaw;
  pitch=clamp(tilt,-.27,.42);
  pause(true);
  loop();
}
let grab;
$('area').onpointerdown=e=>{
  if(!isPortrait())return;
  if(!e.isPrimary || e.button!==0 || !ready)return;
  grab={id:e.pointerId,x:e.clientX,y:e.clientY,yaw:shownAngle,pitch};
  $('area').setPointerCapture(e.pointerId);pause(true);
};
$('area').onpointermove=e=>{
  if(!grab || e.pointerId!==grab.id || !e.buttons)return;
  inspect(grab.yaw+(e.clientX-grab.x)*4/$('area').clientWidth,
          grab.pitch+(e.clientY-grab.y)*1.2/$('area').clientHeight);
};
$('area').onlostpointercapture=()=>grab=null;
$('area').onkeydown=e=>{
  if(!isPortrait()||e.altKey||e.metaKey||e.ctrlKey)return;
  switch(e.key){
    case 'ArrowLeft':inspect(explicitYaw-15*radians,pitch);break;
    case 'ArrowRight':inspect(explicitYaw+15*radians,pitch);break;
    case 'ArrowUp':inspect(explicitYaw,pitch-5*radians);break;
    case 'ArrowDown':inspect(explicitYaw,pitch+5*radians);break;
    case 'Home':inspect(0,normalPitch,'');break;
    case 'End':inspect(-Math.PI,normalPitch,'');break;
    case ' ':if(!e.repeat)pause(playing);break;
    default:return;
  }
  e.preventDefault();
};
for(const b of document.querySelectorAll('[data-mode]'))b.onclick=()=>setMode(b.dataset.mode);
for(const b of angleButtons)b.onclick=()=>{
  const study=studies[b.dataset.pose];
  if(study)inspect(study.yaw*radians,study.tilt*radians,b.dataset.pose);
  else inspect(-Number(b.dataset.angle)*radians,normalPitch,'');
};
$('pause').onclick=()=>pause(playing);
$('slow').onclick=()=>{$('slow').setAttribute('aria-pressed',speed===1);speed=speed===1 ? .4 : 1;};
$('replay').onclick=()=>{restart();pause(false);};
for(const look of app.outfits) {
  const b=document.createElement('button');b.dataset.look=look;b.textContent=app.labels[look];
  b.onclick=()=>dress(look).catch(error);$('looks').appendChild(b);
}
document.addEventListener('visibilitychange',loop);
pause(!playing);
dress(app.outfits[0]).catch(error);
