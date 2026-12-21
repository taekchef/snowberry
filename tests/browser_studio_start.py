"""Exercise the online studio with a slow scene, without timing the GPU."""
import argparse
from pathlib import Path
import re
from urllib.parse import urlsplit

from PIL import Image
from playwright.sync_api import expect, sync_playwright

from browser_utils import serve


def check_frame(page, site, outfit, clip, frame, small=True):
    """Compare the displayed silhouette with the requested source cell."""
    canvas=page.locator('#fallback canvas')
    expect(canvas).to_be_visible()
    expect(canvas).to_have_attribute('data-clip',clip)
    expect(canvas).to_have_attribute('data-outfit',outfit)
    expect(canvas).to_have_attribute('data-frame',str(frame))
    expect(page.locator('#flat')).to_be_hidden()
    expect(page.locator('#doll')).to_be_hidden()
    expect(page.locator('#seek')).to_have_value(str(frame))
    name=clip+('-pet' if small else '')+'.webp'
    with Image.open(site/'media'/outfit/name) as image:
        side=image.width//8
        x,y=frame%8*side,frame//8*side
        expected=image.crop((x,y,x+side,y+side)).getchannel('A').tobytes()
    actual=canvas.evaluate("""c=>Array.from(c.getContext('2d').getImageData(
        0,0,c.width,c.height).data.filter((_,i)=>i%4===3))""")
    assert bytes(actual)==expected, (outfit,clip,frame)


def handoff(page,url,site):
    # Hold the scene and the larger pointer icons independently of the
    # lightweight preview. No 3D frames are needed until the final handoff.
    held={}
    def delay(route):
        path=urlsplit(route.request.url).path
        held[path.split('/media/')[-1]]=route
    page.route('**/media/*/scene.js*',delay)
    page.route('**/media/tools.js*',delay)
    page.route('**/media/berry/run-pet.webp*',delay,times=1)
    page.goto(url+'studio.html?clip=tug&rate=0.25&yaw=-24&pitch=9',wait_until='domcontentloaded')
    expect(page.locator('#actions .pose')).to_have_count(64,timeout=15000)
    expect(page.locator('#loading')).to_contain_text('正面预览')
    canvas=page.locator('#fallback canvas')
    expect(canvas).to_have_attribute('data-clip','tug')
    expect(page.locator('#rate')).to_have_value('0.25')
    page.locator('#rate').select_option('1.5')
    first=canvas.get_attribute('data-frame')
    page.wait_for_function("n=>document.querySelector('#fallback canvas').dataset.frame!==n",arg=first)
    page.locator('#toggle').click()
    expect(page.locator('#toggle')).to_have_attribute('aria-label','播放')
    page.locator('#seek').fill('7')
    check_frame(page,site,'berry','tug',7)
    expect(page.locator('#snap')).to_be_disabled()
    expect(page.locator('#motion-file')).to_be_disabled()

    # A slow image from the first outfit must never replace the second.
    with page.expect_request('**/media/berry/run-pet.webp*'):
        page.locator('.pose[data-clip=run]').click()
    page.locator('[data-costume=daisy]').click()
    page.locator('#seek').fill('5')
    check_frame(page,site,'daisy','run',5)
    held['berry/run-pet.webp'].continue_()
    page.evaluate("""async()=>{
      const run=Snowberry.reactions.find(item=>item.id==='run');
      await Snowberry.front.preview('berry',run);
    }""")
    held['berry/scene.js'].fulfill(status=204)
    check_frame(page,site,'daisy','run',5)

    # An action without a small sheet uses the regular front atlas.
    page.locator('.pose[data-clip=move]').click()
    page.locator('#seek').fill('12')
    check_frame(page,site,'daisy','move',12,small=False)
    held['tools.js'].continue_()
    page.wait_for_function('!!Snowberry.toolAtlas')
    expect(page.locator('#still-file')).to_be_disabled()
    held['daisy/scene.js'].continue_()
    model=page.locator('#doll')
    expect(model).to_be_visible(timeout=35000)
    expect(model).to_have_attribute('data-outfit','daisy')
    expect(model).to_have_attribute('data-clip','move')
    expect(model).to_have_attribute('data-frame','12')
    expect(model).to_have_attribute('aria-label',re.compile('水平 -24 度，俯仰 9 度'))
    expect(page.locator('#rate')).to_have_value('1.5')
    expect(page.locator('#seek')).to_have_value('12')
    expect(page.locator('#make')).to_be_enabled()
    expect(page.locator('#loading')).to_be_hidden()
    expect(page.locator('#fallback')).to_be_hidden()
    expect(canvas).to_have_count(0)


def save_data(page,url,_site):
    page.add_init_script("Object.defineProperty(navigator,'connection',{value:{saveData:true}})")
    pending=[]
    page.route('**/media/*/scene.js*',lambda route:pending.append(route))
    seen=[]
    page.on('request',lambda request:seen.append(urlsplit(request.url).path))
    page.goto(url+'studio.html?outfit=lilac&clip=shiver&yaw=-24',wait_until='domcontentloaded')
    expect(page.locator('#fallback')).to_be_visible(timeout=15000)
    # Let the optional 300 ms preview timer expire while the GLB is held.
    page.wait_for_timeout(650)
    assert len(pending)==1 and not any('/shiver' in name for name in seen), seen
    assert not any('/media/'+name+'/' in path for path in seen
                   for name in ('berry','daisy','sailor','honey')), seen
    expect(page.locator('#fallback canvas')).to_have_count(0)
    # If the scene itself fails, a full fallback is still needed.
    pending[0].fulfill(status=204)
    expect(page.locator('#flat')).to_have_attribute('data-clip','shiver')
    expect(page.locator('#flat')).to_have_attribute('data-outfit','lilac')


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('site',type=Path)
    cli.add_argument('--chrome',default='/usr/bin/chromium')
    args=cli.parse_args()
    errors=[]
    with serve(args.site) as url, sync_playwright() as p:
        browser=p.chromium.launch(executable_path=args.chrome,headless=True,
                 args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader'])
        for test in (handoff,save_data):
            page=browser.new_page(viewport={'width':390,'height':812},is_mobile=True,has_touch=True,
                                  reduced_motion='no-preference')
            page.on('pageerror',lambda error:errors.append(str(error)))
            try:
                test(page,url,args.site)
            finally:
                page.close()
        browser.close()
    assert not errors,errors
    print('OK: slow studio preview, stale requests, camera handoff and data saver.')


if __name__=='__main__': main()
