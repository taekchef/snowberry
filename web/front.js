/* The full studio also offers Cycles front views, one local sheet at a time.
   These work on machines without WebGL and keep Canvas origin-clean on file://. */
(() => {
  'use strict';
  const app=window.Snowberry;
  if (app.scenes) return;
  const pending=new Map(), decoded=new Map();
  const add=(key,base64)=>{
    const job=pending.get(key);
    if (!job) return;
    job.received=true;
    const image=new Image();
    image.src='data:image/webp;base64,'+base64;
    image.decode().then(()=>{
      if (image.naturalWidth!==8*240 || image.naturalHeight!==240*Math.ceil(job.frames/8)) {
        throw new Error('Invalid pose sheet');
      }
      const record={
        key,side:240,
        draw(ctx,index,edge=240) {
          const source=index%job.frames;
          ctx.clearRect(0,0,edge,edge);
          ctx.imageSmoothingQuality='high';
          ctx.drawImage(image,(source%8)*240,Math.floor(source/8)*240,240,240,0,0,edge,edge);
        }
      };
      decoded.set(key,record);
      if (decoded.size>3) decoded.delete(decoded.keys().next().value);
      job.ok(record);
    }).catch(job.fail);
  };
  const load=(outfit,clip)=>{
    const key=outfit+'/'+clip.id;
    if (!['berry','daisy'].includes(outfit)||!(app.states.includes(clip)||app.reactions?.includes(clip))) {
      return Promise.reject(new Error('Invalid pose'));
    }
    if (decoded.has(key)) return Promise.resolve(decoded.get(key));
    if (pending.has(key)) return pending.get(key).task;
    const script=document.createElement('script');
    const work={frames:clip.frames};
    work.task=new Promise((ok,fail)=>{work.ok=ok;work.fail=fail;}).finally(()=>{
      pending.delete(key);
      script.remove();
    });
    pending.set(key,work);
    script.src='media/'+outfit+'/front/'+clip.id+'.js';
    script.onerror=()=>work.fail(new Error('Missing front view: '+key));
    script.onload=()=>{if (!work.received) work.fail(new Error('Unknown front view'));};
    document.head.append(script);
    return work.task;
  };
  app.front={load,add};
})();
