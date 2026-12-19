"""Exercise the WebGL preview, downloads, animation choices, and standalone build."""
import argparse
import json
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright, expect
from browser_utils import serve


def exercise(page,shots,folder,small=False,sweep=False):
    canvas=page.locator('#doll')
    expect(canvas).to_have_attribute('data-outfit','berry',timeout=30000)
    expect(canvas).to_have_attribute('data-clip','arrow',timeout=15000)
    clips=page.evaluate('Snowberry.states.concat(Snowberry.reactions)')
    reactions=page.evaluate('Snowberry.reactions.map(clip=>clip.id)')
    assert len(clips)==page.locator('.pose').count()==48
    assert len(reactions)==16
    expect(page.locator('#total')).to_have_text('48 段')
    expect(page.locator('#count')).to_have_text('01 / 48')
    page.locator('#seek').fill('11')
    expect(canvas).to_have_attribute('data-frame','11')
    expect(page.locator('#frame')).to_have_text('12 / 60')
    for factor in ('0.25','0.5','1.5','2','1'):
        page.locator('#rate').select_option(factor)
        expect(page.locator('#rate')).to_have_value(factor)
        expect(canvas).to_have_attribute('data-frame','11')
        expect(page.locator('#toggle')).to_have_attribute('aria-label','播放')
    label='mobile' if small else 'desktop'
    page.screenshot(path=shots/(label+'-live.png'))
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    if small:
        for width in (320,360,390,412,620,802,926,1024,1440):
            page.set_viewport_size({'width':width,'height':840})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
            assert page.evaluate("""() => document.querySelector('.camera-actions').getBoundingClientRect().left >
              document.querySelector('.wardrobe').getBoundingClientRect().right"""),width
            boxes=page.evaluate("""() => [...document.querySelectorAll('.pose span')].filter(x=>x.scrollWidth>x.clientWidth+1).map(e=>e.textContent)""")
            assert not boxes,(width,boxes)
        page.set_viewport_size({'width':390,'height':840})
        page.locator('[data-costume="daisy"]').tap()
        expect(canvas).to_have_attribute('data-outfit','daisy',timeout=25000)
        page.locator('#groups [data-group="拖放"]').tap()
        page.locator('[data-clip="grabbing"].pose').tap()
        expect(canvas).to_have_attribute('data-clip','grabbing')
        page.locator('#closer').tap()
        full_photo(page,shots,'touch')
        page.locator('#groups [data-group="跟随"]').tap()
        assert page.locator('.pose:visible').count()==len(reactions)
        expect(canvas).to_have_attribute('data-clip','walk')
        page.locator('#prev-action').tap()
        expect(canvas).to_have_attribute('data-clip','land')
        expect(page.locator('#count')).to_have_text('16 / 16')
        page.locator('#next-action').tap()
        expect(canvas).to_have_attribute('data-clip','walk')
        page.locator('.pose[data-clip="glide"]').tap()
        expect(canvas).to_have_attribute('data-clip','glide')
        page.locator('#seek').fill('8')
        expect(canvas).to_have_attribute('data-frame','8')
        full_photo(page,shots,'touch-glide')
        return
    for part in ('berry','daisy'):
        if part=='daisy':
            page.locator('[data-costume="daisy"]').click()
            expect(canvas).to_have_attribute('data-outfit',part,timeout=25000)
        with page.expect_download(timeout=15000) as event:
            page.locator('#get').click()
        download=event.value
        assert download.suggested_filename==('Snowberry.glb' if part=='berry' else 'Snowberry-Daisy.glb')
        assert download.path().read_bytes()==(folder/part/'Snowberry.glb').read_bytes()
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
        with page.expect_download(timeout=15000) as event:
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
    page.locator('#rate').select_option('0.5')
    page.locator('#toggle').click()
    page.wait_for_function('document.getElementById("seek").value!=="0"',timeout=6000)
    page.locator('#toggle').click()
    expect(page.locator('#toggle')).to_have_attribute('aria-label','播放')


def full_photo(page,shots,label):
    canvas=page.locator('#doll')
    view=canvas.get_attribute('aria-label')
    value=page.locator('#seek').input_value()
    with page.expect_download(timeout=30000) as event:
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
                    page.goto(url+'/model.html')
                exercise(page,args.dest,args.models,small,args.all)
            except Exception:
                print('Page errors:',errors,flush=True)
                page.screenshot(path=args.dest/'failed.png')
                raise
            finally:
                page.close()
        browser.close()
        assert not errors,errors
    print('OK: both outfits, playhead, camera, filters, downloads, desktop and touch.')


if __name__=='__main__':
    main()
