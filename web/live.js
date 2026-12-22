/* Real-time companion. This pass runs on the local rig, before skinning.
   Input velocities are screen points per second, with positive Y down.
   It never touches the cursor hotspot, the GLB or its sampled key arrays. */
(() => {
  'use strict';
  const app=window.Snowberry;
  const walking=new Set(['walk','run','climb','glide','rise','dive']);
  const pi=Math.PI;
  const limit=(x,lo=-1,hi=1)=>Math.max(lo,Math.min(hi,x));
  function ramp(x,a,b) {
    const u=limit((x-a)/(b-a),0,1);
    return u*u*(3-2*u);
  }
  // Analytic spring. Head, trunk and suspended feet have different response
  // times, even when several input events arrive in one display interval.
  function spring() {
    let x=0,v=0;
    return (target,dt,w,ratio=1)=>{
      if (dt===null) { x=target; v=0; return x; }
      if (dt===0) return x;
      const a=ratio*w, b=w*Math.sqrt(1-ratio*ratio), d=x-target;
      const e=Math.exp(-a*dt), c=Math.cos(b*dt), s=b?Math.sin(b*dt)/b:dt;
      x=target+e*(d*c+(v+a*d)*s);
      v=e*(v*c-(a*v+w*w*d)*s);
      return x;
    };
  }
  function rotate(q,axis,angle) {
    const [x,y,z,w]=q,c=Math.cos(angle/2),s=Math.sin(angle/2);
    if (!axis) return [c*x+s*w,c*y-s*z,c*z+s*y,c*w-s*x];
    if (axis===1) return [c*x+s*z,c*y+s*w,c*z-s*x,c*w-s*y];
    return [c*x-s*y,c*y+s*x,c*z+s*w,c*w-s*z];
  }
  function pivot(q) {
    // Same neck socket as art/rig.py. Never swing the head off the collar.
    const [x,y,z,w]=q;
    return [1.406*(x*z+w*y),1.406*(y*z-w*x),.703*(1-2*(x*x+y*y))];
  }
  const visible=[1,1,1], hidden=[.00001,.00001,.00001];
  function motionPlayer(scene) {
    const table=new Map(scene.order.map(n=>[n.name,n]));
    const node=key=>table.get('CTRL · '+key);
    const root=table.get('雪美 · Flurry'),hips=node('hips'),head=node('head');
    const ears=[node('ear L'),node('ear R')];
    const sides=['','.001'];
    const lids=['open eye','laughing eye','lowered eyelid','sleeping eye','startled eye','squeezed eye','worried eye'];
    function eyes(kind) {
      for (const suffix of sides) {
        for (const key of lids) node(key+suffix).scale=kind===key?visible:hidden;
      }
    }
    // Only continuous controls take part in anatomical transitions. Different
    // eyelid and lip meshes are mutually exclusive. A prop grows at its own
    // anchor, never travelling through the face from its hidden storage point.
    const joints=scene.order.filter(n=>n===root ||
      /^CTRL · (hips|neck|head|hem|collar|ear |shoulder |foot |brow|glance|calyx|strawberry hat|sailor cap|honey pin|lilac bow)/.test(n.name));
    const bank=[];
    for (const joint of joints) {
      for (const key of ['translation','rotation','scale']) {
        if ((key==='scale' && joint.name.includes('glance')) ||
            (key==='translation' && joint===head)) continue;
        const buf=()=>new Float32Array(key==='rotation'?4:3);
        bank.push({joint,key,old:buf(),from:buf(),current:buf()});
      }
    }
    const heading=spring(),look=spring(),swing=spring(),heave=spring(),chest=spring();
    const vertical=spring(),blink=spring(),pinPitch=spring(),pinTurn=spring();
    // Each footfall sheds one short-lived curl behind the trailing heel.
    // Co-ordinates are relative to a square 4.66-unit view. No screen history.
    const dust=[];
    function trail(ctx,x,y,size) {
      if (!dust.length) return;
      ctx.save();
      ctx.translate(x,y);
      ctx.scale(size,size);
      ctx.lineCap='round';
      for (const {age,sign} of dust) {
        const u=age/.345;
        ctx.save();
        ctx.translate(.5-sign*(.22+.185*u),.836-.076*u);
        ctx.scale(sign,1);
        ctx.globalAlpha=.71*Math.sin(Math.PI*u)**.81;
        const radius=.011+.029*u;
        ctx.strokeStyle='rgba(144,125,109,.56)';
        ctx.lineWidth=.012*(1-.28*u);
        ctx.beginPath();ctx.arc(0,0,radius,2.38+u*.6,6.17+u*.6);ctx.stroke();
        ctx.strokeStyle='#fff9e1';
        ctx.beginPath();ctx.arc(.004,-.004,radius,2.75,5.65);ctx.stroke();
        ctx.fillStyle='#fffdf4';ctx.beginPath();ctx.arc(-.043,-.014,.006+.006*u,0,2*pi);ctx.fill();
        ctx.restore();
      }
      ctx.restore();
    }
    let last, elapsed=0, cross=0, cycle=0, cadence=0, velocity=0, face=-1;
    let distance=0, effort=0, recovery=0, breathing=0, shut=false, lastFrame=0, skidRight=false;
    const reset=()=>{
      last=null; dust.length=0;
      elapsed=cross=cycle=cadence=velocity=distance=effort=recovery=breathing=0;
      shut=false;
    };
    function draw(view,input) {
      const {id,frame=0,right=false,vx=0,vy=0,dt:delta=0,yaw=0,pitch=app.geometry.framing.companionPitch,zoom=1,clay=false}=input;
      if (!last || delta>.35 || delta<0) reset();
      const dt=last ? Math.min(.09,delta) : 0;
      // The very first sample initializes the filters. A repaint at the
      // same timestamp holds their state, even midway through a reversal.
      const tick=last ? dt : null;
      const moving=walking.has(id), wasMoving=walking.has(last), tug=id==='tug';
      const start=last!==id;
      const speed=Math.hypot(vx,vy);
      const change=start || (!moving && !tug && frame<lastFrame-.7 && !scene.doc.animations.find(a=>a.name===id)?.extras.loop);
      if (change) {
        // Speed is zero at the start of a skid. Retain the visible heading
        // even when the last pointer packet was already pointing back.
        if (id==='brake') skidRight=wasMoving ? root.rotation[2]>0 : right;
        elapsed=0;
        cross=!last ? 0 : moving && wasMoving ? .108 : tug ? .165 :
          id==='land' ? .108 : id==='brake' ? .116 : id==='arrow' ? .226 : .144;
        for (const v of bank) v.from.set(v.old);
        if (wasMoving && !moving) {
          effort=id==='brake' || id==='land' ? ramp(distance,320,1650) : 0;
          distance=0;
        }
        if (id==='arrow' && (last==='brake'||last==='land') && effort>.08) {
          recovery=effort;
          breathing=.82+recovery*.78;
        } else breathing=0;
        if (id!=='brake' && id!=='land') effort=0;
      }
      if (!change) elapsed+=dt;
      if (moving) {
        if (!wasMoving) cycle=0;
        distance+=dt*speed*ramp(speed,380,840);
        face=right?1:-1;
        if (id==='rise' || id==='dive') face=0;
      }
      const filter=last?1-Math.exp(-dt/.061):1;
      velocity+=(Math.min(speed,2900)-velocity)*filter;
      const sprint=id==='run' ? ramp(velocity,810,1570) : 0;
      // Schmitt thresholds keep an isolated packet from toggling the eyelids.
      shut=id==='run' && (shut?velocity>900:velocity>1340);
      const lid=blink(shut?1:0,tick,37);
      const rate=moving ? .73+.72*ramp(velocity,22,590)+1.31*ramp(velocity,460,1580) : 0;
      cadence=wasMoving ? cadence+(rate-cadence)*filter : rate;
      for (const p of dust) p.age+=dt;
      while (dust.length && dust[0].age>=.345) dust.shift();
      const foot=cycle<.5;
      if (moving && wasMoving) cycle=(cycle+dt*cadence)%1;
      if (id==='run' && foot!==(cycle<.5) && velocity>730)
        dust.push({age:0,sign:face});
      let at=moving ? cycle*scene.clips.get(id).count : frame;
      const along=id==='walk'||id==='run';
      const turn=along ? face*(id==='run'?1.012:.829) :
        moving ? face*.715 : tug ? limit(vx/840)*.47 : 0;
      const bearing=heading(turn,tick,21,.89);
      const glance=look(turn,tick,32,.96);
      const lean=swing(tug?limit(vx/1010)*.32:0,tick,12,.58);
      const lift=heave(tug?limit(vy/940)*.098:0,tick,16,.65);
      const wind=chest(sprint,tick,21,.92);
      const slope=vertical(moving?limit(vy/970):0,tick,19,.83);
      const breath=breathing>elapsed;
      // The arrow's original greeting follows the full exhale. Delay it by
      // the breath length rather than teleporting to the middle of a wave.
      if (id==='arrow' && breathing) at=(frame+scene.clips.get(id).count-Math.min(breathing,elapsed)*20)%scene.clips.get(id).count;
      function layer(between) {
        if (moving) {
          // Always keep anatomical left and right. Reverse by moving through
          // the front view, with the eyes leading and the hips following.
          const home=(id==='run'?1.012:id==='walk'?.829:face ? .735 : 0);
          root.rotation=rotate(root.rotation,2,home+bearing);
          const u=Math.sin(bearing);
          const dx=along?(id==='run'?.683:.085):id==='glide' ? .617 : id==='climb'?-.096:0;
          root.translation=[-dx*u,root.translation[1],root.translation[2]];
          const lead=limit(glance-bearing,-.42,.42);
          const headLead=lead*.92-(along?(id==='run'?.14:.068):.072)*limit(bearing/Math.max(.5,home));
          head.rotation=rotate(head.rotation,2,headLead-(along?id==='run'?.144:.067:face ? .073 : 0));
          head.rotation=rotate(head.rotation,0,slope*.059-.024*wind);
          hips.rotation=rotate(hips.rotation,0,.065*wind);
          hips.rotation=rotate(hips.rotation,1,-.082*lead);
          // Little counter-rotation follows the shoulders on a tight turn.
          ears.forEach((ear,i)=>{
            ear.rotation=rotate(ear.rotation,1,(i?1:-1)*.054*wind-.16*lead);
          });
          for (const suffix of sides) {
            const spot=node('glance'+suffix),p=spot.translation;
            const x=.016*limit(1.2*glance+1.8*lead);
            spot.translation=[x,p[1]+(suffix?1:-1)*.43*(x-p[0]),p[2]];
          }
          // A sprint passes through the half lid before the happy arc.
          if(id==='run' && lid>.12)eyes(lid<.76?'lowered eyelid':'laughing eye');
          if (id==='run' && !shut) {
            node('delight').scale=hidden;
            if (velocity>690) {
              node('smile').scale=hidden;
              node('puzzled').scale=visible;
            }
          }
        } else if (tug) {
          // Keep the crown close to the anchor while momentum pulls the legs
          // behind it. On a vertical pull the knees and ears lag separately.
          const a=at*2*pi/scene.clips.get(id).count;
          const tilt=.265*Math.sin(a)*.63+lean;
          hips.rotation=rotate(hips.rotation,1,tilt);
          head.rotation=rotate(head.rotation,2,.23+bearing);
          head.rotation=rotate(head.rotation,0,-lift);
          root.translation=[root.translation[0]-2.94*tilt,0,root.translation[2]+lift];
          root.rotation=rotate(root.rotation,2,.23-.197*Math.sin(a-.17));
          for (const ear of ears) ear.rotation=rotate(ear.rotation,0,lift*.81);
        } else if (id==='brake' && skidRight) {
          // Match the travel heading but leave the sign of the stride intact.
          const [x,y,z,w]=root.rotation;
          root.rotation=[x,-y,-z,w];
          root.translation=[-root.translation[0],root.translation[1],root.translation[2]];
          for (const p of [hips,head]) {
            const [x,y,z,w]=p.rotation;
            p.rotation=[x,-y,-z,w];
          }
        } else if (breath) {
          const t=elapsed/breathing;
          const exhale=.5-.5*Math.cos(2*pi*t*(recovery>.53?2:1));
          const weight=ramp(t,0,.09)*(1-ramp(t,.72,1));
          const drop=weight*exhale*recovery;
          hips.scale=[1+.027*drop,1+.012*drop,1-.061*drop];
          head.rotation=rotate(head.rotation,0,-.14*weight+.252*drop);
          if (weight>.28) {
            eyes(exhale>.58?'sleeping eye':'lowered eyelid');
            node('smile').scale=hidden;
            node('surprised').scale=visible;
            node('delight').scale=hidden;
          }
          ears.forEach((ear,i)=>{ear.rotation=rotate(ear.rotation,1,(i?1:-1)*.133*drop);});
        }
        for (const v of bank) {
          const {joint,key,old,from,current}=v;
          const span=cross*(joint===head ? .82 : joint.name.startsWith('CTRL · ear')?1.14:1);
          if (elapsed<span) {
            const u=ramp(elapsed,0,span);
            joint[key]=between(current,from,joint[key],u);
          }
          old.set(joint[key]);
        }
        head.translation=pivot(head.rotation);

        // Follow the final pose, including transitions. The ear tips keep
        // moving briefly when the head stops. Sine components avoid a jump
        // at a wrapped angle. Do not feed this offset back into the bank.
        const [x,y,z,w]=head.rotation, [rx,ry,rz,rw]=root.rotation;
        const nod=2*(w*x+y*z);
        const facing=2*(rw*rz+rx*ry)+1.3*(w*z+x*y);
        const tip=limit((pinPitch(nod,tick,29,.76)-nod)*.36,-.067,.067);
        const twist=limit((pinTurn(facing,tick,26,.74)-facing)*.089,-.084,.084);
        for (const ear of ears) {
          ear.rotation=rotate(rotate(ear.rotation,0,tip),1,twist);
        }
      }
      view.draw(id,at,yaw,pitch,zoom,clay,layer);
      last=id;
      lastFrame=frame;
      return {phase:cycle,frame:at,bearing,sprint:shut,breathing:breath,effort:breath?recovery:effort};
    }
    return {draw,reset,trail};
  }
  app.motionPlayer=motionPlayer;
})();
