"""Create a self-contained, local performance sampler with the real WebGL rig.

The small portraits use one independent render of each clip. A WebGL-free
browser can still open the album and try the four pointer gestures.
"""
from argparse import ArgumentParser
from base64 import b64encode, b64decode
from hashlib import sha256
from pathlib import Path
from io import BytesIO
import sys
import json

from PIL import Image
SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
WEB = ROOT/'web'
sys.path.insert(0, str(ROOT/'src'))
from scene_packet import encode, decode
from atlas import REPRESENTATIVE


def json_text(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('</', r'<\/')


def encoded(data):
    return b64encode(data).decode('ascii')


def album(scene, script, name, model_key, poses, dest, browser):
    """Render 16 representative poses for the outfit's buttons."""
    from playwright.sync_api import sync_playwright
    key = sha256((script + name + model_key + json_text(poses)).encode()).hexdigest()
    thumb = dest/f'{name}-{key[:20]}.webp'
    if thumb.is_file():
        return thumb.read_bytes()
    with sync_playwright() as playwright:
        chromium = playwright.chromium.launch(executable_path=browser, headless=True,
            args=['--disable-dev-shm-usage', '--enable-unsafe-swiftshader'])
        page = chromium.new_page()
        page.context.set_offline(True)
        page.set_content('<!doctype html><meta charset="utf-8"><title>Local thumbnails</title>')
        page.evaluate('data=>{window.Snowberry=data}', scene)
        page.add_script_tag(content=script)
        result = page.evaluate("""async ({name,poses})=>{
          const {load,viewer}=window.Snowberry.geometry;
          const model=await load(name);
          const c=document.createElement('canvas');
          const sheet=document.createElement('canvas');
          c.width=c.height=320;
          sheet.width=sheet.height=c.width*4;
          const ctx=sheet.getContext('2d');
          const view=viewer(c);
          view.upload(model);
          for (const [index,[id,cell]] of poses.entries()) {
            view.draw(id,cell,0,.072,1);
            ctx.drawImage(c,index%4*c.width,Math.floor(index/4)*c.height);
          }
          if (c.getContext('webgl2').getError()) throw Error('GL error in album');
          view.release();
          return sheet.toDataURL('image/png').split(',')[1];
        }""", dict(name=name, poses=poses))
        chromium.close()
    with Image.open(BytesIO(b64decode(result))) as im:
        assert im.mode=='RGBA' and im.size==(1280,1280)
        for i in range(len(poses)):
            x,y=i%4*320,i//4*320
            box=im.getchannel('A').crop((x,y,x+320,y+320)).getbbox()
            assert box and min(box[0],box[1],320-box[2],320-box[3])>=2, (name,poses[i],box)
        im.save(thumb,quality=93,method=5)
    return thumb.read_bytes()


def build(models, art, cache, output, browser, choices=None):
    def read(name):
        return json.loads((art/(name+'.json')).read_text(encoding='utf8'))
    cache.mkdir(exist_ok=True, parents=True)
    script = (WEB/'mesh.js').read_text(encoding='utf-8')
    labels = read('outfits')
    looks = choices or list(labels)
    states, reactions = read('states'), read('reactions')
    assert len(states)==len(reactions)==32
    poses = [(r['id'], round(r['frames']*REPRESENTATIVE[r['id']])) for r in reactions[16:]]
    app = dict(outfits=looks, labels=labels, states=states, reactions=reactions, scenes={}, albums={})
    for name in looks:
        assert name in labels and name.isalpha()
        data=(models/name/'Snowberry.glb').read_bytes()
        bits=encode(data)
        assert decode(bits)==data
        packed = encoded(bits)
        scene = dict(outfits=looks,states=states,reactions=reactions,scenes={name:packed})
        book = album(scene,script,name,sha256(data).hexdigest(),poses,cache,browser)
        app['scenes'][name] = packed
        app['albums'][name] = 'data:image/webp;base64,'+encoded(book)
        print(name, len(bits), len(book), flush=True)
    if not output:
        return
    motion=(SITE/'motion.js').read_text(encoding='utf-8')
    # The same recognizer runs in the page and here, without screen listeners.
    recognition=motion[motion.index('function drawnPose('):motion.index('function pointerDriver(')]
    payload = 'window.Snowberry='+json_text(app)+';\n'+script+'\n(()=>{\n'+recognition+'\n'+(SITE/'play.js').read_text(encoding='utf8')+'\n})();'
    assert '</script>' not in payload.lower()
    html=(SITE/'play.html').read_text(encoding='utf-8')
    icon_names={'berry':'berry-hat','daisy':'daisy-coat'}
    icons=dict(mark='mark',logo='logo',**{name:icon_names.get(name,name) for name in looks})
    def img(name):
        return 'data:image/svg+xml;base64,'+encoded((WEB/(icons[name]+'.svg')).read_bytes())
    buttons=''.join(f'<button data-look="{name}" aria-label="{labels[name]}" title="{labels[name]}"><img src="{img(name)}" alt=""></button>' for name in looks)
    html=html.replace('@wardrobe@',buttons).replace('@mark@',img('mark')).replace('@logo@',img('logo'))
    html=html.replace('@styles@',(SITE/'play.css').read_text(encoding='utf8')).replace('@script@',payload)
    output.parent.mkdir(exist_ok=True,parents=True)
    output.write_text(html,encoding='utf-8',newline='\n')
    print('Offline sampler',output,output.stat().st_size)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('--models',type=Path,default=ROOT/'build/model')
    cli.add_argument('--art',type=Path,default=ROOT/'art')
    cli.add_argument('--cache',type=Path,default=ROOT/'build/play')
    cli.add_argument('--out',type=Path,default=ROOT/'dist/Snowberry-Play.html')
    cli.add_argument('--chromium')
    cli.add_argument('--look',action='append')
    cli.add_argument('--portraits',action='store_true')
    args=cli.parse_args()
    build(args.models,args.art,args.cache,None if args.portraits else args.out,args.chromium,args.look)
