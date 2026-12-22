"""Bake 3.7 homepage and companion frames from the same GLBs as the live viewer.

Run from a fresh build/ directory after 'python3 make.py glb' with Playwright
WebKit installed. This alternate path needs no extracted artwork or screen
recordings. Blender's Cycles and wireframe passes remain available in make.py.
"""
import argparse
from base64 import b64encode, b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import tempfile
from time import monotonic

from PIL import Image

from scene_packet import encode
from theme import ROOT, STATES, OUTFITS, FPS

MESH = ROOT/'web'/'mesh.js'
REACTIONS = json.loads((ROOT/'art'/'reactions.json').read_text(encoding='utf-8'))
EXTRA = [{'id': 'portrait', 'frames': 1}, {'id': 'spin', 'frames': 48}]
SETUP = """async ([look, fps]) => {
    const model = await Snowberry.geometry.load(look);
    if (model.doc.extras.fps !== fps) throw Error('Unexpected model timing');
    const canvas = document.createElement('canvas');
    const device = Snowberry.geometry.viewer(canvas);
    device.upload(model);
    const gl = canvas.getContext('webgl2');
    window.capturePose = ([id, i, count, size]) => {
        if (canvas.width !== size) canvas.width = canvas.height = size;
        const neutral = id === 'spin' || id === 'portrait';
        if (!neutral && model.clips.get(id)?.count !== count) throw Error('Unexpected clip '+id);
        const yaw = id === 'spin' ? 2*Math.PI*i/count : 0;
        device.draw(neutral?'':id, i, yaw, .069, 1);
        if (gl.isContextLost() || gl.getError() !== gl.NO_ERROR) throw Error('WebGL fault '+id);
        return canvas.toDataURL('image/png').split(',')[1];
    };
}"""


def write(dest, data):
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as f:
        f.write(data)
    Path(f.name).replace(dest)


def input_data(build, look):
    model = (build/'model'/look/'Snowberry.glb').read_bytes()
    packet = b64encode(encode(model)).decode('ascii')
    return dict(states=STATES, reactions=REACTIONS, outfits=[look], scenes={look: packet})


def bake(browser, build, look, clips, resume):
    data = input_data(build, look)
    mesh = MESH.read_text(encoding='utf-8')
    source = sha256((json.dumps(data, sort_keys=True)+mesh+SETUP+str(FPS)).encode()).hexdigest()
    folder = build/ look
    record = folder/'webgl-checks.json'
    info = json.loads(record.read_bytes()) if resume and record.exists() else {}
    if info.get('source') != source:
        info = dict(source=source, clips={})
    page = browser.new_page()
    page.route('**/*', lambda route: route.abort())
    page.evaluate('data=>window.Snowberry=data', data)
    page.add_script_tag(content=mesh)
    page.evaluate(SETUP, [look, FPS])
    start = monotonic()
    total = 0
    for clip in clips:
        key, count = clip['id'], clip['frames']
        size = {'portrait': 1536, 'spin': 576, 'arrow': 640, 'link': 640}.get(key, 480)
        if key == 'portrait':
            paths = [folder/'portrait'/'portrait.png']
        else:
            dest = folder/('reactions' if clip in REACTIONS else 'finished')/key
            paths = [dest/f'{i:03}.png' for i in range(count)]
        previous = info['clips'].get(key, {})
        if (previous.get('edge') == size and len(previous.get('sha256', [])) == count
                and all(p.is_file() and sha256(p.read_bytes()).hexdigest()==digest
                        for p,digest in zip(paths, previous['sha256']))):
            print(look, key, 'reused', count, flush=True)
            continue
        checks = []
        margin = size
        for i, path in enumerate(paths):
            raw = b64decode(page.evaluate('a=>capturePose(a)', [key, i, count, size]))
            with Image.open(BytesIO(raw)) as frame:
                if frame.size != (size, size) or frame.mode != 'RGBA':
                    raise ValueError(f'Invalid WebGL frame {path}')
                alpha = frame.getchannel('A')
                bounds = alpha.getbbox()
                if not bounds or alpha.getextrema() != (0,255):
                    raise ValueError(f'Empty frame {path}')
                left, top, right, bottom = bounds
                margin = min(margin, left, top, size-right, size-bottom)
                if margin < 4:
                    raise ValueError(f'Clipped frame {path} {bounds}')
            checks.append(sha256(raw).hexdigest())
            write(path, raw)
        if len(set(checks))<min(2, count):
            raise ValueError(f'Motion missing for {look}/{key}')
        total += count
        info['clips'][key] = dict(sha256=checks, edge=size, margin=margin)
        write(record, json.dumps(info, indent=2).encode())
        print(look, key, count, 'margin', margin, 'px', total, 'frames',
              round(monotonic()-start, 1), 's', flush=True)
    page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', type=Path, default=ROOT/'build')
    parser.add_argument('--outfits', nargs='+', choices=OUTFITS, default=OUTFITS)
    parser.add_argument('--resume', action='store_true')
    catalog = {item['id']: item for item in EXTRA+STATES+REACTIONS}
    parser.add_argument('--clips', nargs='+', choices=tuple(catalog), default=list(catalog))
    args = parser.parse_args()
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.webkit.launch(headless=True, executable_path=pw.webkit.executable_path)
        try:
            for look in args.outfits:
                bake(browser, args.build, look, [catalog[k] for k in args.clips], args.resume)
        finally:
            browser.close()


if __name__ == '__main__':
    main()
