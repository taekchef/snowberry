"""Read only the bundled Xcursor theme. No GTK, X server or archive scripts needed."""
from argparse import ArgumentParser
from contextlib import contextmanager
import os
from pathlib import Path
import re
import shutil
import sys
import tarfile
from tempfile import TemporaryDirectory

if __package__:
    from .motion import POINTER_ROLES
else:
    from motion import POINTER_ROLES

POINTERS = 'Snowberry-Pointers-Linux.tar.gz'
THEME = 'Snowberry-Strawberry'
PREFIX = 'Snowberry-Pointers-Linux/'+THEME+'/'
BAD_PACK = '指针文件不完整，请重新解压。'
VERSION = '3.7.0'


def theme_id(outfit=None):
    if outfit is None:
        return THEME
    if not re.fullmatch('[a-z]{1,24}', outfit):
        raise ValueError('装扮名称无效。')
    # A new character can be installed alongside the previous one. The plain
    # strawberry pointer keeps its original, version-independent name.
    return f'Snowberry-{outfit.title()}-Mini-{VERSION}'


def character_theme(name, outfits):
    """Recognise original, static and versioned companion themes on X11."""
    if not name:
        return False
    base = re.sub(r'-Mini-[0-9]+\.[0-9]+\.[0-9]+$', '-Mini', name)
    return any(base == 'Snowberry-'+outfit.title()+suffix
               for outfit in outfits for suffix in ('', '-Mini', '-Still'))


def theme_label(outfit, label=None):
    return f'Snowberry · {label or outfit.title()} {VERSION}' if outfit else 'Snowberry Strawberry'


def theme_path(root, outfit=None):
    if outfit is None:
        return root/POINTERS
    return root/'assets'/outfit/(theme_id(outfit)+'.tar.xz')


def read_theme(archive, expected=None, outfit=None):
    """Accept only the known cursor images and their sibling aliases."""
    header, images, aliases = None, {}, {}
    prefix = PREFIX if outfit is None else theme_id(outfit)+'/'
    source = {'fileobj': archive} if hasattr(archive, 'read') else {'name': archive}
    try:
        with tarfile.open(mode='r:*', **source) as bundle:
            for item in bundle:
                if not item.name.startswith(prefix):
                    continue
                name = item.name[len(prefix):]
                if name == 'cursors' and item.isdir():
                    continue
                if name == 'index.theme' and item.isfile() and 0 < item.size <= 4096:
                    header = bundle.extractfile(item).read()
                    continue
                match = re.fullmatch(r'cursors/([a-zA-Z0-9_-]{1,64})', name)
                if not match or match.group(1) in aliases:
                    raise ValueError(BAD_PACK)
                key = match.group(1)
                if item.issym() and key not in POINTER_ROLES and item.linkname in POINTER_ROLES:
                    aliases[key] = item.linkname
                elif key in POINTER_ROLES and item.isfile() and 0 < item.size <= 5_000_000:
                    data = bundle.extractfile(item).read()
                    if not data.startswith(b'Xcur'):
                        raise ValueError(BAD_PACK)
                    images[key], aliases[key] = data, key
                else:
                    raise ValueError(BAD_PACK)
    except (tarfile.TarError, EOFError) as exc:
        raise ValueError(BAD_PACK) from exc
    if (not header or not header.startswith(b'[Icon Theme]') or set(images) != set(POINTER_ROLES)
            or not all(aliases.get(k) == v for k, v in [('left_ptr', 'arrow'), ('pointer', 'link'),
                                                       ('xterm', 'text')])
            or (expected is not None and expected != aliases)):
        raise ValueError(BAD_PACK)
    return header, images, aliases


@contextmanager
def theme_files(archive, expected=None, outfit=None):
    """Never extract scripts or trust paths and symlinks supplied by a tar."""
    header, images, aliases = read_theme(archive, expected, outfit)
    with TemporaryDirectory(prefix='snowberry-') as temp:
        root = Path(temp)/theme_id(outfit)
        cursors = root/'cursors'
        cursors.mkdir(parents=True)
        (root/'index.theme').write_bytes(header)
        for key, data in images.items():
            (cursors/key).write_bytes(data)
        if expected is None:  # Only the standalone theme needs alias links.
            for alias, key in aliases.items():
                if alias != key:
                    (cursors/alias).symlink_to(key)
        yield root


def install(archive, outfit=None):
    """Explicit user action for Wayland or X11 without live theme switching."""
    if os.geteuid() == 0:
        raise ValueError('请用普通桌面用户运行，无需 sudo。')
    home = Path.home()
    if not home.is_absolute():
        raise ValueError('请将 HOME 设为主目录的绝对路径。')
    data = Path(os.environ.get('XDG_DATA_HOME', ''))
    icons = (data if data.is_absolute() else home/'.local/share')/'icons'
    dest = icons/theme_id(outfit)
    legacy = home/'.icons'
    link = legacy/dest.name if legacy.resolve() != icons.resolve() else None
    # Never replace a user's theme, directory or dangling symlink.
    for path in (dest, link):
        if path and os.path.lexists(path):
            raise FileExistsError(f'已存在同名项目，已保留。{path}')
    with theme_files(archive, outfit=outfit) as source:
        icons.mkdir(parents=True, exist_ok=True)
        if link:
            legacy.mkdir(exist_ok=True)
        shutil.copytree(source, dest, symlinks=True)
        if link:
            link.symlink_to(dest, target_is_directory=True)
    return dest


def next_step(outfit=None, label=None):
    name = theme_label(outfit, label)
    desktops = os.environ.get('XDG_CURRENT_DESKTOP', '').upper().split(':')
    if 'KDE' in desktops:
        return f'到「系统设置 → 光标」选「{name}」。'
    if 'GNOME' in desktops:
        return f'到「优化 → 外观 → 光标」选「{name}」。'
    return f'在系统的光标设置里选「{name}」。'


def install_cli(root, outfit=None):
    try:
        print('已安装', install(theme_path(root, outfit), outfit))
        print(next_step(outfit))
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    parser = ArgumentParser(description='只为当前用户安装 Xcursor 主题')
    parser.add_argument('--version', action='version', version='Snowberry '+VERSION)
    parser.add_argument('--install-pointer', action='store_true', required=True)
    parser.add_argument('--outfit', help='指定雪美的装扮，留空仅安装草莓图标')
    args = parser.parse_args()
    raise SystemExit(install_cli(Path(__file__).resolve().parent, args.outfit))
