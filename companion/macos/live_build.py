r"""Build the Mac companion with real-time WebKit rendering and native fallback.

Release from source, with five GLBs in build/model and the Strawberry themes:

    python3 companion/macos/render_frames.py --models build/model --out build/mac-frames
    python3 companion/macos/render_icon.py --models build/model --out build/mac-frames
    python3 companion/macos/live_build.py --release --pointers dist/Snowberry-Pointers-macOS.zip \
        --models build/model --frames build/mac-frames --out dist/Snowberry-Companion-macOS.zip

Release from the approved 3.7 preview (no rendering):

    python3 companion/macos/live_build.py --release --base dist/Snowberry-Motion-macOS.zip \
        --models build/model --out dist/Snowberry-Companion-macOS.zip

Without --release, --base accepts the 3.2 companion or a 3.6/3.7 preview.
The preview always uses the supplied models. Omit --frames to retain the
base package's native animation, static pose, menus and application icon.
No code from the base package is run. See BUILD.md for checks and examples.
"""
import argparse
import base64
from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import plistlib
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from build import MAX_BYTES, NAME, OUTFITS, HERE, ROOT, manifest, pointer_assets
from render_frames import index_data, verify
from render_icon import check_icon, read_icon
from scene_packet import encode, decode

PREVIEW = 'Snowberry-Motion-macOS'
# Only this complete 3.7.0 (30700.1) archive was approved for promotion.
# Source builds use the verified frame directory and never depend on this ZIP.
APPROVED_SHA256 = '7837d236df08786d440a288a4ebcb8f8dc46dc7c3ea09f1c523dec27a3c998f6'


def stage(look, folder):
    def load(key):
        return json.loads((ROOT/'art'/f'{key}.json').read_text('utf8'))

    scene = (folder/look/'Snowberry.glb').read_bytes()
    encoded = encode(scene)
    if decode(encoded) != scene:
        raise ValueError('Model packet mismatch')
    data = dict(states=load('states'), reactions=load('reactions'), outfits=[look],
                scenes={look: base64.b64encode(encoded).decode()})
    payload = 'window.Snowberry=' + json.dumps(data, ensure_ascii=False) + ';\n'
    payload += '\n'.join((ROOT/'web'/js).read_text('utf8') for js in ('mesh.js', 'live.js'))
    if '</script>' in payload.lower():
        raise ValueError('Unsafe inline data')
    return (HERE/'Stage.html').read_text('utf8').replace('@engine@', payload).encode()


def checked_prefix(archive):
    """Require one root, an unambiguous manifest, and complete file coverage."""
    names = archive.namelist()
    roots = [name+'/' for name in (NAME, PREVIEW) if name+'/SHA256SUMS' in names]
    if len(roots) != 1 or len(set(names)) != len(names):
        raise ValueError('Expected one Mac package with unique members')
    prefix = roots[0]
    entries = {}
    for line in archive.read(prefix+'SHA256SUMS').decode('utf8').splitlines():
        digest, sep, name = line.partition('  ')
        path = PurePosixPath(name)
        if (not re.fullmatch('[0-9a-f]{64}', digest) or not sep or not name
                or path.is_absolute() or '..' in path.parts or str(path) != name
                or '\\' in name or name in entries or name == 'SHA256SUMS'):
            raise ValueError('Invalid or duplicate Mac checksum entry')
        entries[name] = digest
    if set(names) != {prefix+'SHA256SUMS', *(prefix+k for k in entries)}:
        raise ValueError('Checksum list does not match Mac archive')
    for name, digest in entries.items():
        if sha256(archive.read(prefix+name)).hexdigest() != digest:
            raise ValueError('Mac checksum mismatch for '+name)
    return prefix


@contextmanager
def open_base(path, approved):
    if path is None:
        yield None
        return
    with path.open('rb') as handle:
        if approved:
            digest = sha256()
            for chunk in iter(lambda: handle.read(1024*1024), b''):
                digest.update(chunk)
            if digest.hexdigest() != APPROVED_SHA256:
                raise ValueError('Expected the approved 3.7 preview SHA256')
            handle.seek(0)
        with ZipFile(handle) as archive:
            prefix = checked_prefix(archive)
            if approved and prefix != PREVIEW+'/':
                raise ValueError('Expected a Motion preview')
            yield lambda name: archive.read(prefix+name)


def embedded_pointers(read):
    for osname, system in [('macOS-15-and-earlier','classic'), ('macOS-26-and-later','tahoe')]:
        for style in ('Animated', 'Static'):
            for pt in (32,48):
                name = f'Pointers/{osname}/{style}/Strawberry-{pt}pt.cape'
                cape = read(name)
                expected = f'io.github.taekchef.snowberry.strawberry.{style.lower()}.{system}.p{pt}'
                if plistlib.loads(cape).get('Identifier') != expected:
                    raise ValueError('Unexpected Mousecape theme '+name)
                yield 'Resources/'+name, cape


def launcher():
    script = (HERE/'script/build_and_run.sh').read_text('utf8')
    old = '-framework AppKit -framework ImageIO Motion.swift Snowberry.swift'
    if script.count(old) != 1:
        raise ValueError('Check Swift compiler arguments')
    return script.replace(old, '-D SNOWBERRY_LIVE -framework AppKit -framework ImageIO '
                          '-framework WebKit Motion.swift Stage.swift Snowberry.swift').encode()


def readme(fresh):
    art = ('关闭「实时 3D」或渲染暂时不可用时，会自动播放 3.7 的逐帧动画。'
           '静态跟随、动作相册和应用图标也用这版造型。' if fresh else
           '逐帧动画、静态跟随、动作相册和图标沿用基础包。'
           '使用 3.2 或 3.6 包时，关闭「实时 3D」会播放 3.2 的逐帧动画。')
    note = f"""# 雪美 · 3.7 实时 3D 试用版

本地测试包。{art}

"""
    guide = (HERE/'README.md').read_text('utf8').partition('\n')[2].lstrip()
    return (note+guide).encode()


def assemble(base, models, out, frames=None, *, release=False, pointers=None):
    if (base is None) == (pointers is None):
        raise ValueError('Supply one of --base and --pointers')
    if not release and pointers is not None:
        raise ValueError('Previews require --base')
    if release and (frames is None) != (pointers is None):
        raise ValueError('Use --release with --base alone, or with --pointers and --frames')
    if release and out.name != NAME+'.zip':
        raise ValueError('Release filename must be '+NAME+'.zip')
    if (base or pointers).resolve() == out.resolve():
        raise ValueError('Keep the original Mac package')
    approved = release and base is not None
    root = NAME if release else PREVIEW
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        path = Path(tmp)/out.name
        with open_base(base, approved) as original, ZipFile(path,'w') as archive:
            sums = {}

            def add(name, data):
                if name in sums:
                    raise ValueError('Duplicate package file '+name)
                entry = ZipInfo(root+'/'+name, (2026,1,1,0,0,0))
                entry.create_system = 3
                entry.external_attr = (0o100755 if name == 'Snowberry.command' else 0o100644) << 16
                archive.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=6)
                sums[name] = sha256(data).hexdigest()

            def prior(name):
                return original('Resources/'+name)

            if frames is not None:
                # Reject a partial refresh or a different GLB/renderer. Check
                # each PNG again when copying in case a parallel bake changed it.
                hashes = verify(frames, models)
                payload = (frames/'frames.json').read_bytes()
                if payload != index_data():
                    raise ValueError('Mac frame catalog changed before packaging')
                icon = read_icon(frames, models)
            else:
                payload = prior('frames.json')
                if json.loads(payload) != manifest():
                    raise ValueError('Incompatible fallback')
                icon = prior('Snowberry.icns')
                if approved:
                    check_icon(icon)
                    if payload != index_data():
                        raise ValueError('Approved Mac catalog changed')
            add('Resources/frames.json', payload)
            add('Resources/Snowberry.icns', icon)
            clips = [*manifest()['clips'], 'menu']
            for look in OUTFITS:
                for clip in clips:
                    name = f'assets/{look}/{clip}.png'
                    if frames is None:
                        data = prior(name)
                    else:
                        data = (frames/name).read_bytes()
                        if sha256(data).hexdigest() != hashes[look][clip]:
                            raise ValueError('Mac frame changed before packaging '+name)
                    add('Resources/'+name, data)
                scene = stage(look, models)
                if approved and scene != prior(f'Stage/{look}.html'):
                    raise ValueError('Approved Mac scene changed: '+look)
                add(f'Resources/Stage/{look}.html', scene)
            themes = pointer_assets(pointers) if pointers is not None else embedded_pointers(prior)
            for name, data in themes:
                add(name, data)
            script = launcher()
            if approved and script != original('Snowberry.command'):
                raise ValueError('Approved Mac launcher changed')
            add('Snowberry.command', script)
            for name in ['Motion.swift','Snowberry.swift','Stage.swift']:
                data = (HERE/name).read_bytes()
                if approved and data != original(name):
                    raise ValueError('Approved Mac runtime changed: '+name)
                add(name, data)
            info = plistlib.loads((HERE/'Info.plist').read_bytes())
            info.update(CFBundleShortVersionString='3.7.0', CFBundleVersion='30700.2' if release else '30700.1')
            add('Info.plist', plistlib.dumps(info))
            for name, source in [('Snowberry-Guide.png','docs/guide-macOS.png'),
                                 ('LICENSE','LICENSE'), ('NOTICE.txt','art/NOTICE.txt')]:
                add(name, (ROOT/source).read_bytes())
            add('README.md', (HERE/'README.md').read_bytes() if release else readme(frames is not None))
            add('SHA256SUMS', ''.join(f'{v}  {k}\n' for k,v in sums.items()).encode())
        with ZipFile(path) as archive:
            if checked_prefix(archive) != root+'/' or len(archive.namelist()) != len(sums):
                raise ValueError('Unexpected Mac archive layout')
        if release and path.stat().st_size >= MAX_BYTES:
            raise ValueError('Mac release exceeds the 95 MiB budget')
        path.replace(out)
        print(out, len(sums)-1, 'checksums,', out.stat().st_size, 'bytes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--release', action='store_true', help='Build '+NAME+'.zip instead of a preview')
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--base', type=Path, help='Companion or Motion ZIP. Releases require the approved 3.7 preview.')
    source.add_argument('--pointers', type=Path, help='Strawberry pointer ZIP for a release built with --frames')
    parser.add_argument('--models', type=Path, required=True)
    parser.add_argument('--frames', type=Path,
                        help='Output of render_frames.py and render_icon.py. Omit with --base to keep its native artwork.')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    assemble(args.base, args.models, args.out, args.frames, release=args.release, pointers=args.pointers)
