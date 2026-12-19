"""Test the independent HTML maker with network disabled and fresh test images."""
import argparse
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright,expect
import resvg_py

from validate import check_cur,check_animation

ROOT=Path(__file__).resolve().parents[1]


def check(page,folder,small):
    expect(page.locator('[data-symbol]')).to_have_count(32)
    expect(page.locator('#motion-file')).to_be_enabled(timeout=25000)
    info=page.evaluate("() => ({states: Snowberry.states,sizes: Snowberry.sizes})")
    states={s['id']:s for s in info['states']}
    sizes=info['sizes']
    for width in ([320,375,390,620] if small else [1920,1440,1024,960,756,755,1280]):
        page.set_viewport_size({'width':width,'height':844 if small else 900})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
        if width in (1280,390,320):
            page.screenshot(path=folder/f'maker-{width}.png',full_page=True)
    page.locator('button[data-tone=night]').click()
    page.locator('#pixel-tabs [data-size="96"]').click()
    expect(page.locator('#tiny')).to_have_attribute('width','96')
    page.locator('[data-symbol="link"]').click()
    assert page.locator('#pick').input_value()=='link'
    assert page.locator('#demo').get_attribute('data-tone')=='night'
    berry=runpy.run_path(str(ROOT/'examples/berry.py'))['berry']
    with TemporaryDirectory() as d:
        files=[]
        for index in (10,3,5,1,8):
            path=Path(d)/f'test{index}.png'
            path.write_bytes(resvg_py.svg_to_bytes(svg_string=berry(index/12),skip_system_fonts=True))
            files.append(path)
        def save(what,dest):
            with page.expect_download(timeout=18000) as event:
                page.locator('#'+what+'-file').click()
            event.value.save_as(dest)
            event.value.delete()
        page.locator('#files').set_input_files(files[3])
        expect(page.locator('#make-spec')).to_contain_text('1 张')
        expect(page.locator('#still-file')).to_be_enabled()
        expect(page.locator('#motion-file')).to_be_disabled()
        save('still',folder/'single.cur')
        check_cur((folder/'single.cur').read_bytes(),states['link'],sizes)
        page.locator('#files').set_input_files(files)
        expect(page.locator('#make-spec')).to_contain_text('5 张 · test1.png')
        expect(page.locator('#source-note')).to_contain_text('test10.png')
        expect(page.locator('#motion-file')).to_be_enabled()
        page.locator('#speed').select_option('6')
        page.locator('#work-seek').fill('0')
        save('still',folder/'first.cur')
        page.locator('#work-seek').fill('2')
        page.locator('[data-symbol="arrow"]').click()
        page.locator('[data-symbol="link"]').click()
        expect(page.locator('#work-seek')).to_have_value('2')
        expect(page.locator('#make-state')).to_contain_text('静态取第 3 帧')
        save('still',folder/'picked.cur')
        save('motion',folder/'picked.ani')
        assert (folder/'first.cur').read_bytes()!=(folder/'picked.cur').read_bytes()
        check_animation(folder/'picked.ani',dict(states['link'],frames=5),sizes,folder/'picked.cur',10)
        page.locator('#files').set_input_files(dict(name='bad.png',mimeType='image/png',buffer=b'bad'))
        expect(page.locator('#make-state')).to_contain_text('图片损坏')
        expect(page.locator('#still-file')).to_be_disabled()
        page.locator('#reset').click()
        expect(page.locator('#motion-file')).to_be_enabled(timeout=25000)
        assert page.locator('#pick').input_value()=='arrow'
        for group in ('animated','static'): (folder/group).mkdir(exist_ok=True)
        save('motion',folder/'animated/arrow.ani')
        save('still',folder/'static/arrow.cur')
        state=dict(states['arrow'],frames=40)
        check_animation(folder/'animated/arrow.ani',state,sizes,folder/'static/arrow.cur',20)
        (folder/'catalog.json').write_text(json.dumps(dict(states=[state],fps=20,sizes=sizes)),encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('html',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--chrome',default='/usr/bin/chromium')
    args=p.parse_args()
    errors=[]
    with sync_playwright() as tool:
        browser=tool.chromium.launch(executable_path=args.chrome,headless=True,args=['--disable-dev-shm-usage'])
        for small in (False,True):
            folder=args.output/('touch' if small else 'desktop')
            folder.mkdir(exist_ok=True,parents=True)
            page=browser.new_page(viewport={'width':390 if small else 1280,'height':864},
                                  is_mobile=small,has_touch=small,reduced_motion='reduce')
            page.context.set_offline(True)
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('request',lambda req:errors.append(req.url[:96]) if req.url.startswith('http') else None)
            try:
                page.set_content(args.html.read_text('utf-8'))
                check(page,folder,small)
            except Exception:
                print(errors,flush=True)
                page.screenshot(path=folder/'failed.png',full_page=True)
                raise
            finally: page.close()
        browser.close()
    assert not errors,errors
    print('OK: browser maker, offline, desktop and touch, image sequences, ordering, start frame and downloads.')
