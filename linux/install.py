"""Install selected Xcursor folders for the current user. No desktop settings are changed."""
import argparse
import os
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parent


def packaged_names():
    names = (ROOT/'themes.txt').read_text(encoding='ascii').splitlines()
    if (not names or len(names) != len(set(names))
            or any(not re.fullmatch(r'Snowberry-[A-Za-z][A-Za-z0-9_-]{0,23}(?:-Still)?', n) for n in names)):
        raise ValueError('主题清单损坏，请重新解压下载包。')
    return names


def install(names):
    if os.geteuid() == 0:
        raise ValueError('请用普通桌面用户运行，无需 sudo。')
    home = Path.home()
    if not home.is_absolute():
        raise ValueError('请先将 HOME 设为主目录的绝对路径。')
    data = Path(os.environ.get('XDG_DATA_HOME', ''))
    icons = (data if data.is_absolute() else home/'.local/share')/'icons'
    legacy = home/'.icons'
    folders = [icons]
    if legacy.resolve() != icons.resolve():
        folders.append(legacy)

    # Preflight every selection before creating the first directory.
    for name in names:
        source = ROOT/name
        cursor = source/'cursors'
        if source.is_symlink() or cursor.is_symlink() or not (source/'index.theme').is_file():
            raise ValueError(f'缺少主题文件，请重新解压下载包。{source}')
        if not (cursor/'left_ptr').is_file() or not (cursor/'pointer').is_file():
            raise ValueError(f'缺少指针链接。请在 Linux 用 tar -xzf 重新解压。{source}')
        for file in cursor.iterdir():
            if file.is_symlink() and (not file.is_file() or file.resolve().parent != cursor):
                raise ValueError(f'指针链接损坏或指向了其他目录。{file}')
        for folder in folders:
            target = folder/name
            if os.path.lexists(target):
                raise FileExistsError(f'已有同名文件或目录，请先备份或移走。{target}')

    for folder in folders:
        folder.mkdir(parents=True, exist_ok=True)
    for name in names:
        dest = icons/name
        shutil.copytree(ROOT/name, dest, symlinks=True)
        # Some libXcursor builds only search ~/.icons for per-user themes.
        if len(folders) > 1:
            (legacy/name).symlink_to(dest, target_is_directory=True)
        print(f'已安装 {dest}')
    print('请在桌面系统设置里选择 Snowberry 主题，建议先试 48 px。')


if __name__ == '__main__':
    try:
        themes = packaged_names()
    except (ValueError, OSError) as error:
        sys.exit(str(error))
    parser = argparse.ArgumentParser(description=__doc__, epilog='可选主题  ' + ', '.join(themes))
    parser.add_argument('names', metavar='THEME', nargs='*', help='留空安装全部，也可填写一个或多个主题目录名')
    args = parser.parse_args()
    if set(args.names) - set(themes):
        parser.error('请选择下载包内的主题文件夹名称。')
    try:
        install(list(dict.fromkeys(args.names or themes)))
    except (ValueError, OSError) as error:
        sys.exit(str(error))
