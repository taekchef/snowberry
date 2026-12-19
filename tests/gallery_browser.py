"""Exercise the generic MIT gallery, including native file downloads."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from browser_utils import serve


def gallery(browser,url,gallery_dir,win,out,width,touch=False):
    ctx=browser.new_context(viewport={'width':width,'height':840},has_touch=touch,
                            is_mobile=touch,accept_downloads=True)
    errors=[]
    page=ctx.new_page()
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda req:errors.append(req.url) if not req.url.startswith(url) else None)
    page.goto(url)
    expect(page.locator('#grid button')).to_have_count(32)
    expect(page.locator('#grid canvas').first).to_be_visible()
    assert page.evaluate("document.body.scrollWidth")<=width
    page.screenshot(path=out/('gallery-'+str(width)+'.png'),full_page=True)
    page.locator('#motion').click()
    page.locator('#dark').click()
    expect(page.locator('#grid')).to_have_class('dark')
    page.locator('#sizes button').first.click()
    selection=page.locator('#grid button').nth(1)
    if touch: selection.tap()
    else: selection.click()
    expect(page.locator('#info')).to_contain_text('32 px')
    expect(page.locator('#info')).to_contain_text('已锁定')
    expect(page.locator('#grid canvas').nth(1)).to_be_visible()
    if not touch:
        page.locator('#grid button').nth(3).hover()
        expect(page.locator('#live')).to_be_visible()
        expect(page.locator('#live')).to_have_attribute('data-source','link')
        assert page.locator('#live').bounding_box()['width']==32
    for ext,dirname in [('ani','animated'),('cur','static')]:
        with page.expect_download() as event: page.locator('[data-format="'+ext+'"]').click()
        download=event.value
        assert download.suggested_filename=='link.'+ext
        assert download.path().read_bytes()==(win/dirname/('link.'+ext)).read_bytes()
        download.delete()
    page.keyboard.press('Escape')
    expect(page.locator('#info')).not_to_contain_text('已锁定')
    if (gallery_dir/'Windows.zip').is_file():
        expect(page.locator('#zip')).to_be_visible()
    assert not errors,errors
    ctx.close()


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('site',type=Path)
    p.add_argument('windows',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--chrome',default='/usr/bin/chromium')
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with serve(args.site) as url, sync_playwright() as tool:
        b=tool.chromium.launch(executable_path=args.chrome,headless=True,args=['--disable-dev-shm-usage'])
        try:
            for w in (1280,390,320): gallery(b,url,args.site,args.windows,args.out,w,w<600)
        finally: b.close()
    print('OK: standalone gallery on desktop and touch, both downloads match.')
