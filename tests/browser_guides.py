"""Verify direct links, layout, command copy and printable instructions."""
from argparse import ArgumentParser
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from browser_homepage import homepage

FILES = {
    'Windows': ('Snowberry-Companion-Windows.zip','Snowberry.exe','退出雪美','全部提取'),
    'macOS': ('Snowberry-Companion-macOS.zip','Snowberry.command','Snowberry.app','⌘R','导入到 Mousecape','Snowberry Strawberry','Capes → Apply Cape','macOS 26'),
    'Linux': ('Snowberry-Companion-Linux.tar.gz','sh ./Snowberry.sh','安装雪美指针','装扮'),
}
CHECK = """()=>{
  const clipped=[...document.querySelectorAll('li,h2,p,.command,.diagram,.window,.file,.chosen,.bar,nav')]
    .filter(el=>el.scrollWidth>el.clientWidth+1 || el.scrollHeight>el.clientHeight+1);
  return {width:document.documentElement.scrollWidth, missing:[...document.images].filter(el=>!el.naturalWidth)
    .map(el=>el.src), clipped:clipped.map(el=>[el.className,el.textContent.trim().slice(0,40)])};
}"""


def verify(folder, captures, engine, binary, offline, local=False):
    if captures: captures.mkdir(exist_ok=True,parents=True)
    errors = []
    with homepage(folder.resolve(),offline) as url, sync_playwright() as pw:
        options = dict(executable_path=binary) if binary else {}
        if engine=='chromium':
            options['args']=['--disable-dev-shm-usage']
        browser = getattr(pw,engine).launch(**options)
        page = browser.new_page()
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.on('response',lambda r:errors.append((r.url,r.status)) if r.status>=400 else None)
        page.on('request',lambda req:errors.append(req.url)
                if req.url.startswith(('http:','https:')) and not req.url.startswith(url) else None)
        for number,(system, words) in enumerate(FILES.items(),1):
            page.goto(url.removesuffix('index.html')+'guide-'+system+'.html')
            expect(page.locator('h1')).to_have_text(system+' 使用图解')
            expect(page.locator('nav [aria-current]')).to_have_text(system)
            assert page.locator('.gestures a').evaluate_all('(links)=>links.map(a=>a.getAttribute("href"))')==[
                f'index.html?clip={key}#actions' for key in ('shiver','love','sparkle','yawn')]
            expect(page.locator('header a').last).to_have_attribute('href',f'index.html?os={system}#get')
            if local:
                expect(page.locator('footer a').last).to_have_attribute('href',f'{system}.txt')
                assert (folder/f'{system}.txt').is_file()
                expect(page.locator('footer .on-paper')).to_contain_text('本地预览')
                assert 'taekchef.github.io' not in page.content()
            assert page.locator('li').count()==page.locator('.diagram').count()>=3
            for text in words:
                assert text in page.locator('body').inner_text(), (system,text)
            for width in (320,375,390,540,691,768,868,1024,1346):
                page.set_viewport_size(dict(width=width,height=860))
                page.evaluate('document.fonts.ready')
                qa=page.evaluate(CHECK)
                assert qa['width']==width and not qa['missing'] and not qa['clipped'], (system,width,qa)
                if captures and width in (320,390,1346):
                    page.screenshot(full_page=True,path=captures/f'{system}-{width}.png')
            if captures and engine=='chromium':
                if local:
                    page.evaluate("""name => {
                      document.querySelector('.brand').removeAttribute('href');
                      document.querySelector('footer a:not(.on-screen)').replaceWith(name);
                    }""", f'{number:02} · {system}')
                elif not offline:
                    page.evaluate("""() => {
                      document.querySelector('.brand').href='https://taekchef.github.io/snowberry/';
                    }""")
                page.pdf(path=captures/f'{system}.pdf',print_background=True,prefer_css_page_size=True,tagged=True)
            if system=='Linux':
                # Use a page-local fake. Tests don't touch the system clipboard.
                page.evaluate("""() => Object.defineProperty(navigator, 'clipboard', {
                   configurable:true,value:{writeText:async value=>{window.copiedText=value;}}})""")
                page.locator('#copy').click()
                expect(page.locator('#copied')).to_have_text('已复制')
                assert page.evaluate('window.copiedText')=='sh ./Snowberry.sh'
                page.evaluate('delete navigator.clipboard')
                page.evaluate("Object.defineProperty(navigator, 'clipboard',{value:null})")
                page.locator('#copy').click()
                assert page.evaluate('window.getSelection().toString()')=='sh ./Snowberry.sh'
            print(system,'instructions OK',flush=True)
        page.locator('nav a').first.click()
        expect(page.locator('h1')).to_have_text('Windows 使用图解')
        browser.close()
    assert not errors, errors


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--capture',type=Path)
    p.add_argument('--engine',default='chromium',choices=['chromium','firefox','webkit'])
    p.add_argument('--executable')
    p.add_argument('--offline',action='store_true')
    p.add_argument('--local',action='store_true',help='Check and print private-edition guides')
    args=p.parse_args()
    verify(args.folder,args.capture,args.engine,args.executable,args.offline,args.local)
