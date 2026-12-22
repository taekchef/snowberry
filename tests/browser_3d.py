"""Exercise the WebGL preview, downloads, animation choices, and standalone build."""
import argparse
import json
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright, expect
from browser_utils import serve


def check_face_edges(page):
    """The painted features should not float outside the fleece at grazing angles."""
    samples=page.evaluate("""async () => {
      const {load,viewer}=window.Snowberry.geometry;
      const canvas=document.createElement('canvas');
      const view=viewer(canvas), gl=canvas.getContext('webgl2');
      const stats=[];
      for (const look of window.Snowberry.outfits) {
        const model=await load(look);
        const head=model.order.find(n=>n.name==='CTRL · head');
        let paint;
        // Isolate the painted head from the ears, hat, hands and props.
        view.upload({...model,update(id,t) {
          model.update(id,t);
          for (const n of model.order) {
            if (n===head) continue;
            const child=n.parent===head || n.parent?.parent===head;
            const ink=n.name.match(/eye|smile|delight|surprised|puzzled|frown|gasp|blush|glance|brow|chilled|scowl|starlight/);
            if (!paint || !child || !ink) n.hidden=true;
          }
        }});
        const memory=[gl.ARRAY_BUFFER,gl.ELEMENT_ARRAY_BUFFER].map(target=>gl.getBufferParameter(target,gl.BUFFER_SIZE));
        if (memory.some(n=>!n) || memory[0]+memory[1]>model.binary.byteLength)
          throw Error('Unexpected geometry buffer sizes for '+look+': '+memory);
        function image(id,t,yaw,pitch,withPaint,clay=false) {
          paint=withPaint;
          view.draw(id,t,yaw,pitch,1.15,clay);
          const px=new Uint8Array(canvas.width*canvas.height*4);
          gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,px);
          if (gl.isEnabled(gl.STENCIL_TEST) || gl.getError()) throw Error('WebGL state leak');
          return px;
        }
        const poses=[['arrow',0,0,0],['unavailable',21,-1.05,-.26],
                     ['shy',13,1.02,.12],['inspect',22,-1.48,.2]];
        if (look==='berry') poses.push(['shiver',11,1.24,.08],['pout',21,-1.18,-.31],['sparkle',19,1.14,.32]);
        for (const edge of [192,384]) {
          canvas.width=canvas.height=edge;
          for (const pose of poses) {
            const plain=image(...pose,false), ink=image(...pose,true);
            const bareClay=image(...pose,false,true), clay=image(...pose,true,true);
            // Clay skips the soft lens. Switching on the face nodes must
            // leave every RGBA byte unchanged within that pass.
            if (clay.some((v,i)=>v!==bareClay[i]))
              throw Error('Paint in the clay pass: '+[look,pose,edge]);
            let color=0, alpha=0, clayAlpha=0, clayColor=0;
            for (let i=0;i<ink.length;i+=4) {
              if (plain[i]!==ink[i]) color++;
              const a=plain[i+3], b=ink[i+3];
              if (edge===192) {
                // Native samples give an exact geometric silhouette.
                if (a!==b) alpha++;
                if (clay[i+3]!==a) clayAlpha++;
              } else {
                // On large canvases the lens mixes edge samples based on
                // ink colour. Check the outer footprint and half-opacity contour.
                if ((a===0)!==(b===0) || (a>=128)!==(b>=128)) alpha++;
              }
              if (clay[i+3]===255 && clay[i]-clay[i+2]>35) clayColor++;
            }
            if (clayAlpha || clayColor) throw Error('Clay pass drift: '+[look,pose,edge,clayAlpha,clayColor]);
            stats.push([look,pose[0],edge,color,alpha,gl.getContextAttributes().stencil]);
          }
        }
        model.update('arrow',0);
      }
      view.release();
      return stats;
    }""")
    expected=4*len(page.evaluate('Snowberry.outfits'))+3
    for size in (192,384):
        assert sum(sample[2]==size for sample in samples)==expected
    for look,clip,edge,color,alpha,stencil in samples:
        assert color>10 and (not stencil or alpha==0), (look,clip,edge,color,alpha,stencil)
    return samples


def exercise(page,shots,folder,small=False,sweep=False):
    canvas=page.locator('#doll')
    expect(canvas).to_have_attribute('data-outfit','berry',timeout=30000)
    expect(canvas).to_have_attribute('data-clip','arrow',timeout=15000)
    expect(page.locator('.shadow')).to_be_visible()
    spots=page.locator('.shadow i').evaluate_all('items=>items.map(i=>parseFloat(i.style.left))')
    assert len(spots)==3 and 0<spots[1]<spots[0]<spots[2]<100,spots
    clips=page.evaluate('Snowberry.states.concat(Snowberry.reactions)')
    outfits=page.evaluate('Snowberry.outfits')
    assert outfits==['berry','daisy','sailor','honey','lilac']
    assert page.locator('[data-costume]').evaluate_all('bs=>bs.map(b=>b.dataset.costume)')==outfits
    reactions=page.evaluate('Snowberry.reactions.map(clip=>clip.id)')
    assert len(clips)==page.locator('.pose').count()==64
    assert len(reactions)==32 and reactions[16]=='shiver' and reactions[-1]=='snack'
    expect(page.locator('#total')).to_have_text('64 段')
    expect(page.locator('#count')).to_have_text('01 / 64')
    expect(page.locator('#groups button')).to_have_text(['全部','跟随','表情','常用','调整','拖放','工具'])
    # Keyboard users should be able to cross the action rail in one Tab
    # stop and still reach all of its items with the arrow keys.
    expect(page.locator('.pose[tabindex="0"]')).to_have_count(1)
    page.locator('.pose[tabindex="0"]').press('End')
    expect(canvas).to_have_attribute('data-clip',clips[-1]['id'])
    expect(page.locator('.pose[aria-pressed="true"]')).to_be_focused()
    assert page.evaluate("""() => {
      const a=document.getElementById('actions').getBoundingClientRect();
      const b=document.activeElement.getBoundingClientRect();
      return b.left>=a.left && b.right<=a.right+1 && b.top>=a.top && b.bottom<=a.bottom+1;
    }""")
    page.keyboard.press('Home')
    expect(canvas).to_have_attribute('data-clip','arrow')
    page.locator('#seek').fill('11')
    expect(canvas).to_have_attribute('data-frame','11')
    expect(page.locator('#frame')).to_have_text('12 / 60')
    clay=page.locator('#clay')
    for state in ('true','false'):
        clay.click()
        expect(clay).to_have_attribute('aria-pressed',state)
        expect(canvas).to_have_attribute('data-frame','11')
    for factor in ('0.25','0.5','1.5','2','1'):
        page.locator('#rate').select_option(factor)
        expect(page.locator('#rate')).to_have_value(factor)
        expect(canvas).to_have_attribute('data-frame','11')
        expect(page.locator('#toggle')).to_have_attribute('aria-label','播放')
    label='mobile' if small else 'desktop'
    page.screenshot(path=shots/(label+'-live.png'))
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    if small:
        page.locator('.pose[tabindex="0"]').press('End')
        for width in (320,360,379,380,390,412,620,621,795,802,925,926,1024,1440):
            page.set_viewport_size({'width':width,'height':840})
            assert page.evaluate("""async () => {
              await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
              const tile=document.querySelector('.pose[aria-pressed=true]').getBoundingClientRect();
              const rail=document.getElementById('actions').getBoundingClientRect();
              return tile.left>=rail.left-.5 && tile.right<=rail.right+.5 &&
                tile.top>=rail.top-.5 && tile.bottom<=rail.bottom+.5;
            }"""),('pose lost on resize',width)
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
            assert page.evaluate("""() => document.querySelector('.camera-actions').getBoundingClientRect().left >
              document.querySelector('.wardrobe').getBoundingClientRect().right"""),width
            boxes=page.evaluate("""() => [...document.querySelectorAll('.pose span')].filter(x=>x.scrollWidth>x.clientWidth+1).map(e=>e.textContent)""")
            assert not boxes,(width,boxes)
            # A fixed-width inner grid used to crop the camera and the
            # timeline on 320px screens, with no overflow on <body>.
            clipped=page.evaluate("""() => {
              const stage=document.querySelector('.player').getBoundingClientRect();
              const controls=document.querySelectorAll('.player button,.player input,.player select,#frame,#tip');
              return [...controls].filter(e=>e.offsetWidth && (
                e.getBoundingClientRect().left<stage.left-1 || e.getBoundingClientRect().right>stage.right+1
              )).map(e=>e.id || e.className);
            }""")
            assert not clipped,(width,clipped)
            targets=page.locator('#papers button,.wardrobe button,.headline button,#groups button,#get,#back')
            assert targets.evaluate_all("""items=>items.every(el=>!el.offsetWidth ||
              Math.min(el.offsetWidth, el.offsetHeight)>=32)"""),width
            assert page.evaluate("""() => ['#title','#total'].every(selector=>{
              const el=document.querySelector(selector);
              const range=document.createRange();
              range.selectNodeContents(el);
              return range.getClientRects().length<=1;
            })"""),width
            rail=page.locator('#actions').evaluate("""e=>({
                horizontal:e.scrollWidth>e.clientWidth+1, vertical:e.scrollHeight>e.clientHeight+1
            })""")
            assert rail==dict(horizontal=width<=925,vertical=width>925),(width,rail)
        page.set_viewport_size({'width':390,'height':840})
        page.locator('.pose[tabindex="0"]').press('Home')
        page.locator('#seek').fill('11')
        # The visible swatches are just 18px. Tapping outside the painted
        # disc must still change the background, without rotating the model.
        for paper in ('night','peach','milk','mint'):
            page.locator('#papers [data-paper='+paper+']').tap(position=dict(x=3,y=17))
            expect(page.locator('.stage')).to_have_attribute('data-paper',paper)
        for part in outfits[1:]:
            page.locator(f'[data-costume="{part}"]').tap()
            expect(canvas).to_have_attribute('data-outfit',part,timeout=25000)
            expect(canvas).to_have_attribute('data-frame','11')
        page.locator('#groups [data-group="拖放"]').tap()
        page.locator('[data-clip="grabbing"].pose').tap()
        expect(canvas).to_have_attribute('data-clip','grabbing')
        page.locator('#closer').tap()
        full_photo(page,shots,'touch')
        # Zooming in crops the floor. Return to a full-body view before
        # comparing the two feet at opposite points in the stride.
        page.locator('#reset-view').tap()
        expect(page.locator('.shadow')).to_have_css('opacity','1')
        page.locator('#groups [data-group="表情"]').tap()
        assert page.locator('.pose:visible').evaluate_all('bs=>bs.map(b=>b.dataset.clip)')==reactions[16:]
        expect(page.locator('#total')).to_have_text('16 段')
        expect(canvas).to_have_attribute('data-clip','shiver')
        expect(page.locator('#seek')).to_have_attribute('max','47')
        page.locator('#seek').fill('27')
        expect(canvas).to_have_attribute('data-frame','27')
        full_photo(page,shots,'touch-shiver')
        page.locator('#prev-action').tap()
        expect(canvas).to_have_attribute('data-clip','snack')
        page.locator('#groups [data-group="跟随"]').tap()
        assert page.locator('.pose:visible').evaluate_all('bs=>bs.map(b=>b.dataset.clip)')==reactions[:16]
        expect(page.locator('#total')).to_have_text('16 段')
        expect(canvas).to_have_attribute('data-clip','walk')
        page.locator('#prev-action').tap()
        expect(canvas).to_have_attribute('data-clip','land')
        expect(page.locator('#count')).to_have_text('16 / 16')
        page.locator('#next-action').tap()
        expect(canvas).to_have_attribute('data-clip','walk')
        page.locator('.pose[data-clip="glide"]').tap()
        expect(canvas).to_have_attribute('data-clip','glide')
        left=page.locator('.shadow i').evaluate_all('items=>items.map(i=>parseFloat(i.style.left))')
        page.locator('#seek').fill('8')
        expect(canvas).to_have_attribute('data-frame','8')
        assert page.locator('.shadow i').evaluate_all('items=>items.map(i=>parseFloat(i.style.left))')!=left
        full_photo(page,shots,'touch-glide')
        return
    for part in outfits:
        if part!='berry':
            page.locator(f'[data-costume="{part}"]').click()
            expect(canvas).to_have_attribute('data-outfit',part,timeout=25000)
        with page.expect_download(timeout=15000) as event:
            page.locator('#get').click()
        download=event.value
        assert download.suggested_filename==('Snowberry.glb' if part=='berry' else f'Snowberry-{part.capitalize()}.glb')
        assert download.path().read_bytes()==(folder/part/'Snowberry.glb').read_bytes()
        download.delete()
        for clip in (page.locator('.pose').all() if sweep else
                     [page.locator('.pose[data-clip="'+k+'"]') for k in ['link','zoom-in','text',*reactions]]):
            name=clip.get_attribute('data-clip')
            clip.click()
            expect(canvas).to_have_attribute('data-clip',name)
            state=next(c for c in clips if c['id']==name)
            expect(page.locator('#current')).to_have_text(state['action'])
            expect(page.locator('#seek')).to_have_attribute('max',str(state['frames']-1))
            i=int(page.locator('#seek').get_attribute('max'))//2
            page.locator('#seek').fill(str(i))
            expect(canvas).to_have_attribute('data-frame',str(i))
            assert canvas.evaluate("""c=>{
              const gl=c.getContext('webgl2');
              return !gl.getError() && !gl.isContextLost() && c.width>250 && c.height>250;
            }""")
        page.locator('.pose[data-clip="text"]').click()
        canvas.press('ArrowLeft')
        canvas.press('ArrowUp')
        page.locator('#closer').click()
        page.locator('button[data-paper="night"]').click()
        page.screenshot(path=shots/(part+'-live.png'))
        # The 1600 px transparent export also runs on software WebGL.
        with page.expect_download(timeout=60000) as event:
            page.locator('#snap').click()
        with Image.open(event.value.path()) as image:
            assert image.format=='PNG' and image.mode=='RGBA' and max(image.size)==1600
            assert image.getchannel('A').getextrema()==(0,255)
            box=image.getbbox()
            assert box[2]-box[0]>image.width*.21 and box[3]-box[1]>image.height*.67
            image.save(shots/(part+'-snap.png'))
        full_photo(page,shots,part)
        page.locator('.pose[data-clip="tug"]').click()
        expect(canvas).to_have_attribute('data-clip','tug')
        page.locator('#seek').fill('6')
        expect(canvas).to_have_attribute('data-frame','6')
        full_photo(page,shots,part+'-tug')
        page.locator('#reset-view').click()
        page.locator('#groups [data-group="调整"]').click()
        assert 0<page.locator('.pose:visible').count()<len(clips)
        page.locator('#groups button').first.click()
    # Sample the actual model, without relying on a machine-specific frame
    # rate. The playback cursor can be fractional, saved poses must be exact.
    page.evaluate("""async () => {
      const model=await window.Snowberry.geometry.load(document.getElementById('doll').dataset.outfit);
      const update=model.update;
      window.samples=[];
      model.update=(id,t)=>{window.samples.push(t);update(id,t);};
    }""")
    page.locator('#rate').select_option('0.25')
    page.locator('#toggle').click()
    page.wait_for_function('window.samples.filter(t=>!Number.isInteger(t)).length>=3',timeout=15000)
    page.locator('#toggle').click()
    expect(page.locator('#toggle')).to_have_attribute('aria-label','播放')
    page.wait_for_function('window.samples.at(-1)===Number(document.getElementById("seek").value)',timeout=12000)
    assert canvas.get_attribute('data-frame')==page.locator('#seek').input_value()
    check_face_edges(page)


def full_photo(page,shots,label):
    canvas=page.locator('#doll')
    view=canvas.get_attribute('aria-label')
    value=page.locator('#seek').input_value()
    with page.expect_download(timeout=60000) as event:
        page.locator('#full-snap').click()
    assert event.value.suggested_filename.endswith('-full.png')
    assert '-'+canvas.get_attribute('data-clip')+'-' in event.value.suggested_filename
    with Image.open(event.value.path()) as image:
        assert image.format=='PNG' and image.mode=='RGBA' and image.size==(1600,1600)
        x,y,w,h=image.getbbox()
        assert min(x,y)>12 and max(w,h)<1588 and h-y>960,(x,y,w,h)
        image.save(shots/(label+'-full.png'))
    assert canvas.get_attribute('aria-label')==view
    assert page.locator('#seek').input_value()==value


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('site',type=Path)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--models',type=Path,default=Path('build/model'))
    parser.add_argument('--standalone',type=Path)
    parser.add_argument('--chrome',default='/usr/bin/chromium')
    parser.add_argument('--all',action='store_true')
    args=parser.parse_args()
    args.dest.mkdir(parents=True,exist_ok=True)
    errors=[]
    with serve(args.site) as url, sync_playwright() as p:
        browser=p.chromium.launch(executable_path=args.chrome,headless=True,
            args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader'])
        for small in (False,True):
            page=browser.new_page(viewport={'width':390 if small else 1440,'height':844 if small else 900},
                                  is_mobile=small,has_touch=small,reduced_motion='reduce')
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('requestfailed',lambda req:errors.append(req.url[:165]))
            page.on('response',lambda resp:errors.append(resp.url[:165]) if resp.status>=400 else None)
            try:
                if small and args.standalone:
                    page.context.set_offline(True)
                    page.set_content(args.standalone.read_text('utf-8'),wait_until='load')
                    expect(page.locator('#back')).to_be_hidden()
                else:
                    page.goto(url+'model.html')
                exercise(page,args.dest,args.models,small,args.all)
            except Exception:
                print('Page errors:',errors,flush=True)
                page.screenshot(path=args.dest/'failed.png')
                raise
            finally:
                page.close()
        browser.close()
        if args.standalone:
            browser=p.chromium.launch(executable_path=args.chrome,headless=True,
                args=['--disable-dev-shm-usage','--disable-webgl'])
            page=browser.new_page(viewport={'width':320,'height':710},is_mobile=True,has_touch=True)
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.context.set_offline(True)
            page.set_content(args.standalone.read_text('utf-8'),wait_until='load')
            expect(page.locator('#fallback')).to_be_visible(timeout=25000)
            expect(page.locator('#get')).to_be_enabled()
            expect(page.locator('#make')).to_be_hidden()
            expect(page.locator('#maker')).to_be_hidden()
            page.locator('.pose[data-clip="link"]').tap()
            expect(page.locator('#current')).to_have_text('比个爱心')
            browser.close()
        assert not errors,errors
    print('OK: five outfits, playhead, camera, filters, downloads, desktop and touch.')


if __name__=='__main__':
    main()
