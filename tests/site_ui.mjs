// Exercise the real page controls in an offline DOM. Layout and drawing are
// intentionally outside this test. See check_homepage.py and site_motion.py.
import {strict as assert} from 'node:assert';
import {readFileSync, existsSync} from 'node:fs';
import {resolve, join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createRequire} from 'node:module';
const {parseHTML}=createRequire(import.meta.url)('linkedom');

const dir=resolve(process.argv[2] || 'build/homepage');
const {document,window}=parseHTML(readFileSync(join(dir,'index.html'),'utf8'));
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
    assert(existsSync(join(dir,url)),url);
    requested.add(url);
    // A large enough grid to exercise the async load path without rasterizing.
    this.naturalWidth=64;
    this.naturalHeight=80;
    queueMicrotask(()=>this.onload?.());
  }
}
const flush=()=>new Promise(done=>setImmediate(done));
for (const dialog of all('dialog')){
  dialog.showModal=()=>{dialog.setAttribute('open','');dialog.open=true;};
  dialog.close=()=>{
    dialog.removeAttribute('open');
    dialog.open=false;
    dialog.dispatchEvent(new window.Event('close'));
  };
}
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
const load=file=>import(pathToFileURL(join(dir,file)));
const offline=existsSync(join(dir,'snowberry.js'));
const shared=process.argv.includes('--shared');
const invalid=process.argv.includes('--invalid');
const reduced=process.argv.includes('--reduced');
const trial=invalid?'follow=1&outfit=unknown&size=10000&gap=-8&threshold=NaN':
  'follow=1&outfit=daisy&size=48&gap=4&threshold=0.8';
const siteBase=offline?'file:///user/example/folder/index.html':'https://example.org/cursors/';
globalThis.location=new URL(siteBase+'?ignored=one'+(shared?'&'+trial:'')+'#private');
if(reduced)matchMedia('(prefers-reduced-motion: reduce)').matches=true;
const catalog=offline
  ? JSON.parse(readFileSync(join(dir,'snowberry.js'),'utf8').match(/^const clips = (.*);$/m)[1])
  : (await load('media/actions.js')).default;
if(offline){
  assert.equal(query('script').getAttribute('src'),'snowberry.js');
  const {runInThisContext}=await import('node:vm');
  runInThisContext(readFileSync(join(dir,'snowberry.js'),'utf8'));
}else await load('app.js');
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
assert.equal(all('.postcard').length,6);
assert.equal($('toast').hidden,true);
assert.equal(query('[data-outfit][aria-pressed=true]').dataset.outfit,'berry');
assert($('pet').classList.contains('ready'));
click('[data-outfit="daisy"]');
await flush();
assert.equal(query('[data-outfit][aria-pressed=true]').dataset.outfit,'daisy');
assert.match(query('#pet img').src,/daisy\/cover.webp$/);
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
click('#tune');
assert($('fit').open);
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
assert.equal(copied,(offline?'https://snowberry-cursors.changfenhuang.chatgpt.site/':siteBase)
  +'?follow=1&outfit=daisy&size=96&gap=16&threshold=0.8');
assert.equal(query('#fit-share span').textContent,'链接已复制');
assert($('fit-url').hidden);
delete navigator.clipboard;
$('fit-url').select=()=>{selected=true;};
click('#fit-share');
await flush();
assert(selected && !$('fit-url').hidden);
assert.equal($('fit-url').value,copied);
click('#fit-reset');
assert($('fit-url').hidden);
assert.equal($('current-size').textContent,'64 px');
assert.equal(query('#fit [data-gap][aria-pressed="true"]').dataset.gap,'8');
assert.equal(query('#fit [data-threshold][aria-pressed="true"]').dataset.threshold,'1');
click('#fit-done');
assert(!$('fit').open);
for (const [selector, action] of [['.lead','text'], ['[data-install]','help'], ['.github','link'], ['[data-download]','link']]){
  assert.equal(query(selector).dataset.snowberry,action);
  for(const name of ['berry','daisy'])assert(existsSync(join(dir,'media',name,action+'-pet.webp')));
}
assert.equal($('playback').getAttribute('aria-pressed'),'false');
const key=(target,name)=>{
  const e=new window.Event('keydown',{bubbles:true,cancelable:true});
  e.key=name;
  target.dispatchEvent(e);
};
key(document,'Escape');
assert.equal($('try').getAttribute('aria-pressed'),'false');
assert($('toast').hidden);
key($('pet'),'ArrowRight');
await flush();
assert.equal($('rotate').getAttribute('aria-pressed'),'true');
click('[data-download]');
assert.equal($('rotate').getAttribute('aria-pressed'),'false');
assert($('get').open && !$('guide').open);
assert.equal(query('[data-os][aria-pressed=true]').dataset.os,'Windows');
const base='https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.0.0/';
for(const [platform,ext,guide] of [
  ['Windows','.zip','INSTALL.txt'],['macOS','.zip','MACOS.md'],['Linux','.tar.gz','LINUX.md']]){
  for(const attr of ['platform','os']){
    if(attr==='platform'){
      click('#get [data-close]');
      assert(!$('get').open);
    }
    click('[data-'+attr+'="'+platform+'"]');
    assert($('get').open);
    assert.equal(query('[data-os][aria-pressed=true]').dataset.os,platform);
    assert.deepEqual(all('#choices a').map(el=>el.href),
       ['Companion-',''].map(part=>base+'Snowberry-'+part+platform+ext));
    assert(all('#steps a').some(el=>el.href.endsWith('/docs/'+guide)));
  }
}
$('recording').open=true;
$('recording').dispatchEvent(new window.Event('toggle'));
assert(query('video').playing);
for(const reel of ['wine','x11','flight']){
  click('[data-video="'+reel+'"]');
  assert.equal(query('video').getAttribute('src'),'media/'+reel+'.mp4');
  assert.equal(query('[data-video][aria-pressed=true]').dataset.video,reel);
  assert(existsSync(join(dir,query('video').getAttribute('src'))));
  assert(query('video').playing && $('video-caption').textContent.length>10);
}
click('#get [data-close]');
assert(!query('video').playing && !$('recording').open);
click('[data-install]');
assert($('guide').open && $('get').open);
click('#get [data-close]');
for(const postcard of all('.postcard')){
  postcard.click();
  await flush();
  assert($('album').open);
  assert.equal(query('#list [aria-pressed=true]').dataset.id,postcard.dataset.snowberry);
  click('#album [data-close]');
}
click('#browse');
for(const tab of ['cursor','follow']){
  click('[data-tab="'+tab+'"]');
  const rows=catalog.filter(clip=>(tab==='follow')===(clip.group==='跟随'));
  assert.equal(all('.tile').length,rows.length);
  for(const item of rows){
    click('.tile[data-id="'+item.id+'"]');
    await flush();
    assert.equal(query('#list [aria-pressed=true]').dataset.id,item.id);
    assert.equal($('now').textContent,item.action);
    assert.equal($('cue').textContent,item.cue);
    assert.equal($('tool').hidden,tab==='follow');
    if(tab==='cursor') assert($('tool').src.endsWith('/'+item.id+'.svg'));
    for(const outfit of ['daisy','berry']){
      assert(requested.has('media/'+outfit+'/'+item.id+'.webp'));
      assert.equal($('custom').getAttribute('href'),'studio.html?outfit='+outfit+'&clip='+item.id);
      assert.equal($('atelier').getAttribute('href'),'studio.html?outfit='+outfit);
      click('#toggle-look');
      await flush();
    }
    assert.equal($('resolution').hidden,tab==='follow');
    if(tab==='cursor'){
      for(const px of [32,48,64,96]){
        click('[data-edge="'+px+'"]');
        await flush();
        assert(!$('field').hidden && $('field').classList.contains('loaded'));
        assert.equal(Number($('sample').width),px);
        const [x,y]=item.points[px];
        $('field').getBoundingClientRect=()=>({left:40,top:21});
        $('field').onpointerdown({type:'pointerdown',clientX:122,clientY:103});
        assert.equal($('sample').style.left,82-x+'px');
        assert.equal($('sample').style.top,82-y+'px');
        assert.equal($('hit').style.left,'82px');
        assert(!$('hit').hidden);
        for(const outfit of ['daisy','berry']){
          assert(requested.has('media/'+outfit+'/native/'+item.id+'-'+px+'.webp'));
          click('#toggle-look');
          await flush();
        }
      }
      click('[data-edge="0"]');
      await flush();
      assert($('field').hidden);
    }
  }
  click('#next');
  assert.equal($('now').textContent,rows[0].action);
  key($('album'),'ArrowLeft');
  assert.equal($('now').textContent,rows.at(-1).action);
  click('#previous');
  assert.equal($('now').textContent,rows.at(-2).action);
  key($('album'),'ArrowRight');
  assert.equal($('now').textContent,rows.at(-1).action);
}
click('#toggle-clip');
assert.equal($('toggle-clip').textContent,'播放');
click('#toggle-clip');
assert.equal($('toggle-clip').textContent,'暂停');
click('#album [data-close]');
assert(!query('dialog[open]'));
assert.equal($('toast').hidden,true);
console.log('OK: 96 outfit/actions, 256 sized cursors, hotspots, 360° drag, size, distance, sensitivity, keys, taps, recording and 6 downloads.');
