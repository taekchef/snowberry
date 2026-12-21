"""Playwright check for the motion module, with no network or production assets.

Use a manual animation clock and tiny asymmetric WebP sheets. Each frame has a
different alpha value, so the test can verify the visible frame and orientation.
"""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
HTML = """
<button id="hello"><canvas id="hero" width="16" height="16"></canvas></button>
<div id="zone">
  <a id="link" data-snowberry="link"></a>
  <button id="off" data-snowberry="off"></button>
</div>
<canvas id="pet" style="width:64px;height:64px;position:fixed;left:0;top:0;pointer-events:none"
  width="16" height="16"></canvas>
<canvas id="mirror" width="32" height="32"></canvas>
"""

RUN = r"""async ({counts, reduce}) => {
  const check = (ok, message) => { if (!ok) throw new Error(message); };
  let now = 0, seq = 0;
  const queue = new Map(), errors = [];
  Object.defineProperty(performance, 'now', {value: () => now});
  window.requestAnimationFrame = f => { queue.set(++seq, f); return seq; };
  window.cancelAnimationFrame = id => queue.delete(id);
  async function tick(ms = 16) {
    now += ms;
    const callbacks = Array.from(queue.values());
    queue.clear();
    for (const cb of callbacks) cb(now);
    await Promise.resolve();
    await Promise.resolve();
  }
  function sheet(alpha, side = 16, cols = 8) {
    const c = document.createElement('canvas');
    const frames = Math.max(...Object.values(counts));
    c.width = side * cols;
    c.height = side * Math.ceil(frames / cols);
    const ctx = c.getContext('2d');
    for (let i = 0; i < frames; ++i) {
      ctx.fillStyle = 'rgba(246,120,129,' + (alpha + i) / 255 + ')';
      ctx.fillRect((i % cols) * side, Math.floor(i / cols) * side, side / 2, side);
    }
    return c.toDataURL('image/webp', 1);
  }
  const atlas = {berry:sheet(20), daisy:sheet(128)};
  const config = {
    source:(outfit, id) => ({src:atlas[outfit], frames:counts[id]}),
    onError:id => errors.push(id),
  };
  const hello = document.getElementById('hello'), zone = document.getElementById('zone');
  const hero = document.getElementById('hero'), pet = document.getElementById('pet');
  const main = make(hero, {...config, interaction:hello});
  const follow = make(pet, {...config, follow:zone});
  const pixels = c => {
    const p = c.getContext('2d').getImageData(0, c.height / 2, c.width, 1).data;
    return [p[c.width + 3], p[3 * c.width + 3]];
  };
  const expect = (device, id) => check(device.current === id, 'expected ' + id + ', got ' + device.current);
  const input = (type, x, y = 150, target = zone, pointerType = 'mouse', button = 0) => {
    const event = new PointerEvent('pointer'+type, {isPrimary:true, pointerId:1, pointerType,
      clientX:x, clientY:y, button, bubbles:true, cancelable:true});
    check(target.dispatchEvent(event), 'an input was consumed');
  };
  await tick(0);
  now += 450; // simulate a cold sheet load after the first animation tick
  await main.warm(['arrow', 'joy']);
  await tick(0);
  expect(main, 'arrow');
  check(pixels(hero)[0] === 20, 'incorrect initial frame');
  if (reduce) {
    input('move', 150);
    await tick(3200);
    check(!main.enabled && !follow.enabled && !queue.size, 'reduced motion started a timer');
    check(pet.style.visibility === 'hidden' && pixels(hero)[0] === 20, 'reduced motion advanced');
    main.play('joy');
    await tick(0);
    check(pixels(hero)[0] === 28 && !queue.size, 'paused preview did not show the gesture');
    main.idle();
    await tick(0);
    main.enable(true);
    follow.enable(true);
    await tick(0);
  }
  await tick(500);
  check(pixels(hero)[0] === 30, '20 fps row or column mismatch');
  main.enable(false);
  await tick(1500);
  check(pixels(hero)[0] === 30, 'pause lost the displayed frame');
  main.enable(true);
  await tick(0);
  await tick(2500);
  expect(main, 'curious');
  main.play('run', {loop:true});
  await tick(0);
  await tick(850);
  expect(main, 'run');
  check(pixels(hero)[0] === 23, 'loop did not wrap');
  main.setOutfit('daisy');
  await main.warm(['run']);
  check(pixels(hero)[0] === 131, 'wardrobe change reset the clip');
  main.play('inspect');
  main.play('text');
  await tick(0);
  expect(main, 'text');
  hello.click();
  await tick(0);
  expect(main, 'joy');
  hello.dispatchEvent(new MouseEvent('click', {detail:2}));
  await tick(0);
  expect(main, 'shy');
  hello.dispatchEvent(new MouseEvent('click', {detail:3}));
  await tick(0);
  expect(main, 'dance');
  await tick(2400);
  expect(main, 'arrow');
  main.play('invalid');
  await tick(0); await tick(0);
  expect(main, 'arrow');
  check(errors.join() === 'invalid', 'invalid sheet did not report a single error');
  main.destroy();

  input('move', 40);
  await tick();
  expect(follow, 'arrow');
  check(pet.style.visibility === 'visible', 'pointer never became visible');
  for (let i = 1; i <= 10; i++) { input('move', 40 + i*3); await tick(20); }
  expect(follow, 'walk');
  check(pixels(pet)[1] > 0, 'right-facing walk was not mirrored');
  for (let i = 1; i <= 10; i++) { input('move', 70 + i*30); await tick(); }
  expect(follow, 'run');
  for (let i = 1; i <= 5; i++) { input('move', 370 - i*30); await tick(); }
  expect(follow, 'run');
  check(pixels(pet)[0] > 0, 'left-facing run was mirrored');
  await tick(105);
  expect(follow, 'brake');
  await tick(700);
  expect(follow, 'arrow');
  await tick(5200); expect(follow, 'curious');
  await tick(2400); expect(follow, 'inspect');
  await tick(2800); expect(follow, 'sing');
  await tick(3200); expect(follow, 'dance');
  await tick(2400); expect(follow, 'arrow');
  await tick(3000); expect(follow, 'nap');
  input('move', 221, 150, document.getElementById('link'));
  await tick(150);
  expect(follow, 'link');
  await tick(5851);
  expect(follow, 'curious');
  input('move', 223, 150, document.getElementById('link'));
  await tick(150);
  expect(follow, 'link');
  input('down', 221);
  await tick(130); expect(follow, 'grab');
  input('move', 241);
  await tick(); expect(follow, 'grabbing');
  input('up', 241);
  await tick(110); expect(follow, 'person');
  await tick(counts.person * 50); expect(follow, 'arrow');
  input('down', 241); input('up', 241);
  await tick(90); expect(follow, 'joy');
  await tick(500);
  check(pixels(pet)[0] === 30, 'click animation did not advance');
  input('down', 241); input('up', 241);
  await tick(); expect(follow, 'joy');
  check(pixels(pet)[0] === 20, 'new click did not restart the animation');
  input('down', 241); input('up', 241);
  await tick(); expect(follow, 'shy');
  input('down', 241); input('up', 241);
  await tick(); expect(follow, 'dance');
  input('down', 241, 150, zone, 'mouse', 2);
  await tick(); expect(follow, 'context');
  input('move', 250, 150, document.getElementById('off'));
  await tick();
  check(pet.style.visibility === 'hidden', 'ignored target revealed the follower');
  const off = document.getElementById('off');
  input('down', 250, 150, off);
  input('move', 282, 150, off);
  await tick();
  check(pet.style.visibility === 'hidden', 'control started an unintended drag');
  input('up', 282, 150, off);
  input('down', 220);
  input('move', 282, 150, off);
  await tick(); expect(follow, 'tug');
  input('up', 284, 150, off);
  await tick(); expect(follow, 'land');
  input('move', 285, 150, off);
  await tick();
  check(pet.style.visibility === 'hidden', 'release left the control covered');
  input('down', 795, 595, zone, 'touch');
  input('up', 795, 595, zone, 'touch');
  await tick();
  check(pet.style.visibility === 'hidden', 'touch activated a desktop follower');
  input('down', 235); input('cancel', 235);
  await tick();
  check(pet.style.visibility === 'hidden', 'pointer cancellation leaked a drag');
  input('move', 400); await tick();
  input('out', 400); await tick();
  check(!queue.size && pet.style.visibility === 'hidden', 'pointer departure did not stop the timer');
  follow.destroy();
  input('move', 410);
  check(!queue.size, 'destroy left event handlers active');

  const touch = make(pet, {...config, follow:zone, touch:true, enabled:true});
  input('down', 795, 595, zone, 'touch');
  input('up', 795, 595, zone, 'touch');
  await tick();
  expect(touch, 'joy');
  const box = pet.getBoundingClientRect();
  check(box.right <= 800 && box.bottom <= 600 && box.y >= 0 && box.x >= 0, 'pet went offscreen');
  await tick(1150);
  check(pet.style.visibility === 'hidden', 'tap did not dismiss');
  touch.destroy();

  // Four alternating strokes must work on each axis at different refresh
  // rates. The 90 ms settle interval is measured from input, not the RAF.
  for (const hz of [30,60,120,144]) {
    const dt=1000/hz, events=[];
    const demo=make(pet,{...config,follow:zone,enabled:true,onChange:id=>events.push(id)});
    const point=async (x,y)=>{input('move',x,y); await tick(dt);};
    const shake=async (x,y,steps=Math.round(hz*7/60),strokes=4)=>{
      await point(300,250);
      for (let i=0;i<strokes;i++) for (let j=1;j<=steps;j++) {
        const t=i%2?1-j/steps:j/steps;
        await point(300+t*x,250+t*y);
      }
    };
    await point(300,250);
    await tick(1000);
    await shake(100,0);
    await tick(88-dt);
    check(!['brake','shiver'].includes(demo.current),'early brake or shake');
    await tick(4);
    expect(demo,'shiver');
    await tick(1200);
    check(pixels(pet)[0]===44,'shiver did not advance at 20 fps');
    await tick(1198); expect(demo,'shiver');
    await tick(5); expect(demo,'arrow');
    await shake(0,72); await tick(125);
    check(!events.includes('brake') && events.filter(id=>id==='shiver').length===1,'shake cooldown failed');
    await tick(1600);
    await shake(0,-72); await tick(110); expect(demo,'shiver');
    await point(300,261); expect(demo,'shiver');
    await point(300,262); expect(demo,'dive');
    await tick(4300);
    // A nearly full 750 ms gesture still qualifies when a trackpad sends
    // a few stationary ±1 px samples during the 90 ms settling period.
    await shake(-24,0,Math.floor(hz*.75/4));
    for(let n=0;n<hz*.15;n++) await point(300+n%3-1,250);
    expect(demo,'shiver');
    input('down',300,250); await tick(155); expect(demo,'grab');
    input('up',300,250); await tick(10); expect(demo,'joy');
    await tick(4400);
    events.length=0;
    await shake(23,0); await tick(200);
    await shake(0,72,Math.round(hz/3)); await tick(200);
    await shake(72,0,Math.round(hz/9),2); await tick(200);
    await shake(260,0,1); await tick(200);
    // Two tight circles can fit the absolute cross-axis tolerance.
    await point(315,250);
    for (let i=1;i<=hz*.6;i++) {
      const t=i*4*Math.PI/(hz*.6);
      await point(300+15*Math.cos(t),250+15*Math.sin(t));
    }
    await tick(200);
    input('down',300,250);
    await shake(72,0); await tick(200); expect(demo,'tug');
    input('up',300,250); await tick(110); expect(demo,'land');
    await tick(850);
    await shake(72,0);
    input('out',300,250); await tick(110);
    await point(300,250); await tick(110);
    check(!events.includes('shiver'),'false shake on a short stroke, circle, warp, drag or exit');
    for (let j=0;j<=3*hz;j++) await point(150+150*j/(3*hz),250);
    await shake(72,0); await tick(110); expect(demo,'shiver');
    demo.destroy();
  }

  // The shared trajectory suite covers all outlines. Exercise the web
  // clock and interruption boundaries with a circle starting at 3 o'clock.
  const drawingEvents=[];
  const drawing=make(pet,{...config,follow:zone,enabled:true,autoIdle:false,
                          onChange:id=>drawingEvents.push(id)});
  async function circle(steps=48,dt=15) {
    input('move',390,250);
    await tick(180);
    drawingEvents.length=0;
    for (let j=1;j<=steps;j++) {
      await tick(dt);
      const a=2*Math.PI*j/steps;
      input('move',Math.round(300+90*Math.cos(a)),Math.round(250+74*Math.sin(a)));
    }
    await tick(0);
  }
  await circle();
  await tick(129);
  check(!drawingEvents.some(id=>['brake','land','sparkle'].includes(id)),
        'the drawing must settle before reacting');
  await tick(1); expect(drawing,'sparkle');
  await tick(1999); expect(drawing,'sparkle');
  await tick(1); expect(drawing,'arrow');
  for (const x of [450,390,450,390]) { input('move',x,250); await tick(65); }
  await tick(100);
  check(!drawingEvents.includes('shiver'),'a shake bypassed the shared cooldown');
  await tick(1800);
  await circle(324,6); // high-frequency sampling exercises trail compaction
  await tick(140); expect(drawing,'sparkle');
  input('move',401,250); await tick(10); expect(drawing,'sparkle');
  input('move',402,250); await tick(10); expect(drawing,'walk');
  await tick(4050);
  for (const cancel of [
    ()=>zone.dispatchEvent(new Event('contextmenu')),
    ()=>window.dispatchEvent(new Event('blur')),
    ()=>input('move',390,250,document.getElementById('off')),
    ()=>input('down',390,250),
    ()=>input('move',551,250),
    ()=>{drawing.enable(false);drawing.enable(true);},
    ()=>tick(265),
  ]) {
    await circle();
    await cancel();
    await tick(150);
    input('up',390,250);
    check(!drawingEvents.includes('sparkle'),'a canceled gesture fired on return');
  }
  await circle(20,6);
  await tick(180);
  check(!drawingEvents.includes('sparkle'),'a momentary loop was misread');
  await circle();
  for (let j=0;j<17;j++) {
    input('move',390+j%3-1,250);
    await tick(16);
  }
  expect(drawing,'sparkle');
  drawing.destroy();

  const resting=make(pet,{...config,follow:zone,enabled:true});
  let x=200;
  for (const sequence of [
    ['curious','inspect','sing','dance'],
    ['curious','sweep','water','snack','yawn'],
    ['stretch','clap','laugh','love','sparkle'],
    ['surprise','shiver','sneeze','sigh','idea'],
  ]) {
    input('move',x++);
    await tick(5600); expect(resting,'arrow'); // prefetch must not advance the story
    await tick(411);
    for (const action of sequence) {
      expect(resting,action);
      await tick(50*counts[action]);
    }
    expect(resting,'arrow');
    await tick(4000); expect(resting,'nap');
    await tick(60000); expect(resting,'nap');
  }
  resting.destroy();

  for (const hz of [30,60,90,120,144]) {
    const step = 1000 / hz;
    for (const [x,y,id] of [
      [-1,0,'run'],[1,0,'run'],[0,1,'dive'],[0,-1,'rise'],
      [-1,-1,'climb'],[1,-1,'climb'],[-1,1,'glide'],[1,1,'glide']
    ]) {
      let floor;
      const demo=make(pet,{...config,follow:zone,enabled:true,autoIdle:false,
        onFrame:(frame,count,clip,flip)=>floor={frame,count,clip,flip}});
      input('move',400,300); await tick(step);
      for(let i=1;i<=hz*.22;i++){
        input('move',400+x*i*990/hz,300+y*i*990/hz);
        await tick(step);
      }
      expect(demo,id);
      const [a,b]=pixels(pet);
      check(x>0 ? b>a : a>b,'wrong mirror on '+id+' at '+hz);
      check(floor.clip===id && floor.count===counts[id] && floor.flip===(x>0) &&
        floor.frame===Math.max(a,b)-20,'mirror and ground out of phase');
      await tick(110); expect(demo,x===0?'land':'brake');
      await tick(810); expect(demo,'arrow');
      demo.destroy();
    }
  }
  for (const type of ['mouse','touch','pen']) {
    const drag=make(pet,{...config,follow:zone,touch:true,enabled:true});
    input('down',300,240,zone,type); await tick(130); expect(drag,'grab');
    input('move',308,250,zone,type); await tick(); expect(drag,'grabbing');
    input('move',310,283,zone,type); await tick(); expect(drag,'tug');
    input('move',300,245,zone,type); await tick(50); expect(drag,'tug');
    input('up',300,245,zone,type); await tick(); expect(drag,'land');
    await tick(815);
    if(type!=='touch')expect(drag,'arrow');
    else check(pet.style.visibility==='hidden','touch release leaked companion');
    drag.destroy();
  }

  for (const hz of [30, 60, 120]) {
    const dt = 1000 / hz;
    const demo = make(pet, {...config, follow:zone, enabled:true, autoIdle:false,
      exclude:['context', 'person']});
    let x = 35;
    input('move', x); await tick(dt);
    for (const [v, id] of [[130, 'walk'], [1350, 'run']]) {
      for (let i = 0; i < hz * .25; ++i) {
        x += v / hz;
        input('move', x);
        await tick(dt);
      }
      expect(demo, id);
    }
    await tick(100); expect(demo, 'brake');
    await tick(700); expect(demo, 'arrow');
    input('down', x); input('move', x + 16); await tick(dt);
    input('up', x + 16); await tick(100); expect(demo, 'arrow');
    input('down', x + 16, 150, zone, 'mouse', 2);
    await tick(); expect(demo, 'arrow');
    demo.play('context'); await tick(0); expect(demo, 'context');
    await tick(25000); expect(demo, 'arrow');
    demo.destroy();
    check(!queue.size, 'test retained a timer');
  }

  // Delay the decode of selected synthetic WebP sheets, including two slow
  // primary requests. No HTTP server or external image is involved.
  const large = document.getElementById('mirror');
  const flush = () => new Promise(resolve => setTimeout(resolve, 0));
  const originalDecode = HTMLImageElement.prototype.decode;
  const gates = new Map();
  HTMLImageElement.prototype.decode = function () {
    return gates.get(this.src)?.() ?? originalDecode.call(this);
  };
  function slow(alpha, side = 32) {
    const src = sheet(alpha, side, 6);
    let start, release;
    const started = new Promise(resolve => { start = resolve; });
    const wait = new Promise(resolve => { release = resolve; });
    gates.set(src, () => { start(); return wait; });
    return {
      src, cols:6,
      async ready() {
        let timer;
        const timeout = new Promise((_, reject) => {
          timer = setTimeout(() => reject(new Error('missing decode ' + alpha)), 4000);
        });
        try { await Promise.race([started, timeout]); } finally { clearTimeout(timer); }
      },
      async release() { release(); await flush(); },
    };
  }
  // Switch clothes with the first requested take still decoding. The last
  // selected frame belongs to that motion, not to the old wardrobe request.
  const late = slow(93, 16), history = [];
  const player = make(hero,{
    ...config,enabled:false,autoIdle:false,
    source:(look,id)=>look==='berry' && id==='link'
      ? {...late,frames:counts[id]} : config.source(look,id),
    onFrame:(i,n,id)=>history.push([id,i]),
  });
  player.play('link',{loop:true});
  await late.ready();
  player.seek(21);
  player.seek(7);
  player.setOutfit('daisy');
  await tick(0);
  await late.release();
  expect(player, 'link');
  check(history.at(-1).join()==='link,7' && pixels(hero)[0]===135, 'cold selection lost the chosen frame');
  await tick(800);
  check(!queue.size && !player.enabled && pixels(hero)[0]===135, 'scrub did not pause');
  player.setRate(.5);
  player.enable(true);
  await tick(0); await tick(400);
  check(pixels(hero)[0]===139, 'half speed did not preserve time');
  player.setRate(1.5);
  await tick(200);
  check(pixels(hero)[0]===145, 'speed change reset phase');
  player.seek(9999);
  check(!queue.size && pixels(hero)[0]===128+counts.link-1,'seek past end of clip');
  player.seek(-17);
  check(pixels(hero)[0]===128,'seek before start of clip');
  player.destroy();
  const small = {precision:slow(41, 16), 'zoom-in':slow(43, 16)};
  const hd = {
    arrow:slow(31), run:slow(48), daisy:slow(154),
    text:slow(66), sing:slow(77), dance:slow(88),
  };
  const changes = [];
  const mirrored = make(pet, {
    ...config, follow:zone, autoIdle:false, enabled:true,
    source:(look, id) => small[id] ? {...small[id], frames:counts[id]} : config.source(look, id),
    mirror:{canvas:large, source:(look, id) => {
      if (id === 'help') throw new Error('optional high-resolution sheet is missing');
      if (id === 'wait') return {...hd.run, frames:counts[id] - 1};
      const sheet = hd[look === 'daisy' ? look : id];
      return sheet ? {...sheet, frames:counts[id]} : config.source(look, id);
    }},
    onChange(id) {
      check(large.style.visibility === 'visible', 'onChange ran before the mirror was ready');
      changes.push(id);
    },
    onHide() {
      check(large.style.visibility === 'hidden', 'onHide ran before hiding the mirror');
      changes.push('hide');
    },
  });
  const pair = (little, big = little, right = false) => {
    const expected = v => right ? '0,' + v : v + ',0';
    check(pixels(pet).join() === expected(little), 'unexpected primary frame ' + pixels(pet));
    check(pixels(large).join() === expected(big), 'unexpected mirror frame ' + pixels(large));
  };
  const hidden = () => check(pet.style.visibility === 'hidden' &&
    large.style.visibility === 'hidden' && !queue.size, 'inactive mirror or timer');
  hidden();
  input('move', 100); await tick(0); await hd.arrow.ready();
  await tick(150); pair(23);
  input('move', 144); await tick(16); await hd.run.ready();
  expect(mirrored, 'run'); pair(20, 20, true);
  await hd.arrow.release(); pair(20, 20, true);
  input('move', 176); await tick(50); pair(21, 21, true);
  await hd.run.release(); pair(21, 49, true);
  // At this speed the feet ease slightly below 1×. Stay within the third
  // frame, clear of the exact 100 ms boundary, for the mirrored pair check.
  input('move', 140); await tick(57); pair(22, 50);
  check(changes.join() === 'arrow,run', 'mirror upgrade replayed a clip');
  mirrored.setOutfit('daisy'); await tick(0); await hd.daisy.ready(); pair(130);
  mirrored.setOutfit('berry'); await tick(0); await flush(); pair(22, 50);
  await hd.daisy.release(); pair(22, 50);
  mirrored.play('help', {loop:true}); await tick(0); await tick(250); pair(25);
  mirrored.play('wait', {loop:true}); await tick(0); await flush(); pair(20);

  mirrored.play('text', {loop:true}); await tick(0); await hd.text.ready();
  input('out', 140); await hd.text.release(); hidden(); pair(20);
  input('move', 140); await tick(0); await flush(); pair(20, 66);
  check(changes.slice(-3).join() === 'text,hide,text', 'same clip did not reshow');
  await tick(450); pair(29, 75); // a different row in the two atlases
  mirrored.play('sing', {loop:true}); await tick(0); await hd.sing.ready();
  mirrored.enable(false); mirrored.enable(false); await hd.sing.release(); hidden(); pair(20);
  mirrored.enable(true); hidden();
  input('move', 140); await tick(0); await flush(); pair(20, 77);
  check(changes.slice(-3).join() === 'sing,hide,sing', 'pause notification mismatch');
  mirrored.play('precision'); await small.precision.ready();
  mirrored.play('context'); await tick(0); await small.precision.release(); pair(20);
  mirrored.play('zoom-in'); await small['zoom-in'].ready();
  input('out', 140); await small['zoom-in'].release(); hidden();
  check(changes.slice(-2).join() === 'context,hide', 'stale primary replaced a newer request');
  mirrored.play('dance', {loop:true});
  input('move', 140); await tick(0); await hd.dance.ready();
  mirrored.destroy(); await hd.dance.release(); hidden(); pair(20);
  check(changes.slice(-2).join() === 'dance,hide', 'destroy revived the mirror');
  // Scrolling to downloads should leave only the small pointer clock and
  // should not decode a second, large atlas for every direction change.
  const Observe = window.IntersectionObserver;
  let visibility, disconnected = false;
  window.IntersectionObserver = class {
    constructor(callback) { visibility = shown => callback([{isIntersecting:shown}]); }
    observe(node) { check(node === large,'observing the cursor instead of the stage'); }
    disconnect() { disconnected = true; }
  };
  const upgrades = [], pending = slow(57);
  const deferred = make(pet,{
    ...config, follow:zone, enabled:true, autoIdle:false,
    mirror:{canvas:large, source:(look,id)=>{
      upgrades.push(id); return {...pending, frames:counts[id]};
    }},
  });
  visibility(false);
  input('move',235); await tick(0);
  deferred.play('joy',{loop:true}); await tick(0); await tick(200);
  check(pixels(pet)[0]===24 && !upgrades.length,'loaded a hidden mirror or stopped following');
  visibility(true); pair(24);
  await pending.ready();
  visibility(false); await tick(100); visibility(true); pair(26);
  await pending.release(); pair(26,63);
  visibility(false); await tick(50); visibility(true); pair(27,64);
  check(upgrades.join()==='joy','visibility duplicated the high resolution read');
  deferred.destroy(); visibility(true); hidden();
  check(disconnected, 'stage observer survived cleanup');
  window.IntersectionObserver = Observe;
  // A cold follower can reuse a loaded cover while the real atlas is
  // delayed. Its poster is not a clip and must not advance the mirror.
  const coldSheets={berry:slow(134,16),daisy:slow(101,16)};
  const cover=new Image();
  cover.src=sheet(39,16,1);
  await cover.decode();
  const firstFrames=[];
  const cold=make(pet,{
    ...config,follow:zone,enabled:true,autoIdle:false,mirror:{canvas:large},
    source:(look,id)=>({...coldSheets[look],frames:counts[id]}),
    poster:look=>look==='berry'?cover:null,
    onFrame:i=>firstFrames.push(i),
  });
  input('move',100); await tick(0); await coldSheets.berry.ready();
  check(pet.style.visibility==='visible' && pixels(pet)[0]===39 &&
    large.style.visibility==='hidden' && !firstFrames.length, 'missing cold-start cover');
  cold.setOutfit('daisy'); await tick(0); await coldSheets.daisy.ready();
  await coldSheets.berry.release();
  check(pet.style.visibility==='hidden' && !firstFrames.length, 'old cover or atlas after a switch');
  await coldSheets.daisy.release(); pair(101);
  check(firstFrames.join()==='0','cover skipped the actual first frame');
  cold.destroy(); hidden();
  HTMLImageElement.prototype.decode = originalDecode;

  for (const mode of ['absent', 'same', 'shared-url', 'save-data']) {
    let reads = 0, secondary = 0;
    const source = (...args) => { reads++; return config.source(...args); };
    const mirror = {canvas:large};
    if (mode === 'same') mirror.source = source;
    if (mode === 'shared-url' || mode === 'save-data') {
      mirror.source = (...args) => { secondary++; return config.source(...args); };
    }
    if (mode === 'save-data') Object.defineProperty(navigator, 'connection',
      {value:{saveData:true}, configurable:true});
    const player = make(pet, {...config, source, mirror, enabled:true, follow:zone});
    input('move', 180); await tick(0); await tick(50); pair(21);
    check(reads === 1 && secondary === Number(mode === 'shared-url'), 'duplicate read ' + mode);
    player.destroy(); hidden();
    if (mode === 'save-data') delete navigator.connection;
  }
  const failed = [];
  const wardrobe = make(pet, {
    follow:zone, enabled:true, mirror:{canvas:large},
    source:(look, id) => look === 'missing' ? null : config.source(look, id),
    onError:id => failed.push(id),
  });
  input('move', 115); await tick(0); pair(20);
  wardrobe.setOutfit('missing'); await tick(0); hidden();
  check(failed.join() === 'arrow', 'failed primary sheet did not report its error');
  wardrobe.setOutfit('daisy'); input('move', 115); await tick(0); pair(128);
  wardrobe.destroy(); hidden();
  check(errors.join() === 'invalid', 'unexpected asset failure');
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chrome', default='/usr/bin/chromium')
    args = parser.parse_args()
    counts = {
        clip['id']: clip['frames']
        for name in ('states', 'reactions')
        for clip in json.loads((ROOT / 'art' / (name + '.json')).read_text(encoding='utf-8'))
    }
    module = (ROOT / 'site/motion.js').read_text(encoding='utf-8')
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chrome)
        for reduce in (False, True):
            page = browser.new_page(offline=True, viewport={'width': 800, 'height': 600},
                                    reduced_motion='reduce' if reduce else 'no-preference')
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.set_content(HTML)
            page.add_script_tag(type='module', content=module+'\nwindow.make = createMascot;')
            page.evaluate(RUN, {'counts': counts, 'reduce': reduce})
            page.close()
            assert not errors, errors
        browser.close()
    print('OK: timing, outfits, reduced motion, pointer, shake, drawing, rest, touch, mirror sync, slow loads, cleanup')


if __name__ == '__main__':
    main()
