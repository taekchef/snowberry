/* Snowberry Studio. Plain scripts load from a disk folder as well as HTTP. */
(() => {
  'use strict';
  const $ = selector => document.querySelector(selector);
  const $$ = selector => Array.from(document.querySelectorAll(selector));
  const on = (target, kind, callback, opts) => target.addEventListener(kind, callback, opts);
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(v, hi));
  const wrap = (v, n) => (v % n + n) % n;
  const setPressed = (button, isPressed) => button.setAttribute('aria-pressed', String(isPressed));
  const setIcon = (button, icon) => button.querySelector('use').setAttribute('href', '#' + icon);
  const byId = id => states.find(item => item.id === id);
  const { states, columns, fps, hero, card, sizes, turn } = window.Snowberry;
  const native = window.Snowberry.native;
  const tick = 1000 / fps;
  const pausedOS = window.matchMedia('(prefers-reduced-motion: reduce)');
  const coarse = window.matchMedia('(pointer: coarse)');
  const read = key => {
    try { return localStorage.getItem('sb.' + key); } catch { return null; }
  };
  const save = (key, value) => {
    try { localStorage.setItem('sb.' + key, String(value)); } catch { /* storage optional */ }
  };
  const app = window.Snowberry;
  const initial = new URLSearchParams(location.search).get('outfit') || read('outfit');
  app.outfit = app.outfits.includes(initial) ? initial : app.outfits[0];
  const media = () => 'media/' + app.outfit + '/';
  const actionPage = key => 'model.html?outfit=' + app.outfit + '&clip=' + key;
  const modal = $('#viewer');
  const lab = $('#lab');
  const isModel = id => ['wave','spin','clay','wire'].includes(id);
  const announce = text => { $('#status').textContent = text; };
  const playSwitch = $('#motion');
  let motion = read('motion') === null ? !pausedOS.matches : read('motion') === 'true';
  let cursorSize = sizes.includes(Number(read('size'))) ? Number(read('size')) : 64;
  let category = '全部';
  let list = states;
  let current = states[0];
  let chosen = null;
  let overCard = null;
  let activeCard = null;
  let lastInput = null;
  let inView = true;
  let epoch = performance.now();

  // Keep only a handful of decoded sprite sheets. Loading a page does not load
  // the complete three-dimensional collection.
  const sheets = new Map();
  function sheet(id) {
    if (!sheets.has(id)) {
      const image = new Image();
      image.decoding = 'async';
      image.src = media() + (isModel(id) ? '' : 'clips/') + id + '.webp';
      image.onerror = () => {
        if (sheets.get(id) !== image) return;
        if (id === 'spin') stopSpin();
        if (liveId === id) clearLive();
      };
      sheets.set(id, image);
    }
    const image = sheets.get(id);
    if (sheets.size > 6) {
      const pinned = new Set(['wave', 'spin', id, liveId, current.id, overCard?.dataset.tool]);
      for (const key of sheets.keys()) {
        if (sheets.size <= 6) break;
        if (!pinned.has(key)) sheets.delete(key);
      }
    }
    return image.complete && image.naturalWidth ? image : null;
  }

  const paintRecord = new WeakMap();
  function paint(canvas, id, frame) {
    const stamp = app.outfit + '.' + id + '.' + frame;
    if (paintRecord.get(canvas) === stamp) return true;
    const source = sheet(id);
    if (!source) return false;
    const s = (isModel(id)) ? hero : card;
    const context = canvas.getContext('2d');
    context.clearRect(0, 0, canvas.width, canvas.height);
    context.imageSmoothingQuality = 'high';
    context.drawImage(source, frame % columns * s, Math.floor(frame/columns) * s,
                      s, s, 0, 0, canvas.width, canvas.height);
    paintRecord.set(canvas, stamp);
    return true;
  }

  // Figure and turntable. Rotation uses 48 real camera views, never a CSS flip.
  const model = $('#mascot');
  const table = $('#turntable');
  const spinButton = $('#spin');
  let angle = 0, rotation = false, autoSpin = false, dragStart = null;
  let spinEpoch = 0, resetTime = 0, spinFrom = 0;
  function setAngle(n) {
    angle = wrap(Math.round(n), turn);
    const degrees = Math.round(angle*360/turn);
    table.setAttribute('aria-valuenow', String(degrees));
    table.setAttribute('aria-valuetext', degrees + ' 度');
  }
  function stopSpin() {
    rotation = autoSpin = false;
    resetTime = 0;
    setAngle(0);
    setPressed(spinButton, false);
    spinButton.querySelector('span').textContent = '拖动旋转';
    table.classList.remove('loading');
  }
  function startSpin() {
    if (coarse.matches && !motion) {
      rotation = true;
      setAngle(angle + turn/8);
      resetTime = performance.now()+3200;
      return;
    }
    rotation = autoSpin = true;
    spinEpoch = 0;
    spinFrom = angle;
    setPressed(spinButton, true);
    spinButton.querySelector('span').textContent = '回到正面';
  }
  on(spinButton, 'click', () => (autoSpin || (rotation && motion)) ? stopSpin() : startSpin());
  on(table, 'pointerdown', event => {
    if (event.button !== 0 || !event.isPrimary) return;
    dragStart = { x: event.clientX, angle, id: event.pointerId, moved: false };
    table.setPointerCapture(event.pointerId);
    autoSpin = false;
    setPressed(spinButton, false);
    resetTime = 0;
    sheet('spin');
  });
  on(table, 'pointermove', event => {
    if (!dragStart || dragStart.id !== event.pointerId) return;
    const dx = event.clientX-dragStart.x;
    if (Math.abs(dx) < 3 && !dragStart.moved) return;
    dragStart.moved = rotation = true;
    setAngle(dragStart.angle + dx * turn / table.clientWidth);
  });
  function releaseSpin(event) {
    if (!dragStart || dragStart.id !== event.pointerId) return;
    const moved = dragStart.moved;
    dragStart = null;
    if (event.type === 'pointercancel') stopSpin();
    else if (moved) resetTime = performance.now()+2600;
    else if (rotation) stopSpin();
    else startSpin();
  }
  on(table, 'pointerup', releaseSpin);
  on(table, 'pointercancel', releaseSpin);
  on(table, 'keydown', event => {
    if (['ArrowRight','ArrowLeft','ArrowUp','ArrowDown','Home','End','Enter',' '].includes(event.key)) {
      event.preventDefault();
      if (event.key === 'Enter' || event.key === 'Home' || event.key === ' ') return stopSpin();
      rotation = true;
      autoSpin = false;
      resetTime = 0;
      setAngle(event.key === 'End' ? turn-1 : angle + (['ArrowRight','ArrowUp'].includes(event.key) ? 1 : -1));
    }
  });
  function figure(now) {
    if (!inView) return;
    if (rotation && resetTime && now > resetTime) stopSpin();
    if (rotation) {
      if (!sheet('spin')) { table.classList.add('loading'); return; }
      table.classList.remove('loading');
      if (autoSpin) {
        if (!spinEpoch) spinEpoch = now;
        const diff = Math.floor((now-spinEpoch)/62);
        if (diff >= turn) stopSpin();
        else setAngle(spinFrom+diff);
      }
    }
    const clip = rotation ? 'spin' : 'wave';
    const frame = rotation ? angle : motion ? Math.floor((now-epoch)/tick) % states[0].frames : 0;
    if (paint(model, clip, Math.max(0, frame)) && !$('#hello').hidden) $('#hello').hidden = true;
  }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(entries => { inView = entries[0].isIntersecting; }).observe(table);
  }

  // Gallery, filter controls and background options.
  const grid = $('#cards');
  const wall = $('#wall');
  let playGrid = motion && new URLSearchParams(location.search).get('play') === 'all';
  function updateGrid() {
    setPressed(wall, playGrid);
    setIcon(wall, playGrid ? 'pause' : 'play');
    wall.title = (playGrid ? '停止播放' : '一起播放')+'这 '+list.length+' 款指针';
    wall.setAttribute('aria-label',wall.title);
    for (const b of grid.children) {
      const image = b.querySelector('img');
      const running = playGrid && !b.hidden;
      const src = media() + (running ? 'loops/'+b.dataset.tool+'.webp' : 'stills/'+b.dataset.tool+'.png');
      if (image.getAttribute('src')===src) continue;
      image.loading = running ? 'lazy' : 'eager';
      image.onerror = running ? () => {
        image.onerror=null;
        image.src=media()+'stills/'+b.dataset.tool+'.png';
      } : null;
      image.src = src;
    }
  }
  on(wall,'click',() => {
    stopCard();
    playGrid=!playGrid;
    if (playGrid && !motion) {
      motion=true;
      motionState();
    }
    updateGrid();
    announce(playGrid?'正在播放 '+list.length+' 款指针':'已停止图鉴动画');
  });
  const groups = ['全部', ...new Set(states.map(item => item.group))];
  function makeButton(text, container, action) {
    const button = document.createElement('button');
    button.textContent = text;
    button.type = 'button';
    on(button, 'click', action);
    container.append(button);
    return button;
  }
  for (const group of groups) {
    const button = makeButton(group, $('.filters'), () => filter(group));
    setPressed(button, group === category);
  }
  function filter(group) {
    category = group;
    list = group === '全部' ? states : states.filter(item => item.group === group);
    $$('.filters button').forEach(btn => setPressed(btn, btn.textContent === group));
    $('#total').textContent = String(list.length);
    stopCard();
    for (const btn of grid.children) btn.hidden = !list.includes(byId(btn.dataset.tool));
    updateGrid();
    announce('已显示 ' + list.length + ' 款指针');
  }
  function changePaper(value) {
    const swatches = $$('.swatch');
    if (!swatches.some(b => b.dataset.paper === value)) value = 'milk';
    document.body.dataset.bg = value;
    swatches.forEach(b => setPressed(b, b.dataset.paper === value));
    save('paper', value);
  }
  for (const swatch of $$('.swatch')) on(swatch,'click',() => changePaper(swatch.dataset.paper));
  changePaper(read('paper'));
  let hoverEpoch = 0;
  function stopCard() {
    if (overCard) {
      overCard.querySelector('img').hidden = false;
      overCard.querySelector('canvas').hidden = true;
    }
    overCard = null;
  }
  function startCard(button) {
    stopCard();
    if (playGrid) return;
    overCard = button;
    hoverEpoch = performance.now();
  }
  function animateCard(now) {
    if (!overCard || !motion || modal.open) return;
    const state = byId(overCard.dataset.tool);
    const frame = Math.max(0, Math.floor((now-hoverEpoch)/tick)) % state.frames;
    const canvas = overCard.querySelector('canvas');
    if (paint(canvas, state.id, frame) && canvas.hidden) {
      canvas.hidden = false;
      overCard.querySelector('img').hidden = true;
    }
  }
  states.forEach(state => {
    const button = makeButton('', grid, () => showViewer(state, button));
    button.className = 'card';
    button.dataset.tool = state.id;
    button.setAttribute('aria-haspopup','dialog');
    button.innerHTML = '<span class="card-art"><img alt="" width="256" height="256" src="' + media() + 'stills/' +
      state.id + '.png"><canvas hidden aria-hidden="true" width="256" height="256"></canvas></span>' +
      '<span>' + state.name + '</span>';
    on(button,'pointerenter',e => { if (e.pointerType !== 'touch') startCard(button); });
    on(button,'pointerleave',() => { if (overCard === button) stopCard(); });
    on(button,'focus',() => { if (button.matches(':focus-visible')) startCard(button); });
    on(button,'blur',() => { if (overCard === button) stopCard(); });
  });

  // Preview dialog. The timeline also works when global autoplay is off.
  const seek = $('#seek');
  const loop = $('#loop');
  const still = $('#still');
  const marker = $('#pin');
  const raw = $('#raw-frame');
  const sample = $('#sample');
  const reading = $('#reading');
  let playing = false, offset = 0, start = 0, index = 0;
  let mode = 'art', packet = null, lastReadout = '';
  function changeMode(value) {
    mode = value;
    sample.dataset.view = mode;
    for (const b of $$('#inspect button')) setPressed(b,b.dataset.view===mode);
    still.hidden = mode!=='art';
    loop.hidden = true;
    raw.hidden = true;
    reading.hidden = mode==='art' || !!packet;
    displayFrame(performance.now());
  }
  function readFile(state) {
    const outfit = app.outfit;
    packet = native.peek(state.id);
    $('#fallback').hidden = true;
    $('#individual').hidden = $('#inspect').hidden = !native.available;
    for (const b of $$('#individual button')) b.disabled = !packet;
    changeMode(native.available ? mode : 'art');
    native.get(state).then(data => {
      if (current!==state || outfit!==app.outfit) return;
      packet = data;
      $('#individual').hidden = $('#inspect').hidden = !data;
      $('#fallback').hidden = !!data;
      if (data) {
        for (const b of $$('#individual button')) b.disabled = false;
        displayFrame(performance.now());
      } else changeMode('art');
    });
  }
  for (const btn of $$('#inspect button')) on(btn, 'click', () => changeMode(btn.dataset.view));
  for (const btn of $$('#individual button')) on(btn,'click', () => {
    if (!packet) return;
    const ext = btn.dataset.format;
    const file = new Blob([packet.bytes(ext)], {type:'application/octet-stream'});
    const link = document.createElement('a');
    const href = URL.createObjectURL(file);
    link.href = href;
    link.download = current.id+'.'+ext;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(href),30000);
  });
  function setPlay(on) {
    playing = on;
    offset = index;
    start = performance.now();
    setIcon($('#local-play'), playing ? 'pause' : 'play');
    $('#local-play').setAttribute('aria-label', playing ? '暂停动作' : '播放动作');
  }
  function coordinates() {
    const [x,y] = current.hotspots[cursorSize];
    sample.style.setProperty('--sample-size',cursorSize+'px');
    $('#coords').textContent = '(' + x + ', ' + y + ') px';
    marker.style.left = (x+.5)/cursorSize*100+'%';
    marker.style.top = (y+.5)/cursorSize*100+'%';
  }
  function sizeTo(n) {
    cursorSize = n;
    save('size', n);
    $$('.sizes button').forEach(b => setPressed(b, Number(b.dataset.size) === n));
    live.style.width = live.style.height = n + 'px';
    coordinates();
    if (liveId && lastInput) positionLive();
  }
  function chooseState(state) {
    current = state;
    $('#position').textContent = String(list.indexOf(state)+1).padStart(2,'0') + ' / ' + String(list.length).padStart(2,'0');
    $('#viewer-title').textContent = state.name + ' · ' + state.action;
    $('#cue').textContent = state.cue;
    $('#scope').textContent = state.role ? 'Windows · '+state.role : '应用扩展';
    seek.max = state.frames-1;
    index = state.still;
    $('#viewer [data-3d]').href = actionPage(state.id);
    still.src = media() + 'stills/' + state.id + '.png';
    $('#save-loop').href = media()+'loops/'+state.id+'.webp';
    $('#save-loop').download = 'Snowberry-'+app.outfit+'-'+state.id+'.webp';
    still.hidden = false;
    loop.hidden = true;
    setPlay(motion);
    coordinates();
    readFile(state);
  }
  function showViewer(state, button) {
    clearLive();
    stopCard();
    activeCard = button;
    chooseState(state);
    modal.showModal();
    document.body.classList.add('locked');
  }
  function step(delta) { chooseState(list[wrap(list.indexOf(current)+delta, list.length)]); }
  function displayFrame(now) {
    if (playing) index = (offset + Math.max(0, Math.floor((now-start)/tick))) % current.frames;
    const readout = (index+1) + ' / ' + current.frames;
    if (lastReadout!==readout) {
      seek.value = index;
      $('#frame').textContent = readout;
      lastReadout = readout;
    }
    if (mode!=='art') {
      if (packet) {
        packet.draw(raw,cursorSize,index);
        if (raw.hidden) {
          raw.hidden = false;
          reading.hidden = true;
        }
      }
      return;
    }
    if (paint(loop, current.id, index)) {
      if (!still.hidden) still.hidden = true;
      if (loop.hidden) loop.hidden = false;
    }
  }
  on(seek, 'input', () => { index = Number(seek.value); setPlay(false); displayFrame(performance.now()); });
  on($('#local-play'), 'click', () => setPlay(!playing));
  on($('#show-pin'), 'click', e => { marker.hidden = !marker.hidden; setPressed(e.currentTarget, !marker.hidden); });
  on($('#prev'), 'click', () => step(-1));
  on($('#next'), 'click', () => step(1));
  on($('#dismiss'), 'click', () => modal.close());
  on(modal, 'click', e => {
    if (e.target !== modal) return;
    const r = modal.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) modal.close();
  });
  on(modal, 'close', () => {
    document.body.classList.remove('locked');
    if (activeCard && !activeCard.hidden) activeCard.focus({preventScroll:true});
  });
  on(modal, 'keydown', e => {
    if (e.target === seek) return;
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
      e.preventDefault();
      step(e.key === 'ArrowRight'?1:-1);
    }
  });

  // Actual click coordinates always belong to the browser. Only the artwork
  // moves. The canvas never receives pointer events or changes hit testing.
  const live = $('#live');
  let liveId = null, liveEpoch = 0, liveTouch = false, nativeTimer = 0;
  const topLayer = $('#testbar');
  function clearLive() {
    clearTimeout(nativeTimer);
    document.documentElement.classList.remove('custom');
    live.hidden = true;
    liveId = null;
  }
  function positionLive() {
    const [x,y] = byId(liveId).hotspots[cursorSize];
    live.style.transform = 'translate3d(' + (lastInput.x-x) + 'px,' + (lastInput.y-y) + 'px,0)';
  }
  function updateLive(event) {
    if (!event.isPrimary || modal.open || lab.open) return;
    lastInput = { x: event.clientX, y: event.clientY };
    const touch = event.pointerType === 'touch';
    const target = event.target.closest?.('[data-tool]');
    // A pinned trial follows the pointer over normal links and buttons, too.
    // Keep the exit bar on the system cursor so the user can always leave.
    const avoid = event.target.closest?.(chosen ? '#testbar' :
      '#testbar,.mast,.sizes,#turntable,#spin,.edition,.hero-actions');
    const id = avoid ? null : chosen?.id || target?.dataset.tool;
    if (!id || (touch && (!event.buttons || (!chosen && !target?.closest('.playground'))))) {
      clearLive();
      return;
    }
    if (id !== liveId) {
      clearLive();
      liveEpoch = performance.now();
      liveId = id;
      // The high-resolution clip is the instant fallback. Once the pointer
      // settles on a card, use the actual Windows bitmap for the live cursor.
      if (!native.peek(id)) {
        nativeTimer = setTimeout(() => {
          if (liveId===id) native.get(byId(id));
        },target?.closest('.playground') ? 0 : 140);
      }
    }
    liveTouch = touch;
    positionLive();
    updateFrame(performance.now());
  }
  function updateFrame(now) {
    if (!liveId || !lastInput || modal.open) return;
    const state = byId(liveId);
    const frame = motion ? Math.max(0, Math.floor((now-liveEpoch)/tick)) % state.frames : 0;
    const exact = chosen===state && packet && current===state ? packet : native.peek(liveId);
    if (exact) {
      paintRecord.delete(live);
      exact.draw(live,cursorSize,frame);
    } else {
      if (live.dataset.source) {
        delete live.dataset.source;
        live.width = live.height = card;
      }
      if (!paint(live,liveId,frame)) return;
    }
    if (live.hidden) {
      live.hidden = false;
      if (!liveTouch) document.documentElement.classList.add('custom');
    }
  }
  function use(state) {
    chosen = state;
    topLayer.hidden = !state;
    clearLive();
    if (!state) return;
    native.get(state);
    $('#in-use').textContent = state.name + (coarse.matches ? ' · 触摸试用' : ' · ' + cursorSize + ' px');
    topLayer.querySelector('img').src = media() + 'stills/'+state.id+'.png';
    announce('正在试用' + state.name + '，按 Esc 或结束试用退出');
  }
  on($('#use'), 'click', () => { modal.close(); use(current); });
  on($('#exit'), 'click', () => use(null));
  on(document,'keydown',e => { if (e.key === 'Escape' && !modal.open && !lab.open) use(null); });
  on(document,'pointermove',updateLive);
  on(document,'pointerdown',updateLive);
  on(document,'pointerup',e => { if (e.pointerType === 'touch') clearLive(); else updateLive(e); });
  on(document,'pointercancel',clearLive);
  on(document.documentElement,'pointerleave',clearLive);
  on(window,'blur',clearLive);
  on(window,'scroll',clearLive,{passive:true});
  for (const group of $$('.sizes')) {
    const label = document.createElement('span');
    label.textContent = '指针大小';
    group.append(label);
    for (const n of sizes) {
      const btn = makeButton(n+'px', group, () => { sizeTo(n); if (chosen) use(chosen); });
      btn.dataset.size = n;
    }
  }
  sizeTo(cursorSize);

  // The practice desk.
  const fruit = $('#fruit'), basket = $('#basket'), harvest = $('#harvest');
  let dragging = null, berries = 0;
  function resetFruit() {
    fruit.style.transform = '';
    fruit.dataset.tool = 'grab';
    basket.classList.remove('near');
    dragging = null;
  }
  function score() {
    resetFruit();
    if (berries >= 3) return;
    berries++;
    const pick = document.createElement('img');
    pick.alt = '';
    pick.src = 'media/berry.webp';
    harvest.append(pick);
    $('#score').textContent = berries + ' / 3';
    $('#drag-note').textContent = berries === 3 ? '装满啦，今天大丰收！' : '收到了，再来一颗！';
    if (berries === 3) {
      fruit.hidden = true;
      $('#reset').focus({preventScroll:true});
    }
  }
  function inBasket() {
    const f = fruit.getBoundingClientRect();
    const r = basket.getBoundingClientRect();
    return Math.abs(f.left+f.width/2-r.left-r.width/2) < r.width*.62 &&
           Math.abs(f.top+f.height/2-r.top-r.height/2) < r.height*.68;
  }
  on(fruit, 'pointerdown', e => {
    if (e.button !== 0 || !e.isPrimary) return;
    e.preventDefault();
    dragging = { id:e.pointerId, x:e.clientX, y:e.clientY };
    fruit.setPointerCapture(e.pointerId);
    fruit.dataset.tool = 'grabbing';
    $('#drag-note').textContent = '把草莓送进篮子';
  });
  on(fruit, 'pointermove', e => {
    if (dragging?.id !== e.pointerId) return;
    fruit.style.transform = 'translate('+(e.clientX-dragging.x)+'px,'+(e.clientY-dragging.y)+'px) rotate(12deg)';
    basket.classList.toggle('near',inBasket());
  });
  on(fruit, 'pointerup', e => {
    if (dragging?.id !== e.pointerId) return;
    if (inBasket()) score();
    else {
      resetFruit();
      $('#drag-note').textContent = '差一点，再试试吧';
    }
  });
  on(fruit,'pointercancel',resetFruit);
  on(fruit,'lostpointercapture',() => { if (dragging) resetFruit(); });
  on(fruit,'click',e => { if (e.detail === 0) score(); });
  on($('#reset'),'click',() => {
    berries = 0;
    resetFruit();
    harvest.replaceChildren();
    fruit.hidden = false;
    $('#score').textContent = '0 / 3';
    $('#drag-note').textContent = '抓起草莓，拖到右边';
  });
  const letter = $('#letter');
  const countChars = () => { $('#count').textContent = letter.value.length + ' / 48'; };
  countChars();
  on(letter,'input',countChars);
  const target = $('#target');
  const points = [[.32,.39],[.75,.68],[.16,.81],[.86,.16],[.51,.63]];
  let hits = 0;
  function showTarget() {
    $('#hits').textContent = hits + ' / 5';
    const done = hits === points.length;
    target.hidden = done;
    $('#meadow').classList.toggle('complete',done);
    if (done) {
      $('#shot-note').textContent = '五朵小花都点中了！';
      $('#replay').focus({preventScroll:true});
      return;
    }
    target.style.left = 'calc('+(points[hits][0]*100)+'% + '+((.5-points[hits][0])*55)+'px)';
    target.style.top = 'calc('+(points[hits][1]*100)+'% + '+((.5-points[hits][1])*55)+'px)';
    $('#shot-note').textContent = hits ? '再点下一朵的花心' : '用十字准星瞄准花心';
  }
  function hitFlower(e) {
    if (target.hidden) return;
    const r = target.getBoundingClientRect();
    const dx = e.clientX-r.x-r.width/2, dy = e.clientY-r.y-r.height/2;
    const distance = Math.hypot(dx,dy);
    const touch = e.pointerType === 'touch';
    if ((touch || e.detail) && distance > r.width * (touch ? .45 : .23)) {
      $('#shot-note').textContent = '再靠近一点黄色花心';
      return;
    }
    hits++;
    showTarget();
  }
  // A tap that dismisses text selection may not generate a compatibility
  // click. Use the primary touch release and count the synthetic click once.
  let flowerTap = null, tapTime = -Infinity;
  on(target,'pointerdown',e => {
    if (e.isPrimary && e.pointerType==='touch') flowerTap = e.pointerId;
  });
  on(target,'pointercancel',e => { if (flowerTap===e.pointerId) flowerTap = null; });
  on(target,'pointerup',e => {
    if (flowerTap!==e.pointerId) return;
    flowerTap = null;
    tapTime = performance.now();
    hitFlower(e);
    if (document.activeElement===letter) letter.blur();
  });
  on(target,'click',e => {
    if (e.detail && (e.pointerType==='touch' || (!e.pointerType && performance.now()-tapTime<650))) return;
    hitFlower(e);
  });
  on($('#replay'),'click',() => { hits = 0; showTarget(); });
  showTarget();

  // Inspection view. The same camera and pose are sampled at the same angles.
  const orbit = $('#orbit');
  const orbitPlay = $('#orbit-play');
  const dial = $('#angle');
  const notes = {
    spin:'左右拖动看一圈。下载 .blend 可编辑模型和动作。',
    clay:'去掉服装和毛发的色彩，观察脸颊、耳窝与裙摆的体积。',
    wire:'展示原网格的部分边线，便于小屏查看。完整拓扑可在 Blender 中查看。'
  };
  let view = 'spin', orbitPos = 0, rolling = false, orbitDrag = null, orbitTime = 0;
  function roll(enabled) {
    rolling = enabled;
    orbitTime = performance.now();
    setIcon(orbitPlay, rolling ? 'pause' : 'play');
    setPressed(orbitPlay,rolling);
    orbitPlay.setAttribute('aria-label', rolling?'暂停旋转':'自动旋转');
  }
  function orbitTo(n) {
    orbitPos = wrap(Math.round(n),turn);
    dial.value = orbitPos;
    $('#degrees').textContent = (orbitPos*360/turn) + '°';
    dial.setAttribute('aria-valuetext', (orbitPos*360/turn) + ' 度');
  }
  function selectMaterial(id) {
    view = id;
    for (const b of $$('.lab-tabs button')) setPressed(b,b.dataset.look === id);
    $('#model-note').textContent = notes[id];
    $('.lab-stage').dataset.mode = id;
  }
  function showAngle(now) {
    const image = sheet(view);
    if (image && rolling && now-orbitTime >= 78) {
      orbitTo(orbitPos+1);
      orbitTime = now;
    }
    const ready = paint(orbit,view,orbitPos);
    const msg = $('#orbit-wait');
    if (msg.hidden!==ready) msg.hidden = ready;
    if (!ready) {
      const failed = sheets.get(view)?.complete;
      const message = failed ? '视图未能载入，请检查预览文件是否完整。' : '正在载入模型视图…';
      if (msg.textContent !== message) msg.textContent = message;
    }
  }
  on($('#model-link'),'click', () => {
    clearLive();
    stopCard();
    orbitTo(angle);
    roll(false);
    selectMaterial('spin');
    showAngle(performance.now());
    lab.showModal();
    document.body.classList.add('locked');
  });
  on($('#close-lab'),'click', () => lab.close());
  on(lab,'click',e => {
    if (e.target !== lab) return;
    const r = lab.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) lab.close();
  });
  on(lab,'close', () => {
    document.body.classList.remove('locked');
    roll(false);
    sheets.delete('clay');
    sheets.delete('wire');
    if (hamburger.offsetWidth) hamburger.focus({preventScroll:true});
  });
  for (const btn of $$('.lab-tabs button')) on(btn,'click', () => selectMaterial(btn.dataset.look));
  on(dial,'input', () => { roll(false); orbitTo(Number(dial.value)); });
  on(orbitPlay,'click', () => roll(!rolling));
  on($('#straight'),'click',() => { roll(false); orbitTo(0); });
  on(orbit,'pointerdown', e => {
    if (e.button !== 0 || !e.isPrimary) return;
    roll(false);
    orbitDrag = { x:e.clientX, id:e.pointerId, pos:orbitPos };
    orbit.setPointerCapture(e.pointerId);
  });
  on(orbit,'pointermove',e => {
    if (orbitDrag?.id === e.pointerId) orbitTo(orbitDrag.pos + turn*(e.clientX-orbitDrag.x)/orbit.clientWidth);
  });
  on(orbit,'lostpointercapture', () => { orbitDrag = null; });

  // Keep the pointer, views and downloads on one outfit, even during a slow load.
  function outfitUI() {
    const outfit = app.outfit[0].toUpperCase()+app.outfit.slice(1);
    const name = $('[data-costume="'+app.outfit+'"]').title;
    document.body.dataset.outfit = app.outfit;
    for (const b of $$('[data-costume]')) setPressed(b,b.dataset.costume===app.outfit);
    for (const el of $$('[data-costume-label]')) el.textContent = name;
    for (const el of $$('[data-scheme]')) el.textContent = 'Flurry'+outfit;
    for (const a of $$('[data-mix]')) a.href = 'mix.html?outfit='+app.outfit;
    for (const a of $$('[data-zip]')) {
      a.href = 'Snowberry-'+outfit+'.zip';
      a.title = '下载雪美' + name + ' · 动态和静态 Windows 指针';
    }
    $('#blend').href = app.outfit==='berry' ? 'Snowberry.blend' : 'Snowberry-'+outfit+'.blend';
    for (const a of $$('[data-3d]')) a.href = actionPage('arrow');
    $('#hello').src = media() + 'hello.webp';
    updateGrid();
    save('outfit',app.outfit);
    return name;
  }
  for (const b of $$('[data-costume]')) on(b,'click',() => {
    if (app.outfit === b.dataset.costume) return;
    stopSpin();
    stopCard();
    clearLive();
    packet = null;
    sheets.clear();
    app.outfit = b.dataset.costume;
    for (const canvas of [model,orbit,loop]) {
      canvas.getContext('2d').clearRect(0,0,canvas.width,canvas.height);
      paintRecord.delete(canvas);
    }
    epoch = performance.now();
    const name = outfitUI();
    $('#hello').hidden = false;
    if (chosen) use(chosen);
    try {
      const url = new URL(location.href);
      url.searchParams.set('outfit',app.outfit);
      history.replaceState(null,'',url);
    } catch { /* Optional for file URLs. */ }
    announce('已换上' + name + '。指针和下载文件已同步。');
  });
  outfitUI();
  const nav = $('#links');
  const hamburger = $('.hamburger');
  function toggleMenu(open) {
    nav.classList.toggle('open',open);
    setIcon(hamburger, open ? 'close' : 'menu');
    hamburger.setAttribute('aria-expanded', String(open));
    hamburger.setAttribute('aria-label', open ? '关闭导航' : '打开导航');
  }
  on(hamburger,'click',() => toggleMenu(!nav.classList.contains('open')));
  on(document,'click',e => { if (!hamburger.contains(e.target) && nav.classList.contains('open')) toggleMenu(false); });
  on(document,'keydown',e => { if (e.key === 'Escape' && nav.classList.contains('open')) toggleMenu(false); });
  const navLinks = $$('nav a');
  function syncNav() {
    const bottom = Math.ceil(scrollY+innerHeight) >= document.documentElement.scrollHeight-4;
    const section = bottom || $('#install').getBoundingClientRect().top < innerHeight*.41 ? '#install' :
      $('#try').getBoundingClientRect().top < innerHeight*.44 ? '#try' : '#collection';
    for (const a of navLinks) {
      if (a.hash === section) a.setAttribute('aria-current','location');
      else a.removeAttribute('aria-current');
    }
  }
  on(window,'scroll',syncNav,{passive:true});
  on(window,'resize',syncNav);
  syncNav();
  function motionState() {
    playSwitch.setAttribute('aria-checked',String(motion));
    document.documentElement.classList.toggle('paused',!motion);
    if (!motion) {
      stopCard();
      stopSpin();
      playGrid=false;
      updateGrid();
    }
    epoch = performance.now();
  }
  on(playSwitch,'click',() => { motion = !motion; save('motion',motion); motionState(); });
  on(pausedOS,'change',event => { if (read('motion') === null) { motion = !event.matches; motionState(); } });
  motionState();
  let prev = 0;
  function animate(now) {
    if (now-prev >= 16) {
      if (lab.open) showAngle(now);
      else if (modal.open) displayFrame(now);
      else {
        figure(now);
        animateCard(now);
        updateFrame(now);
      }
      prev = now;
    }
    requestAnimationFrame(animate);
  }
  requestAnimationFrame(animate);
})();
