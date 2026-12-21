"""Use the same controls as a visitor to make and reimport a Windows scheme."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile
from playwright.sync_api import sync_playwright,expect

from browser_utils import serve
from validate import check_animation,check_scripts


def check_archive(folder,build):
    with ZipFile(folder/'Snowberry-Mix.zip') as z:
        assert not z.testzip()
        assert len(set(z.namelist()))==len(z.namelist())==40
        for path in z.namelist():
            assert path.startswith('Snowberry-Windows/') and '..' not in path and '\\' not in path
        z.extractall(folder)
    win=folder/'Snowberry-Windows'
    info=json.loads((win/'catalog.json').read_text(encoding='utf-8'))
    assert info['layout']=='windows-17' and len(info['states'])==17
    assert info['sizes']==[32,48,64,96] and info['fps']==20
    check_scripts(win,info['states'])
    verified=0
    for s in info['states']:
        k=s['id']
        ani=win/'animated'/(k+'.ani')
        still=win/'static'/(k+'.cur')
        check_animation(ani,s,info['sizes'],still,info['fps'])
        if s['clip']==k:
            src=build/s['outfit']/'windows'
            for f in (ani,still):
                assert f.read_bytes()==(src/f.relative_to(win)).read_bytes(),k
            verified+=1
    print(f'OK: {verified} original + {17-verified} recomposed roles, actual CUR and ANI data, scripts, checksums.',flush=True)
    return win/'catalog.json'


def click(page,selector):
    page.locator(selector).click(timeout=9000)


def wait_picture(page,role):
    page.wait_for_function("""role=>{
      if(document.querySelector('#slots [aria-pressed=true]').dataset.id!==role)return false;
      const c=document.querySelector('#tiny');
      return c.getContext('2d').getImageData(0,0,c.width,c.height).data.some((n,i)=>i%4===3&&n>160)
    }""",arg=role,timeout=24000)


def trial(page,folder,touch,role,px):
    pad=page.locator('#artwork')
    pad.scroll_into_view_if_needed()
    box=pad.bounding_box()
    x,y=[round(box[dim]+box[length]*.38) for dim,length in [('x','width'),('y','height')]]
    if touch:
        client=page.context.new_cdp_session(page)
        client.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[dict(x=x,y=y)]))
    else:
        page.mouse.move(x,y)
        page.mouse.down()
    ok=page.evaluate("""([role,px,x,y])=>{
      const c=document.querySelector('#trial'),echo=document.querySelector('#echo');
      const small=document.querySelector('#tiny');
      const pos=c.getBoundingClientRect(),e=echo.getBoundingClientRect();
      const [u,v]=Snowberry.states.find(s=>s.id===role).hotspots[px];
      const pixels=k=>k.getContext('2d').getImageData(0,0,px,px).data;
      const data=pixels(small);
      return !c.hidden && c.width===px && !echo.hidden &&
        Math.abs(pos.x+u-x)<1 && Math.abs(pos.y+v-y)<1 &&
        Math.abs(e.x+e.width/2-x)<1 && Math.abs(e.y+e.height/2-y)<1 &&
        pixels(c).every((v,i)=>v===data[i]);
    }""",[role,px,x,y])
    page.screenshot(path=folder/f'trial-{px}.png')
    assert ok,(touch,role,px,x,y)
    if touch:
        client.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
        client.detach()
    else:
        page.mouse.up()
        page.mouse.move(0,0)
    expect(page.locator('#trial')).to_be_hidden()


def save_pair(page,folder,stem):
    for ext in ['ani','cur']:
        with page.expect_download() as event:
            click(page,'#one-'+ext)
        item=event.value
        assert item.suggested_filename==stem+'.'+ext
        item.save_as(folder/item.suggested_filename)
        item.delete()


def save(page,folder,build):
    with page.expect_download(timeout=120000) as event:
        click(page,'#export')
        page.wait_for_function("document.getElementById('cancel').textContent!=='取消'",timeout=120000)
        assert page.locator('#caption').text_content()=='自选方案已生成',page.locator('#message').text_content()
    file=event.value
    assert file.suggested_filename=='Snowberry-Mix.zip'
    file.save_as(folder/file.suggested_filename)
    file.delete()
    click(page,'#cancel')
    return check_archive(folder,build)


def test(page,url,build,folder,touch,full):
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response',lambda r:errors.append((r.status,r.url)) if r.status>=400 else None)
    page.on('request',lambda r:errors.append('unexpected '+r.url[:60])
            if r.url.startswith('http') and not r.url.startswith(url) else None)
    page.goto(url+'mix.html',wait_until='load')
    expect(page.locator('#slots button')).to_have_count(17)
    expect(page.locator('#motions button')).to_have_count(64)
    expect(page.locator('#tabs button')).to_have_text(['全部','跟随','表情','常用','调整','拖放','工具'])
    wait_picture(page,'arrow')
    outfits=page.evaluate('Snowberry.outfits')
    assert outfits==['berry','daisy','sailor','honey','lilac']
    expect(page.locator('.costume button')).to_have_count(len(outfits))
    original=page.url.split('#')[-1]
    assert original.startswith('v2-') and len(original)==20
    # Invalid outfit numbers in an otherwise well-formed bookmark must
    # fall back to the default recipe without requesting arbitrary assets.
    broken='zA'*17
    page.goto(url+'mix.html?outfit=berry&role=arrow#v3-'+broken)
    wait_picture(page,'arrow')
    assert page.url.split('#')[-1]==original
    for outfit in outfits[2:]:
        click(page,f'[data-outfit={outfit}]')
        wait_picture(page,'arrow')
        code=page.url.split('#')[-1]
        assert code.startswith('v3-') and len(code)==37
        assert code[3:5]=='ABCDE'[outfits.index(outfit)]+'A'
        page.reload()
        wait_picture(page,'arrow')
        expect(page.locator(f'[data-outfit={outfit}]')).to_have_attribute('aria-pressed','true')
        expect(page.locator('#slots [data-id=arrow]')).to_have_attribute('data-edited','true')
        click(page,'#restore-one')
        assert page.url.split('#')[-1]==original
        click(page,'#undo-change')
        assert page.url.split('#')[-1]==code
        click(page,'#reset')
        wait_picture(page,'arrow')
    sizes=[320,360,390,412,550,680,690,691,720,768,810,390] if touch else [1920,1440,1280,1111,1110,1024,950,936,935,1280]
    for w in sizes:
        page.set_viewport_size({'width':w,'height':844 if touch else 900})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
        assert page.evaluate("""() => Array.from(document.querySelectorAll('#tabs,#tabs button,#motions button'))
            .every(box=>box.scrollWidth<=box.clientWidth+1)"""),('Motion labels',w)
        assert page.evaluate("""() => {
          const panel=document.getElementById('stage').getBoundingClientRect();
          const row=document.querySelector('.costume').getBoundingClientRect();
          return row.left>=panel.left && row.right<=panel.right;
        }"""),w
        if w in (320,390,691,936,1280):
            page.screenshot(path=folder/f'width-{w}.png',full_page=True)
    click(page,'#tabs [data-group="表情"]')
    expect(page.locator('#motions button:visible')).to_have_count(16)
    click(page,'#motions [data-clip="shiver"]')
    click(page,'[data-outfit="lilac"]')
    wait_picture(page,'arrow')
    expect(page.locator('#name')).to_contain_text('冷得直哆嗦')
    expect(page.locator('#point')).to_contain_text('48 帧')
    save_pair(page,folder,'Snowberry-lilac-arrow-shiver')
    state=page.evaluate('Snowberry.states[0]')
    state.update(frames=48)
    check_animation(folder/'Snowberry-lilac-arrow-shiver.ani',state,[32,48,64,96],
                    folder/'Snowberry-lilac-arrow-shiver.cur',20)
    click(page,'#reset')
    wait_picture(page,'arrow')
    click(page,'#next')
    wait_picture(page,'link')
    trial(page,folder,touch,'link',48)
    click(page,'#prev')
    wait_picture(page,'arrow')
    click(page,'#tabs [data-group="拖放"]')
    click(page,'#motions [data-clip="grabbing"]')
    click(page,'[data-outfit="daisy"]')
    wait_picture(page,'arrow')
    expect(page.locator('#name')).to_contain_text('抱紧草莓')
    expect(page.locator('#slots [data-id="arrow"]')).to_have_attribute('data-edited','true')
    click(page,'[data-px="96"]')
    expect(page.locator('#point')).to_contain_text('40 帧')
    click(page,'#swatches [data-paper="night"]')
    wait_picture(page,'arrow')
    page.screenshot(path=folder/'example.png',full_page=True)
    trial(page,folder,touch,'arrow',96)
    save_pair(page,folder,'Snowberry-daisy-arrow-grabbing')
    click(page,'#all-costumes')
    expect(page.locator('#all-costumes')).to_be_disabled()
    click(page,'#undo-change')
    expect(page.locator('#all-costumes')).to_be_enabled()
    click(page,'#slots [data-id="link"]')
    click(page,'[data-outfit="daisy"]')
    wait_picture(page,'link')
    save_pair(page,folder,'Snowberry-daisy-link-link')
    code=page.url
    page.reload()
    wait_picture(page,'link')
    expect(page.locator('[data-outfit="daisy"]')).to_have_attribute('aria-pressed','true')
    click(page,'#slots [data-id="arrow"]')
    wait_picture(page,'arrow')
    click(page,'#toggle')
    click(page,'#toggle')
    click(page,'#export')
    expect(page.locator('#progress')).to_be_visible()
    if touch: click(page,'#cancel')
    else: page.keyboard.press('Escape')
    expect(page.locator('#progress')).not_to_be_visible()
    click(page,'#reset')
    wait_picture(page,'arrow')
    expect(page.locator('#name')).to_contain_text('招手问好')
    click(page,'#undo-change')
    wait_picture(page,'arrow')
    expect(page.locator('#name')).to_contain_text('抱紧草莓')
    page.locator('#recipe').set_input_files(dict(name='bad.json',mimeType='application/json',
                                                 buffer=b'{"layout":"windows-17","states":[{"clip":"no"}]}'))
    expect(page.locator('#toast')).to_contain_text('catalog.json')
    first=save(page,folder,build)
    for sub,ext in [('animated','ani'),('static','cur')]:
        for tool,clip in [('arrow','grabbing'),('link','link')]:
            path=folder/f'Snowberry-daisy-{tool}-{clip}.{ext}'
            assert path.read_bytes()==(first.parent/sub/(tool+'.'+ext)).read_bytes(),path
    catalog=json.loads(first.read_text('utf-8'))
    assert catalog['states'][0]['clip']=='grabbing' and catalog['states'][0]['outfit']=='daisy'
    assert catalog['states'][1]['outfit']=='daisy'
    click(page,'#reset')
    page.locator('#recipe').set_input_files(first)
    expect(page.locator('#toast')).to_contain_text('已导入')
    expect(page.locator('#name')).to_contain_text('抱紧草莓')
    assert page.url.split('#')[-1]==code.split('#')[-1]
    if full and not touch:
        # A deterministic recipe covering every outfit and 17 non-default gestures.
        click(page,'#shuffle')
        click(page,'#undo-change')
        data=page.evaluate('Snowberry.reactions.slice(15)')
        import copy
        shuffled=copy.deepcopy(catalog)
        for j,state in enumerate(shuffled['states']):
            state['clip']=data[j]['id']
            state['outfit']=outfits[j%len(outfits)]
            assert state['clip']!=state['id']
        page.locator('#recipe').set_input_files(dict(name='custom.json',mimeType='application/json',
                                                     buffer=json.dumps(shuffled).encode('utf8')))
        expect(page.locator('#toast')).to_contain_text('已导入')
        wait_picture(page,'arrow')
        bookmark=page.url
        assert '#v3-' in bookmark
        page.reload()
        wait_picture(page,'arrow')
        assert page.url==bookmark
        more=folder/'mixed'
        more.mkdir(exist_ok=True)
        saved=save(page,more,build)
        result=json.loads(saved.read_text('utf-8'))
        assert [s['clip'] for s in shuffled['states']]==[s['clip'] for s in result['states']]
        assert [s['outfit'] for s in shuffled['states']]==[s['outfit'] for s in result['states']]
    assert not errors,errors


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('site',type=Path)
    p.add_argument('shots',type=Path)
    p.add_argument('--build',type=Path,default=Path('build'))
    p.add_argument('--full',action='store_true')
    p.add_argument('--chrome',default='/usr/bin/chromium')
    args=p.parse_args()
    with serve(args.site) as url,sync_playwright() as tool:
        browser=tool.chromium.launch(executable_path=args.chrome,headless=True,args=['--disable-dev-shm-usage'])
        for touch in (False,True):
            folder=args.shots/('touch' if touch else 'desktop')
            folder.mkdir(parents=True,exist_ok=True)
            page=browser.new_page(viewport={'width':390 if touch else 1280,'height':900},
                                  is_mobile=touch,has_touch=touch,reduced_motion='reduce' if touch else 'no-preference')
            try: test(page,url,args.build,folder,touch,args.full)
            except Exception:
                page.screenshot(path=folder/'failed.png',full_page=True)
                print('PAGE:',page.locator('#toast').text_content(),page.locator('#message').text_content(),flush=True)
                raise
            finally: page.close()
        browser.close()
    print('OK: mix page, desktop + touch, undo, import, replay and export.',flush=True)
