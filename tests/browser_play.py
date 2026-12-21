"""Check the offline sampler, pointer controller and WebGL-free fallback."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

LAYOUT="""()=>{
  const stage=document.getElementById('stage').getBoundingClientRect();
  const frame=document.getElementById('figure').getBoundingClientRect();
  const outside=Array.from(document.querySelectorAll('button,footer,.hint,h1,h2')).filter(el=>
      el.scrollWidth>el.clientWidth+1 || el.scrollHeight>el.clientHeight+1).map(el=>
        [el.textContent.trim(),el.scrollWidth-el.clientWidth,el.scrollHeight-el.clientHeight]);
  return {w:document.documentElement.scrollWidth, h:document.documentElement.scrollHeight,
    figure:frame.width,stage:stage.width,outside};
}"""

SHAPE="""shape=>{
  const stage=document.getElementById('stage'),r=stage.getBoundingClientRect();
  const emit=(t,x,y,type='pointermove')=>{
    const e=new PointerEvent(type,{clientX:r.x+r.width/2+x,clientY:r.y+r.height/2+y,
      pointerType:'mouse',pointerId:1,isPrimary:true,bubbles:true});
    Object.defineProperty(e,'timeStamp',{value:performance.timeOrigin+t});
    stage.dispatchEvent(e);
  };
  const steps=shape==='shiver'?32:72;
  for(let i=0;i<=steps;i++){
    const t=i/steps, a=t*2*Math.PI;
    if(shape==='love')emit(18*i,88*Math.sin(a)**3,-5*(13*Math.cos(a)-5*Math.cos(2*a)-2*Math.cos(3*a)-Math.cos(4*a)));
    if(shape==='sparkle')emit(18*i,73*Math.sin(a),73*Math.cos(a));
    if(shape==='shiver')emit(15*i,-75*Math.cos(a*2),4*Math.sin(a));
    if(shape==='yawn'){
      const f=3*t;
      emit(18*i,((f<1?f:f<2?2-f:f-2)-.5)*140,(Math.max(0,Math.min(1,f-1))-.5)*140);
    }
  }
  emit(1800,0,0,'pointerup');
}"""

def check(file, dest, browser, engine, gl, quick, via_file, site=False):
    dest.mkdir(exist_ok=True,parents=True)
    errors=[]
    with sync_playwright() as p:
        options = {'executable_path':browser} if browser else {}
        if engine=='chromium':
            options['args']=['--disable-dev-shm-usage','--enable-unsafe-swiftshader' if gl else '--disable-webgl']
        app=getattr(p,engine).launch(**options)
        page=app.new_page(viewport={'width':1280,'height':800},reduced_motion='reduce')
        page.set_default_timeout(120000)
        page.on('pageerror',lambda e:errors.append(str(e)[:400]))
        origin='https://preview.test/snowberry/'
        allowed=('data:',origin) if site else ('file:','data:')
        page.on('request',lambda req:errors.append(req.url[:100]) if not req.url.startswith(allowed) else None)
        fetched=[]
        def serve(route):
            url=route.request.url
            if not url.startswith(origin):
                errors.append(url[:150])
                return route.abort()
            name=url[len(origin):].split('?',1)[0]
            target=(file.parent/name).resolve()
            if (not target.is_relative_to(file.parent.resolve()) or
                    (name not in ('play.html','moves.html') and target.name!='scene.js')):
                errors.append(name)
                return route.abort()
            if target.name=='scene.js':
                fetched.append(target.parent.name)
            route.fulfill(path=target)
        page.on('console',lambda msg:print('browser',msg.text[:300]) if msg.type=='error' else None)
        if not gl:
            page.add_init_script('delete window.WebGL2RenderingContext;')
            page.evaluate('delete window.WebGL2RenderingContext;')
        # WebKit's offline switch blocks file navigation too. Intercept
        # every network request instead and fail on any attempted fetch.
        if site:
            page.route('**/*',serve)
        elif via_file and engine=='webkit':
            page.route('http://**/*',lambda route:route.abort())
            page.route('https://**/*',lambda route:route.abort())
        else:
            page.context.set_offline(True)
        if site:
            page.goto(origin+'play.html')
        elif via_file:
            page.goto(file.resolve().as_uri())
        else:
            page.set_content(file.read_text('utf-8'),wait_until='load')
        stage=page.locator('#stage')
        # Leave the self-contained page's CSP intact. Avoid eval from
        # Playwright's wait_for_function poller inside the page.
        expect(stage).not_to_have_attribute('data-ready','no',timeout=120000)
        print('State',stage.get_attribute('data-ready'),'errors',errors)
        assert stage.get_attribute('data-ready')==('yes' if gl else 'album')
        assert page.locator('[data-pose]:is(button)').count()==16
        looks=page.evaluate("window.Snowberry.outfits")
        assert page.locator('button[data-look]').count()==len(looks)
        assert len(looks)==5 or quick
        if site:
            assert fetched==([looks[0]] if gl else []),fetched
        if gl:
            expect(page.locator('#toggle')).to_have_attribute('aria-label','播放')
            assert page.evaluate("document.querySelector('#figure').getContext('webgl2').getError()")==0
        else:
            expect(page.locator('#still')).to_be_visible()
            expect(page.locator('.scrub')).to_be_hidden()
        for w,h in [(1280,800),(1100,720),(820,690),(768,1024),(440,920),(390,844),(360,780),(320,640),(280,600)]:
            page.set_viewport_size(dict(width=w,height=h))
            page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
            layout=page.evaluate(LAYOUT)
            print(w,layout)
            if w in (1280,390,320):
                page.screenshot(path=dest/(f'{"gl" if gl else "flat"}-{w}.png'),full_page=True,animations='disabled')
            assert layout['w']<=w+1 and layout['figure']<=layout['stage']+1 and not layout['outside']
        if not quick:
            page.set_viewport_size(dict(width=440,height=840))
            for look in looks:
                page.locator('button[data-look="'+look+'"]').click()
                expect(stage).not_to_have_attribute('data-ready','no',timeout=120000)
                assert stage.get_attribute('data-look')==look
                assert stage.get_attribute('data-ready')==('yes' if gl else 'album')
            for shape in ('sparkle','shiver','yawn','love'):
                page.evaluate(SHAPE,shape)
                assert stage.get_attribute('data-pose')==shape, (shape,stage.get_attribute('data-pose'))
                if gl:page.locator('#toggle').evaluate('(el)=>el.click()')
            for key in ('water','snack','sigh','shiver'):
                page.locator('button[data-pose="'+key+'"]').evaluate('(el)=>el.click()')
                if gl:
                    page.locator('#seek').evaluate("(el)=>{el.value=14;el.dispatchEvent(new Event('input'))}")
                    expect(page.locator('#count')).to_contain_text('15 /',timeout=120000)
                assert stage.get_attribute('data-pose')==key
            if gl:
                page.locator('#speed').click()
                expect(page.locator('#speed')).to_have_text('0.5×')
                page.locator('#speed').click()
                expect(page.locator('#speed')).to_have_text('1.5×')
                page.locator('#turn').click()
                page.locator('#advance').click()
                expect(stage).not_to_have_attribute('data-pose','shiver',timeout=240000)
                page.locator('#toggle').evaluate('(el)=>el.click()')
        if site:
            if gl and not quick:
                assert set(fetched)==set(looks)
            page.locator('a[href="moves.html"]').click()
            expect(page.locator('article[data-id]')).to_have_count(4)
            expect(page.locator('a[href="play.html"]')).to_be_visible()
        assert not errors,errors
        app.close()
        print(engine,'site' if site else 'offline',gl,'ok',len(looks),'outfits')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('file',type=Path)
    cli.add_argument('dest',type=Path)
    cli.add_argument('--browser')
    cli.add_argument('--engine',choices=['chromium','firefox','webkit'],default='chromium')
    cli.add_argument('--no-gl',action='store_true')
    cli.add_argument('--quick',action='store_true')
    cli.add_argument('--file',dest='via_file',action='store_true')
    cli.add_argument('--site',action='store_true',help='Exercise the on-demand player with intercepted local resources')
    a=cli.parse_args()
    check(a.file,a.dest,a.browser,a.engine,not a.no_gl,a.quick,a.via_file,a.site)
