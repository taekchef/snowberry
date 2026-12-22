"""Bake the Mac sprite fallback directly from the same GLBs as the live renderer.

    python3 companion/macos/render_frames.py --models build/model --out build/mac-frames
    python3 companion/macos/render_frames.py --models build/model --out build/mac-frames --verify

Requires requirements-render.txt and requirements-browser.txt with Playwright WebKit
installed. The verifier and packaging step do not launch a browser. Use --outfits
to render different costumes in separate processes. Interrupted runs can resume.
"""
import argparse
import base64
from hashlib import sha256
from io import BytesIO
import json
from math import isfinite
from pathlib import Path
import tempfile
import time

from PIL import Image
from build import COLS, EDGE, FPS, MENU_EDGE, OUTFITS, ROOT, manifest, shrink
from scene_packet import encode
from wardrobe import png_bytes

MESH = ROOT/'web/mesh.js'

# Frame indices, pose timing and left-facing stride are stored in the GLB.
# Swift selects the clip, advances phase and mirrors directional gestures.
# A live motionPlayer would also advance cadence and overlay cursor physics.
START = """async ([look, edge, columns, samples, pitch, fps]) => {
  const scene = await Snowberry.geometry.load(look);
  const tilt = pitch ?? Snowberry.geometry.framing.companionPitch;
  if (scene.doc.extras.fps !== fps) throw Error('Unexpected model frame rate');
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = edge*samples;
  const viewer = Snowberry.geometry.viewer(canvas);
  viewer.upload(scene);
  const gl = canvas.getContext('webgl2');
  window.sheet = ([id, count]) => {
    if (scene.clips.get(id)?.count !== count) throw Error('Clip mismatch: '+id);
    const out = document.createElement('canvas');
    out.width = columns*edge;
    out.height = Math.ceil(count/columns)*edge;
    const g = out.getContext('2d');
    g.imageSmoothingQuality = 'high';
    for (let i=0; i<count; i++) {
      viewer.draw(id, i, 0, tilt);
      g.drawImage(canvas, (i%columns)*edge, Math.floor(i/columns)*edge, edge, edge);
      if (gl.isContextLost() || gl.getError()!==gl.NO_ERROR) throw Error('WebGL: '+id+' '+i);
    }
    return out.toDataURL('image/png').split(',')[1];
  };
}"""


def write(path, data):
    """Replace only finished, validated files, even for concurrent outfits."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(data)
    Path(tmp.name).replace(path)


def index_data():
    return (json.dumps(manifest(), ensure_ascii=False, indent=2)+'\n').encode()


def signature(model, mesh):
    return dict(model=sha256(model.read_bytes()).hexdigest(),
                mesh=sha256(mesh.read_bytes()).hexdigest(),
                catalog=sha256(index_data()).hexdigest(),
                renderer=sha256(START.encode()).hexdigest())


def tile(sheet, side, i):
    x, y = (i % COLS)*side, (i // COLS)*side
    return sheet.crop((x, y, x+side, y+side))


def inspect(data, name, count, side=EDGE):
    """Reject empty, clipped, frozen or nontransparent padding frames."""
    with Image.open(BytesIO(data)) as im:
        shape = COLS*side, ((count+COLS-1)//COLS)*side
        if im.format != 'PNG' or im.n_frames != 1 or im.size != shape:
            raise ValueError(f'{name} expected one {shape} PNG sheet')
        sheet = im.convert('RGBA')
    alpha = sheet.getchannel('A')
    margin = side
    for i in range(sheet.height//side * COLS):
        area = tile(alpha, side, i)
        box = area.getbbox()
        if i >= count:
            if box:
                raise ValueError(f'{name} stray pixels in unused slot {i}')
            continue
        if not box or area.getextrema()[1] < 192:
            raise ValueError(f'{name} blank frame {i}')
        x, y, right, bottom = box
        margin = min(margin, x, y, side-right, side-bottom)
        if margin < 1:
            raise ValueError(f'{name} clipped frame {i} {box}')
    if count > 1:
        first = tile(sheet, side, 0).tobytes()
        if all(tile(sheet, side, i).tobytes() == first for i in range(1, count)):
            raise ValueError(f'{name} frozen animation')
    return sheet, margin


def thumbnail(sheet, clip):
    # Two pixels of padding contain any Lanczos fringe around a raised prop.
    src = tile(sheet, EDGE, clip['poster'])
    return shrink(src, MENU_EDGE-4, tiny=True)


def prepare(page, look, model, mesh, settings):
    page.route('**/*', lambda route: route.abort())
    data = {k: json.loads((ROOT/'art'/f'{k}.json').read_text('utf8'))
            for k in ('states', 'reactions')}
    data.update(outfits=[look], scenes={look: base64.b64encode(encode(model.read_bytes())).decode()})
    page.evaluate('data=>window.Snowberry=data', data)
    page.add_script_tag(content=mesh.read_text('utf8'))
    page.evaluate(START, [look, EDGE, COLS, settings['samples'], settings['pitch'], FPS])


def paths(out, look):
    return out/'assets'/look, out/'checks'/f'{look}.json'


def bake(browser, out, models, mesh, look, names, settings):
    folder, record = paths(out, look)
    model = models/look/'Snowberry.glb'
    meta = dict(source=signature(model, mesh), settings=settings)
    old = json.loads(record.read_bytes()) if record.exists() else {}
    valid = all(old.get(k) == v for k,v in meta.items())
    meta['sha256'] = old.get('sha256', {}) if valid else {}
    clips = manifest()['clips']
    menu = Image.new('RGBA', (MENU_EDGE*COLS, MENU_EDGE*((len(clips)+COLS-1)//COLS)))
    total = count = 0
    start = time.monotonic()
    page = None
    for key in names:
        clip = clips[key]
        n = clip['frames']
        path = folder/f'{key}.png'
        data = path.read_bytes() if path.is_file() else None
        cached = data is not None and meta['sha256'].get(key) == sha256(data).hexdigest()
        if cached:
            decoded, margin = inspect(data, key, n)
        else:
            if page is None:
                page = browser.new_page()
                prepare(page, look, model, mesh, settings)
            raw = base64.b64decode(page.evaluate('a=>sheet(a)', [key, n]), validate=True)
            atlas, _ = inspect(raw, key, n)
            data = png_bytes(atlas)
            decoded, margin = inspect(data, key, n)
            write(path, data)
            meta['sha256'][key] = sha256(data).hexdigest()
            meta['sha256'].pop('menu', None)
            write(record, json.dumps(meta, indent=2).encode())
        i = clip['icon']
        menu.paste(thumbnail(decoded, clip), (2+i%COLS*MENU_EDGE, 2+i//COLS*MENU_EDGE))
        total += len(data)
        count += n
        status = 'cached' if cached else 'rendered'
        print(f'{look} {key} {status} {n} frames, margin {margin}px, '
              f'{count} frames / {total} bytes / {time.monotonic()-start:.1f}s', flush=True)
    if page is not None:
        page.close()
    if set(names) == clips.keys():
        stream = BytesIO()
        menu.save(stream, format='PNG', compress_level=8)
        data = stream.getvalue()
        inspect(data, 'menu', len(clips), MENU_EDGE)
        write(folder/'menu.png', data)
        meta['sha256']['menu'] = sha256(data).hexdigest()
        write(record, json.dumps(meta, indent=2).encode())
        print(f'{look} complete, {total+len(data)} bytes', flush=True)


def verify(out, models, mesh=MESH, outfits=OUTFITS):
    """Verify every hash and the decoded image geometry before packaging."""
    if (out/'frames.json').read_bytes() != index_data():
        raise ValueError('Wrong Mac frame catalog')
    clips = manifest()['clips']
    total = 0
    records = {}
    for look in outfits:
        folder, record = paths(out, look)
        meta = json.loads(record.read_bytes())
        if meta['source'] != signature(models/look/'Snowberry.glb', mesh):
            raise ValueError(f'{look} frame sources changed')
        hashes = meta['sha256']
        if set(hashes) != set(clips)|{'menu'}:
            raise ValueError(f'{look} incomplete frame catalog')
        def read(key):
            data = (folder/f'{key}.png').read_bytes()
            if sha256(data).hexdigest() != hashes[key]:
                raise ValueError(f'{look} {key} checksum mismatch')
            return data
        data = read('menu')
        total += len(data)
        menu, _ = inspect(data, 'menu', len(clips), MENU_EDGE)
        margin = EDGE
        for name, clip in clips.items():
            data = read(name)
            total += len(data)
            sheet, gap = inspect(data, name, clip['frames'])
            margin = min(margin, gap)
            cell = tile(menu, MENU_EDGE, clip['icon'])
            poster = cell.crop((2, 2, MENU_EDGE-2, MENU_EDGE-2))
            if poster.tobytes() != thumbnail(sheet, clip).tobytes():
                raise ValueError(f'{look} wrong menu poster for {name}')
        records[look] = hashes
        print(f'{look} verified {len(clips)} clips, narrowest margin {margin}px', flush=True)
    print('All verified assets:', total, 'bytes')
    return records


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--models', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--mesh', type=Path, default=MESH)
    parser.add_argument('--outfits', nargs='+', choices=OUTFITS, default=OUTFITS)
    parser.add_argument('--clips', nargs='+', choices=manifest()['clips'])
    parser.add_argument('--pitch', type=float, help='Optional camera tilt override in radians')
    parser.add_argument('--samples', type=int, choices=(1,2), default=2)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    if args.verify:
        if args.clips:
            parser.error('--verify requires full outfits')
        verify(args.out, args.models, args.mesh, args.outfits)
    else:
        if args.pitch is not None and not isfinite(args.pitch):
            parser.error('Invalid camera pitch')
        from playwright.sync_api import sync_playwright
        settings = dict(pitch=args.pitch, samples=args.samples)
        names = args.clips or list(manifest()['clips'])
        write(args.out/'frames.json', index_data())
        with sync_playwright() as pw:
            browser = pw.webkit.launch(headless=True, executable_path=pw.webkit.executable_path)
            for look in args.outfits:
                bake(browser, args.out, args.models, args.mesh, look, names, settings)
            browser.close()
