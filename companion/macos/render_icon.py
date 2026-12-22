"""Build the Mac application icon from the same default greeting as the stage.

    python3 companion/macos/render_icon.py --models build/model --out build/mac-frames
    python3 companion/macos/render_icon.py --models build/model --out build/mac-frames --verify

Packaging can call read_icon(out, models) without a browser or Playwright.
"""
from argparse import ArgumentParser
import base64
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image

from build import OUTFITS, icon
from render_frames import MESH, prepare, signature, write

GREETING = """async look=>{
  const model=await Snowberry.geometry.load(look);
  const c=document.createElement('canvas');
  c.width=c.height=1536;
  const viewer=Snowberry.geometry.viewer(c);
  viewer.upload(model);
  viewer.draw('arrow',0,0,Snowberry.geometry.framing.companionPitch);
  const gl=c.getContext('webgl2');
  if (gl.isContextLost() || gl.getError()!==gl.NO_ERROR) throw Error('WebGL icon');
  return c.toDataURL('image/png').split(',')[1];
}"""


def check_icon(payload):
    with Image.open(BytesIO(payload)) as result:
        if result.format != 'ICNS' or result.size != (1024, 1024):
            raise ValueError('Icon lacks a 1024 px ICNS image')
        sizes = {width*scale for width, height, scale in result.info['sizes'] if width == height}
        if not {32, 64, 128, 256, 512, 1024}.issubset(sizes):
            raise ValueError(f'Missing Mac icon resolutions in {sizes}')
        largest = result.convert('RGBA')
        bbox = largest.getchannel('A').getbbox()
        if not bbox or min(bbox[:2]) == 0 or max(bbox[2:]) == 1024:
            raise ValueError('Blank or clipped application icon')


def sources(models, mesh, look):
    return dict(outfit=look, image=signature(models/look/'Snowberry.glb', mesh),
                greeting=sha256(GREETING.encode()).hexdigest())


def read_icon(out, models, mesh=MESH, look='berry'):
    meta = json.loads((out/'checks'/'icns.json').read_bytes())
    data = (out/'Snowberry.icns').read_bytes()
    if meta['source'] != sources(models, mesh, look) or meta['sha256'] != sha256(data).hexdigest():
        raise ValueError('Mac application icon or its inputs changed')
    check_icon(data)
    return data


def bake_icon(out, models, mesh=MESH, look='berry'):
    from playwright.sync_api import sync_playwright
    source = sources(models, mesh, look)
    with sync_playwright() as pw:
        browser = pw.webkit.launch(headless=True, executable_path=pw.webkit.executable_path)
        page = browser.new_page()
        prepare(page, look, models/look/'Snowberry.glb', mesh, dict(samples=1, pitch=None))
        raw = base64.b64decode(page.evaluate(GREETING, look), validate=True)
        browser.close()
    with Image.open(BytesIO(raw)) as frame:
        bounds = frame.convert('RGBA').getchannel('A').getbbox()
        if not bounds or min(bounds[:2]) == 0 or max(bounds[2:]) == frame.width:
            raise ValueError('Blank or clipped greeting frame')
    data = icon(BytesIO(raw))
    check_icon(data)
    write(out/'Snowberry.icns', data)
    checks = dict(source=source, sha256=sha256(data).hexdigest())
    write(out/'checks'/'icns.json', json.dumps(checks, indent=2).encode())


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--models', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--mesh', type=Path, default=MESH)
    parser.add_argument('--outfit', choices=OUTFITS, default='berry')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    paths = args.out, args.models, args.mesh, args.outfit
    if not args.verify:
        bake_icon(*paths)
    print('Verified', args.outfit, 'icon', len(read_icon(*paths)), 'bytes')
