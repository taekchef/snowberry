"""Exercise the project Pages subdirectory or an extracted offline preview.

   python tests/browser_homepage.py build/homepage --capture build/home-check
   python tests/browser_homepage.py path/to/Snowberry-Preview
   python tests/browser_homepage.py path/to/Snowberry-Preview --offline

The first two commands serve the specified folder on loopback. The last one
also checks file:// in browsers where local-file navigation is allowed.
"""
from argparse import ArgumentParser
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit
import json
import re
import shutil
import struct

from playwright.sync_api import expect, sync_playwright

from browser_utils import serve


@contextmanager
def homepage(folder, offline):
    if offline:
        yield (folder/'index.html').as_uri()
        return
    # A root-relative link would succeed at localhost/ but fail on a project
    # page. Serve only the generated files, below the actual repository name.
    with TemporaryDirectory() as directory:
        target = Path(directory)/'snowberry'
        try:
            target.symlink_to(folder, target_is_directory=True)
        except OSError:
            shutil.copytree(folder, target)
        with serve(target.parent) as base:
            yield base+'snowberry/'


def capture(page, dest, name):
    if dest:
        dest.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=dest/(name+'.png'), full_page=True, animations='disabled')


def try_motion(page, dest):
    """Use real page controls and atlas data, with separate pointer and pose clocks."""
    page.locator('#try').click()
    expect(page.locator('#try')).to_have_attribute('aria-pressed','true')
    expect(page.locator('.draw-tip svg')).to_be_visible()
    expect(page.locator('.drag-tip')).to_be_hidden()
    box=page.locator('#pet').bounding_box()
    x,y=box['x']+box['width']/2,box['y']+box['height']/2
    page.evaluate("""() => {
      const hint=document.querySelector('#hello span');
      window.clipsSeen=[];
      new MutationObserver(()=>clipsSeen.push(hint.textContent))
        .observe(hint,{childList:true,subtree:true,characterData:true});
    }""")
    page.mouse.move(x,y)
    expect(page.locator('#pet.mirroring')).to_be_visible()
    for dx in (72,0,72,0):
        page.mouse.move(x+dx,y)
    expect(page.locator('#hello span')).to_have_text('好冷呀',timeout=15000)
    expect(page.locator('#follower')).to_be_visible()
    page.mouse.down()
    page.mouse.move(x+55,y-82,steps=4)
    expect(page.locator('#hello span')).to_have_text('抓紧我',timeout=15000)
    expect(page.locator('#mirror')).to_be_visible()
    expect(page.locator('#follower')).to_be_visible()
    floor=page.locator('#floor ellipse').first
    start=floor.get_attribute('cx')
    page.wait_for_function("v=>document.querySelector('#floor ellipse').getAttribute('cx')!==v",arg=start)
    # Reverse the drag across both axes before releasing. The operating
    # system pointer remains at the requested position throughout.
    page.mouse.move(x-62,y+28,steps=6)
    expect(page.locator('#hello span')).to_have_text('抓紧我')
    if dest:
        page.locator('#hero').screenshot(path=dest/'drag.png')
    page.mouse.up()
    page.wait_for_function("clipsSeen.includes('站稳啦')")
    page.mouse.click(x,y)
    page.wait_for_function("clipsSeen.includes('送给你')")
    # The settings row spans half the hero. Start on its empty right end,
    # cross the link while holding the mouse, then pass over the heading.
    row=page.locator('.systems.fitting').bounding_box()
    tune=page.locator('#tune').bounding_box()
    title=page.locator('#headline').bounding_box()
    page.mouse.move(row['x']+row['width']-60,row['y']+row['height']/2)
    page.mouse.down()
    page.mouse.move(tune['x']+tune['width']/2,tune['y']+tune['height']/2,steps=9)
    expect(page.locator('#hello span')).to_have_text('抓紧我')
    page.mouse.move(title['x']+title['width']/2,title['y']+title['height']/2,steps=7)
    expect(page.locator('#follower')).to_be_visible()
    expect(page.locator('#hello span')).to_have_text('抓紧我')
    page.mouse.up()
    expect(page.locator('#hello span')).to_have_text('站稳啦')
    page.mouse.down()
    page.mouse.move(title['x']+70,title['y']+10,steps=6)
    expect(page.locator('#hello span')).to_have_text('抓紧我')
    page.mouse.up()
    expect(page.locator('#hello span')).to_have_text('站稳啦')
    page.mouse.move(tune['x']+12,tune['y']+12)
    expect(page.locator('#follower')).to_be_hidden()
    page.keyboard.press('Escape')
    expect(page.locator('#try')).to_have_attribute('aria-pressed','false')
    expect(page.locator('#mirror')).to_be_hidden()
    expect(page.locator('#follower')).to_be_hidden()
    expect(page.locator('#mascot')).to_be_visible()


def screen(page, widths):
    """Catch text and drawing collisions even with no document overflow."""
    for width in widths:
        page.set_viewport_size({'width': width, 'height': 825 if width>375 else 666})
        if width in (768,1050):
            # Six columns with a short last row, and eight with rounded gaps.
            # Up from the first tile must wrap within its own column.
            focused=page.locator('.tile[aria-pressed=true]')
            focused.press('Home')
            last=focused.evaluate("""e=>Array.from(e.parentNode.children)
                .filter(b=>b.offsetLeft===e.offsetLeft).at(-1).dataset.id""")
            focused.press('ArrowUp')
            expect(focused).to_have_attribute('data-id',last)
            focused.press('ArrowDown')
            expect(page.locator('.tile').first).to_be_focused()
        errors = page.evaluate("""async () => {
          await document.fonts.ready;
          await new Promise(resolve => requestAnimationFrame(()=>requestAnimationFrame(resolve)));
          const errors=[];
          if (document.documentElement.scrollWidth>innerWidth) errors.push('horizontal scroll');
          const box=e=>e.getBoundingClientRect();
          const visible=e=>e.getClientRects().length;
          for (const x of document.querySelectorAll('button,a,h1,h2,.sample-pair')) {
            if (!visible(x)) continue;
            if (x.clientWidth && x.scrollWidth>x.clientWidth+2) errors.push(x.outerHTML.slice(0,110));
            if (box(x).left<-.5||box(x).right>innerWidth+.5) errors.push('edge '+x.textContent);
          }
          const brand=box(document.querySelector('.brand'));
          if (brand.right>box(document.querySelector('nav')).left+1) errors.push('brand');
          for (const a of document.querySelectorAll('.bar a,.foot a,.links a,#custom,#install-doc,#video-link,.wardrobe button')) {
            if (visible(a) && Math.min(box(a).width,box(a).height)<32)
              errors.push('small touch target '+a.textContent);
          }
          const looks=Array.from(document.querySelectorAll('.wardrobe button'));
          for(const look of looks) {
            if(box(look).bottom>box(document.querySelector('.wardrobe')).bottom+1)
              errors.push('off wardrobe '+look.dataset.outfit);
            const center=box(look);
            if (center.top>=0 && center.bottom<innerHeight &&
                !look.contains(document.elementFromPoint(center.x+center.width/2,center.y+center.height/2)))
              errors.push('covered outfit '+look.dataset.outfit);
          }
          if(looks.length!==5 || Math.max(...looks.map(el=>box(el).y))-Math.min(...looks.map(el=>box(el).y))>1)
            errors.push('wardrobe row');
          const tabs=Array.from(document.querySelectorAll('.tabs button'));
          if(tabs.length!==3 || Math.max(...tabs.map(el=>box(el).y))-Math.min(...tabs.map(el=>box(el).y))>1)
            errors.push('action tabs');
          if(tabs.some(tab=>box(tab).width<36 || box(tab).height<32))errors.push('small action tab');
          for(const fig of document.querySelectorAll('[data-guide]:not([hidden]) .figure')) {
            for(const drawing of fig.children) {
              const rect=box(drawing);
              if(rect.width<3 || rect.height<3 || rect.right>box(fig).right+1 || rect.left<box(fig).left-1 ||
                 rect.bottom>box(fig).bottom+5 || rect.top<box(fig).top-1)errors.push('diagram '+drawing.outerHTML.slice(0,70));
            }
          }
          // SVG and canvas intrinsic sizes follow different CSS layout rules.
          // The same 1000-unit pose must map to the same box at each breakpoint.
          for (const [a,b] of [['floor','mascot'],['gallery-floor','detail']]) {
            const shadow=document.getElementById(a), figure=document.getElementById(b);
            const drawn=e=>!!visible(e) && getComputedStyle(e).visibility==='visible';
            if (drawn(shadow)!==drawn(figure)) errors.push(a+' visibility');
            if (!drawn(figure)) continue;
            for(const k of ['left','top','width','height']) {
              if (Math.abs(box(shadow)[k]-box(figure)[k])>1) errors.push(a+' '+k);
            }
          }
          for (const tile of document.querySelectorAll('.tile')) {
            const icon=box(tile.firstElementChild.firstElementChild), text=box(tile.lastElementChild);
            if (icon.bottom>text.top+.5 || text.bottom>box(tile).bottom+1)
              errors.push('overlap '+tile.dataset.id);
          }
          return errors;
        }""")
        assert not errors, (width, errors)


def cold_outfit(page, url, dest):
    """Freeze both atlas requests and inspect the visible state between outfits."""
    held = {}
    def hold(route):
        held[urlsplit(route.request.url).path.rsplit('/', 1)[-1]] = route
    pattern = '**/media/daisy/{arrow,run}.webp*'
    seen = []
    def record(req):
        seen.append(req.url)
    page.route(pattern,hold)
    page.on('request',record)
    try:
        with page.expect_request('**/daisy/arrow.webp*'),page.expect_request('**/daisy/run.webp*'):
            page.locator('[data-outfit=daisy]').click()
        page.wait_for_function("""() => {
          const img=document.querySelector('#pet .cover');
          return new URL(img.src).pathname.endsWith('/daisy/cover.webp') && img.complete && img.naturalWidth;
        }""")
        if dest:
            page.locator('#hero').screenshot(path=dest/'wardrobe.png')
        expect(page.locator('#pet .cover')).to_be_visible()
        expect(page.locator('#mascot')).to_be_hidden(timeout=1500)
        expect(page.locator('#stage')).to_have_attribute('aria-busy','true',timeout=1500)
        assert 'daisy/thumbs.webp' in page.locator('#detail').evaluate('e=>getComputedStyle(e).backgroundImage')
        page.locator('#scrub').press('ArrowRight')
        frame=page.locator('#scrub').input_value()
        assert sorted(held)==['arrow.webp','run.webp'],list(held)
    finally:
        for route in held.values():
            route.continue_()
        page.unroute(pattern,hold)
    expect(page.locator('#pet.ready #mascot')).to_be_visible()
    expect(page.locator('#pet .cover')).to_be_hidden()
    expect(page.locator('#stage')).to_have_attribute('aria-busy','false')
    expect(page.locator('#scrub')).to_have_value(frame)
    assert page.locator('#detail').evaluate('e=>getComputedStyle(e).backgroundImage')=='none'
    # If the next clip fails once, her idle wave must not appear under the
    # wrong title. Play should retry without requiring a page refresh.
    broken='**/media/daisy/sing.webp*'
    page.route(broken,lambda route:route.abort(),times=1)
    page.locator('[data-id=sing]').click()
    expect(page.locator('#note')).to_contain_text('没能加载')
    expect(page.locator('#detail.thumb')).to_be_visible()
    expect(page.locator('#toggle-clip')).to_have_attribute('aria-label','播放动作')
    with page.expect_request(broken):
        page.locator('#toggle-clip').click()
    expect(page.locator('#stage')).to_have_attribute('aria-busy','false')
    expect(page.locator('#detail.thumb')).to_have_count(0)
    expect(page.locator('#toggle-clip')).to_have_attribute('aria-label','暂停动作')
    expect(page.locator('#note')).to_be_empty()
    seen.clear()
    page.goto(url+'?outfit=daisy')
    expect(page.locator('#pet.ready')).to_be_visible()
    assert not any(urlsplit(name).path.endswith('/berry/arrow.webp') for name in seen),seen
    page.remove_listener('request',record)
    page.locator('[data-outfit=berry]').click()
    expect(page.locator('#pet.ready')).to_be_visible()


def wardrobe(page, url):
    """A new outfit must keep the inspected frame and change all three previews."""
    looks=('berry','daisy','sailor','honey','lilac')
    page.goto(url+'?outfit=sailor&clip=tug&frame=7#actions')
    selected=page.locator('[data-outfit][aria-pressed=true]')
    expect(selected).to_have_attribute('data-outfit','sailor')
    for look in (*looks[2:],*looks[:2]):
        expect(page.locator('#pet.ready')).to_be_visible()
        expect(page.locator('#stage')).to_have_attribute('aria-busy','false')
        expect(selected).to_have_attribute('data-outfit',look)
        expect(page.locator('#scrub')).to_have_value('7')
        assert urlsplit(page.locator('#pet .cover').get_attribute('src')).path.endswith('/'+look+'/cover.webp')
        for item in ('.tile .thumb','.gift .thumb','[data-guide]:not([hidden]) .mini-pair .thumb'):
            image=page.locator(item).first.evaluate('el=>getComputedStyle(el).backgroundImage')
            assert '/'+look+'/thumbs.webp' in image,(look,item,image)
        qs=parse_qs(urlsplit(page.locator('#custom').get_attribute('href')).query)
        assert qs['outfit']==[look] and qs['frame']==['7'] and qs['clip']==['tug']
        page.locator('#toggle-look').click()
    expect(selected).to_have_attribute('data-outfit','sailor')
    # A fast sequence of outfit switches must finish on the final choice.
    for look in ('lilac','sailor','honey','berry'):
        page.locator(f'[data-outfit="{look}"]').click()
    expect(page.locator('#pet.ready')).to_be_visible()
    expect(selected).to_have_attribute('data-outfit','berry')
    expect(page.locator('#stage')).to_have_attribute('aria-busy','false')
    expect(page.locator('#scrub')).to_have_value('7')
    expect(page.locator('#note')).to_be_empty()


def expressions(page, url):
    """Opening a pose from an app or workshop link should keep the right gallery."""
    page.goto(url+'?outfit=lilac&clip=shiver&frame=15#actions')
    expect(page.locator('[data-tab=emote]')).to_have_attribute('aria-pressed','true')
    expect(page.locator('#stage')).to_have_attribute('aria-busy','false')
    expect(page.locator('.tile')).to_have_count(16)
    expect(page.locator('[data-id=shiver]')).to_have_attribute('aria-pressed','true')
    expect(page.locator('#gesture')).to_have_text('来回晃一晃')
    expect(page.locator('#count')).to_have_text('15 / 48')
    expect(page.locator('#fit')).to_be_visible()
    expect(page.locator('#tool')).to_be_hidden()
    expect(page.locator('[data-id=shiver] .thumb')).to_have_css('background-size','800% 800%')
    for key,prompt in [('sparkle','画个圆'),('love','画颗心'),('yawn','写个 Z')]:
        page.locator('[data-id='+key+']').click()
        expect(page.locator('#gesture')).to_have_text(prompt)
    page.locator('[data-id=snack]').click()
    expect(page.locator('#now')).to_have_text('偷吃小草莓')
    page.locator('[data-tab=follow]').click()
    expect(page.locator('[data-id=run]')).to_have_attribute('aria-pressed','true')
    page.locator('[data-tab=emote]').click()
    expect(page.locator('[data-id=snack]')).to_have_attribute('aria-pressed','true')
    page.locator('#next').click()
    expect(page.locator('#count')).to_have_text('15 / 48')
    params=parse_qs(urlsplit(page.locator('#custom').get_attribute('href')).query)
    assert params['clip']==['shiver'] and params['frame']==['15'] and params['outfit']==['lilac']


def installation(page, name):
    """One action installs the pair. The visible guide must match that OS."""
    expect(page.locator('[data-os][aria-pressed=true]')).to_have_attribute('data-os',name)
    link=page.locator('#choices .fetch')
    ext='tar.gz' if name=='Linux' else 'zip'
    target='https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/'
    expect(link).to_have_count(1)
    local=page.locator('html').get_attribute('data-local')
    file=f'Snowberry-Companion-{name}.{ext}'
    if local is None:
        expect(link).to_have_attribute('href',target+file)
        expect(link).to_have_text(f'下载 {name} 版')
    else:
        expect(page.locator('#fit-share')).to_be_hidden()
        expect(page.locator('#all-releases')).to_be_hidden()
        expect(page.locator('a[href*="v3.7.0"]')).to_have_count(0)
        if local=='../':
            expect(link).to_have_attribute('href','../'+file)
            expect(link).to_have_attribute('download',file)
        else:
            expect(link).to_have_attribute('href','#steps')
            expect(link).to_have_text(f'看 {name} 用法')
    group=page.locator('[data-guide]:visible')
    expect(group).to_have_count(1)
    expect(group).to_have_attribute('data-guide',name)
    expect(group.locator('ol li .figure:visible')).to_have_count(3)
    targets={'Windows':'Snowberry.exe','Linux':'sh ./Snowberry.sh','macOS':'Snowberry.command'}
    expect(group).to_contain_text(targets[name])
    expect(group).to_contain_text(file)
    if local is not None:
        expect(group).to_contain_text('Snowberry-Preview' if local=='../' else '单独保存')
    doc=page.locator('#install-doc')
    expect(doc).to_have_attribute('href',f'guide-{name}.html')
    expect(doc).to_have_text(name+' 详细图解 →')
    assert not doc.get_attribute('target')


def catalog(folder):
    """Read the expected hotspots independently of the canvas position."""
    bundle = folder/'snowberry.js'
    if bundle.exists():
        source = bundle.read_text('utf-8').split('const clips = ', 1)[1]
    else:
        source = (folder/'media/actions.js').read_text('utf-8').removeprefix('export default ')
    clips, _ = json.JSONDecoder().raw_decode(source)
    return {clip['id']:clip for clip in clips}


def adjust_pose(page):
    """Hold the chosen export frame through filters and camera rebuilds."""
    page.locator('#work-seek').fill('12')
    expect(page.locator('#seek')).to_have_value('12')
    expect(page.locator('#work-frame')).to_have_text('13 / 40')
    page.locator('#pick').select_option('wait')
    tiny=page.locator('#tiny')
    start=tiny.evaluate('c=>c.toDataURL()')
    page.locator('#return-view').click()
    page.locator('#groups [data-group="常用"]').click()
    page.locator('.pose[data-clip="link"]').click()
    expect(page.locator('#seek')).to_have_value('12')
    expect(page.locator('#rate')).to_have_value('0.5')
    if not page.locator('#doll').is_visible():
        return
    for key in ('ArrowRight','0'):
        page.locator('#doll').press(key)
        page.locator('#make').click()
        expect(page.locator('#still-file')).to_be_enabled(timeout=90000)
        expect(page.locator('#work-seek')).to_have_value('12')
        expect(page.locator('#pick')).to_have_value('wait')
        expect(page.locator('#pixel-label')).to_have_text('原尺寸 · 96 px')
        if key=='ArrowRight':
            assert tiny.evaluate('c=>c.toDataURL()')!=start
            with page.expect_download() as file:
                page.locator('#still-file').click()
            assert file.value.suggested_filename.endswith('-13.cur')
            data=file.value.path().read_bytes()
            assert struct.unpack_from('<HHH',data)==(0,2,4)
            # A CUR stores its BGRA rows bottom first. Match the 96 px
            # alpha plane, including the moving hourglass, pixel for pixel.
            offset=next(struct.unpack_from('<I',data,i+12)[0]+40
                        for i in range(6,6+4*16,16) if data[i]==96)
            rows=data[offset+3:offset+4*96*96:4]
            expected=b''.join(rows[i:i+96] for i in range(96*95,-1,-96))
            actual=tiny.evaluate("""c=>Array.from(c.getContext('2d').getImageData(
                    0,0,96,96).data.filter((_,i)=>i%4===3))""")
            assert bytes(actual)==expected
            file.value.delete()
        elif not page.url.startswith('file:'):
            # Same front atlas, same pose and same animated hourglass phase.
            assert tiny.evaluate('c=>c.toDataURL()')==start
        page.locator('#return-view').click()


def bookmark(page,url,dest):
    """Share one posed pointer. Check the preview pixels again after a round trip."""
    page.goto(url+'?clip=tug&frame=7&os=macOS&size=48&gap=4&threshold=0.8#actions')
    expect(page.locator('[data-os=macOS]')).to_have_attribute('aria-pressed','true')
    page.locator('#fit [data-size="80"]').click()
    page.locator('#atelier').click()
    expect(page.locator('#target-os')).to_have_value('mac')
    expect(page.locator('#seek')).to_have_value('6')
    doll=page.locator('#doll')
    expect(page.locator('#make')).to_be_enabled(timeout=60000)
    page.locator('#papers [data-paper=night]').click()
    gl=doll.is_visible()
    if gl:
        for key in ('ArrowLeft','ArrowUp','+'):
            doll.press(key)
        expect(doll).to_have_attribute('data-frame','6')
        page.locator('#clay').click()
        expect(page.locator('#clay')).to_have_attribute('aria-pressed','true')
    else:
        expect(page.locator('#clay')).to_be_hidden()
    page.locator('#make').click()
    expect(page.locator('#still-file')).to_be_enabled(timeout=90000)
    page.locator('#target-os').select_option('mac26')
    page.locator('#pt-size').select_option('48')
    page.locator('#pick').select_option('wait')
    for group,value in (('figure-scale','0.86'),('glyph-scale','0.9'),('speed','4')):
        page.locator(f'#{group} label:has(input[value="{value}"])').click()
    expect(page.locator('#make-state')).to_contain_text('48 pt')
    expect(page.locator('#work-seek')).to_have_value('6')
    expect(page.locator('#still-file')).to_be_enabled()
    tiny=page.locator('#tiny')
    raster=tiny.evaluate('c=>c.toDataURL()')
    if dest:
        page.locator('#maker').screenshot(path=dest/'bookmark.png')
    choices=dict(frame='7',os='macOS',mac='26',pt='48',paper='night',tool='wait',figure='86',glyph='90',
                 fps='15',size='80',gap='4',threshold='0.8')
    if gl:
        choices.update(yaw='-15',zoom='1.16',clay='1')
    # Read only our own mocked clipboard. Nothing goes to the system clipboard.
    page.evaluate("""() => Object.defineProperty(navigator,'clipboard',{value:{
      writeText:async url=>{ window.__copied=url; }
    }}) && true""")
    page.locator('#copy-pose').click()
    expect(page.locator('#copy-note')).to_have_text('已复制第 7 帧的链接')
    shared=page.evaluate('window.__copied')
    assert shared.startswith('https://taekchef.github.io/snowberry/studio.html?') and '#' not in shared
    if dest:
        page.screenshot(path=dest/'copy-pose.png')
    for link in [shared,page.locator('#back').get_attribute('href')]+([] if url.startswith('file:') else [page.url]):
        qs=parse_qs(urlsplit(link).query)
        for name,value in choices.items():
            assert qs.get(name)==[value],(name,qs)
        assert 'follow' not in qs
    page.locator('#back').click()
    page.wait_for_url('**/index.html*#actions')
    expect(page.locator('#try')).to_have_attribute('aria-pressed','false')
    expect(page.locator('#fit-size')).to_have_text('80 px')
    expect(page.locator('[data-gap="4"]')).to_have_attribute('aria-pressed','true')
    expect(page.locator('[data-threshold="0.8"]')).to_have_attribute('aria-pressed','true')
    page.locator('#custom').click()
    expect(page.locator('#still-file')).to_be_enabled(timeout=90000)
    expect(page.locator('#target-os')).to_have_value('mac26')
    expect(page.locator('.stage')).to_have_attribute('data-paper','night')
    expect(page.locator('#pt-size')).to_have_value('48')
    expect(page.locator('#pick')).to_have_value('wait')
    expect(page.locator('#speed input:checked')).to_have_value('4')
    if gl:
        expect(page.locator('#make-spec')).to_contain_text('水平 -15° / 俯仰 10°')
        expect(page.locator('#clay')).to_have_attribute('aria-pressed','true')
        page.locator('#clay').click()
        expect(page.locator('#clay')).to_have_attribute('aria-pressed','false')
    assert tiny.evaluate('c=>c.toDataURL()')==raster
    page.locator('#target-os').select_option('linux')
    page.locator('#back').click()
    expect(page.locator('[data-os=Linux]')).to_have_attribute('aria-pressed','true')
    page.locator('.tile[data-id=walk]').click()
    qs=parse_qs(urlsplit(page.locator('#custom').get_attribute('href')).query)
    assert 'tool' not in qs and 'mac' not in qs and 'pt' not in qs


def gallery(page, url, clips, dest):
    page.goto(url+'?outfit=daisy&clip=link&px=48&frame=7&rate=0.5&os=Windows#actions')
    expect(page.locator('#field.loaded')).to_be_visible()
    expect(page.locator('dialog,details,[aria-haspopup]')).to_have_count(0)
    expect(page.locator('#list button')).to_have_count(32)
    expect(page.locator('#scrub')).to_have_value('7')
    expect(page.locator('#count')).to_have_text('07 / 40')
    expect(page.locator('#rate')).to_have_text('0.5×')
    expect(page.locator('#toggle-clip')).to_have_attribute('aria-label','播放动作')
    expect(page.locator('#sample')).to_have_attribute('width','48')
    # Change absolute size while paused. Check the visible raster, not just a class.
    for n in [96,32,64,48]:
        page.locator(f'[data-edge="{n}"]').click()
        expect(page.locator('#field.loaded')).to_be_visible()
        expect(page.locator('#scrub')).to_have_value('7')
        assert page.locator('#sample').bounding_box()['width']==n
        page.locator('#field').click(position={'x':130,'y':127})
        expect(page.locator('#hit')).to_be_visible()
        rect=page.locator('#field').bounding_box()
        sample=page.locator('#sample').bounding_box()
        dx=round(rect['x']+130-sample['x'])
        dy=round(rect['y']+127-sample['y'])
        assert 0<=dx<n and 0<=dy<n
        point=clips['link']['points'][str(n)]
        assert abs(dx-point[0])<=1 and abs(dy-point[1])<=1,(n,dx,dy,point)
    page.locator('#scrub').press('ArrowRight')
    expect(page.locator('#count')).to_have_text('08 / 40')
    capture(page,dest,'native')
    link=page.locator('#custom').get_attribute('href')
    assert urlsplit(link).fragment=='maker'
    qs=parse_qs(urlsplit(link).query)
    assert qs==dict(outfit=['daisy'],clip=['link'],px=['48'],frame=['8'],rate=['0.5'],os=['Windows']), qs
    page.locator('#custom').click()
    page.wait_for_url('**/studio.html*#maker')
    expect(page.locator('#seek')).to_have_value('7')
    expect(page.locator('#rate')).to_have_value('0.5')
    expect(page.locator('#pixel-label')).to_have_text('原尺寸 · 48 px', timeout=35000)
    expect(page.locator('#work-frame')).to_have_text('08 / 40', timeout=35000)
    expect(page.locator('#still-file')).to_be_enabled(timeout=35000)
    page.locator('#pixel-tabs [data-size="96"]').click()
    adjust_pose(page)
    page.locator('#back').click()
    page.wait_for_url('**/index.html*#actions')
    expect(page.locator('#field.loaded')).to_be_visible()
    expect(page.locator('#count')).to_have_text('13 / 40')
    expect(page.locator('[data-edge="96"]')).to_have_attribute('aria-pressed','true')
    expect(page.locator('[data-outfit="daisy"]')).to_have_attribute('aria-pressed','true')
    page.locator('[data-tab=follow]').click()
    expect(page.locator('.tile')).to_have_count(16)
    page.locator('[data-tab=cursor]').click()
    expect(page.locator('#field.loaded')).to_be_visible()
    expect(page.locator('#sample')).to_have_attribute('width','96')
    expect(page.locator('#count')).to_have_text('13 / 40')
    page.locator('[data-tab=follow]').click()
    if not url.startswith('file:'):
        # When paused, switching clips starts on the representative frame.
        # Saving and reopening the link must retain that frame, including on
        # slower devices where decoding lags behind the URL update.
        expect(page.locator('#count')).to_have_text(f"{clips['run']['still']+1:02} / 14")
        qs=parse_qs(urlsplit(page.url).query)
        assert qs['frame']==[str(clips['run']['still']+1)] and qs['clip']==['run']
        assert 'px' not in qs
        page.reload()
        expect(page.locator('#scrub')).to_have_value(qs['frame'][0])
        expect(page.locator('#toggle-clip')).to_have_attribute('aria-label','播放动作')
    page.locator('.tile[aria-pressed=true]').press('End')
    expect(page.locator('[data-id=land]')).to_have_attribute('aria-pressed','true')
    page.locator('[data-id=land]').press('Home')
    expect(page.locator('[data-id=walk]')).to_have_attribute('aria-pressed','true')
    first=page.locator('#scrub').input_value()
    page.locator('#toggle-clip').click()
    page.wait_for_function("value=>document.getElementById('scrub').value!==value",arg=first)
    page.locator('#toggle-clip').click()
    expect(page.locator('#toggle-clip')).to_have_attribute('aria-label','播放动作')
    page.goto(url+'?outfit=daisy&clip=tug&frame=7&px=96#actions')
    expect(page.locator('#scrub')).to_have_value('7')
    assert parse_qs(urlsplit(page.locator('#custom').get_attribute('href')).query)['px']==['96']
    expect(page.locator('#fit-size')).to_have_text('64 px')


def size_sample(page, edge, gap, held):
    """Check actual rendered desktop offsets from the 32 px arrow's (3,3) tip."""
    tip=page.locator('.sample-pair img').bounding_box()
    body=page.locator('#fit-pet').bounding_box()
    label=page.locator('#fit-size').bounding_box()
    box=page.locator('.swatch').bounding_box()
    # Firefox exposes float32 DOMRects. An exact CSS width of 96 can be
    # reported as 95.99999 when centered at a fractional origin.
    for rect,expected in ((tip,32),(body,edge)):
        assert all(abs(rect[key]-expected)<.001 for key in ('width','height')),(rect,expected)
    left=body['x']-tip['x']-3
    top=body['y']-tip['y']-3
    assert abs(left-(-edge/2 if held else gap+21-edge*.20))<.1,(edge,gap,left)
    assert abs(top-(gap+(21 if held else 9)))<.1,(edge,gap,top)
    for rect in (tip,body):
        assert rect['x']>=box['x'] and rect['x']+rect['width']<=box['x']+box['width']
        assert rect['y']>=box['y'] and rect['y']+rect['height']<=label['y']


def swipe(page, target, dx, dy=0, secondary=False):
    def pointer(event,x,y,primary=True):
        page.locator(target).dispatch_event('pointer'+event,dict(
            isPrimary=primary,pointerType='touch',pointerId=1 if primary else 2,
            clientX=x,clientY=y,bubbles=True))
    pointer('down',153,240)
    if secondary:
        pointer('down',184,270,False)
    pointer('move',153+dx,240+dy)
    pointer('up',153+dx,240+dy)


def fitting(page, url, dest):
    page.goto(url)
    expect(page.locator('#pet.ready')).to_be_visible()
    # With browser toolbars visible, changing outfits, trying the pet and
    # the download must all fit without a preliminary scroll.
    original=page.viewport_size
    if original['width']==320:
        for w,h in [(320,480),(375,555),(390,660),(430,740)]:
            page.set_viewport_size(dict(width=w,height=h))
            for selector in ('.wardrobe','#try','.calls [data-download]','[data-platform=Linux]'):
                expect(page.locator(selector)).to_be_in_viewport(ratio=.99)
        page.set_viewport_size(original)
    page.locator('#try').tap()
    expect(page.locator('.drag-tip')).to_be_visible()
    expect(page.locator('.draw-tip')).to_be_hidden()
    page.locator('[data-tab=emote]').tap()
    expect(page.locator('[data-id=shiver]')).to_have_attribute('aria-pressed','true')
    swipe(page,'#detail',-81)
    expect(page.locator('[data-id=sneeze]')).to_have_attribute('aria-pressed','true')
    expect(page.locator('#follower')).to_be_hidden()
    expect(page.locator('#try')).to_have_attribute('aria-pressed','true')
    swipe(page,'#detail',81)
    page.locator('#tune').tap()
    expect(page.locator('#fit')).to_be_in_viewport()
    for selector in ('[data-size="96"]','[data-gap="16"]','[data-threshold="0.8"]'):
        page.locator(selector).tap()
        expect(page.locator(selector)).to_have_attribute('aria-pressed','true')
    size_sample(page,96,16,False)
    # The fixed preview may obscure these buttons even if each is in the viewport.
    page.locator('#fit-reset').tap()
    expect(page.locator('#fit-size')).to_have_text('64 px')
    size_sample(page,64,8,False)
    page.locator('#fit-try').tap()
    expect(page.locator('#try')).to_have_attribute('aria-pressed','false')
    page.locator('#actions').evaluate("el=>el.scrollIntoView()")
    page.locator('[data-tab=emote]').tap()
    expect(page.locator('[data-id=shiver]')).to_have_attribute('aria-pressed','true')
    swipe(page,'#detail',-81)
    expect(page.locator('[data-id=sneeze]')).to_have_attribute('aria-pressed','true')
    page.locator('[data-tab=follow]').tap()
    page.locator('.tile').last.tap()
    expect(page.locator('#now')).to_have_text('弹一下站稳')
    size_sample(page,64,8,True)
    page.locator('[data-id=tug]').tap()
    page.locator('[data-size="96"]').tap()
    page.locator('[data-gap="16"]').tap()
    size_sample(page,96,16,True)
    page.locator('#fit-reset').tap()
    page.locator('[data-id=land]').tap()
    page.locator('[data-tab=cursor]').tap()
    page.locator('.tile').last.tap()
    expect(page.locator('.tile').last).to_have_attribute('aria-pressed','true')
    page.locator('[data-edge="64"]').tap()
    field=page.locator('#field.loaded')
    expect(field).to_be_visible()
    swipe(page,'#field',-86)
    expect(page.locator('.tile').last).to_have_attribute('aria-pressed','true')
    field.tap(position={'x':90,'y':71})
    expect(page.locator('#hit')).to_be_visible(timeout=1000)
    # The 550 ms flash may already have closed on a busy runner. Its
    # absolute position remains available after offsetLeft returns to zero.
    x,y=page.locator('#hit').evaluate('el=>[parseFloat(el.style.left),parseFloat(el.style.top)]')
    assert abs(x-90)<=1 and abs(y-71)<=1, (x,y)
    expect(page.locator('#hit')).to_be_hidden()
    for name in ('Windows','macOS','Linux'):
        platform=page.locator(f'[data-platform="{name}"]')
        expect(platform).to_have_attribute('href','?os='+name+'#get')
        platform.tap()
        installation(page,name)
        if not url.startswith('file:'):
            assert urlsplit(page.url).fragment=='get'
            assert parse_qs(urlsplit(page.url).query)['os']==[name]
    page.locator('[data-tab=follow]').tap()
    page.evaluate('window.scrollTo(0,0)')
    capture(page,dest,'touch-'+str(page.viewport_size['width']))
    page.goto(url+'?clip=link&frame=37&px=64#fit')
    expect(page.locator('#fit')).to_be_in_viewport()
    expect(page.locator('[data-tab=follow]')).to_have_attribute('aria-pressed','true')
    page.goto(url+'?clip=run&frame=3#actions')
    expect(page.locator('[data-id=run]')).to_have_attribute('aria-pressed','true')
    for dx,dy,second in [(10,0,False),(-70,100,False),(-83,0,True)]:
        swipe(page,'#detail',dx,dy,second)
        expect(page.locator('[data-id=run]')).to_have_attribute('aria-pressed','true')
    swipe(page,'#detail',-81)
    expect(page.locator('[data-id=brake]')).to_have_attribute('aria-pressed','true')
    swipe(page,'#detail',91)
    expect(page.locator('[data-id=run]')).to_have_attribute('aria-pressed','true')
    expect(page.locator('#count')).to_have_text('03 / 14')
    page.goto(url+'?os=macOS#get')
    expect(page.locator('#get')).to_be_in_viewport()
    installation(page,'macOS')
    page.locator('[data-os=Windows]').tap()
    if not url.startswith('file:'):
        page.reload()
        expect(page.locator('#get')).to_be_in_viewport()
    installation(page,'Windows')
    page.goto(url+'?os=Linux#steps')
    expect(page.locator('#steps-title')).to_be_in_viewport()
    installation(page,'Linux')


def early_maker(page, url, dest):
    """Hold the GLB until a real, downloadable front cursor is on screen."""
    scene='**/media/daisy/scene.js*'
    pending=[]
    page.route(scene,lambda route:pending.append(route))
    try:
        page.goto(url+'studio.html?clip=text&outfit=daisy&frame=11&px=48#maker',
                  wait_until='domcontentloaded')
        expect(page.locator('#still-file')).to_be_enabled(timeout=35000)
        if page.locator('#flat').is_visible():
            assert not pending
            return  # This browser has no 3D context.
        assert len(pending)==1
        expect(page.locator('#doll')).to_be_hidden()
        expect(page.locator('#loading')).to_be_visible()
        expect(page.locator('#fallback')).to_be_visible()
        expect(page.locator('#tiny')).to_be_in_viewport()
        expect(page.locator('#work-seek')).to_have_value('10')
        page.locator('#work-seek').press('ArrowRight')
        expect(page.locator('#work-seek')).to_have_value('11')
        tiny=page.locator('#tiny')
        image=tiny.evaluate('c=>c.toDataURL()')
        assert len(image)>500
        with page.expect_download() as item:
            page.locator('#still-file').click()
        assert item.value.suggested_filename=='Snowberry-daisy-text-text-12.cur'
        assert item.value.path().read_bytes()[:6]==struct.pack('<HHH',0,2,4)
        item.value.delete()
        if dest:
            page.screenshot(path=dest/'early-export.png')
    finally:
        for route in pending:
            route.continue_()
        page.unroute(scene)
    expect(page.locator('#doll')).to_have_attribute('data-frame','11',timeout=35000)
    expect(page.locator('#loading')).to_be_hidden()
    expect(page.locator('#fallback')).to_be_hidden()
    expect(page.locator('#still-file')).to_be_enabled()
    assert tiny.evaluate('c=>c.toDataURL()')==image


def flat_view(pw, chrome, url, errors):
    """A phone without WebGL should not need a scene packet to show a front view."""
    browser=pw.chromium.launch(executable_path=chrome,headless=True,
                               args=['--disable-webgl','--disable-dev-shm-usage'])
    page=browser.new_page(viewport=dict(width=320,height=640),has_touch=True,is_mobile=True)
    page.on('pageerror',lambda error:errors.append(str(error)))
    seen=[]
    page.on('request',lambda req:seen.append(req.url))
    page.goto(url+'studio.html?clip=move&outfit=daisy&frame=8&px=48&extra=unrelated&yaw=40#maker')
    expect(page.locator('#flat')).to_have_attribute('data-frame','7',timeout=12000)
    expect(page.locator('#pixel-label')).to_have_text('原尺寸 · 48 px')
    expect(page.locator('#return-view')).to_have_text('调整动作')
    expect(page.locator('#still-file')).to_be_enabled(timeout=35000)
    assert not any(urlsplit(s).path.endswith('/scene.js') for s in seen),seen
    # Without clipboard access, select a clean public link inline. Do not
    # reintroduce an angle the current device couldn't actually display.
    page.evaluate("""() => {Object.defineProperty(navigator,'clipboard',{value:undefined});}""")
    page.locator('#copy-pose').tap()
    field=page.locator('#pose-url')
    expect(field).to_be_focused()
    assert field.evaluate('e=>e.selectionStart===0 && e.selectionEnd===e.value.length')
    assert field.input_value()=='https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=move&px=48&frame=8'
    field.press('Escape')
    expect(field).to_be_hidden()
    expect(page.locator('#tip')).to_be_visible()
    # The copied frame is pinned, while playback continues for the sender.
    page.locator('#toggle').tap()
    page.locator('#copy-pose').tap()
    expect(page.locator('#toggle')).to_have_attribute('aria-label','暂停')
    assert 'frame' in parse_qs(urlsplit(field.input_value()).query)
    field.press('Escape')
    # Loading the GLB is independent of the live renderer.
    with page.expect_download(timeout=30000) as file:
        page.locator('#get').tap()
    assert file.value.suggested_filename=='Snowberry-Daisy.glb'
    assert file.value.path().read_bytes()[:4]==b'glTF'
    file.value.delete()
    assert sum(urlsplit(s).path.endswith('/daisy/scene.js') for s in seen)==1
    assert all(not s.startswith(('https:','http:')) or s.startswith(url) for s in seen)
    browser.close()


def check_version(req, folder, media, errors):
    """A cached pre-upgrade script, atlas or scene must have a different URL."""
    url=urlsplit(req.url)
    path=Path(url.path)
    if path.suffix not in {'.css','.js','.mp4','.jpg','.webp'}:
        return
    if not media:
        if url.query:
            errors.append(('versioned offline asset',req.url))
        return
    if 'media' in path.parts:
        version=media
    else:
        version=sha256((folder/path.name).read_bytes()).hexdigest()[:12]
    if url.query!='v='+version:
        errors.append(('stale resource',req.url,version))


def main():
    cli=ArgumentParser()
    cli.add_argument('folder',type=Path)
    cli.add_argument('--offline',action='store_true')
    cli.add_argument('--capture',type=Path)
    cli.add_argument('--chrome',default='/usr/bin/chromium')
    args=cli.parse_args()
    folder=args.folder.resolve()
    assert (folder/'index.html').exists() and (folder/'studio.html').exists()
    match=re.search(r'<html data-media="([0-9a-f]{12})"',(folder/'index.html').read_text('utf-8'))
    media=match[1] if match else None
    assert bool(media) != (folder/'snowberry.js').exists()
    errors=[]
    with homepage(folder,args.offline) as url,sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=args.chrome,headless=True,
                                   args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader'])
        for width in (1376,320,390):
            small=width<600
            page=browser.new_page(viewport=dict(width=width,height=665 if width==320 else 860),
                                  has_touch=small,is_mobile=small,reduced_motion='reduce')
            page.on('pageerror',lambda err:errors.append(str(err)))
            page.on('request',lambda req:check_version(req,folder,media,errors))
            page.on('response',lambda res:errors.append((res.status,res.url)) if res.status>=400 else None)
            page.on('request',lambda req:errors.append(req.url) if urlsplit(req.url).scheme in ('http','https')
                    and not req.url.startswith(url) else None)
            if args.offline:
                page.context.set_offline(True)
            if small:
                fitting(page,url,args.capture)
            else:
                page.goto(url)
                expect(page.locator('#pet.ready')).to_be_visible()
                capture(page,args.capture,'wide')
                if not args.offline:
                    cold_outfit(page,url,args.capture)
                expressions(page,url)
                wardrobe(page,url)
                try_motion(page,args.capture)
                widths=[320,360,390,416,524,620,740,741,768,848,849,935,1024,1050,1140,1376,1600]
                screen(page,widths)
                page.locator('[data-tab=cursor]').click()
                screen(page,widths)
                page.set_viewport_size(dict(width=width,height=860))
                for name in ('Windows','macOS','Linux'):
                    page.locator(f'[data-os={name}]').click()
                    installation(page,name)
                    if args.capture:
                        page.locator('#get').screenshot(path=args.capture/('guide-'+name+'.png'),animations='disabled')
                page.evaluate("""Object.defineProperty(navigator,'clipboard',{configurable:true,value:undefined})""")
                page.locator('#copy-command').click()
                expect(page.locator('#command-status')).to_contain_text('已选中')
                assert page.evaluate('getSelection().toString()')=='sh ./Snowberry.sh'
                gallery(page,url,catalog(folder),args.capture)
                bookmark(page,url,args.capture)
                if not args.offline:
                    early_maker(page,url,args.capture)
            print(width,'OK',flush=True)
            page.context.close()
        browser.close()
        if not args.offline:
            flat_view(pw,args.chrome,url,errors)
    assert not errors,errors
    print('OK: responsive layout, 5 looks, 3 package guides, touch, settings, pixel preview and gallery ↔ 3D studio.')


if __name__=='__main__':
    main()
