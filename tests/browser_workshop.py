"""Make custom Windows files from real poses. Inspect every embedded bitmap."""
import argparse
import json
from pathlib import Path
import struct
import time
from playwright.sync_api import sync_playwright,expect

from browser_utils import serve
from validate import check_animation


def capture(page, folder, stamps, item, clip, fps, selected):
    files={}
    for section,ext,target in [('animated','ani','motion-file'),('static','cur','still-file')]:
        with page.expect_download(timeout=25000) as dl:
            page.locator('#'+target).click()
        file=dl.value
        assert file.suggested_filename.endswith(('-'+str(fps)+'fps.ani') if ext=='ani' else '-'+str(selected+1)+'.cur')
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


def run(page,dest,small,sweep=False,flat=False,straight=False):
    label='touch' if small else 'desktop'
    folder=dest/label
    folder.mkdir(exist_ok=True,parents=True)
    canvas=page.locator('#flat' if flat else '#doll')
    expect(canvas).to_have_attribute('data-clip','arrow',timeout=35000)
    info=page.evaluate('() => ({states:Snowberry.states,sizes:Snowberry.sizes})')
    names={s['id']:s for s in info['states']}
    size_list=info['sizes']
    if small:
        page.locator('button[data-costume=daisy]').tap()
        expect(canvas).to_have_attribute('data-outfit','daisy',timeout=30000)
    else:
        # An interrupted export should not write to the next preview.
        page.locator('#make').click()
        expect(page.locator('#maker')).to_be_visible()
        page.keyboard.press('Escape')
        expect(page.locator('#maker')).to_be_hidden()
    clip=names['link' if small else 'grabbing']
    page.locator('.pose[data-clip="'+clip['id']+'"]').click()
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
    expect(page.locator('#maker')).to_be_visible()
    expect(page.locator('#motion-file')).to_be_enabled(timeout=180000)
    elapsed=time.monotonic()-when
    print(label,'generated',clip['frames'],'frames in',round(elapsed,2),'s',flush=True)
    assert page.locator('#pick').input_value()==clip['id']
    assert page.locator('#make-play').get_attribute('aria-label')=='播放预览'
    assert page.locator('#pick option').count()==32
    page.locator('#make-play').click()
    expect(page.locator('#make-play')).to_have_attribute('aria-label','暂停预览')
    page.locator('#make-play').click()
    page.locator('#speed').select_option('4')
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
        custom.append(capture(page,folder,size_list,purpose,clip,15,pos))
    (folder/'catalog.json').write_text(json.dumps(dict(sizes=size_list,states=custom,fps=15)),encoding='utf-8')
    page.locator('#close-maker').click()
    expect(page.locator('#maker')).to_be_hidden()
    expect(canvas).to_have_attribute('data-frame',str(pos))
    assert page.locator('#seek').input_value()==str(pos)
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
                if small and args.standalone:
                    page.context.set_offline(True)
                    page.set_content(args.standalone.read_text('utf-8'),wait_until='load')
                else:
                    page.goto(url+'model.html')
                run(page,args.dest,small,args.all,args.no_gl,args.straight)
            except Exception:
                print('Page errors:',errors,flush=True)
                page.screenshot(path=args.dest/'failed.png')
                raise
            finally:
                page.close()
        browser.close()
    assert not errors,errors
    print('OK: custom ANI and CUR, native pixels, timing, downloads and dialog state.')


if __name__=='__main__': main()
