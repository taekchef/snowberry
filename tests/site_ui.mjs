// Exercise the real page controls in an offline DOM. Layout and drawing are
// intentionally outside this test. See check_homepage.py and site_motion.py.
import {strict as assert} from 'node:assert';
import {readFileSync, existsSync} from 'node:fs';
import {resolve, join} from 'node:path';
import {createHash} from 'node:crypto';
import {runInThisContext} from 'node:vm';
import {createRequire} from 'node:module';
const {parseHTML}=createRequire(import.meta.url)('linkedom');

const dir=resolve(process.argv[2] || 'build/homepage');
const labels=JSON.parse(readFileSync(new URL('../art/outfits.json',import.meta.url),'utf8'));
const outfits=Object.keys(labels);
const {document,window}=parseHTML(readFileSync(join(dir,'index.html'),'utf8'));
// Exercise both private packages using the same runtime as the public page.
if(process.argv.includes('--private'))document.documentElement.setAttribute('data-local','');
if(process.argv.includes('--bundle'))document.documentElement.setAttribute('data-local','../');
const local=document.documentElement.getAttribute('data-local');
const bundled=local==='../';
const mediaRevision=document.documentElement.dataset.media;
const mediaQuery=mediaRevision?'?v='+mediaRevision:'';
const $=id=>document.getElementById(id);
const query=css=>document.querySelector(css);
const all=css=>[...document.querySelectorAll(css)];
const click=css=>{
  const element=query(css);
  assert(element,css);
  element.click();
};
const media=new Map();
function matchMedia(test){
  if(!media.has(test)){
    const target=new window.EventTarget();
    target.matches=false;
    media.set(test,target);
  }
  return media.get(test);
}
const requested=new Set();
class LocalImage{
  set src(url){
    const [file]=url.split('?');
    assert.equal(url,file+mediaQuery);
    assert(existsSync(join(dir,file)),url);
    requested.add(file);
    // A large enough grid to exercise the async load path without rasterizing.
    this.naturalWidth=64;
    this.naturalHeight=80;
    queueMicrotask(()=>this.onload?.());
  }
}
const flush=()=>new Promise(done=>setImmediate(done));
assert.equal(all('dialog,details,[aria-haspopup]').length,0);
assert.equal($('get').hidden,false);
assert.equal($('actions').hidden,false);
for(const node of all('video')){
  node.play=async()=>{node.playing=true;};
  node.pause=()=>{node.playing=false;};
}
window.HTMLElement.prototype.scrollIntoView=()=>{};
window.HTMLCanvasElement.prototype.getContext=function(){
  return {canvas:this,save(){},restore(){},clearRect(){},drawImage(){},scale(){},translate(){}};
};
Object.assign(globalThis,{document,window,matchMedia,Image:LocalImage,requestAnimationFrame:()=>1,
  cancelAnimationFrame:()=>{}});
Object.defineProperty(globalThis,'navigator',{value:{platform:'Win32',userAgent:'Win32'},configurable:true});
const offline=existsSync(join(dir,'snowberry.js'));
const shared=process.argv.includes('--shared');
const invalid=process.argv.includes('--invalid');
const reduced=process.argv.includes('--reduced');
const trial=invalid?'follow=1&outfit=unknown&size=10000&gap=-8&threshold=NaN':
  'follow=1&outfit=daisy&size=48&gap=4&threshold=0.8';
const siteBase=offline?'file:///user/example/folder/index.html':'https://example.org/cursors/';
globalThis.location=new URL(siteBase+'?ignored=one'+(shared?'&'+trial:'')+'#private');
if(reduced)matchMedia('(prefers-reduced-motion: reduce)').matches=true;
const script=offline?'snowberry.js':'runtime.js';
const runtime=readFileSync(join(dir,script),'utf8');
const hash=createHash('sha256').update(runtime).digest('hex').slice(0,12);
assert.equal(all('script').length,1);
assert.equal(query('script').getAttribute('src'),script+(mediaRevision?'?v='+hash:''));
assert.equal(query('script').getAttribute('type'),null);
assert(query('script').hasAttribute('defer'));
const catalog=JSON.parse(runtime.match(/^const clips = (.*);$/m)[1]);
assert.equal(catalog.length,64);
assert.equal(catalog[16].id,'shiver');
assert.equal(catalog.find(clip=>clip.id==='sparkle').name,'星星眼');
assert.equal(catalog.find(clip=>clip.id==='yawn').name,'哈欠');
assert.equal(catalog.reduce((sum,clip)=>sum+clip.frames,0),2536);
if(!offline) assert.deepEqual(JSON.parse(readFileSync(join(dir,'media/actions.js'),'utf8').match(/^export default (.*);$/m)[1]),catalog);
runInThisContext(runtime);
await flush();
if(shared) {
  assert.equal(document.documentElement.classList.contains('following'),!reduced);
  assert.equal(query('[data-outfit][aria-pressed=true]').dataset.outfit,invalid?'berry':'daisy');
  assert.equal($('current-size').textContent,invalid?'64 px':'48 px');
  assert.equal(query('#fit [data-gap][aria-pressed=true]').dataset.gap,invalid?'8':'4');
  assert.equal(query('#fit [data-threshold][aria-pressed=true]').dataset.threshold,invalid?'1':'0.8');
  console.log('OK: shared settings', {offline,invalid,reduced});
  process.exit(0);
}
assert.equal(all('.tile').length,16);
assert.equal($('now').textContent,catalog.find(c=>c.id==='run').action);
assert.equal($('note').textContent,'');
assert.equal(query('[data-download]').getAttribute('href'),'#get');
assert.equal(query('[data-install]').getAttribute('href'),'#get');
assert.equal($('tune').getAttribute('href'),'#fit');
assert.equal(query('[data-outfit][aria-pressed=true]').dataset.outfit,'berry');
assert.equal(outfits.length,5);
assert.deepEqual(all('[data-outfit]').map(b=>b.dataset.outfit),outfits);
for(const b of all('[data-outfit]')) {
  assert.equal(b.getAttribute('aria-label'),labels[b.dataset.outfit]);
  assert(existsSync(join(dir,b.querySelector('img').getAttribute('src'))));
}
assert($('pet').classList.contains('ready'));
click('[data-outfit="daisy"]');
await flush();
assert.equal(query('[data-outfit][aria-pressed=true]').dataset.outfit,'daisy');
assert.equal(query('#pet img').src,'media/daisy/cover.webp'+mediaQuery);
for(let i=1;i<=3;i++){
  const e=new window.Event('click');
  e.detail=i;
  $('pet').dispatchEvent(e);
  await flush();
  assert(requested.has('media/daisy/'+['joy','shy','dance'][i-1]+'.webp'));
}
click('#playback');
assert.equal($('playback').getAttribute('aria-pressed'),'true');
click('#rotate');
await flush();
assert(requested.has('media/daisy/spin.webp'));
assert($('pet').classList.contains('turning'));
const gesture=(type,x,y)=>{
  const input=new window.Event(type,{bubbles:true});
  Object.assign(input,{clientX:x,clientY:y,isPrimary:true,pointerId:1,button:0});
  $('pet').dispatchEvent(input);
};
gesture('pointerdown',60,40);
gesture('pointermove',210,48);
gesture('pointerup',210,48);
const afterDrag=new window.Event('click');
afterDrag.detail=1;
$('pet').dispatchEvent(afterDrag);
assert($('pet').classList.contains('turning'),'Dragging must not trigger a tap');
click('#try');
await flush();
assert(!$('pet').classList.contains('turning'));
assert(document.documentElement.classList.contains('following'));
assert.equal(query('.draw-tip svg').getAttribute('aria-label'),'圆、爱心或 Z');
for(const pose of ['shiver','sparkle','love','yawn']) {
  assert(requested.has('media/daisy/'+pose+'-pet.webp'));
  assert(!requested.has('media/daisy/'+pose+'.webp'));
}
for(const selector of ['.tabs','#stage','#list']) {
  assert.equal(query(selector).closest('[data-snowberry]').dataset.snowberry,'off');
}
click('#tune');
assert(!$('fit').hidden);
for (const [control, values] of [['size',[40,48,64,80,96]],['gap',[4,8,16]],['threshold',[1.25,1,0.8]]]) {
  for (const value of values) {
    const spec='#fit [data-'+control+'="'+value+'"]';
    click(spec);
    assert.equal(query(spec).getAttribute('aria-pressed'),'true');
    if (control==='size') assert.equal($('current-size').textContent,value+' px');
  }
}
let copied, selected=false;
navigator.clipboard={writeText:async value=>{copied=value;}};
click('#fit-share');
await flush();
if(local!==null){
  assert.equal(copied,undefined);
  assert($('fit-url').hidden && $('fit-share').hidden);
  assert($('all-releases').hidden);
  assert(!query('a[href*="v3.7.0"]'));
  assert(!query('a[href*="Snowberry-Source"]'));
}else{
  assert.equal(copied,(offline?'https://taekchef.github.io/snowberry/':siteBase)
    +'?follow=1&outfit=daisy&size=96&gap=16&threshold=0.8');
  assert.equal(query('#fit-share span').textContent,'链接已复制');
  assert($('fit-url').hidden);
  delete navigator.clipboard;
  $('fit-url').select=()=>{selected=true;};
  click('#fit-share');
  await flush();
  assert(selected && !$('fit-url').hidden);
  assert.equal($('fit-url').value,copied);
}
click('#fit-reset');
assert($('fit-url').hidden);
assert.equal($('current-size').textContent,'64 px');
assert.equal(query('#fit [data-gap][aria-pressed="true"]').dataset.gap,'8');
assert.equal(query('#fit [data-threshold][aria-pressed="true"]').dataset.threshold,'1');
click('#fit-try');
assert(!document.documentElement.classList.contains('following'));
click('#fit-try');
assert(document.documentElement.classList.contains('following'));
for (const [selector, action] of [['#headline','text'], ['[data-install]','help'], ['.github','link'], ['[data-download]','link']]){
  assert.equal(query(selector).dataset.snowberry,action);
  for(const name of outfits)assert(existsSync(join(dir,'media',name,action+'-pet.webp')));
}
assert.equal($('playback').getAttribute('aria-pressed'),'false');
const key=(target,name)=>{
  const e=new window.Event('keydown',{bubbles:true,cancelable:true});
  e.key=name;
  target.dispatchEvent(e);
};
key(document,'Escape');
assert.equal($('try').getAttribute('aria-pressed'),'false');
key($('pet'),'ArrowRight');
await flush();
assert.equal($('rotate').getAttribute('aria-pressed'),'true');
click('#rotate');
await flush();
assert.equal(query('[data-os][aria-pressed=true]').dataset.os,'Windows');
const base='https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/';
const facts={
  Windows:['x64','未签名','Snowberry.exe','换装','退出雪美'],
  macOS:['实验版','命令行工具','Mousecape','Snowberry.command','Snowberry.app','Apply Cape','⌘R'],
  Linux:['X11','Wayland','sh ./Snowberry.sh','装扮','终端可以最小化，别关掉','退出','安装雪美指针'],
};
for(const [platform,ext] of [
  ['Windows','.zip'],['macOS','.zip'],['Linux','.tar.gz']]){
  for(const attr of ['platform','os']){
    click('[data-'+attr+'="'+platform+'"]');
    assert.equal(query('[data-os][aria-pressed=true]').dataset.os,platform);
    assert.equal(new URL($('custom').getAttribute('href'),siteBase).searchParams.get('os'),platform);
    const file='Snowberry-Companion-'+platform+ext;
    const href=bundled?'../'+file:local===null?base+file:'#steps';
    assert.deepEqual(all('#choices .fetch').map(el=>el.getAttribute('href')),[href]);
    assert.equal($('package-link').getAttribute('download'),bundled?file:null);
    assert($('package-link').textContent.includes(platform));
    const guideFile='guide-'+platform+'.html';
    assert.equal($('install-doc').getAttribute('href'),guideFile);
    assert.equal($('install-doc').getAttribute('target'),null);
    assert(existsSync(join(dir,guideFile)));
    const [guide]=all('[data-guide]').filter(node=>!node.hidden);
    assert.equal(all('[data-guide]:not([hidden])').length,1);
    assert.equal(guide.dataset.guide,platform);
    assert(guide.textContent.includes('Snowberry-Companion-'+platform+ext));
    assert(guide.textContent.includes(bundled?'Snowberry-Preview':local===null?'「下载」':'单独保存'));
    assert.equal(guide.querySelectorAll('ol li').length,3);
    assert.equal(guide.querySelectorAll('li .figure[aria-hidden=true]').length,3);
    for(const fact of facts[platform]) assert(($('choices').textContent+guide.textContent).includes(fact),fact);
    assert(!query('[data-close]'));
  }
}
navigator.clipboard={writeText:async value=>{copied=value;}};
click('#copy-command');
await flush();
assert.equal(copied,'sh ./Snowberry.sh');
assert.equal($('command-status').textContent,'命令已复制');
assert.equal(query('video').getAttribute('src'),'media/flight.mp4'+mediaQuery);
assert.equal($('video-link').getAttribute('href'),query('video').getAttribute('src'));
assert.equal(query('video').getAttribute('poster'),'media/flight.jpg'+mediaQuery);
for (const ext of ['.mp4','.jpg']) assert(existsSync(join(dir,'media/flight'+ext)));
if(local===null)assert.equal($('all-releases').href,'https://github.com/taekchef/snowberry/releases/tag/v3.7.0');
assert(!query('dialog,details'));
// The previous control test left Daisy selected. Cycling the entire
// wardrobe must end on the same pose and outfit it started on.
const cycle=outfits.slice(1).concat(outfits[0]);
assert.deepEqual(all('[data-tab]').map(b=>b.textContent.trim()),['跟随 16','表情 16','指针 32']);
assert.equal(document.documentElement.style.getPropertyValue('--thumb-height'),'800%');
for(const tab of ['cursor','emote','follow']){
  click('[data-tab="'+tab+'"]');
  const rows=tab==='cursor'?catalog.slice(32):tab==='emote'?catalog.slice(16,32):catalog.slice(0,16);
  assert.deepEqual(all('.tile').map(b=>b.dataset.id),rows.map(clip=>clip.id));
  if(tab==='emote'){
    assert.equal(query('.tile[aria-pressed=true]').dataset.id,'shiver');
    assert.equal($('gesture').textContent,'来回晃一晃');
  }
  for(const item of rows){
    click('.tile[data-id="'+item.id+'"]');
    await flush();
    assert.equal(query('#list [aria-pressed=true]').dataset.id,item.id);
    assert.equal($('now').textContent,item.action);
    const prompt={sparkle:'画个圆', love:'画颗心', yawn:'写个 Z'}[item.id];
    if(prompt)assert.equal($('gesture').textContent,prompt);
    assert.equal($('cue').textContent,item.cue);
    assert.equal($('tool').hidden,tab!=='cursor');
    if(tab==='cursor') assert($('tool').src.endsWith('/'+item.id+'.svg'));
    for(const outfit of cycle){
      assert.equal(query('[data-outfit][aria-pressed=true]').dataset.outfit,outfit);
      assert.equal($('toggle-look').getAttribute('aria-label'),'换'+labels[outfits[(outfits.indexOf(outfit)+1)%outfits.length]]);
      assert(requested.has('media/'+outfit+'/'+item.id+'.webp'));
      const studio='studio.html?outfit='+outfit+'&clip='+item.id+'&os=Linux';
      assert.equal($('custom').getAttribute('href'),studio+'#maker');
      assert.equal($('atelier').getAttribute('href'),studio);
      click('#toggle-look');
      await flush();
    }
    assert.equal($('resolution').hidden,tab!=='cursor');
    assert.equal($('fit').hidden,tab==='cursor');
    assert.equal(all('.tile').filter(el=>el.getAttribute('aria-pressed')==='true').length,1);
    assert.equal(Number($('scrub').max),item.frames);
    const chosen=String(item.frames-1);
    $('scrub').value=chosen;
    $('scrub').oninput();
    assert.equal($('toggle-clip').getAttribute('aria-label'),'播放动作');
    assert.equal($('count').textContent,chosen+' / '+item.frames);
    if(tab==='cursor'){
      for(const px of [32,48,64,96]){
        click('[data-edge="'+px+'"]');
        await flush();
        assert(!$('field').hidden && $('field').classList.contains('loaded'));
        assert.equal(Number($('sample').width),px);
        assert.equal($('scrub').value,chosen);
        const [x,y]=item.points[px];
        $('field').getBoundingClientRect=()=>({left:40,top:21});
        $('field').onpointerdown({type:'pointerdown',clientX:122,clientY:103});
        assert.equal($('sample').style.left,82-x+'px');
        assert.equal($('sample').style.top,82-y+'px');
        assert.equal($('hit').style.left,'82px');
        assert(!$('hit').hidden);
        for(const outfit of cycle){
          assert(requested.has('media/'+outfit+'/native/'+item.id+'-'+px+'.webp'));
          click('#toggle-look');
          await flush();
        }
      }
      click('[data-edge="0"]');
      await flush();
      assert($('field').hidden);
    }
    click('#toggle-clip');
    assert.equal($('toggle-clip').getAttribute('aria-label'),'暂停动作');
  }
  click('#next');
  assert.equal($('now').textContent,rows[0].action);
  key($('list'),'ArrowLeft');
  assert.equal($('now').textContent,rows.at(-1).action);
  click('#previous');
  assert.equal($('now').textContent,rows.at(-2).action);
  key($('list'),'ArrowRight');
  assert.equal($('now').textContent,rows.at(-1).action);
}
// Preserve a paused frame on outfit changes and queue input on a cold sheet.
await flush();
$('scrub').value='3';
$('scrub').oninput();
click('#toggle-look');
await flush();
assert.equal($('scrub').value,'3');
click('.tile[data-id="tug"]');
$('scrub').value='9';
$('scrub').oninput();
await flush();
assert.equal($('scrub').value,'9');
assert.equal($('count').textContent,'09 / 24');
for (const speed of ['0.5×','1.5×','1×']) {
  click('#rate');
  assert.equal($('rate').textContent,speed);
}
click('#toggle-clip');
assert.equal($('toggle-clip').getAttribute('aria-label'),'暂停动作');
click('#toggle-clip');
assert.equal($('toggle-clip').getAttribute('aria-label'),'播放动作');
click('[data-tab="cursor"]');
assert($('fit').hidden);
click('#tune');
assert(!$('fit').hidden);
assert.equal($('note').textContent,'');
console.log('OK: 320 outfit/action pairs, 640 native cursors, hotspots, scrubbing, speed, 360° drag, fit, keys, taps and 3 illustrated package guides.');
