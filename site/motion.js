/* Snowberry • 20 fps sprite playback and pointer reactions.
 *
 * source(outfit, id) returns {src, frames, cols: 8} for a row-major sheet
 * of square, transparent frames. The canvas width and height attributes set
 * the drawing resolution. Use a fixed, pointer-events:none canvas at (0,0)
 * when passing a follow target. The native cursor is never hidden or moved.
 * Optional still is a zero-based frame for an explicitly paused preview.
 */

const sheets = new Map();
const idle = ['arrow', 'curious', 'arrow', 'inspect', 'arrow', 'sing', 'dance', 'arrow', 'nap'];
const stride = id => id === 'walk' || id === 'run';

// A coarse touch target allows a little more imprecision than a mouse.
function tapAt(last, x, y, touch, count = 1) {
  const time = performance.now();
  const repeat = last && last.touch === touch && time - last.time < (touch ? 460 : 400)
    && Math.hypot(x - last.x, y - last.y) < (touch ? 28 : 12);
  if (count === 1 && repeat) count = last.count + 1;
  count = (count - 1) % 3 + 1;
  return {id: ['joy', 'shy', 'dance'][count - 1], x, y, time, touch, count};
}

// Share image loads across canvases. A 448 px idle sheet alone can occupy
// nearly 50 MiB when decoded. Bound memory by pixels as well as sheet count.
function imageFor(src, secondary = false) {
  const cached = sheets.get(src);
  if (cached) {
    sheets.delete(src);
    sheets.set(src, cached);
    return cached.ready;
  }
  const image = new Image();
  image.decoding = 'async';
  if (secondary) image.fetchPriority = 'low';
  const entry = { pixels: 0 };
  entry.ready = new Promise((resolve, reject) => {
    image.onload = async () => {
      // Decode off the drawing path when possible. Some browsers reject
      // decode() for a valid, already available image, so retain onload.
      if (image.decode) await image.decode().catch(() => {});
      entry.pixels = image.naturalWidth * image.naturalHeight;
      let pixels = 0, count = 0;
      for (const [key, item] of [...sheets].reverse()) {
        if (!item.pixels) continue;
        if (count >= 12 || (count && pixels + item.pixels > 24 * 1024 * 1024)) {
          sheets.delete(key);
          continue;
        }
        pixels += item.pixels;
        count++;
      }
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

async function readSheet(source, outfit, id, base) {
  const {src, frames, cols = 8, fps = 20, still} = source(outfit, id) || {};
  if (base && base.src === src) return base;
  if (!src || !Number.isInteger(frames) || frames < 1 ||
      !Number.isInteger(cols) || cols < 1 || !Number.isFinite(fps) || fps <= 0 ||
      (still != null && !Number.isInteger(still))) {
    throw new Error('Invalid sprite descriptor for ' + id);
  }
  const image = await imageFor(src, !!base);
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
  source, outfit, available, animated, onChange, onError,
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
    paint(context,sheet,(step%sheet.frames+sheet.frames)%sheet.frames,false);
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
  return (p, size, limit, reverse = false) => {
    const room = reverse ? p : limit - p;
    flipped = room < size * (flipped ? 1.38 : 1.04);
    const value = p + size * (flipped !== reverse ? -1.06 : .06);
    return Math.max(0, Math.min(limit - size, value));
  };
}

function pointerDriver(canvas, zone, listen, canMove, sync, onHide) {
  const springX = axis(), springY = axis();
  const anchorX = anchor(), anchorY = anchor();
  let x, y, px, py, jump, active = false, touch, pressed, tap, context;
  let speed = 0, turn = 0, right = false, lastMove, activity;
  let lastRun = -Infinity, distanceRun = 0;
  let motion, reaction, hideAt = Infinity;

  function hide() {
    if (!active) return;
    active = false;
    pressed = motion = reaction = tap = null;
    hideAt = Infinity;
    speed = turn = distanceRun = 0;
    lastRun = -Infinity;
    canvas.style.visibility = 'hidden';
    sync();
    onHide();
  }

  function position(e) {
    if (!e.isPrimary || !canMove(e)) return;
    context = e.target.closest?.('[data-snowberry]')?.dataset.snowberry;
    if (context === 'off') return hide();
    const now = performance.now();
    touch = e.pointerType === 'touch';
    const changed = x !== e.clientX || y !== e.clientY;
    x = e.clientX;
    y = e.clientY;
    if (!active) {
      active = jump = true;
      px = x;
      py = y;
      lastMove = activity = now;
      sync();
    }
    if (changed) {
      hideAt = Infinity;
      lastMove = activity = now;
      if (reaction && Math.hypot(x - reaction.x, y - reaction.y) > 9) reaction = null;
      if (pressed && Math.hypot(x - pressed.x, y - pressed.y) > 5) pressed.drag = true;
    }
    return true;
  }

  listen(zone, 'pointerover', position);
  listen(zone, 'pointermove', position);
  listen(zone, 'pointerdown', e => {
    if ((e.button !== 0 && e.button !== 2) || !position(e)) return;
    reaction = motion = null;
    lastRun = -Infinity;
    speed = distanceRun = 0;
    hideAt = Infinity;
    activity = performance.now();
    if (e.button === 2) {
      pressed = tap = null;
      reaction = {id: 'context', x, y};
    } else pressed = {x, y, time: activity, id: e.pointerId};
  });
  listen(zone, 'pointerup', e => {
    if (e.button !== 0 || !pressed || pressed.id !== e.pointerId || !position(e)) return;
    const now = activity = performance.now();
    if (pressed.drag) {
      tap = null;
      reaction = {id: 'person', x, y};
    } else if (now - pressed.time < 430) {
      reaction = tap = tapAt(tap, x, y, touch);
    } else tap = null;
    if (touch) hideAt = now + (reaction ? 3200 : 350);
    pressed = null;
  });
  listen(zone, 'pointercancel', e => { if (e.isPrimary && canMove(e)) hide(); });
  listen(zone, 'pointerout', e => {
    if (e.isPrimary && e.pointerType !== 'touch' && !zone.contains(e.relatedTarget)) hide();
  });
  listen(window, 'blur', hide);
  listen(window, 'keydown', e => { if (e.key === 'Escape' || e.key === 'Tab') hide(); });

  function step(now, dt) {
    if (now >= hideAt) return hide();
    const tx = anchorX(x, canvas.offsetWidth, window.innerWidth);
    const ty = anchorY(y, canvas.offsetHeight, window.innerHeight, touch);
    const left = springX(tx, dt, jump), top = springY(ty, dt, jump);
    const transform = 'translate3d(' + left + 'px, ' + top + 'px, 0px)';
    if (canvas.style.transform !== transform) canvas.style.transform = transform;
    jump = false;
    const dx = x - px, dy = y - py;
    px = x;
    py = y;
    if (reaction) return reaction.id;
    // Filter distance per second to behave similarly on 60 and 120 Hz screens.
    const d = Math.max(.004, dt);
    const distance = Math.hypot(dx, dy);
    const instant = distance / d;
    speed += (instant - speed) * (1 - Math.exp(-d / .042));
    turn = Math.max(-4, Math.min(4, turn + dx));
    if (Math.abs(turn) === 4) right = turn > 0;
    if (pressed) {
      const held = now - pressed.time;
      if (pressed.drag || held > 320) return 'grabbing';
      return held > 120 ? 'grab' : (context || 'arrow');
    }
    const sudden = distance > 12 && instant > 1080;
    if (now - lastMove < 86 && (speed > (motion ? 20 : 44) || sudden || (motion && !distance))) {
      // Avoid inserting a single walk frame between a sprint and its skid.
      if (distance) {
        const run = sudden || speed > (motion === 'run' ? 445 : 700);
        motion = run ? 'run' : 'walk';
        if (run) {
          distanceRun = distance + (now - lastRun < 175 ? distanceRun : 0);
          lastRun = now;
        }
      }
      return motion;
    }
    if (motion) {
      speed = 0;
      motion = null;
      const skid = now - lastRun < 175 && distanceRun > 38;
      distanceRun = 0;
      if (skid) {
        reaction = {id: 'brake', x, y};
        return reaction.id;
      }
    }
    // A link or text selection earns a short reaction, then the same quiet
    // idle cycle as the desktop app, even if the pointer stays on the link.
    return now - activity < 6000 ? (context || null) : null;
  }
  return {
    get active() { return active; },
    get right() { return right; },
    get reaction() { return reaction; },
    step, hide,
    idle(now) {
      const rest = now - activity;
      // Full cycles at 20 fps, aligned with the desktop companions.
      if (rest < 6000) return 'arrow';
      if (rest < 8400) return 'curious';
      if (rest < 11200) return 'inspect';
      if (rest < 14400) return 'sing';
      if (rest < 16800) return 'dance';
      if (rest < 19800) return 'arrow';
      return 'nap';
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
  touch = false, exclude = [], mirror, onHide = () => {},
  enabled, onChange = () => {}, onError = () => {},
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
  let shown = true, dead = false, index = 0, phase = 0, firstPaint = 0, stamp;
  let paused = enabled === false;
  enabled ??= !reduced.matches;

  function draw(upgrade = false) {
    if (!playing || (pointer && (!pointer.active || request !== playing))) return;
    const {sheet, id} = playing;
    const frame = Math.min(sheet.frames - 1, Math.floor(phase * sheet.frames / sheet.duration));
    const right = (stride(id) || id === 'brake') && pointer?.right;
    const key = frame * 2 + (right ? 1 : 0);
    if (stamp === key && !upgrade) return;
    if (stamp !== key) paint(ctx, sheet, frame, right);
    if (large) paint(large, playing.detail || sheet, frame, right);
    if (pointer && canvas.style.visibility !== 'visible') canvas.style.visibility = 'visible';
    if (large && large.canvas.style.visibility !== 'visible') large.canvas.style.visibility = 'visible';
    stamp = key;
  }

  // The small sheet owns the clock. Upgrade only the enlarged image, in place,
  // after its matching low-resolution frame has already been presented.
  async function sharpen(take) {
    if (!mirror.source || mirror.source === source || navigator.connection?.saveData) return;
    let detail;
    try {
      detail = await readSheet(mirror.source, take.outfit, take.id, take.sheet);
    } catch {
      return; // The enlarged view can keep playing from the original sheet.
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
    if (!restart && request?.id === id && request.outfit === outfit && request.gesture === gesture) return;
    const next = request = {id, outfit, gesture};
    readSheet(source, outfit, id).then(sheet => {
      if (dead || request !== next) return;
      // Walk and run use the same footfall cycle at different clip lengths.
      const related = playing?.id === id || (stride(playing?.id) && stride(id));
      if (related && !restart && playing.gesture === gesture) {
        phase = phase / playing.sheet.duration * sheet.duration;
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
      else if (playing) pointer?.hide(); // avoid retaining the wrong outfit if fallback fails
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
    phase += Math.min(delta, now - firstPaint);
    if (playing && phase >= playing.sheet.duration) {
      phase %= playing.sheet.duration;
      if (request === playing) {
        if (manual) {
          if (!manual.loop) manual = null;
        } else if (pointer) {
          if (playing.gesture === pointer.reaction) pointer.finish(playing.id);
        } else if (autoIdle) index = (index + 1) % idle.length;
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
    if (playing && autoIdle && !manual && !action && !navigator.connection?.saveData) {
      const next = pointer ? pointer.idle(now + 500) :
        phase + 500 >= playing.sheet.duration ? idle[(index + 1) % idle.length] : rest;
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

  function play(id, {loop = false} = {}) {
    manual = {id, loop};
    failures.delete(id);
    index = 0;
    select(id, true);
  }

  if (follow) {
    canvas.style.visibility = 'hidden';
    if (large) large.canvas.style.visibility = 'hidden';
    const accepts = e => enabled && !document.hidden && (touch || e.pointerType !== 'touch');
    pointer = pointerDriver(canvas, follow, listen, accepts, sync, () => {
      // Invalidate both pending decodes, even if the same clip is next.
      request = playing = null;
      if (large) large.canvas.style.visibility = 'hidden';
      onHide();
    });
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
    idle() {
      manual = null;
      index = 0;
      if (!pointer || pointer.active) select('arrow', true);
    },
    setOutfit(next) {
      if (outfit === next) return;
      outfit = next;
      hinted = null;
      failures.clear();
      if (!pointer || pointer.active) select(request?.id ?? 'arrow');
    },
    warm(ids) {
      return Promise.all(ids.map(id => readSheet(source, outfit, id).then(() => true,
        err => { if (!dead) onError(id, err); return false; })));
    },
    destroy() {
      dead = true;
      pointer?.hide();
      events.abort();
      observer?.disconnect();
      playing = request = null;
      sync();
    },
  };
}
