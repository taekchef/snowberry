// Activated only after the visitor chooses "试试跟随". Reuse a single
// off-screen render for the pointer and the large mirror. The native 2D
// canvas survives a context loss, missing model or unsupported browser.
(() => {
  const app=window.Snowberry;
  function canFollowIn3D(canvas) {
    // Keep the same drawing buffer as geometry.viewer. Some browsers grant
    // this context even when every draw would block the input thread on CPU.
    const gl=canvas.getContext('webgl2',{alpha:true,antialias:true,stencil:true,
      preserveDrawingBuffer:true,failIfMajorPerformanceCaveat:true});
    if(!gl)return false;
    const info=gl.getExtension('WEBGL_debug_renderer_info');
    if(!info)return true;
    // Local capability check only. Never store the renderer string.
    return !/swiftshader|llvmpipe|softpipe|software rasterizer|microsoft basic render driver/i
      .test(gl.getParameter(info.UNMASKED_RENDERER_WEBGL));
  }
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
          if(!canFollowIn3D(canvas)) { release(); return; }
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
      // Two severe stalls would already span the gesture sampling window.
      // A single pause (such as switching tabs) must not disable live motion.
      if (slow>=9 || (dt>.25 && slow>=2)) { release(); return; }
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
