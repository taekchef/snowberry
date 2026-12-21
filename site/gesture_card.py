"""Generate and exercise a printable gesture sheet from the reviewed sampler."""
from argparse import ArgumentParser
from pathlib import Path
from base64 import b64decode, b64encode
from io import BytesIO
import json
import re

from PIL import Image
from getting_started import STROKES

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
LOOKS = {
    'shiver': ('berry','左右或上下，快速晃两个来回。'),
    'love': ('lilac','从底下的尖角起笔，两边连起来。'),
    'sparkle': ('sailor','顺时针、逆时针都可以，回到起点。'),
    'yawn': ('honey','从左上角开始，横、斜、横。'),
}
ACTION = {'shiver':'冷得直哆嗦','love':'送你一颗心','sparkle':'亮起星星眼','yawn':'打个大哈欠'}


def data_url(data, mime):
    return 'data:image/'+mime+';base64,'+b64encode(data).decode('ascii')


def poster(sampler):
    """Only copy the five selected portraits into the illustrated sheet."""
    html=sampler.read_text('utf-8').split('window.Snowberry=',1)[1]
    app=json.loads(html.split(';\n',1)[0])
    poses=[p['id'] for p in app['reactions'][16:]]
    def shot(look,pose):
        i=poses.index(pose)
        b64=app['albums'][look].split(',',1)[1]
        with Image.open(BytesIO(b64decode(b64))) as im:
            assert im.size==(1280,1280) and im.mode=='RGBA'
            x,y=i%4*320,i//4*320
            data=BytesIO()
            im.crop((x,y,x+320,y+320)).save(data,format='PNG')
        return data_url(data.getvalue(),'png')
    parts=[]
    for i,(key,action,_,path,x,y) in enumerate(STROKES):
        look,hint=LOOKS[key]
        parts.append(f'''<article data-id="{key}">
          <div class="demo">
            <svg viewBox="-1 -2 58 46" aria-label="{action}" role="img">
              <path d="{path}" class="rail" pathLength="100"/>
              <path d="{path}" class="trace" pathLength="100"/>
              <circle cx="{x}" cy="{y}" r="2.25"/>
            </svg>
            <img src="{shot(look,key)}" alt="{app['labels'][look]} · {ACTION[key]}">
          </div>
          <h2>{action}<span aria-hidden="true">→</span>{ACTION[key]}</h2>
          <p>{hint}</p>
        </article>''')
    doc=(SITE/'gesture_card.html').read_text('utf8')
    for name in ['mark','logo']:
        doc=doc.replace('@'+name+'@',data_url((ROOT/'web'/(name+'.svg')).read_bytes(),'svg+xml'))
    doc=doc.replace('@cards@','\n'.join(parts)).replace('@still@',shot('daisy','sweep'))
    assert not re.search(r'@[a-z]+@',doc)
    return doc


# Draw the printed paths through precisely the same recognizer used in the app.
TRY = """() => {
  const results=[];
  for (const p of document.querySelectorAll('.trace')) {
    const key=p.closest('article').dataset.id;
    const len=p.getTotalLength();
    for(const speed of [1, .85, 1.15]){
      const ms=(key==='shiver'?540:1440)*speed;
      const count=Math.ceil(ms/16);
      const draw=gestureDetector();
      let last=p.getPointAtLength(0);
      for(let i=1;i<=count;i++){
        const c=p.getPointAtLength(i*len/count);
        draw.move((c.x-last.x)*4,(c.y-last.y)*4,ms*i/count);
        last=c;
      }
      results.push([key,draw.stop(ms+142)]);
    }
  }
  return results;
}"""


def render(doc, directory, executable):
    from playwright.sync_api import sync_playwright
    source=(SITE/'motion.js').read_text('utf8')
    gesture=source[source.index('function drawnPose('):source.index('function pointerDriver(')]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=executable,args=['--disable-dev-shm-usage'])
        page=browser.new_page()
        page.context.set_offline(True)
        page.set_content(doc,wait_until='load')
        result=page.evaluate('()=>{'+gesture+'\nreturn ('+TRY+')();}')
        assert len(result)==12 and all(a==b for a,b in result), result
        for w in (320,390,660,720,1056):
            page.set_viewport_size({'width':w,'height':840})
            page.evaluate('document.fonts.ready')
            assert page.evaluate('document.documentElement.scrollWidth')==w,w
            assert page.evaluate('Array.from(document.images).every(i=>i.naturalWidth>0)')
            assert page.evaluate('Array.from(document.querySelectorAll("h1,h2,p,.demo")).every(el=>el.scrollWidth<=el.clientWidth+1)'),w
            if w in (390,1056):
                page.screenshot(path=directory/f'Gestures-{w}.png',full_page=True,animations='disabled')
        page.pdf(path=directory/'Gestures.pdf',print_background=True,prefer_css_page_size=True,tagged=True)
        browser.close()
    print('Recognized all 12 traces. Mobile, desktop and PDF rendered.')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('sampler',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--chromium')
    args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    doc=poster(args.sampler)
    (args.output/'Gestures.html').write_text(doc,encoding='utf-8',newline='\n')
    render(doc,args.output,args.chromium)
