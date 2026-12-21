"""End-to-end interaction suite against the release directory."""
import argparse
import hashlib
import json
import struct
from zipfile import ZipFile
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from browser_utils import serve

parser = argparse.ArgumentParser()
parser.add_argument('site',type=Path)
parser.add_argument('shots',type=Path)
parser.add_argument('--chrome',default='/usr/bin/chromium')
parser.add_argument('--quick',action='store_true')
args=parser.parse_args()
args.shots.mkdir(parents=True,exist_ok=True)
data=json.loads((args.site/'media/data.js').read_text(encoding='utf-8').split(' = ',1)[1].rstrip(';\n'))
errors=[]


def box(page, selector):
    element=page.locator(selector)
    element.scroll_into_view_if_needed()
    r=element.bounding_box()
    assert r,selector
    return r['x']+r['width']/2,r['y']+r['height']/2


def drag(page, start, end, touch=False):
    p=box(page,start)
    q=box(page,end) if isinstance(end,str) else (p[0]+end,p[1])
    route=[(p[0]+(q[0]-p[0])*i/10,p[1]+(q[1]-p[1])*i/10) for i in range(11)]
    if touch:
        driver=page.context.new_cdp_session(page)
        for i,(x,y) in enumerate(route):
            driver.send("Input.dispatchTouchEvent",{"type":"touchStart" if i==0 else "touchMove",
                        "touchPoints":[{"x":x,"y":y}]})
        driver.send("Input.dispatchTouchEvent",{"type":"touchEnd","touchPoints":[]})
        driver.detach()
    else:
        page.mouse.move(*p)
        page.mouse.down()
        for point in route[1:]:
            page.mouse.move(*point)
        page.mouse.up()


def open_studio(browser,url,width=1440,touch=False,reduce=False):
    ctx=browser.new_context(viewport={'width':width,'height':900 if not touch else 844},
        has_touch=touch,is_mobile=touch,device_scale_factor=1,accept_downloads=True,
        reduced_motion='reduce' if reduce else 'no-preference')
    page=ctx.new_page()
    page.set_default_timeout(14000)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
    page.on('request',lambda req:errors.append('External request: '+req.url) if not req.url.startswith(url) else None)
    page.on('response',lambda r:errors.append(f'{r.status} {r.url}') if r.status>=400 else None)
    page.goto(url)
    page.add_style_tag(content='html{scroll-behavior:auto !important}')
    page.wait_for_function("document.querySelector('#hello').hidden")
    expect(page.locator('.card')).to_have_count(32)
    assert page.evaluate("Array.from(document.images).filter(i=>i.src && !i.naturalWidth).map(i=>i.src)")==[]
    return page


def check_download(page,selector,filename):
    with page.expect_download(timeout=30000) as event:
        page.locator(selector).first.click()
    download=event.value
    assert download.suggested_filename==filename
    assert hashlib.sha256(download.path().read_bytes()).digest()==hashlib.sha256((args.site/filename).read_bytes()).digest()
    download.delete()


def native_viewer(page,outfit='berry'):
    """Compare both downloadable files and native canvas images to the ZIP."""
    page.locator('#inspect [data-view="actual"]').click()
    expect(page.locator('#raw-frame')).to_be_visible()
    page.locator('#seek').fill('0')
    with ZipFile(args.site/f'Snowberry-{outfit.capitalize()}.zip') as archive:
        for folder,ext in [('animated','ani'),('static','cur')]:
            original=archive.read('Snowberry-Windows/'+folder+'/arrow.'+ext)
            with page.expect_download() as event:
                page.locator('[data-format="'+ext+'"]').click()
            download=event.value
            assert download.suggested_filename=='arrow.'+ext
            assert download.path().read_bytes()==original
            download.delete()
        for n in [32,48,96,64]:
            page.locator('#viewer [data-size="'+str(n)+'"]').click()
            canvas=page.locator('#raw-frame')
            expect(canvas).to_have_attribute('width',str(n))
            assert canvas.bounding_box()['width']==n
            # JS putImageData must preserve row orientation and alpha at every pixel.
            alpha=canvas.evaluate('''c => Array.from(c.getContext('2d').getImageData(
                0,0,c.width,c.height).data.filter((e,i)=>i%4===3))''')
            offset=struct.unpack_from('<I',original,6+16*data['sizes'].index(n)+12)[0]+40
            rows=original[offset+3:offset+4*n*n:4]
            expected=b''.join(rows[y*n:y*n+n] for y in range(n-1,-1,-1))
            assert bytes(alpha)==expected,n
        page.locator('#inspect [data-view="pixel"]').click()
        assert page.locator('#raw-frame').bounding_box()['width']>96
        page.screenshot(path=args.shots/'native.png')
        page.locator('#next').click()
        expect(page.locator('#raw-frame')).to_have_attribute('data-source','link')
        page.locator('#prev').click()
        expect(page.locator('#raw-frame')).to_have_attribute('data-source','arrow')
        page.locator('#inspect [data-view="art"]').click()
        expect(page.locator('#loop')).to_be_visible()
        page.locator('#local-play').click()
    print('Native pixel view, Windows alpha and individual downloads passed',flush=True)


def all_packets(page,outfit):
    expect(page.locator('body')).to_have_attribute('data-outfit',outfit)
    result=page.evaluate('''async () => {
      async function hash(bytes) {
        const h = new Uint8Array(await crypto.subtle.digest('SHA-256',bytes));
        return Array.from(h,n=>n.toString(16).padStart(2,'0')).join('');
      }
      const records={};
      for (const state of Snowberry.states) {
        const packet = await Snowberry.native.get(state);
        if (!packet) throw new Error('Failed packet for '+state.id);
        records[state.id]=[await hash(packet.bytes('ani')),await hash(packet.bytes('cur'))];
      }
      return records;
    }''')
    with ZipFile(args.site/f'Snowberry-{outfit.capitalize()}.zip') as archive:
        for key,digests in result.items():
            files=['animated/'+key+'.ani','static/'+key+'.cur']
            assert digests==[hashlib.sha256(archive.read('Snowberry-Windows/'+f)).hexdigest()
                             for f in files],key
    print(outfit,'individual files match all 64 Windows ZIP entries',flush=True)


def costumes(page,touch=False):
    """All views and the full cursor bundle follow the selected outfit."""
    if page.locator('#motion').get_attribute('aria-checked')=='true':
        page.locator('#motion').click()
    page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
    page.wait_for_function("document.querySelector('#turntable').getBoundingClientRect().y < innerHeight")
    page.evaluate("new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))))")
    known={}
    outfits=page.evaluate('Snowberry.outfits')
    assert outfits==['berry','daisy','sailor','honey','lilac']
    for chosen in (*outfits,'berry'):
        btn=page.locator(f'[data-costume="{chosen}"]')
        if touch: btn.tap()
        else: btn.click()
        expect(btn).to_have_attribute('aria-pressed','true')
        expect(page.locator('[data-costume][aria-pressed="false"]')).to_have_count(len(outfits)-1)
        expect(page.locator('body')).to_have_attribute('data-outfit',chosen)
        expect(page.locator('#hello')).to_be_hidden(timeout=15000)
        page.wait_for_function("() => [...document.querySelectorAll('.card img')].every(img => img.complete && img.naturalWidth>0)")
        assert page.locator(f'.card img[src^="media/{chosen}/stills/"]').count()==32
        assert page.locator(f'[data-zip][href="Snowberry-{chosen.capitalize()}.zip"]').count()==3
        expect(page.locator('[data-scheme]')).to_have_text(['Flurry'+chosen.capitalize()]*2)
        expect(page.locator('.apply')).to_contain_text('Snowberry - Flurry'+chosen.capitalize()+' (Animated)')
        assert page.locator(f'[data-mix][href="mix.html?outfit={chosen}"]').count()==3
        scene='model.html?outfit='+chosen+'&clip='
        expect(page.locator('.hero [data-3d]')).to_have_attribute('href',scene+'arrow')
        portrait=page.locator('#mascot').evaluate("c=>c.toDataURL()")
        page.locator('.card[data-tool=link]').click()
        expect(page.locator('#viewer [data-3d]')).to_have_attribute('href',scene+'link')
        page.locator('#inspect [data-view=actual]').click()
        expect(page.locator('#raw-frame')).to_be_visible()
        page.locator('#seek').fill('18')
        pic=page.locator('#raw-frame').evaluate("c=>c.toDataURL()")
        for other in known.keys()-{chosen}:
            assert pic!=known[other][0] and portrait!=known[other][1],(chosen,other)
        if chosen in known:
            assert (pic,portrait)==known[chosen],chosen
        known[chosen]=(pic,portrait)
        page.locator('#dismiss').click()
        blend='Snowberry.blend' if chosen=='berry' else 'Snowberry-'+chosen.capitalize()+'.blend'
        expect(page.locator('#blend')).to_have_attribute('href',blend)
    if not touch:
        page.locator('[data-costume=daisy]').click()
        page.reload()
        page.add_style_tag(content='html{scroll-behavior:auto!important}')
        expect(page.locator('body')).to_have_attribute('data-outfit','daisy')
        check_download(page,'.hero [data-zip]','Snowberry-Daisy.zip')
        all_packets(page,'daisy')
        page.locator('[data-costume=berry]').click()
    page.locator('#motion').click()
    print('Outfit continuity, reload, links, and real frame switching passed',flush=True)


def exercise(page,touch=False,quick=False):
    page.locator('a[href="#try"]').last.click()
    drag(page,'#fruit','#basket',touch)
    expect(page.locator('#score')).to_have_text('1 / 3')
    drag(page,'#fruit','#basket',touch)
    drag(page,'#fruit','#basket',touch)
    expect(page.locator('#score')).to_have_text('3 / 3')
    expect(page.locator('#fruit')).to_be_hidden()
    page.locator('#reset').click()
    expect(page.locator('#score')).to_have_text('0 / 3')
    page.locator('#letter').fill('草莓甜甜的')
    expect(page.locator('#count')).to_have_text('5 / 48')
    page.locator('#letter').select_text()
    assert page.locator('#letter').evaluate("el => el.selectionEnd - el.selectionStart")==5
    for i in range(5):
        if touch:
            page.locator('#target').tap()
        else:
            page.locator('#target').click()
        expect(page.locator('#hits')).to_have_text(f'{i+1} / 5')
    expect(page.locator('#target')).to_be_hidden()
    page.locator('#replay').click()
    expect(page.locator('#hits')).to_have_text('0 / 5')
    page.locator('#install').scroll_into_view_if_needed()
    expect(page.locator('.steps .how:visible')).to_have_count(3)
    expect(page.locator('.guide a.maker')).to_have_attribute('href','Snowberry-Maker.html')
    expect(page.locator('.guide-notes')).to_contain_text('Uninstall.cmd')
    if not quick:
        check_download(page,'.small-link','Snowberry-Berry.zip')
        check_download(page,'a.kit','Snowberry-CursorKit.zip')
    print('Practice desk, text, targets, help passed',flush=True)


def viewer(page,quick=False):
    for index,style in enumerate(['rose','cocoa','checkers','milk']):
        page.locator('.swatch[data-paper="'+style+'"]').click()
        expect(page.locator('body')).to_have_attribute('data-bg',style)
    for group in ['工具','调整','常用','拖放','全部']:
        page.locator('.filters button').get_by_text(group,exact=True).click()
        n=len([s for s in data['states'] if s['group']==group or group=='全部'])
        expect(page.locator('.card:visible')).to_have_count(n)
        expect(page.locator('#total')).to_have_text(str(n))
    page.locator('.card').first.hover()
    expect(page.locator('#live')).to_be_visible()
    if not quick: expect(page.locator('#live')).to_have_attribute('data-source','arrow')
    page.locator('.card').first.click()
    expect(page.locator('#viewer')).to_be_visible()
    expect(page.locator('#live')).to_be_hidden()
    page.locator('#show-pin').click()
    if not quick: native_viewer(page)
    for n in [32,48,96,64]:
        page.locator('#viewer [data-size="'+str(n)+'"]').click()
        x,y=data['states'][0]['hotspots'][str(n)]
        expect(page.locator('#coords')).to_have_text(f'({x}, {y}) px')
        r=page.locator('#sample').bounding_box()
        k=page.locator('#pin').bounding_box()
        assert abs(k['x']+k['width']/2-r['x']-r['width']*(x+.5)/n)<1
    page.locator('#local-play').click()
    page.locator('#seek').fill('20')
    expect(page.locator('#frame')).to_have_text('21 / 60')
    page.wait_for_timeout(170)
    expect(page.locator('#frame')).to_have_text('21 / 60')
    page.locator('#local-play').click()
    page.wait_for_timeout(230)
    assert page.locator('#seek').input_value()!='20'
    page.locator('#next').click()
    expect(page.locator('#viewer-title')).to_contain_text('链接选择')
    page.keyboard.press('ArrowLeft')
    expect(page.locator('#viewer-title')).to_contain_text('正常选择')
    page.locator('#use').click()
    expect(page.locator('#testbar')).to_be_visible()
    hx,hy=data['states'][0]['hotspots']['64']
    for selector in ['.hero-actions [data-zip]','.card[data-tool="link"]']:
        area=page.locator(selector).bounding_box()
        x,y=round(area['x']+area['width']*.5),round(area['y']+area['height']*.5)
        page.mouse.move(x,y)
        expect(page.locator('#live')).to_be_visible()
        art=page.locator('#live').bounding_box()
        assert abs(art['x']+hx-x)<1 and abs(art['y']+hy-y)<1 and art['width']==64,art
    page.locator('#exit').hover()
    expect(page.locator('#live')).to_be_hidden()
    page.keyboard.press('Escape')
    expect(page.locator('#testbar')).to_be_hidden()
    page.locator('#motion').click()
    expect(page.locator('#motion')).to_have_attribute('aria-checked','false')
    page.locator('.card').first.click()
    expect(page.locator('#local-play')).to_have_attribute('aria-label','播放动作')
    for state in (data['states'][:5] if quick else data['states']):
        expect(page.locator('#viewer-title')).to_contain_text(state['name'])
        expect(page.locator('#loop')).to_be_visible(timeout=14000)
        page.locator('#next').click()
    page.keyboard.press('Escape')
    page.reload()
    expect(page.locator('#motion')).to_have_attribute('aria-checked','false')
    page.add_style_tag(content='html{scroll-behavior:auto!important}')
    page.locator('#motion').click()
    print('Filters, backgrounds, frames, keyboard, hotspots and playback passed',flush=True)


def model(page,touch=False):
    page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
    drag(page,'#turntable',105,touch)
    assert page.locator('#turntable').get_attribute('aria-valuenow')!='0'
    page.locator('#turntable').press('Home')
    expect(page.locator('#turntable')).to_have_attribute('aria-valuenow','0')
    if touch:
        page.locator('.hamburger').tap()
        page.locator('#model-link').tap()
    else:
        page.locator('#model-link').click()
    expect(page.locator('#lab')).to_be_visible()
    for mode in ['spin','wire','clay','wire']:
        page.locator('[data-look="'+mode+'"]').click()
        expect(page.locator('.lab-stage')).to_have_attribute('data-mode',mode)
        expect(page.locator('#orbit-wait')).to_be_hidden(timeout=14000)
    drag(page,'#orbit',-77,touch)
    assert page.locator('#angle').input_value()!='0'
    page.locator('#angle').fill('12')
    expect(page.locator('#degrees')).to_have_text('90°')
    page.locator('#angle').fill('4')
    page.screenshot(path=args.shots/('phone-wire.png' if touch else 'wire.png'))
    page.locator('#orbit-play').click()
    page.wait_for_timeout(350)
    assert page.locator('#angle').input_value()!='4'
    page.locator('#straight').click()
    expect(page.locator('#degrees')).to_have_text('0°')
    check_download(page,'#blend','Snowberry.blend')
    page.locator('#close-lab').click()
    print('Turntable, inspection modes, Blender download passed',flush=True)


def wall(page,outfit='berry',touch=False):
    """Play all current cards, filter, and save a transparent animation."""
    earlier=page.locator('#motion').get_attribute('aria-checked')=='true'
    toggle=page.locator('#wall')
    if touch: toggle.tap()
    else: toggle.click()
    expect(toggle).to_have_attribute('aria-pressed','true')
    expect(page.locator('#motion')).to_have_attribute('aria-checked','true')
    expect(page.locator(f'.card img[src^="media/{outfit}/loops/"]')).to_have_count(32)
    page.locator('[data-tool="arrow"].card').scroll_into_view_if_needed()
    page.wait_for_function("""()=>Array.from(document.querySelectorAll('.cards .card img')).every(
      img=>img.getBoundingClientRect().top>=innerHeight || img.naturalWidth===192)""")
    page.mouse.move(1,1)
    page.screenshot(path=args.shots/('wall-touch.png' if touch else 'wall.png'))
    page.locator('.filters button').filter(has_text='拖放').click()
    count=page.locator('.card:not([hidden])').count()
    assert 0<count<32
    expect(page.locator('.card img[src*="/loops/"]')).to_have_count(count)
    page.locator('.card[data-tool="grabbing"]').click()
    expect(page.locator('#save-loop')).to_be_visible()
    with page.expect_download() as event:
        page.locator('#save-loop').click()
    download=event.value
    assert download.suggested_filename==f'Snowberry-{outfit}-grabbing.webp'
    assert download.path().read_bytes()==(args.site/'media'/outfit/'loops'/'grabbing.webp').read_bytes()
    download.delete()
    page.locator('#dismiss').click()
    page.locator('.filters button').filter(has_text='全部').click()
    if earlier:
        toggle.click()
    else:
        page.locator('#motion').click()
    expect(toggle).to_have_attribute('aria-pressed','false')
    expect(page.locator('.card img[src*="/stills/"]')).to_have_count(32)
    print('Animated grid, filtering, stop and WebP download passed',flush=True)


def layouts(page):
    for w in (320,360,375,390,450,570,650,651,720,780,781,830,960,961,1024,1180,1181,1280,1440,1920):
        page.set_viewport_size({'width':w,'height':900})
        details=page.evaluate('''() => {
            const bounds = s => document.querySelector(s).getBoundingClientRect();
            const lastButton = bounds('.hero-actions .outline');
            const heading = bounds('h1');
            const cursor = bounds('.hero-cursor');
            const intersect = (r,s) => Math.max(0,Math.min(r.right,s.right)-Math.max(r.left,s.left)) *
                                      Math.max(0,Math.min(r.bottom,s.bottom)-Math.max(r.top,s.top));
            return [document.body.scrollWidth, intersect(lastButton,bounds('#turntable')),
                    intersect(heading, cursor), bounds('.hero').height, bounds('.card').width,
                    bounds('.gallery h2').height, bounds('.mast-buttons').right,
                    bounds('.mast-content').right, bounds('#motion').height];
        }''')
        assert details[0]<=w and details[2]<1 and details[4]>75 and details[5]<50,(w,details)
        assert details[6]<=details[7]+1 and details[8]<=36,(w,details)
        assert page.evaluate("""() => Array.from(document.querySelectorAll('.steps li,.how,.guide-notes'))
            .every(box=>box.scrollWidth<=box.clientWidth+1)"""),('Installation guide',w)
    print('Responsive sweep passed',flush=True)


with serve(args.site) as url, sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path=args.chrome,args=['--disable-dev-shm-usage'])
    page=open_studio(browser,url)
    try:
        viewer(page,args.quick)
        exercise(page,quick=args.quick)
        wall(page)
        if not args.quick:
            model(page)
            all_packets(page,'berry')
            costumes(page)
        layouts(page)
        page.context.close()
        page=open_studio(browser,url,390,True,True)
        expect(page.locator('#motion')).to_have_attribute('aria-checked','false')
        page.locator('.card').nth(2).tap()
        expect(page.locator('#viewer')).to_be_visible()
        page.locator('#dismiss').tap()
        exercise(page,True,True)
        wall(page,touch=True)
        if not args.quick:
            model(page,True)
            costumes(page,True)
        assert not errors, errors
    except Exception:
        print('Page errors:', errors,flush=True)
        if not page.is_closed():
            page.screenshot(path=args.shots/'failure.png')
        raise
    finally:
        browser.close()
print('PASS: desktop and touch. Assets stayed local.')
