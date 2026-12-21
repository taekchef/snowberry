"""Publish the small theatre next to the homepage. Load only the selected outfit."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json

from gesture_card import poster


def publish(sampler, dest, separate=False):
    """Use the workshop's existing scene packets, or write an independent preview."""
    dest.mkdir(exist_ok=True, parents=True)
    source = sampler.read_text('utf-8')
    before, program = source.split('window.Snowberry=', 1)
    inline, code = program.split(';\n', 1)
    app = json.loads(inline)
    scenes = app.pop('scenes')
    assert list(scenes) == app['outfits'] and scenes.keys() == app['albums'].keys()
    folder = 'theatre' if separate else 'media'
    signature = sha256()
    for outfit, data in scenes.items():
        assert outfit.isascii() and outfit.isalpha()
        path = dest/folder/outfit/'scene.js'
        payload = f'window.Snowberry.modelData("{outfit}","{data}");\n'.encode('ascii')
        if separate:
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(payload)
        elif path.read_bytes() != payload:
            raise ValueError(f'The sampler and the workshop have different {outfit} models')
        signature.update(payload)

    # Only same-origin model scripts are needed in addition to the inline player.
    before = before.replace("script-src 'unsafe-inline'", "script-src 'self' 'unsafe-inline'")
    before = before.replace('<html ', f'<html data-media="{signature.hexdigest()[:12]}" ', 1)
    before = before.replace('<div class="brand">', '<a class="brand" href="index.html" aria-label="返回首页">')
    before = before.replace('alt="Snowberry"></div>', 'alt="Snowberry"></a>')
    before = before.replace('3.2　·　离线版', '3.2　·　抢先看' if separate else '3.2')
    before = before.replace('<footer>', '<footer><nav><a href="moves.html">手势图解</a>'
                            '　 · 　<a href="index.html#get">带她回家</a></nav>')
    before = before.replace('</style>', 'footer nav{margin-bottom:10px;font-size:14px}'
                            'nav a{color:var(--mint);font-weight:700;text-underline-offset:4px}</style>')
    if separate:
        assert code.count("source.src='media/'") == 1
        code = code.replace("source.src='media/'", "source.src='theatre/'")
    config = json.dumps(app, ensure_ascii=False, separators=(',', ':')).replace('</', r'<\/')
    page = before + 'window.Snowberry=' + config + ';\n' + code
    assert '离线版' not in page and len(page.encode()) < 2 * 1024**2
    (dest/'play.html').write_text(page, encoding='utf-8', newline='\n')
    guide = poster(sampler).replace('<span>鼠标手势</span>',
        '<a style="color:inherit" href="play.html">试试手势 →</a>')
    assert 'href="play.html"' in guide
    (dest/'moves.html').write_text(guide, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('sampler', type=Path)
    cli.add_argument('out', type=Path)
    cli.add_argument('--separate', action='store_true', help='Include independent model packets')
    args = cli.parse_args()
    publish(args.sampler, args.out, args.separate)
