// Activated only after the visitor chooses "试试跟随". Reuse a single
// off-screen render for the pointer and the large mirror. The native 2D
// canvas survives a context loss, missing model or unsupported browser.
(() => {
  const app=window.Snowberry;
  app.followerRig=()=>{
    if (!window.WebGL2RenderingContext || !window.DecompressionStream ||
        navigator.connection?.saveData) return null;
    let canvas, viewer, player, look, wanted, pending, last, lost=false, slow=0;
    function release() {
      wanted=look=player=last=null;
      if(viewer) viewer.release();
      viewer=null;
      canvas=null;
      lost=true;
    }
    function prepare(name) {
      if(lost || (wanted===name && (look===name || pending)))return;
      wanted=name;
      look=player=last=null;
      if(!canvas) {
        canvas=document.createElement('canvas');
        canvas.width=canvas.height=416;
        canvas.addEventListener('webglcontextlost',release,{once:true});
        try {
          viewer=app.geometry.viewer(canvas);
        } catch {
          release();
          return;
        }
      }
      const job=pending=app.geometry.load(name);
      job.then(model=>{
        if (lost || pending!==job) return;
        viewer.upload(model);
        player=app.motionPlayer(model);
        look=name;
        pending=null;
      }).catch(()=>{ if (pending===job)release(); });
    }
    function draw(ctx,mirror,pose) {
      const t=performance.now();
      const dt=(t-(last??t))/1000;
      last=t;
      // A software WebGL implementation can be slower than the original
      // sheets. Don't force a visitor to stay on a stalled rendering path.
      slow=dt>.047?slow+1:Math.max(0,slow-1);
      if (slow>=9) { release(); return; }
      const {frame}=player.draw(viewer,{...pose,dt});
      for (const target of [ctx,mirror]) {
        if(!target)continue;
        const {width,height}=target.canvas;
        target.clearRect(0,0,width,height);
        player.trail(target,0,0,width);
        target.drawImage(canvas,0,0,width,height);
      }
      return Math.floor(frame);
    }
    return {prepare,draw,release,
      ready:name=>look===name && !!player,
      reset(){last=null;slow=0;player?.reset();}
    };
  };
})();
