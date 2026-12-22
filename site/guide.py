"""Export the actual homepage steps to the PNGs included with the desktop app.

   python site/guide.py build/homepage --out docs --chromium /usr/bin/chromium
   python site/guide.py build/homepage --pdf dist/Snowberry-Guide.pdf
"""
from argparse import ArgumentParser
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tests'))
from browser_utils import serve

SYSTEMS = ('Windows', 'macOS', 'Linux')
WIDTH, HEIGHT = 1120, 492
STYLE = """
:root{font-size:17px}
body{background:#fff9f0}
body> :not(.defs, main),main> :not(#get),#get> :not(.download),
.download> :not(#steps),#install-doc{display:none!important}
#get,.download{display:block;background:none;border:none;width:auto;max-width:none;padding:0}
#steps{border:none;padding:32px 44px;margin:0;width:1120px;height:492px;
  background:linear-gradient(#fffcf5,#fff4e9);position:relative;overflow:hidden;
  break-after:page;print-color-adjust:exact;-webkit-print-color-adjust:exact}
#steps:last-child{break-after:auto}
#steps::before{content:'';position:absolute;inset:0 0 auto;height:11px;
 background:repeating-linear-gradient(90deg,transparent 0 13px,#ffffff40 13px 26px),
 repeating-linear-gradient(#ffd3d9 0 6px,#ffc5ce 6px 12px)}
#steps .step-heading{justify-content:space-between;align-items:center}
#steps-title{font-size:1.6rem}
#steps .brand{display:flex;align-items:center;transform:none;gap:7px}
#steps .brand img:first-child{width:30px}
#steps .brand img:last-child{width:133px}
#steps ol{gap:3.4%;margin-top:25px}
#steps h4{font-size:1.04rem}
#steps li p{font-size:16px;line-height:1.66}
#steps .tip{font-size:15px;text-align:left}
#steps .bottom{display:flex;justify-content:space-between;align-items:center;
 position:absolute;left:44px;right:44px;bottom:26px;gap:20px;padding-top:16px;
 border-top:1px dashed #d8ad93}
#steps .bottom>*{margin:0}
#steps .bottom a{font-size:.84rem;flex:none}
#steps li a,#copy-command{text-decoration:none;cursor:default;font-weight:700}
#copy-command svg{display:none}
@page{size:1120px 492px;margin:0}
"""
SETUP = """async ([name,local]) => {
  document.title='Snowberry · 下载后怎么用？';
  const guide=document.getElementById('steps'), panel=guide.querySelector('[data-guide="'+name+'"]');
  guide.querySelector('h3').textContent=name+' 下载后怎么用？';
  const mark=document.querySelector('a.brand').cloneNode(true);
  mark.href='https://taekchef.github.io/snowberry/';
  guide.querySelector('.step-heading').append(mark);
  const bottom=document.createElement('div');
  bottom.className='bottom';
  const a=document.createElement('a');
  a.textContent='taekchef.github.io/snowberry';
  a.href=mark.href+'?os='+name+'#steps';
  if(local) {
    mark.removeAttribute('href');
    a.removeAttribute('href');
    a.textContent='Snowberry 3.7 · 本地预览';
  }
  bottom.append(panel.querySelector('.tip'),a);
  guide.append(bottom);
  for (const row of guide.querySelectorAll('[data-guide]')) if (row!==panel) row.remove();
  await document.fonts.ready;
  await Promise.all([...guide.querySelectorAll('img')].map(i=>i.decode()));
  await new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)));
  const items=panel.querySelectorAll('li');
  if (items.length!==3 || panel.offsetHeight < 100 ||
      panel.getBoundingClientRect().bottom > bottom.getBoundingClientRect().top - 4)
    throw Error('Illustrations do not fit '+name);
  if (getComputedStyle(panel.querySelector('.thumb')).backgroundImage==='none')
    throw Error('Missing motion atlas');
  return guide.outerHTML;
}"""


def render(folder, out, pdf, executable, local=False):
    pages = []
    out.mkdir(parents=True, exist_ok=True)
    with serve(folder) as url, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=executable, args=['--disable-dev-shm-usage'])
        page = browser.new_page(viewport=dict(width=WIDTH,height=HEIGHT+100),
                                device_scale_factor=2, reduced_motion='reduce')
        page.set_default_timeout(60000)
        for system in SYSTEMS:
            page.goto(f'{url}?os={system}#steps')
            expect(page.locator(f'[data-guide="{system}"]')).to_be_visible(timeout=30000)
            page.add_style_tag(content=STYLE)
            pages.append(page.evaluate(SETUP, [system,local]))
            target = out/f'guide-{system}.png'
            page.locator('#steps').screenshot(path=target, animations='disabled')
            if not 50000 < target.stat().st_size < 1024**2:
                raise ValueError(f'Unexpected file size for {target}')
            print(target, target.stat().st_size)
        if pdf:
            pdf.parent.mkdir(parents=True, exist_ok=True)
            page.evaluate("""async sections => {
              document.querySelector('#steps').outerHTML=sections.join('');
              await Promise.all([...document.querySelectorAll('#steps img')].map(i=>i.decode()));
              await document.fonts.ready;
            }""", pages)
            page.emulate_media(media='screen')
            page.pdf(path=pdf, print_background=True, prefer_css_page_size=True, tagged=True)
        browser.close()


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('homepage',type=Path)
    parser.add_argument('--out',type=Path,default=ROOT/'docs')
    parser.add_argument('--pdf',type=Path)
    parser.add_argument('--chromium',help='Executable path; defaults to Playwright Chromium')
    parser.add_argument('--local',action='store_true', help='Omit public download links from private builds')
    args=parser.parse_args()
    render(args.homepage,args.out,args.pdf,args.chromium,args.local)
