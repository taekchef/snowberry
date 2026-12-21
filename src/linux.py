"""Build native Xcursor themes from the same pixels used in the Windows pack."""
import argparse
from gzip import GzipFile
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from struct import pack
import tarfile
from tempfile import TemporaryDirectory

import numpy as np

from ani import load
from theme import FPS, LABELS, ROOT, SIZES, STATES, points

FOLDER = 'Snowberry-Linux'
THEMES = {key: (key.title(), name) for key, name in LABELS.items()}
IMAGE = 0xfffd0002

# The primary file is always the internal state ID. Each link goes directly
# to a file in the same directory, including the old X11 bitmap hash names.
# Also cover all 36 names in Wayland cursor-shape-v1, version 2.
ALIASES = {
    'arrow': 'default left_ptr top_left_arrow center_ptr right_ptr X_cursor x-cursor wayland-cursor',
    'link': 'pointer pointing_hand hand1 hand2 9d800788f1b08800ae810202380a0822 e29285e634086352946a0e7090d73106',
    'text': 'xterm ibeam',
    'precision': 'crosshair cross tcross cross_reverse diamond_cross',
    'move': ('dnd-move fleur all-resize size_all 4498f0e0c1937ffe01fd06f973665830 '
             '9081237383d90e509aa00f00170e968f fcf21c00b30f7e3f83fe0dfd12e71cff'),
    'wait': 'watch',
    'unavailable': 'not-allowed forbidden crossed_circle circle 03b6e0fcb3499374a867c041f52298f0',
    'help': ('question_arrow left_ptr_help whats_this dnd-ask '
             '5c6cd98b3f3ebcb1f9c7f1c204630408 d9ce0ab605698f320427677b458ad60b'),
    'ew': ('ew-resize w-resize e-resize left_side right_side size_hor size-hor '
           'h_double_arrow sb_h_double_arrow sb_left_arrow sb_right_arrow left-arrow right-arrow'),
    'ns': ('ns-resize n-resize s-resize top_side bottom_side size_ver size-ver '
           'v_double_arrow sb_v_double_arrow sb_up_arrow sb_down_arrow down-arrow 00008160000006810000408080010102'),
    'nwse': ('nwse-resize nw-resize se-resize top_left_corner bottom_right_corner '
             'size_fdiag size-fdiag bd_double_arrow'),
    'nesw': ('nesw-resize ne-resize sw-resize top_right_corner bottom_left_corner '
             'size_bdiag size-bdiag fd_double_arrow'),
    'grab': 'openhand open_hand',
    'grabbing': 'closedhand closed_hand',
    'progress': ('left_ptr_watch half-busy 00000000000000020006000e7e9ffc3f '
                 '08e8e1c95fe2fc01f976f1e063a24ccd 3ecb610c1bf2410f44200f48c40d3599'),
    'pen': 'pencil draft',
    'alternate': 'up-arrow based_arrow_up',
    'location': 'pin',
    'copy': ('dnd-copy 1081e37283d90000800003c07f3ef6bf 6407b0e94181790501fd1e167b474872 '
             'b66166c04f8c3109214a4fbd64a50fc8'),
    'alias': ('dnd-link 3085a0e285430894940527032f8b26df 640fb0e74195791501fd1ed57b41487f '
              'a2a266d0498c3104214a47bd64ab0fc8'),
    'context': 'context-menu',
    'cell': 'plus',
    'col': 'col-resize split_h',
    'row': 'row-resize split_v',
    'scroll': 'all-scroll',
    'no-drop': 'dnd-no-drop dnd-none',
    'picker': 'color-picker eyedropper',
    'erase': 'eraser',
}


def xcursor(sizes, *, pointer_only=False):
    """Encode one cursor, in nominal-size order then in playback order."""
    if not sizes:
        raise ValueError('At least one cursor size is required')
    # The tool-only Windows theme repeats still icons for ANI compatibility.
    # Xcursor can use a single image, so clients need no redraw timer. Check
    # every size before changing the timeline, never a character animation.
    if pointer_only and all(ms > 0 and len(frames) == 2 and np.array_equal(frames[0], frames[1])
                            for frames, _, ms in sizes.values()):
        sizes = {n: (frames[:1], xy, 0) for n, (frames, xy, _) in sizes.items()}
    count = sum(len(frames) for frames, _, _ in sizes.values())
    toc = bytearray(pack('<4sIII', b'Xcur', 16, 0x10000, count))
    offset = 16 + count*12
    body = bytearray()
    for n, (frames, (x, y), delay) in sorted(sizes.items()):
        if not 1 <= n <= 0x7fff or frames.dtype != np.uint8 or frames.shape[1:] != (n, n, 4):
            raise ValueError('Expected square RGBA8 frames')
        if not len(frames) or not (0 <= x < n and 0 <= y < n) or delay < (1 if len(frames) > 1 else 0):
            raise ValueError('Invalid cursor frames, hotspot or delay')
        # Xcursor packs premultiplied ARGB as little-endian CARD32. Keep
        # 16 bits for the products, and round rather than truncate edges.
        bgra = np.empty_like(frames)
        bgra[..., :3] = (frames[..., 2::-1].astype(np.uint16) * frames[..., 3:] + 127)//255
        bgra[..., 3] = frames[..., 3]
        header = pack('<9I', 36, IMAGE, n, 1, n, n, x, y, delay)
        for pixels in bgra:
            toc.extend(pack('<3I', IMAGE, n, offset + len(body)))
            body.extend(header)
            body.extend(pixels.tobytes())
    return bytes(toc + body)


def cursor_files(base, animated, custom=False):
    catalog = json.loads((base/'catalog.json').read_text('utf-8'))
    roles = {state['id']: state for state in catalog['states']}
    if (set(roles) != {s['id'] for s in STATES} or len(catalog['states']) != len(STATES)
            or sorted(catalog['sizes']) != list(SIZES) or catalog['fps'] <= 0):
        raise ValueError(f'{base} needs a complete catalog with all states and sizes')
    delay = round(1000/catalog['fps'])
    if not custom and catalog['fps'] != FPS:
        raise ValueError('Unexpected Snowberry frame rate')
    for state in STATES:
        key = state['id']
        role = roles[key]
        path = base / ('animated/' + key + '.ani' if animated else 'static/' + key + '.cur')
        sizes = load(path)
        expected = {n: tuple(role['hotspots'][str(n)]) for n in SIZES}
        if not custom and (expected != points(key) or role['frames'] != state['frames']):
            raise ValueError(f'Catalog and Snowberry settings disagree for {key}')
        if set(sizes) != set(SIZES):
            raise ValueError(f'{path} has missing or unexpected sizes')
        for n, (frames, xy, ms) in sizes.items():
            if len(frames) != (role['frames'] if animated else 1) or xy != expected[n]:
                raise ValueError(f'Wrong frame count or hotspot in {path} at {n}px')
            if ms != (delay if animated else 0):
                raise ValueError(f'Wrong frame duration in {path}')
        yield key, xcursor(sizes, pointer_only=custom and animated and catalog.get('variant') == 'pointer')


def custom_readme(label, prefix, pointer):
    if pointer:
        intro = ('这套草莓工具图标可单独使用，也适合搭配独立跟随程序。'
                 '「等待」和「后台运行」有动画，其他 30 种状态各保留一帧，避免重复播放相同图案。')
    else:
        intro = '动画帧、播放速度与点击位置由源主题决定。'
    return f"""# Snowberry · {label}

{intro}

Linux Xcursor 主题。动态款为 `Snowberry-{label}`，静态款为 `Snowberry-{label}-Still`。每款包含 32 个状态，提供 32、48、64 和 96 px 四档。

1. 请在 Linux 用 `tar -xzf` 解压下载包，保留指针的相对符号链接。进入解压出的 `{prefix}` 文件夹。
2. 用普通用户运行 `python3 install.py`。只装动态款时运行 `python3 install.py Snowberry-{label}`。脚本只安装到当前用户目录，遇到同名主题会停止。
3. 在 KDE 系统设置的「光标」或 GNOME 优化工具的「外观」里选择对应主题和尺寸。GNOME 也可以用 `gsettings set org.gnome.desktop.interface cursor-theme 'Snowberry-{label}'`。

可选手动安装，把所选主题文件夹复制到 `~/.local/share/icons/`，并根据需要在 `~/.icons/` 建立指向它的链接。已设置 `XDG_DATA_HOME` 时，请使用该目录下的 `icons/`。

主题支持 X11 和使用 Xcursor 的 Wayland 客户端。状态由桌面和应用选择，部分程序只显示首帧或使用自带光标。主题不会读取移动速度或按键。卸载时先换回其他主题，再移除用户图标目录的同名文件夹和 `~/.icons/` 下对应的链接。

许可与素材说明见包内的 `LICENSE` 与 `NOTICE.txt`。
""".encode('utf-8')


def write_pack(archive, sources, custom, notice):
    """Create an unprivileged, deterministic tar stream, including relative aliases."""
    if custom:
        source, label, _ = sources[0]
        pointer = json.loads((source/'catalog.json').read_text('utf-8')).get('variant') == 'pointer'
        prefix = 'Snowberry-Pointers-Linux' if pointer else f'Snowberry-{label}-Linux'
        readme = custom_readme(label, prefix, pointer)
    else:
        prefix = FOLDER
        readme = (ROOT/'docs/LINUX.md').read_bytes()
    members = set()
    checksums = []

    def add(name, data=None, *, target=None):
        if name in members or '..' in name.split('/') or name.startswith('/'):
            raise ValueError(f'Invalid or duplicate archive entry {name!r}')
        members.add(name)
        item = tarfile.TarInfo(f'{prefix}/{name}')
        if target is not None:
            if '/' in target or target in ('', '.', '..'):
                raise ValueError('A cursor alias must name its sibling file')
            item.type = tarfile.SYMTYPE
            item.linkname = target
            item.mode = 0o777
            archive.addfile(item)
        elif data is None:
            item.type = tarfile.DIRTYPE
            item.mode = 0o755
            archive.addfile(item)
        else:
            checksums.append(f'{sha256(data).hexdigest()}  {name}\n')
            item.size = len(data)
            archive.addfile(item, BytesIO(data))

    add('')
    add('README.md', readme)
    add('NOTICE.txt', notice)
    add('LICENSE', (ROOT/'LICENSE').read_bytes())
    add('install.py', (ROOT/'linux/install.py').read_bytes())
    names = [f'Snowberry-{label}{suffix}' for _, label, _ in sources for suffix in ('', '-Still')]
    add('themes.txt', ''.join(name + '\n' for name in names).encode('ascii'))
    for folder, label, chinese in sources:
        for animated in (True, False):
            theme = 'Snowberry-' + label + ('' if animated else '-Still')
            name = 'Snowberry ' + label + ('' if animated else ' (Still)')
            local = (f'Snowberry {label}' if custom else f'雪美 · {chinese}') + (' 动态' if animated else ' 静态')
            add(theme)
            add(f'{theme}/index.theme', (
                f'[Icon Theme]\nName={name}\nName[zh_CN]={local}\n'
                'Comment=Snowberry · 32, 48, 64, 96 px\nInherits=Adwaita\n'
            ).encode('utf-8'))
            directory = f'{theme}/cursors'
            add(directory)
            for key, data in cursor_files(folder, animated, custom=custom):
                add(f'{directory}/{key}', data)
                for alias in ALIASES.get(key, '').split():
                    add(f'{directory}/{alias}', target=key)
            print('Packed', theme, flush=True)
    add('SHA256SUMS', ''.join(checksums).encode('ascii'))


def package(build, out, *, windows=None, name='Custom', notice=None):
    if windows is not None:
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,23}', name):
            raise ValueError('Choose a simple ASCII theme name, up to 24 characters')
        sources = [(windows, name, name)]
        default_notice = 'MIT 许可只适用于源代码，不涵盖图形、模型或动画。自备素材保留其各自适用的许可和权利声明。\n'.encode('utf-8')
    else:
        sources = [(build/outfit/'windows', label, cn) for outfit, (label, cn) in THEMES.items()]
        default_notice = (ROOT/'art/NOTICE.txt').read_bytes()
    contents = notice.read_bytes() if notice else default_notice
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as temp:
        path = Path(temp)/'themes.tar.gz'
        with path.open('wb') as raw, GzipFile(filename='', fileobj=raw, mode='wb', mtime=0, compresslevel=8) as stream:
            with tarfile.open(fileobj=stream, mode='w|', format=tarfile.USTAR_FORMAT) as archive:
                write_pack(archive, sources, windows is not None, contents)
        path.replace(out)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument('--build', type=Path, default=ROOT/'build')
    inputs.add_argument('--windows', type=Path, help='One full exported folder, with catalog.json, animated and static')
    parser.add_argument('--name', default='Custom', help='ASCII theme label for --windows')
    parser.add_argument('--notice', type=Path, help='Include a custom UTF-8 rights notice')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    if not args.out:
        filename = f'Snowberry-{args.name}-Linux.tar.gz' if args.windows else 'Snowberry-Linux.tar.gz'
        args.out = ROOT/'dist'/filename
    package(args.build, args.out, windows=args.windows, name=args.name, notice=args.notice)
    print(args.out, args.out.stat().st_size, 'bytes')
