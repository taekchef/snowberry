/* Snowberry • 20 fps sprite playback and pointer reactions.
 *
 * source(outfit, id) returns {src, frames, cols: 8} for a row-major sheet
 * of square, transparent frames. The canvas width and height attributes set
 * the drawing resolution. Use a fixed, pointer-events:none canvas at (0,0)
 * when passing a follow target. The native cursor is never hidden or moved.
 * Optional still is a zero-based frame for an explicitly paused preview.
 */

const sheets = new Map();
// End times in milliseconds from the stop. The first six seconds are
// quiet. Each subsequent action gets one uncut 20 fps cycle.
const rests = [
  [['curious',8400],['inspect',11200],['sing',14400],['dance',16800]],
  [['curious',8400],['sweep',10800],['water',13200],['snack',15200],['yawn',17600]],
  [['stretch',8400],['clap',10400],['laugh',12400],['love',14400],['sparkle',16400]],
  [['surprise',7600],['shiver',10000],['sneeze',12000],['sigh',14000],['idea',16000]],
];
const heroRests = [
  ['arrow', 'curious', 'arrow', 'inspect', 'arrow', 'sing', 'dance', 'arrow', 'nap'],
  ...rests.slice(1).map(story=>['arrow','arrow',...story.map(([id])=>id),'arrow','nap']),
];
const locomotion = new Set(['walk','run','rise','dive','climb','glide']);
const mirrored = new Set(['walk','run','brake','climb','glide','tug']);
const stride = id => locomotion.has(id);
const clamp = (value, lo, hi) => Math.max(lo,Math.min(hi,value));

// A coarse touch target allows a little more imprecision than a mouse.
function tapAt(last, x, y, touch, count = 1) {
  const time = performance.now();
  const repeat = last && last.touch === touch && time - last.time < (touch ? 460 : 400)
    && Math.hypot(x - last.x, y - last.y) < (touch ? 28 : 12);
  if (count === 1 && repeat) count = last.count + 1;
  count = (count - 1) % 3 + 1;
  return {id: ['joy', 'shy', 'dance'][count - 1], x, y, time, touch, count};
}

// The enlarged idle loop alone costs nearly 50 MiB decoded. In the shared
// 24 MP cache give recent <=128 px clips first claim on 7 MP, enough for
// the eight-way warmup plus four gestures (6.625 MP). A big mirror upgrade
// must not displace the very next step, landing or reversal at the pointer.
function trimSheets() {
  let pixels = 24 * 1024 * 1024, small = 7 * 1024 * 1024, slots = 24;
  const regular = [];
  for (const [key, item] of [...sheets].reverse()) {
    if (!item.pixels) continue;
    if (slots === 24 || (item.compact && item.pixels <= small && slots > 6)) {
      if (item.compact) small -= item.pixels;
      pixels -= item.pixels;
      slots--;
    } else regular.push([key, item]);
  }
  for (const [key, item] of regular) {
    if (!slots || item.pixels > pixels) sheets.delete(key);
    else {
      pixels -= item.pixels;
      slots--;
    }
  }
}

function imageFor(src, secondary = false, cols = 8, urgent = false) {
  const cached = sheets.get(src);
  if (cached) {
    sheets.delete(src);
    sheets.set(src, cached);
    return cached.ready;
  }
  const image = new Image();
  image.decoding = 'async';
  if (urgent) image.fetchPriority = 'high';
  else if (secondary) image.fetchPriority = 'low';
  const entry = { pixels: 0 };
  entry.ready = new Promise((resolve, reject) => {
    image.onload = async () => {
      // Decode off the drawing path when possible. Some browsers reject
      // decode() for a valid, already available image, so retain onload.
      if (image.decode) await image.decode().catch(() => {});
      entry.pixels = image.naturalWidth * image.naturalHeight;
      entry.compact = image.naturalWidth <= cols * 128;
      trimSheets();
      resolve(image);
    };
    image.onerror = () => {
      sheets.delete(src);
      reject(new Error('Could not load ' + src));
    };
    image.src = src;
  });
  sheets.set(src, entry);
  return entry.ready;
}

async function readSheet(source, outfit, id, base, urgent) {
  const {src, frames, cols = 8, fps = 20, still} = source(outfit, id) || {};
  if (base && base.src === src) return base;
  if (!src || !Number.isInteger(frames) || frames < 1 ||
      !Number.isInteger(cols) || cols < 1 || !Number.isFinite(fps) || fps <= 0 ||
      (still != null && !Number.isInteger(still))) {
    throw new Error('Invalid sprite descriptor for ' + id);
  }
  const image = await imageFor(src, !!base, cols, urgent);
  const side = image.naturalWidth / cols;
  if (!side || !Number.isInteger(side) || image.naturalHeight < Math.ceil(frames / cols) * side) {
    throw new Error('Unexpected sprite dimensions for ' + id);
  }
  return {src, image, side, frames, cols, duration: frames * 1000 / fps, still};
}

function paint(ctx, sheet, frame, right) {
  const {image, side, cols} = sheet;
  const {width, height} = ctx.canvas;
  ctx.clearRect(0, 0, width, height);
  ctx.save();
  if (right) {
    ctx.translate(width, 0);
    ctx.scale(-1, 1);
  }
  ctx.imageSmoothingQuality = 'high';
  ctx.drawImage(image, frame % cols * side, Math.floor(frame / cols) * side, side, side,
    0, 0, width, height);
  ctx.restore();
}

// A separate 360° render lets the visitor actually turn the model. A horizontal
// drag has priority over a tap, but never consumes vertical page scrolling.
export function turntable(button, canvas, spinButton, {
  source, outfit, available, animated, onChange, onFrame, onError,
}) {
  const context=canvas.getContext('2d');
  let pointer, sequence, spinning, hideTimer, suppressUntil=0;
  let turns=0, visible=false;

  function clearTimers(){
    cancelAnimationFrame(spinning);
    clearTimeout(hideTimer);
  }
  function stop(){
    clearTimers();
    sequence=pointer=null;
    turns=0;
    button.classList.remove('turning');
    spinButton.removeAttribute('aria-busy');
    if(visible){
      visible=false;
      onChange(false);
    }
  }
  function draw(){
    const sheet=sequence?.sheet;
    if(!sheet)return;
    const step=Math.round(turns*sheet.frames);
    const frame=(step%sheet.frames+sheet.frames)%sheet.frames;
    paint(context,sheet,frame,false);
    onFrame?.(frame);
    if(!visible){
      visible=true;
      button.classList.add('turning');
      onChange(true);
    }
  }
  function prepare(){
    clearTimers();
    if(sequence)return sequence;
    const current=sequence={};
    spinButton.setAttribute('aria-busy','true');
    readSheet(source,outfit(),'spin').then(sheet=>{
      if(sequence!==current)return;
      spinButton.removeAttribute('aria-busy');
      current.sheet=sheet;
      draw();
      current.ready?.();
    },()=>{
      if(sequence!==current)return;
      stop();
      onError();
    });
    return current;
  }
  function ready(fn){
    const item=prepare();
    if(item.sheet)fn();
    else item.ready=fn;
  }
  function rotate(to,duration){
    const from=turns, start=performance.now();
    function frame(){
      const fraction=Math.min(1,(performance.now()-start)/duration);
      turns=from+(to-from)*(.5-.5*Math.cos(fraction*Math.PI));
      draw();
      if(fraction<1)spinning=requestAnimationFrame(frame);
      else stop();
    }
    frame();
  }
  function inspect(delta){
    ready(()=>{
      turns+=delta;
      draw();
      hideTimer=setTimeout(stop,2400);
    });
  }
  spinButton.addEventListener('click',()=>{
    if(!available())return;
    if(!animated())return inspect(.25);
    if(visible)return stop();
    ready(()=>rotate(1,2450));
  });
  button.addEventListener('keydown',e=>{
    if(!available() || !['ArrowLeft','ArrowRight'].includes(e.key))return;
    e.preventDefault();
    inspect(e.key==='ArrowLeft'?-.0625:.0625);
  });
  button.addEventListener('pointerdown',e=>{
    if(!available() || !e.isPrimary || e.button!==0)return;
    suppressUntil=0;
    pointer={id:e.pointerId,x:e.clientX,y:e.clientY,from:turns,drag:false};
  });
  button.addEventListener('pointermove',e=>{
    if(!pointer || pointer.id!==e.pointerId || !available())return;
    const dx=e.clientX-pointer.x;
    if(!pointer.drag){
      if(Math.abs(dx)<7 || Math.abs(dx)<Math.abs(e.clientY-pointer.y))return;
      pointer.drag=true;
      button.setPointerCapture?.(e.pointerId);
      prepare().ready=null;
    }
    turns=pointer.from+dx/Math.max(180,button.offsetWidth*1.13);
    draw();
  });
  function finish(e){
    if(!pointer || pointer.id!==e.pointerId)return;
    const wasDrag=pointer.drag;
    pointer=null;
    if(!wasDrag)return;
    suppressUntil=performance.now()+420;
    ready(()=>{
      hideTimer=setTimeout(()=>{
        if(!animated())return stop();
        const front=Math.round(turns);
        rotate(front,180+Math.abs(front-turns)*1350);
      },animated()?550:2200);
    });
  }
  button.addEventListener('pointerup',finish);
  button.addEventListener('lostpointercapture',finish);
  button.addEventListener('pointerleave',()=>{ if(!pointer?.drag)pointer=null; });
  button.addEventListener('pointercancel',stop);
  window.addEventListener('blur',stop);
  window.addEventListener('keydown',e=>{if(e.key==='Escape')stop();});
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
  return {
    stop,
    takeClick(e){
      if(e.detail && performance.now()<suppressUntil)return true;
      stop();
      return false;
    },
  };
}

// Closed-form critically damped spring. Only the companion trails the pointer.
function axis() {
  let x, v = 0;
  return (target, dt, jump) => {
    if (jump) { x = target; v = 0; }
    const decay = Math.exp(-34 * dt);
    const drift = (v + 34 * (x - target)) * dt;
    x = target + (x - target + drift) * decay;
    v = (v - 34 * drift) * decay;
    return Math.round(x * 2) / 2;
  };
}

// Switch sides near the window edge. Different enter and leave thresholds
// prevent chattering while moving along a narrow strip at the screen edge.
function anchor() {
  let flipped = false;
  return (p, size, limit, gap, reverse = false, reserve = 0) => {
    const room = reverse ? p : limit - p;
    flipped = room < size * (flipped ? 1.27 : 1) + gap + reserve && limit-room >= size+gap;
    const value = p + (flipped !== reverse ? -size-gap : gap);
    return Math.max(0, Math.min(limit - size, value));
  };
}

// Offsets from the real hotspot, also used by the desktop-size sample.
// The arrow extends 21 px to the right. A larger transparent canvas already
// gives the shoulder some space. On touch leave room for a fingertip.
const clearance=(touch,pull)=>touch?26:9+12*pull;
export function followerOffsets(edge, gap, hanging, touch = false) {
  const side=gap+Math.max(0,21-edge*.20);
  return {side, crown:-edge/2, drop:gap+clearance(touch,hanging?1:0)};
}

// Apply inertia only to the mascot. Keep its entire canvas clear of the
// hotspot, including halfway through a flip near the lower screen edge.
function followerPosition() {
  const springX=axis(), springY=axis(), anchorX=anchor(), anchorY=anchor();
  const ease=v=>{v=clamp(v,0,1);return v*v*(3-2*v);};
  let turn, sideways, held=0, crossRight, lastX, velocity=0;
  return (x,y,edge,gap,hanging,touch,dt,jump) => {
    const w=window.innerWidth, h=window.innerHeight;
    const maxX=Math.max(0,w-edge), maxY=Math.max(0,h-edge);
    const {side:reach,crown,drop}=followerOffsets(edge,gap,hanging,touch);
    const side=anchorX(x,edge,w,reach,false,edge*.3);
    const right=Number(side>=x);
    const center=clamp(x+crown,0,maxX);
    // Allow enough space to swing aside while approaching the edge.
    const reserve=Math.max(40,edge*.56);
    const below=Number(anchorY(y,edge,h,drop,touch,reserve)>=y);
    jump ||= turn===undefined;
    if(jump){
      sideways=right;
      turn=below;
      held=hanging?1:0;
      velocity=0;
      lastX=x;
    }
    velocity+=((x-lastX)/Math.max(dt,.004)-velocity)*(1-Math.exp(-dt/.045));
    lastX=x;
    held=clamp(held+(hanging?1:-1)*dt/.15,0,1);
    sideways+=clamp(right-sideways,-dt/.146,dt/.146);
    const pull=ease(held), swing=.29, travel=.585;
    // Choose one side for the crossing, including a short look ahead.
    // An independent left/right anchor could flip right under the cursor.
    if((turn===1 || turn===0) && turn!==below){
      const forecast=x+velocity*travel*.56;
      const room=right?w-Math.max(x,forecast):Math.min(x,forecast);
      crossRight=!hanging && room>=edge+reach+.5*reserve ? !!right :
        x+clamp(forecast-x,-.42*edge,.42*edge)<w/2;
    }
    // 'turn' is always 0 above and 1 below. Reversing or releasing a
    // drag partway through the arc must continue from the visible pose.
    let phase=below?turn:1-turn;
    if(phase<1){
      phase=Math.min(1,phase+dt/travel);
      // Advance a rapidly approaching boundary, first passing to the
      // side of the pointer, then finishing before the corner closes.
      const vertical=below?y-edge-gap:maxY-gap-y;
      const horizontal=crossRight?maxX-gap-x:x-edge-gap;
      const approach=clamp((crossRight?1:-1)*velocity*.21,1,reserve);
      phase=Math.max(phase,swing*clamp(1-vertical/reserve,0,1),
                     (1-swing)*clamp(1-horizontal/approach,0,1));
    }
    turn=below?phase:1-phase;
    const outside=ease(Math.min(turn,1-turn)/swing);
    const pass=ease((turn-swing)/(1-2*swing));
    const rest=x-edge-reach+(edge+2*reach)*ease(sideways);
    let left=clamp(springX(hanging?center:rest,dt,jump),0,maxX);
    const limit=edge*.28;
    left+=pull*(clamp(left,center-limit,center+limit)-left);
    const across=clamp(crossRight?x+reach:x-edge-reach,0,maxX);
    left+=(across-left)*outside;
    const slack=clearance(touch,pull);
    const drift=springY(y,dt,jump)-y;
    const lag=(drift+pull*(clamp(drift,-edge*.09,edge*.09)-drift))*(1-outside);
    const high=y-edge-gap-slack+Math.min(lag,slack);
    const low=y+gap+slack+Math.max(lag,-slack);
    const top=clamp(high+pass*(low-high),0,maxY);
    // Small viewports, configuration changes and flings can consume a
    // margin in one tick. Correct to the closest available side.
    if(Math.max(left-x,x-left-edge,top-y,y-top-edge)<gap-1e-6){
      const closest=(p,v,max)=>{
        const near=p-edge-gap, far=p+gap;
        if(near>=0 && (far>max || v+edge/2<=p))return near;
        return far<=max?far:Infinity;
      };
      const clearX=closest(x,left,maxX), clearY=closest(y,top,maxY);
      if(Math.abs(clearX-left)<Math.abs(clearY-top))left=clearX;
      else if(Number.isFinite(clearY))return [left,clearY];
    }
    return [left,top];
  };
}

// Classify the *filtered* velocity, with a six-degree dead band on both
// sides of sector edges. Vertical travel stays frontal through small jitters.
function travelBand(x,y,previous) {
  const angle = Math.atan2(Math.abs(y),Math.abs(x)) * 180 / Math.PI;
  const low = 22.5 + (!previous ? 0 : previous === 'across' ? 6 : -6);
  const high = 67.5 + (!previous ? 0 : previous === 'vertical' ? -6 : 6);
  return angle <= low ? 'across' : angle >= high ? 'vertical' : 'diagonal';
}

// Compare one deliberate outline after the pointer settles. Distances are
// measured in the drawing's own bounding box, with positive y downwards.
function drawnPose(trail) {
  if (trail.length<10 || trail.at(-1).time-trail[0].time<180) return null;
  const path=[trail[0]];
  for (const p of trail) {
    const last=path.at(-1);
    if (Math.hypot(p.x-last.x,p.y-last.y)>=3) path.push(p);
  }
  if (path.length<10 || path.at(-1).time-path[0].time<180) return null;
  const xs=path.map(p=>p.x), ys=path.map(p=>p.y);
  const left=Math.min(...xs), top=Math.min(...ys);
  const width=Math.max(...xs)-left, height=Math.max(...ys)-top;
  if (Math.min(width,height)<52 || Math.max(width,height)>620 ||
      width/height<.56 || width/height>1.8) return null;
  const q=path.map(p=>[(p.x-left)/width,(p.y-top)/height]);
  const [x0,y0]=q[0], [x1,y1]=q.at(-1);
  const gap=Math.hypot(x0-x1,y0-y1);
  let length=0, area=0;
  for (let i=0;i<q.length;i++) {
    const [x,y]=q[i], [u,v]=q[(i+1)%q.length];
    if (i<q.length-1) length+=Math.hypot(x-u,y-v);
    area+=x*v-u*y;
  }
  // An open Z must visit the two corners in order and stay near its bars.
  if (x0<.18 && y0<.18 && x1>.82 && y1>.82 && length>=2.85 && length<=4.12) {
    let stage=0, error=0;
    for (const [x,y] of q) {
      if (!stage && x>.80 && y<.195) stage=1;
      else if (stage===1 && x<.20 && y>.805) stage=2;
      error+=Math.min(y,1-y,Math.abs(x+y-1)*Math.SQRT1_2);
    }
    if (stage===2 && error/q.length<.093) return 'yawn';
  }
  if (gap>.23 || length+gap<2.65 || length+gap>4.22) return null;
  area=Math.abs(area)/2;
  // Require a heart's cleft, two lobes and lower tip. A circle may start
  // anywhere or turn in either direction, but must stay round throughout.
  const dip=q.some(([x,y])=>x>.392 && x<.608 && y>.147 && y<.451);
  if (area>.4 && area<.78 && dip &&
      q.some(([x,y])=>x>=.08 && x<=.375 && y<.11) &&
      q.some(([x,y])=>x>=.625 && x<=.92 && y<.11) &&
      q.some(([x,y])=>x>.32 && x<.68 && y>.922)) return 'love';
  if (area>.618 && area<.887 && !dip) {
    const radii=q.map(([x,y])=>Math.hypot(x-.5,y-.5));
    if (Math.min(...radii)>.295 &&
        radii.reduce((sum,r)=>sum+Math.abs(r-.5),0)/q.length<.086) return 'sparkle';
  }
  return null;
}

// Retain only relative movement for the current freehand gesture. No
// pointer events, targets or screen coordinates are stored in this buffer.
function gestureDetector() {
  const trail=[];
  let x=0, y=0, anchor, pen, match, longStroke=false;
  let cooldown=-Infinity, blocked=-Infinity;

  function clear() {
    trail.length=0;
    x=y=0;
    anchor=pen=null;
    longStroke=false;
    match=undefined;
    blocked=-Infinity;
  }
  function move(dx,dy,now) {
    if (now<cooldown) return;
    if (trail.length && now-trail.at(-1).time>250) clear();
    if (now<blocked || Math.hypot(dx,dy)>160) {
      clear();
      blocked=now+130;
      return;
    }
    x+=dx;
    y+=dy;
    // Once qualified, allow tiny hand tremors while she settles. They
    // must not push the first stroke outside the 750 ms window.
    if (anchor && Math.hypot(x-anchor.x,y-anchor.y)<=4) return;
    anchor=null;
    match=undefined;
    if (!trail.length) {
      pen={x:0,y:0,time:now};
      trail.push(pen);
    }
    // Ordinary travel can last longer than a drawing. Discard the outline
    // but keep recognizing a quick shake at the end of such a movement.
    if (now-trail[0].time>2500) longStroke=true;
    if (longStroke) while (trail[0].time<now-750) trail.shift();
    if (trail.length===256) {
      for (let i=1;i<128;i++) trail[i]=trail[2*i];
      trail[128]=trail[255];
      trail.length=129;
    }
    const p={x,y,time:now};
    trail.push(p);
    if (Math.hypot(x-pen.x,y-pen.y)>=3) pen=p;
    if (trail.length>=5 && (alternating('x','y') || alternating('y','x'))) anchor=p;
  }
  // Look back from each possible endpoint to ignore the approach. A turn
  // requires 24 px in the opposite direction and a narrow cross-axis span.
  function alternating(axis,cross) {
    const end=trail.at(-1);
    let lo=end[axis], hi=lo, near=end[cross], far=near;
    let count=0, direction=0, extreme;
    for (let i=trail.length-2;i>=0;i--) {
      const p=trail[i], value=p[axis];
      if (p.time<end.time-750) return false;
      near=Math.min(near,p[cross]);
      far=Math.max(far,p[cross]);
      if (far-near>32) return false;
      lo=Math.min(lo,value);
      hi=Math.max(hi,value);
      if (!direction) {
        if (hi-lo<24) continue;
        direction=value===hi ? 1 : -1;
        extreme=value;
        count=1;
      } else if ((value-extreme)*direction>=0) extreme=value;
      else if ((extreme-value)*direction>=24) {
        extreme=value;
        direction=-direction;
        count++;
      }
      if (count>=4 && far-near <= .7*(hi-lo)) return true;
    }
    return false;
  }
  function stop(now) {
    if (!trail.length) return;
    const quiet=now-trail.at(-1).time;
    if (quiet>250) return clear();
    const still=anchor ? quiet : now-pen.time;
    if (still<86) return;
    // Only a qualified gesture can bridge the interval after the normal
    // skid. Keep walking through this beat to avoid a flash of braking.
    if (match===undefined) match=anchor ? 'shiver' : longStroke ? null : drawnPose(trail);
    // A slowly drawn heart can linger at its tip before turning back.
    // Wait for real stillness. Bound tiny end-of-stroke jitter to 250 ms.
    if (quiet<(anchor?90:130) && still<250) return match ? 'pending' : null;
    const id=match;
    clear();
    if (id) cooldown=now+4000;
    return id;
  }
  return {move, stop, clear};
}

function pointerDriver(canvas, zone, listen, canMove, sync, onHide, tuning) {
  const follow=followerPosition();
  const drawing=gestureDetector();
  let x, y, px, py, jump, active = false, touch, pressed, tap, context;
  let activePointerId = null, trackButtons = false;
  let speed = 0, turn = 0, right = false, lastMove, activity;
  let lastRun = -Infinity, distanceRun = 0;
  let vx=0, vy=0, band, sprint=false, pace=1, downward=false;
  let startX=0, startY=0, anchorX, anchorY;
  let pendingBand=null, turnAt=0;
  let motion, reaction, hideAt = Infinity;
  let restIndex=0, rested=false;

  function wake(now) {
    if (rested) restIndex=(restIndex+1)%rests.length;
    rested=false;
    activity=now;
  }

  function clearMotion() {
    lastRun = -Infinity;
    motion = band = pendingBand = null;
    speed = distanceRun = vx = vy = turn = startX = startY = 0;
    sprint = false;
    pace = 1;
  }

  function hide() {
    if (!active) return;
    active = false;
    activePointerId = null;
    trackButtons = false;
    pressed = motion = reaction = tap = null;
    hideAt = Infinity;
    drawing.clear();
    clearMotion();
    canvas.style.visibility = 'hidden';
    sync();
    onHide();
  }

  function position(e) {
    if (!e.isPrimary || !canMove(e)) return;
    // Mouse, pen and touch each have their own primary pointer. A hover or
    // second device must not move the anchor of a held tap or drag.
    if ((pressed || trackButtons) && activePointerId !== e.pointerId) return;
    const previousContext=context;
    context = e.target.closest?.('[data-snowberry]')?.dataset.snowberry;
    if (context === 'off') {
      // A control owns gestures that begin on it. Moving a held character
      // across that control must not drop her in the middle of a drag.
      if (!pressed || e.type === 'pointerdown') return hide();
      context = undefined;
    }
    const now = performance.now();
    touch = e.pointerType === 'touch';
    const changed = x !== e.clientX || y !== e.clientY;
    if (!active || activePointerId!==e.pointerId || touch || pressed ||
        trackButtons || e.buttons || e.type==='pointerdown') {
      drawing.clear();
      if (reaction?.drawn) reaction=null;
    } else if (changed) drawing.move(e.clientX-x,e.clientY-y,now);
    activePointerId = e.pointerId;
    x = e.clientX;
    y = e.clientY;
    if (!active) {
      active = jump = true;
      px = anchorX = x;
      py = anchorY = y;
      lastMove = now;
      wake(now);
      sync();
    }
    if (changed) {
      hideAt = Infinity;
      // Sensor jitter after a real movement must not make the feet keep
      // walking on the spot. The first event after a pause still wakes her
      // immediately, even a tiny nudge within a hovered link.
      // Measure actual travel so a slow diagonal counts as much as a
      // horizontal stroke. A pen wavering from -2 px to +2 px can rest.
      if (context!==previousContext || now-lastMove>=86 ||
          Math.hypot(x-anchorX,y-anchorY)>4) {
        anchorX=x;
        anchorY=y;
        wake(now);
      }
      lastMove = now;
      if (reaction) {
        const drift=Math.hypot(x-reaction.x,y-reaction.y);
        if (reaction.drawn) {
          if (drift>=12) {
            // The last few pixels may have been sub-threshold nudges.
            // Count the full displacement for the very first new step.
            px=reaction.x;
            py=reaction.y;
            reaction=null;
          }
        } else if (drift>9) reaction=null;
      }
      if (pressed) {
        const distance = Math.hypot(x - pressed.x, y - pressed.y);
        if (distance > (touch ? 9 : 5)) pressed.drag = true;
        if (distance >= 24) pressed.lift = true;
      }
    }
    return true;
  }

  function press(secondary = false) {
    reaction = null;
    clearMotion();
    hideAt = Infinity;
    wake(performance.now());
    if (secondary) {
      pressed = tap = null;
      reaction = {id: 'context', x, y};
    } else pressed = {x, y, time: activity};
  }

  function release() {
    const now = performance.now();
    wake(now);
    if (pressed.drag) {
      tap = null;
      reaction = {id: pressed.lift ? 'land' : 'person', released: !!pressed.lift, x, y};
    } else if (now - pressed.time < 430) {
      reaction = tap = tapAt(tap, x, y, touch);
    } else tap = null;
    if (touch) hideAt = now + (reaction ? 3200 : 350);
    pressed = null;
    clearMotion();
  }

  const hasButtonMask = e => (e.pointerType === 'mouse' || e.pointerType === 'pen')
    && Number.isInteger(e.buttons);

  listen(zone, 'pointerover', position);
  listen(zone, 'contextmenu', drawing.clear);
  listen(zone, 'pointerdown', e => {
    if (!position(e)) return;
    trackButtons = hasButtonMask(e) && e.buttons !== 0;
    if (e.button === 0) press();
    else if (e.button === 2 && !pressed) press(true);
  });
  listen(zone, 'pointermove', e => {
    if (!position(e) || !hasButtonMask(e)) return;
    // Only the first button generates pointerdown and the last generates
    // pointerup. Follow bit 0 in between, once a nonzero mask is observed
    // for a press begun here. Synthetic events may omit buttons or keep it 0.
    if (!trackButtons && !(pressed && e.buttons)) return;
    trackButtons = e.buttons !== 0;
    if (e.buttons & 1) {
      if (!pressed) press();
    } else if (pressed) release();
  });
  listen(zone, 'pointerup', e => {
    if (!e.isPrimary || activePointerId !== e.pointerId) return;
    trackButtons = false;
    if (!pressed || (e.button !== 0 && !(hasButtonMask(e) && e.buttons === 0))) return;
    if (position(e)) release();
  });
  listen(zone, 'pointercancel', e => {
    if (e.isPrimary && activePointerId === e.pointerId && canMove(e)) hide();
  });
  listen(zone, 'pointerout', e => {
    if (!e.isPrimary || activePointerId !== e.pointerId || zone.contains(e.relatedTarget)) return;
    // Touch synthesizes pointerout immediately after pointerup. Let the tap
    // or landing finish, but discard a press if the owner leaves mid-drag.
    if (e.pointerType !== 'touch' || pressed) hide();
  });
  listen(window, 'blur', hide);
  listen(window, 'keydown', e => { if (e.key === 'Escape' || e.key === 'Tab') hide(); });

  function step(now, dt) {
    if (now >= hideAt) return hide();
    const gap = tuning.gap ?? 8;
    const hanging = pressed?.lift || reaction?.released;
    const edge = canvas.offsetWidth;
    const [left,top]=follow(x,y,edge,gap,hanging,touch,dt,jump);
    const transform = 'translate3d(' + left + 'px, ' + top + 'px, 0px)';
    if (canvas.style.transform !== transform) canvas.style.transform = transform;
    jump = false;
    const dx = x - px, dy = y - py;
    px = x;
    py = y;
    const gesture=drawing.stop(now);
    if (gesture==='pending') return motion;
    if (gesture) {
      clearMotion();
      reaction={id:gesture,drawn:true,x,y};
    }
    if (reaction) return reaction.id;
    // Filter distance per second to behave similarly on 60 and 120 Hz screens.
    const d = Math.max(.004, dt);
    const distance = Math.hypot(dx, dy);
    const instant = distance / d;
    const smooth = 1 - Math.exp(-d / .042);
    speed += (Math.min(3600, instant) - speed) * smooth;
    // Average tiny direction changes over a longer window. A one-pixel
    // wobble can otherwise look like diagonal travel at 120 Hz.
    const precise = Math.max(Math.abs(dx),Math.abs(dy))<=4 && Math.hypot(vx,vy)<155;
    const heading = precise ? 1-Math.exp(-d/.115) : smooth;
    vx += (dx/d-vx)*heading;
    vy += (dy/d-vy)*heading;
    if (!band) {
      startX+=dx;
      startY+=dy;
    }
    if (distance && (band || Math.max(Math.abs(startX), Math.abs(startY)) >= 5)) {
      const fresh = !band || band === 'vertical';
      const next = band ? travelBand(vx,vy,band) : travelBand(startX,startY);
      if (next === band) pendingBand=null;
      else {
        if (pendingBand !== next) { pendingBand=next; turnAt=now; }
        // On a sharp direction change, a brief deceleration can look like
        // one frame of slow walking. Let the next sector settle first.
        if (!band || now-turnAt >= 25 || instant >= 1080 || speed >= 700) {
          band=next;
          pendingBand=null;
        }
      }
      if (Math.abs(vy)>12) downward=vy>0;
      if (band !== 'vertical') {
        // Commit the facing with the first step. Keep the four-pixel
        // deadband for reversals while already walking.
        turn = clamp((turn*dx < 0 ? 0 : turn) + dx,-4,4);
        if (fresh) right = vx > 0;
        else if (Math.abs(turn) === 4 && (pressed || band==='across' ||
            (dy && (dy>0)===downward && !pendingBand))) right = turn > 0;
      }
    }
    if (pressed) {
      const held = now - pressed.time;
      if (pressed.lift) return 'tug';
      if (pressed.drag || held > 320) return 'grabbing';
      return held > 120 ? 'grab' : (context || 'arrow');
    }
    const sensitivity = tuning.threshold ?? 1;
    const sudden = distance > 12 && instant > 1080*sensitivity;
    const recent = now-lastMove < 86 && now-activity < 200;
    // The speed of a trembling pen can be high with very little progress.
    // Keep the pace tied to net movement during fine pointing.
    const paceSpeed = precise ? Math.min(speed, Math.hypot(vx,vy)+14) : speed;
    if (band && recent && (paceSpeed > (motion ? 20 : 44) || sudden || (motion && !distance))) {
      // Avoid inserting a single walk frame between a sprint and its skid.
      if (distance) {
        sprint = sudden || paceSpeed > (sprint ? 445 : 700)*sensitivity;
        motion = band === 'vertical' ? (downward ? 'dive' : 'rise') :
          band === 'diagonal' ? (downward ? 'glide' : 'climb') : sprint ? 'run' : 'walk';
        const rate = sprint ? .90 + .36 * clamp((paceSpeed-445)/1205,0,1)
                            : .78 + .42 * clamp((paceSpeed-45)/515,0,1);
        pace += (rate-pace)*(1-Math.exp(-d/.088));
        if (sprint) {
          distanceRun = distance + (now - lastRun < 175 ? distanceRun : 0);
          lastRun = now;
        }
      }
      return motion;
    }
    if (motion) {
      const skid = now - lastRun < 175 && distanceRun > 38;
      const vertical = band === 'vertical';
      clearMotion();
      if (skid) {
        reaction = {id: vertical ? 'land' : 'brake', x, y};
        return reaction.id;
      }
    } else if (now-lastMove >= 86 && (startX || startY || band)) clearMotion();
    // A link or text selection earns a short reaction, then the same quiet
    // idle cycle as the desktop app, even if the pointer stays on the link.
    rested=now-activity>=6000;
    return rested ? null : (context || null);
  }
  return {
    get active() { return active; },
    get right() { return right; },
    get pace() { return pace; },
    get vx() { return vx; },
    get vy() { return vy; },
    get reaction() { return reaction; },
    step, hide,
    idle(now) {
      const rest = now - activity;
      // Also used to prefetch the next sheet. Looking ahead must never
      // advance the sequence or count as another stop.
      if (rest<6000) return 'arrow';
      if (rest>=19800) return 'nap';
      for (const [id,end] of rests[restIndex]) if (rest<end) return id;
      return 'arrow';
    },
    finish(id) {
      if (reaction?.id === id) {
        reaction = null;
        if (touch && !pressed) hide();
      }
    },
  };
}

/**
 * A stationary hero by default. Set follow to document or an element for a
 * pointer companion. Use data-snowberry="text" etc. on contextual targets,
 * or data-snowberry="off" to keep a control clear. No input is consumed.
 * A follower responds to mouse and pen. Pass touch:true for a touch demo.
 * exclude skips listed automatic reactions. Explicit play(id) still works.
 * mirror:{canvas, source} enlarges a follower with an optional sharper atlas.
 * onHide fires once per departure. Re-entering triggers onChange again.
 */
export function createMascot(canvas, {
  source, outfit = 'berry', follow, interaction, autoIdle = true, initial = 'arrow',
  touch = false, exclude = [], mirror, poster, rig, tuning = {}, onHide = () => {},
  enabled, onChange = () => {}, onFrame, onError = () => {},
} = {}) {
  const ctx = canvas.getContext('2d');
  const large = follow && mirror?.canvas && mirror.canvas !== canvas
    ? mirror.canvas.getContext('2d') : null;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const events = new AbortController();
  const listen = (element, type, handler) => element.addEventListener(type, handler,
    {signal: events.signal, passive: true});
  const failures = new Set();
  const excluded = new Set(exclude);
  excluded.delete('arrow');
  let previous, playing, request, manual, pointer, observer, frameRequest, hinted;
  let shown = true, mirrorVisible = true, dead = false, index = 0, phase = 0, firstPaint = 0, stamp;
  let paused = enabled === false, speed = 1;
  let restIndex=0, idle=heroRests[0];
  enabled ??= !reduced.matches;

  function draw(upgrade = false) {
    if (pointer && !pointer.active) return;
    if (!playing || playing.outfit !== outfit) {
      // A visible pointer should not have to wait for an entire atlas.
      // Reuse the cover but never count it as the start of a gesture.
      if (pointer && poster && canvas.style.visibility !== 'visible') {
        const image = poster(outfit);
        if (image?.complete && image.naturalWidth) {
          paint(ctx, {image, side:image.naturalWidth, cols:1}, 0, false);
          canvas.style.visibility = 'visible';
        }
      }
      return;
    }
    if (pointer && request !== playing) return;
    const {sheet, id} = playing;
    let frame = Math.min(sheet.frames - 1, Math.floor(phase * sheet.frames / sheet.duration));
    const right = mirrored.has(id) && pointer?.right;
    // The opposite half of the swing mirrors the body about the crown.
    // On a reversal keep her feet on the same arc, without resetting time.
    if (id==='tug' && right!==playing.firstRight) {
      frame=(frame+Math.floor(sheet.frames/2))%sheet.frames;
    }
    const key = frame * 2 + (right ? 1 : 0);
    if (sheet.live) {
      let rendered;
      try {
        rendered=rig.draw(ctx,mirrorVisible && large,{id,right:!!right,
          vx:pointer.vx,vy:pointer.vy,frame:phase*sheet.frames/sheet.duration});
      } catch {
        rig.release();
      }
      if (rendered==null) {
        // Go straight back to the matching atlas, retaining the clip clock.
        request=null;
        select(id);
        return;
      }
      frame=rendered;
    } else {
      if (stamp === key && !upgrade) return;
      if (stamp !== key) paint(ctx, sheet, frame, right);
      if (large && mirrorVisible) paint(large, playing.detail || sheet, frame, right);
    }
    if (pointer && canvas.style.visibility !== 'visible') canvas.style.visibility = 'visible';
    if (large && large.canvas.style.visibility !== 'visible') large.canvas.style.visibility = 'visible';
    if (sheet.live || stamp !== key) onFrame?.(frame, sheet.frames, id, !!right);
    stamp = key;
  }

  // The small sheet owns the clock. Upgrade only the enlarged image, in place,
  // after its matching low-resolution frame has already been presented.
  async function sharpen(take) {
    if (take.sheet.live || !mirrorVisible || take.upgrading || take.detail || !mirror.source ||
        mirror.source === source || navigator.connection?.saveData) return;
    take.upgrading = true;
    let detail;
    try {
      detail = await readSheet(mirror.source, take.outfit, take.id, take.sheet);
    } catch {
      return; // The enlarged view can keep playing from the original sheet.
    } finally {
      take.upgrading = false;
    }
    if (request !== take || detail === take.sheet || detail.frames !== take.sheet.frames) return;
    take.detail = detail;
    draw(true);
  }

  function select(id, restart = false) {
    if (dead) return;
    if (failures.has(id) || (!manual && excluded.has(id))) {
      pointer?.finish(id);
      if (manual?.id === id) manual = null;
      id = 'arrow';
    }
    if (pointer && !pointer.active) return;
    const gesture = manual ? null : pointer?.reaction;
    if(pointer)rig?.prepare(outfit);
    const live=!!(pointer && !manual && rig?.ready(outfit));
    if (!restart && request?.id === id && request.outfit === outfit &&
        request.live===live && request.gesture === gesture) return;
    const next = request = {id, outfit, gesture, live};
    const descriptor=live && source(outfit,id);
    const job=live ? Promise.resolve({live,frames:descriptor.frames,
      duration:descriptor.frames*1000/(descriptor.fps||20)}) :
      readSheet(source, outfit, id, null, !!pointer);
    job.then(sheet => {
      if (dead || request !== next) return;
      // Walk and run use the same footfall cycle at different clip lengths.
      const related = playing?.id === id || (stride(playing?.id) && stride(id));
      next.firstRight = pointer?.right;
      if (next.frame != null) {
        phase = Math.min(sheet.frames-1,next.frame) * sheet.duration / sheet.frames;
      } else if (related && !restart && playing.gesture === gesture) {
        phase = phase / playing.sheet.duration * sheet.duration;
        if (id==='tug') next.firstRight=playing.firstRight;
      } else if (manual && !enabled) {
        // When motion is paused, a deliberate preview still shows the action.
        const still = sheet.still ?? Math.floor(.4 * sheet.frames);
        phase = Math.max(0, Math.min(sheet.frames - 1, still)) * sheet.duration / sheet.frames;
      } else phase = 0;
      next.sheet = sheet;
      playing = next;
      stamp = undefined;
      draw();
      firstPaint = performance.now();
      onChange(id);
      if (large && request === next) sharpen(next);
    }, error => {
      if (dead || request !== next) return;
      failures.add(id);
      pointer?.finish(id);
      if (manual?.id === id) manual = null;
      if (id !== 'arrow') select('arrow');
      else if (playing || poster) pointer?.hide(); // avoid retaining the wrong outfit if fallback fails
      onError(id, error);
    });
  }

  function tick() {
    frameRequest = null;
    const now = performance.now();
    const delta = now - (previous ?? now);
    previous = now;
    // A cold decode can take longer than one tick. Do not spend the first
    // beats of a new gesture while its sheet is still being prepared.
    const tempo = pointer && !manual && stride(playing?.id) ? pointer.pace : 1;
    phase += Math.min(delta, now - firstPaint) * tempo * speed;
    if (playing && phase >= playing.sheet.duration) {
      phase %= playing.sheet.duration;
      if (request === playing) {
        if (manual) {
          if (!manual.loop) manual = null;
        } else if (pointer) {
          if (playing.gesture === pointer.reaction) pointer.finish(playing.id);
        } else if (autoIdle) index = Math.min(index+1,idle.length-1);
      }
    }
    if (pointer && !pointer.active) return;
    const action = pointer?.step(now, Math.min(.1, delta / 1000));
    if (pointer && !pointer.active) return;
    const rest = pointer ? (autoIdle ? pointer.idle(now) : 'arrow') : idle[index];
    select(manual?.id || action || rest);
    draw();
    // Decode the next idle sheet just before it will be visible. Interaction
    // stays on demand and a data-saver connection never prefetches anything.
    if (playing && !playing.sheet.live && autoIdle && !manual && !action && !navigator.connection?.saveData) {
      const next = pointer ? pointer.idle(now + 500) :
        phase + 500 >= playing.sheet.duration ? idle[Math.min(index+1,idle.length-1)] : rest;
      if (next !== rest && hinted !== next && !failures.has(next) && !excluded.has(next)) {
        hinted = next;
        readSheet(source, outfit, next).catch(() => {});
      }
    }
    sync();
  }

  function sync() {
    if (!dead && enabled && !document.hidden && shown && (!pointer || pointer.active)) {
      frameRequest ??= requestAnimationFrame(tick);
    } else {
      if (frameRequest != null) cancelAnimationFrame(frameRequest);
      previous = frameRequest = null;
    }
  }

  function enable(value = true) {
    paused = !value;
    enabled = !!value;
    if (!enabled) pointer?.hide();
    sync();
  }

  function restartIdle() {
    if (index>0) {
      restIndex=(restIndex+1)%heroRests.length;
      idle=heroRests[restIndex];
    }
    index=0;
  }

  function play(id, {loop = false} = {}) {
    manual = {id, loop};
    failures.delete(id);
    restartIdle();
    select(id, true);
  }

  if (follow) {
    canvas.style.visibility = 'hidden';
    if (large) large.canvas.style.visibility = 'hidden';
    const accepts = e => enabled && !document.hidden && (touch || e.pointerType !== 'touch');
    pointer = pointerDriver(canvas, follow, listen, accepts, sync, () => {
      // Invalidate both pending decodes, even if the same clip is next.
      request = playing = null;
      rig?.reset();
      if (large) large.canvas.style.visibility = 'hidden';
      onHide();
    }, tuning);
    if (large && 'IntersectionObserver' in window) {
      // Keep the small canvas and its clock running below the fold. On
      // re-entry show this exact frame, even if its large sheet is still cold.
      observer = new IntersectionObserver(([entry]) => {
        const wasVisible = mirrorVisible;
        mirrorVisible = entry.isIntersecting;
        if (dead || wasVisible || !mirrorVisible || !pointer.active ||
            !playing || request !== playing) return;
        draw(true);
        sharpen(playing);
      });
      observer.observe(large.canvas);
    }
  } else {
    if ('IntersectionObserver' in window) {
      observer = new IntersectionObserver(([entry]) => {
        shown = entry.isIntersecting;
        sync();
      });
      observer.observe(canvas);
    }
    select(initial);
  }
  if (interaction) {
    let last;
    listen(interaction, 'click', e => {
      if (follow && !touch && e.pointerType === 'touch') return;
      last = e.detail ? tapAt(last, e.clientX, e.clientY, e.pointerType === 'touch', e.detail) : null;
      const id = last?.id ?? 'joy';
      if (!excluded.has(id)) play(id);
    });
  }
  listen(reduced, 'change', () => {
    enabled = !paused && !reduced.matches;
    if (!enabled) pointer?.hide();
    sync();
  });
  listen(document, 'visibilitychange', () => {
    if (document.hidden) pointer?.hide();
    sync();
  });
  sync();
  return {
    get current() { return playing?.id ?? null; },
    get enabled() { return enabled; },
    enable, play,
    setRate(rate) {
      if (!pointer && Number.isFinite(rate)) speed = clamp(rate, .25, 2);
    },
    seek(frame) {
      // Pause the stationary preview. While decoding, attach a seek to the
      // matching request only so rapid outfit/clip switches cannot replay it.
      if (pointer || !request || dead || !Number.isInteger(frame)) return;
      enable(false);
      request.frame = Math.max(0,frame);
      if (request === playing) {
        const {duration,frames} = playing.sheet;
        phase = Math.min(frames-1,request.frame) * duration / frames;
        draw();
      }
    },
    idle() {
      manual = null;
      restartIdle();
      if (!pointer || pointer.active) select('arrow', true);
    },
    setOutfit(next) {
      if (outfit === next) return;
      outfit = next;
      hinted = null;
      failures.clear();
      if (pointer?.active && poster) {
        canvas.style.visibility = 'hidden';
        if (large) large.canvas.style.visibility = 'hidden';
        onHide();
      }
      if (!pointer || pointer.active) {
        const pending=request!==playing ? request?.frame : null;
        select(request?.id ?? 'arrow');
        // A seek issued before the old outfit decoded has no playing phase
        // to inherit. Carry that seek across to the same clip on the new sheet.
        if (pending!=null && request) request.frame=pending;
      }
    },
    warm(ids) {
      if(pointer && enabled)rig?.prepare(outfit);
      if(rig?.ready(outfit))return Promise.resolve(ids.map(()=>true));
      return Promise.all(ids.map(id => readSheet(source, outfit, id).then(() => true,
        err => { if (!dead) onError(id, err); return false; })));
    },
    destroy() {
      dead = true;
      pointer?.hide();
      rig?.release();
      events.abort();
      observer?.disconnect();
      playing = request = null;
      sync();
    },
  };
}
