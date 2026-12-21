"""Make cross-platform cursor files from real poses and compare pixels."""
import argparse
import gzip
import json
from pathlib import Path
import struct
import time
from PIL import Image
from playwright.sync_api import sync_playwright,expect

from browser_utils import serve
from validate import check_animation
from check_workshop_files import cross_check


def option(page,group,value):
    button=page.locator(f'#{group} input[value="{value}"]')
    button.check()
    expect(button).to_be_checked()


def back_to_model(page):
    page.locator('#return-view').click()
    expect(page.locator('#viewer')).to_be_focused()
    expect(page.locator('#maker')).to_be_visible()
    assert page.evaluate('scrollY===0')


def capture(page, folder, stamps, item, clip, fps, selected, sizing=None):
    files={}
    for section,ext,target in [('animated','ani','motion-file'),('static','cur','still-file')]:
        with page.expect_download(timeout=25000) as dl:
            page.locator('#'+target).click()
        file=dl.value
        assert file.suggested_filename.endswith(('-'+str(fps)+'fps.ani') if ext=='ani' else '-'+str(selected+1)+'.cur')
        if sizing:
            assert '-'+sizing+'-' in file.suggested_filename
        dest=folder/section/(item['id']+'.'+ext)
        dest.parent.mkdir(exist_ok=True,parents=True)
        file.save_as(dest)
        file.delete()
        files[ext]=dest
    state=dict(item,frames=clip['frames'])
    check_animation(files['ani'],state,stamps,files['cur'],fps)
    # The start frame in the Windows file must match the current pixel preview.
    n=int(page.locator('#tiny').get_attribute('width'))
    raw=files['cur'].read_bytes()
    offset=struct.unpack_from('<I',raw,6+16*stamps.index(n)+12)[0]+40
    rows=raw[offset+3:offset+4*n*n:4]
    expected=b''.join(rows[y*n:y*n+n] for y in range(n-1,-1,-1))
    actual=page.locator('#tiny').evaluate("""c=>Array.from(c.getContext('2d').getImageData(
        0,0,c.width,c.height).data.filter((_,i)=>i%4===3))""")
    assert bytes(actual)==expected
    return state


def companion_export(page,folder,canvas,clip,tools,sizes,flat):
    """Export a non-tool animation with both its default and a reassigned tool."""
    group='表情' if clip['id']=='shiver' else '跟随'
    page.locator(f'#groups [data-group="{group}"]').click()
    page.locator('.pose[data-clip="'+clip['id']+'"]').click()
    expect(canvas).to_have_attribute('data-clip',clip['id'])
    pos=clip['frames']//3
    page.locator('#seek').fill(str(pos))
    expect(canvas).to_have_attribute('data-frame',str(pos))
    page.locator('#rate').select_option('0.25')
    if flat:
        with page.expect_download(timeout=15000) as event:
            page.locator('#snap').click()
        assert event.value.suggested_filename.endswith(f"-{clip['id']}-{pos+1:02}-front.png")
        with Image.open(event.value.path()) as image:
            side=canvas.evaluate('c=>c.width') if page.evaluate('!!Snowberry.homepage') else 240
            assert side>=240
            assert image.size==(side,side) and image.format=='PNG' and image.mode=='RGBA'
            assert image.getchannel('A').getextrema()==(0,255)
    page.locator('#make').click()
    expect(page.locator('#motion-file')).to_be_enabled(timeout=180000)
    expect(page.locator('#make-spec')).to_contain_text(clip['action'])
    expect(page.locator('#pick')).to_have_value('arrow')
    expect(page.locator('#pick option')).to_have_count(32)
    option(page,'speed','3')
    expect(page.locator('#figure-scale :checked')).to_have_value('1')
    expect(page.locator('#glyph-scale :checked')).to_have_value('1')

    def covered_area():
        page.evaluate('new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok())))')
        return page.locator('#tiny').evaluate("""c => {
          const pixels=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
          let total=0;
          for (let i=3;i<pixels.length;i+=4) total+=pixels[i];
          return total/255;
        }""")

    for role in ('arrow','text'):
        page.locator('#pick').select_option(role)
        page.locator('#pixel-tabs [data-size="64"]').click()
        original=covered_area()
        x,y=tools[role]['hotspots']['64']
        expect(page.locator('#make-hot')).to_have_text(f'落点 ({x}, {y})')
        sizing=None
        if role=='text':
            option(page,'figure-scale','0.76')
            smaller=covered_area()
            option(page,'glyph-scale','0.8')
            assert 0<covered_area()<smaller<original
            expect(page.locator('#make-hot')).to_have_text(f'落点 ({x}, {y})')
            sizing='76x80'
        capture(page,folder/'follow',sizes,tools[role],clip,20,pos,sizing)
        if role=='text':
            cross_check(page,role,folder/'follow/animated/text.ani',folder/'follow/static/text.cur')
    back_to_model(page)
    expect(page.locator('#rate')).to_have_value('0.25')
    expect(canvas).to_have_attribute('data-frame',str(pos))


def finish_linux_export(page, reference):
    """Hold the real gzip result until a different clip is ready to export."""
    page.locator('#make').click()
    page.locator('#target-os').select_option('linux')
    page.evaluate("""() => {
      const original=Snowberry.xcursor;
      Snowberry.xcursor={async encode(options) {
        Snowberry.xcursor=original;
        const bytes=await original.encode(options);
        await new Promise(resolve=>window.resumeLinux=resolve);
        return bytes;
      }};
    }""")
    downloads=[]
    def record(download):
        downloads.append(download)
    page.on('download',record)
    page.locator('#motion-file').click()
    page.wait_for_function("typeof window.resumeLinux==='function'")
    expect(page.locator('#motion-file')).to_be_disabled()
    back_to_model(page)
    page.locator('.pose[data-clip="run"]').click()
    page.locator('#make').click()
    page.locator('#target-os').select_option('win')
    expect(page.locator('#still-file')).to_be_enabled(timeout=90000)
    page.locator('#work-seek').fill('2')
    with page.expect_download(timeout=10000) as pending:
        page.evaluate('() => window.resumeLinux()')
    archive=pending.value
    assert archive.suggested_filename=='Snowberry-berry-text-tug-76x80-20fps.tar.gz'
    assert gzip.decompress(archive.path().read_bytes())==gzip.decompress(reference.read_bytes())
    archive.delete()
    expect(page.locator('#pick')).to_have_value('arrow')
    expect(page.locator('#work-seek')).to_have_value('2')
    expect(page.locator('#make-state')).to_contain_text('静态取第 3 帧')
    with page.expect_download(timeout=10000) as current:
        page.locator('#still-file').click()
    assert current.value.suggested_filename=='Snowberry-berry-arrow-run-76x80-3.cur'
    current.value.delete()
    page.remove_listener('download',record)
    assert downloads==[archive,current.value]


def run(page,dest,small,sweep=False,flat=False,straight=False):
    label='touch' if small else 'desktop'
    folder=dest/label
    folder.mkdir(exist_ok=True,parents=True)
    canvas=page.locator('#flat' if flat else '#doll')
    expect(canvas).to_have_attribute('data-clip','arrow',timeout=35000)
    info=page.evaluate('() => ({states:Snowberry.states,reactions:Snowberry.reactions,sizes:Snowberry.sizes})')
    names={s['id']:s for s in info['states']}
    follow={s['id']:s for s in info['reactions']}
    assert len(names)==32 and len(follow)==32 and not names.keys() & follow.keys()
    size_list=info['sizes']
    expect(page.locator('dialog,details,[aria-haspopup="dialog"]')).to_have_count(0)
    expect(page.locator('#maker')).to_be_visible()
    expect(page.locator('#install-tip')).to_contain_text('main.cpl')
    if small:
        for outfit in ('daisy','sailor','honey','lilac'):
            button=page.locator(f'button[data-costume={outfit}]')
            button.tap()
            expect(canvas).to_have_attribute('data-outfit',outfit,timeout=30000)
            expect(page.locator('#make-spec')).to_contain_text(button.get_attribute('title'))
    else:
        # Scrolling into view alone should start a render. Returning and
        # changing the pose mid-render must discard the earlier result.
        page.locator('#maker').scroll_into_view_if_needed()
        expect(page.locator('#make-progress')).to_be_visible()
        back_to_model(page)
    clip=names['link' if small else 'grabbing']
    page.locator('.pose[data-clip="'+clip['id']+'"]').click()
    expect(page.locator('#motion-file')).to_be_disabled()
    expect(page.locator('#still-file')).to_be_disabled()
    expect(canvas).to_have_attribute('data-clip',clip['id'])
    pos=17 if small else 7
    page.locator('#seek').fill(str(pos))
    expect(canvas).to_have_attribute('data-frame',str(pos))
    if not flat and not straight:
        canvas.press('ArrowLeft')
        if small: canvas.press('ArrowUp')
    page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
    page.screenshot(path=folder/'before.png')
    when=time.monotonic()
    page.locator('#make').click()
    expect(page.locator('#make-title')).to_be_focused()
    expect(page.locator('#make-title')).to_be_in_viewport()
    expect(page.locator('#make-spec')).to_contain_text(clip['action'])
    expect(page.locator('#motion-file')).to_be_enabled(timeout=180000)
    expect(page.locator('#work-seek')).to_have_value(str(pos))
    elapsed=time.monotonic()-when
    print(label,'generated',clip['frames'],'frames in',round(elapsed,2),'s',flush=True)
    assert page.locator('#pick').input_value()==clip['id']
    assert page.locator('#make-play').get_attribute('aria-label')=='播放预览'
    assert page.locator('#pick option').count()==32
    page.locator('#make-play').click()
    expect(page.locator('#make-play')).to_have_attribute('aria-label','暂停预览')
    expect(page.locator('#make-state')).to_contain_text('静态保存当前帧')
    page.wait_for_function('start=>Number(document.querySelector("#work-seek").value)!==start',arg=pos)
    with page.expect_download(timeout=25000) as frozen:
        page.locator('#still-file').click()
    current=int(page.locator('#work-seek').input_value())
    assert frozen.value.suggested_filename.endswith(f'-{current+1}.cur')
    frozen.value.delete()
    expect(page.locator('#make-play')).to_have_attribute('aria-label','播放预览')
    # The chosen workshop frame can cross the clip's last/first boundary.
    # A deliberate selection also pins the stage, without changing its rate.
    selected=pos-3
    page.locator('#work-seek').fill(str(selected))
    expect(page.locator('#make-state')).to_contain_text('静态取第 '+str(selected+1)+' 帧')
    option(page,'speed','4')
    custom=[]
    options=list(names) if sweep and not small else ['arrow','wait'] if not small else ['text']
    for j,k in enumerate(options):
        purpose=names[k]
        page.locator('#pick').select_option(k)
        px=[64,48,32,96][j%4]
        page.locator('#pixel-tabs [data-size="'+str(px)+'"]').click()
        page.evaluate('new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve())))')
        expect(page.locator('#tiny')).to_have_attribute('width',str(px))
        x,y=purpose['hotspots'][str(px)]
        expect(page.locator('#make-hot')).to_have_text(f'落点 ({x}, {y})')
        assert page.locator('#maker').evaluate('e=>e.scrollWidth<=e.clientWidth')
        if j<2:
            page.screenshot(path=folder/('custom-'+k+'.png'))
        custom.append(capture(page,folder,size_list,purpose,clip,15,selected))
    (folder/'catalog.json').write_text(json.dumps(dict(sizes=size_list,states=custom,fps=15)),encoding='utf-8')
    back_to_model(page)
    expect(canvas).to_have_attribute('data-frame',str(selected))
    assert page.locator('#seek').input_value()==str(selected)
    companion_export(page,folder,canvas,follow['shiver' if small else 'tug'],names,size_list,flat)
    if not small:
        finish_linux_export(page,folder/'follow/animated/text.ani-linux.tar.gz')
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('site',type=Path)
    cli.add_argument('dest',type=Path)
    cli.add_argument('--standalone',type=Path)
    cli.add_argument('--chrome',default='/usr/bin/chromium')
    cli.add_argument('--all',action='store_true')
    cli.add_argument('--no-gl',action='store_true',help='Exercise the full studio without WebGL 2')
    cli.add_argument('--straight',action='store_true')
    args=cli.parse_args()
    errors=[]
    with serve(args.site) as url, sync_playwright() as p:
        mode='--disable-webgl' if args.no_gl else '--enable-unsafe-swiftshader'
        browser=p.chromium.launch(executable_path=args.chrome,headless=True,
            args=['--disable-dev-shm-usage',mode])
        for small in (False,True):
            page=browser.new_page(viewport={'width':320 if small else 1290,'height':710 if small else 862},
                                  is_mobile=small,has_touch=small,reduced_motion='reduce')
            page.on('pageerror',lambda err:errors.append(str(err)))
            page.on('console',lambda m:errors.append(m.text[:220]) if m.type=='warning' and 'generate cursor' in m.text else None)
            page.on('requestfailed',lambda req:errors.append(req.url[:165]))
            page.on('response',lambda resp:errors.append(resp.url[:165]) if resp.status>=400 else None)
            try:
                if small and args.standalone and not args.no_gl:
                    page.context.set_offline(True)
                    page.set_content(args.standalone.read_text('utf-8'),wait_until='load')
                else:
                    page.goto(url+('model.html' if (args.site/'model.html').is_file() else 'studio.html'))
                run(page,args.dest,small,args.all,args.no_gl,args.straight)
            except Exception:
                print('Page errors:',errors,flush=True)
                page.screenshot(path=args.dest/'failed.png')
                raise
            finally:
                page.close()
        browser.close()
    assert not errors,errors
    print('OK: inline workshop, interrupted render, downloads, native pixels and timing.')


if __name__=='__main__': main()
