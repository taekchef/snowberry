// Exercise chorded buttons in the real follower, including Pointer Events
// that report intermediate presses/releases only through pointermove.buttons.
import {strict as assert} from 'node:assert';
import {simulate} from './pointer_sim.mjs';

async function replay(check, pointerType='mouse'){
  const {tick,close}=simulate(800,600,60,64);
  async function send(type,x,buttons,button=-1){
    const event=Object.assign(new Event('pointer'+type),{
      clientX:x, clientY:230, button, pointerType, pointerId:1, isPrimary:true,
    });
    if(buttons!==undefined)event.buttons=buttons;
    document.dispatchEvent(event);
    return tick(x,230,!!(buttons&1));
  }
  try {
    await send('over',200,0);
    await check(send,tick);
  } finally {
    close();
  }
}

// Secondary, middle, back and forward buttons. The bit mask and button
// number are distinct (e.g. middle button has mask 4, button number 1).
for(const [bit,button] of [[2,2],[4,1],[8,3],[16,4]]){
  await replay(async (send,tick)=>{
    await send('down',200,1,0);
    assert.equal((await send('move',240,1)).id,'tug');
    assert.equal((await send('move',240,1|bit,button)).id,'tug');
    assert.equal((await send('move',240,bit)).id,'land','release left first');
    for(let i=0;i<6;i++)await tick(240,230);
    const last=await send('up',240,0,button);
    assert.equal(last.id,'land');
    assert(last.frame>0,'the other button restarted the landing');
  });
  await replay(async send=>{
    const first=await send('down',200,bit,button);
    if(button===2)assert.equal(first.id,'context');
    document.dispatchEvent(Object.assign(new Event('pointermove'),{
      pointerId:2, pointerType:'pen', isPrimary:true, clientX:400, clientY:230, buttons:0,
    }));
    await send('move',200,bit|1);
    assert.equal((await send('move',240,bit|1)).id,'tug','left pressed second');
    assert.equal((await send('move',240,1,button)).id,'tug','left still held');
    assert.equal((await send('up',240,0,0)).id,'land');
  });
}

// A missing intermediate event must not leave a permanent drag.
await replay(async send=>{
  await send('down',200,1,0);
  await send('move',240,3);
  assert.equal((await send('up',240,0,2)).id,'land');
});
await replay(async send=>{
  await send('down',200,1,0);
  await send('move',240,1);
  assert.equal((await send('move',240,0)).id,'land');
});
await replay(async send=>{
  await send('down',200,undefined,0);
  assert.equal((await send('move',240,3)).id,'tug');
  assert.equal((await send('move',240,2)).id,'land');
});

// Only clicks begun on the input surface can start a chord. Re-entering
// with a button already held must not revive an old press.
await replay(async send=>{
  await send('down',200,2,2);
  document.dispatchEvent(Object.assign(new Event('pointerout'),{
    pointerId:1, pointerType:'mouse', isPrimary:true, relatedTarget:null,
  }));
  await send('over',200,3);
  await send('move',202,3);
  assert.notEqual((await send('move',242,3)).id,'tug');
});

// Plain Event can omit buttons, while synthetic PointerEvent defaults to 0.
// Both must work like the explicit down/move/up paths in the existing suite.
for(const mask of [undefined,0,1]){
  await replay(async send=>{
    await send('down',200,mask,0);
    assert.equal((await send('move',240,mask,0)).id,'tug');
    assert.equal((await send('up',240,0,0)).id,'land');
  });
}
await replay(async send=>{
  await send('down',200,1,0);
  assert.equal((await send('move',240,0)).id,'tug');
  assert.equal((await send('up',240,0,0)).id,'land');
},'touch');
await replay(async send=>{
  await send('down',200,1,0);
  assert.equal((await send('move',240,3,2)).id,'tug');
  assert.equal((await send('move',240,2,0)).id,'land','tip lifted with barrel still pressed');
  assert.equal((await send('up',240,0,2)).id,'land');
},'pen');

// A touchscreen, mouse/trackpad and pen may all advertise isPrimary at once.
// The pointer that pressed first owns its tap or drag until it releases.
const devices=['touch','mouse','pen'];
for(const owner of devices)for(const other of devices){
  if(owner===other)continue;
  const {tick,close}=simulate(800,600,60,64);
  const send=(type,id,x,buttons=0)=>{
    document.dispatchEvent(Object.assign(new Event('pointer'+type),{
      pointerId:id, pointerType:id===1?owner:other, isPrimary:true, relatedTarget:null,
      clientX:x, clientY:230, button:type==='move'?-1:0, buttons,
    }));
  };
  try {
    send('down',1,200,1);
    await tick(200,230,true);
    send('over',2,400);
    send('move',2,410);
    assert.equal((await tick(200,230,true)).id,'arrow','foreign hover moved the owner');
    send('down',2,410,1);
    send('move',2,460,1);
    send('up',2,460);
    send('up',1,200);
    assert.equal((await tick(200,230)).id,'joy','foreign drag replaced a tap');

    send('down',1,200,1);
    send('move',1,240,1);
    send('cancel',2,400);
    send('out',2,400);
    assert.equal((await tick(240,230,true)).id,'tug','foreign pointer ended the drag');
    send('up',1,240);
    if(owner==='touch')send('out',1,240);
    assert.equal((await tick(240,230)).id,'land');
    send('down',2,400,1);
    send('move',2,440,1);
    assert.equal((await tick(440,230,true)).id,'tug','new primary blocked after release');

    // No tick between departure and re-entry. The old canvas and gesture
    // must still be discarded before the new pointer starts its first tap.
    send('cancel',2,440);
    send('down',1,200,1);
    assert.equal((await tick(200,230,true)).id,'arrow','cancel retained ownership');
    send('out',1,200);
    send('down',2,400,1);
    send('up',2,400);
    assert.equal((await tick(400,230)).id,'joy','exit retained ownership');
  } finally {
    close();
  }
}
console.log('Chorded buttons, single drags and mixed primary pointers release correctly');
