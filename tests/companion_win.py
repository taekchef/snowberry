"""Portable tests for the Windows companion. Native tests are in companion_win_smoke.c."""
import importlib.util
import os
from argparse import ArgumentParser
from pathlib import Path
from struct import unpack_from
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'companion/windows'
spec = importlib.util.spec_from_file_location('companion_build', SOURCE/'build.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def check_archive(path, pointers, states):
    assert path.stat().st_size <= 95 * (1 << 20), 'Companion package exceeds 95 MiB'
    prefix = 'Snowberry-Companion/'
    expected = {prefix+s for s in (builder.EXE, 'Readme.txt', 'LICENSE.txt', 'NOTICE.txt')}
    optional = builder.pointer_files(pointers, states) if pointers else []
    expected.update(prefix+name for name, _ in optional)
    with ZipFile(path) as archive:
        assert sorted(archive.namelist()) == sorted(expected)
        assert archive.testzip() is None
        for name, data in optional:
            assert archive.read(prefix+name) == data
        binary = archive.read(prefix+builder.EXE)
    assert binary[:2] == b'MZ'
    pe, = unpack_from('<I', binary, 0x3c)
    assert binary[pe:pe+4] == b'PE\0\0'
    machine, _, timestamp = unpack_from('<HHI', binary, pe+4)
    assert machine == 0x8664 and timestamp == 0
    opt = pe + 24
    assert unpack_from('<H', binary, opt)[0] == 0x20b  # PE32+
    assert unpack_from('<H', binary, opt+68)[0] == 2  # Windows GUI
    assert unpack_from('<II', binary, opt+112+8*6) == (0, 0)  # no debug directory
    assert b'level="asInvoker" uiAccess="false"' in binary
    assert b'PerMonitorV2' in binary
    for root in (ROOT, Path.cwd(), Path.home()):
        if len(str(root)) > 7:
            for encoding in ('utf-8', 'utf-16le'):
                assert str(root).encode(encoding) not in binary, 'Local path found in release'
    print(f'Companion: {len(expected)} files, x64 GUI, normal privileges and archive checks passed.')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--zip', type=Path, help='also check a built ZIP')
    parser.add_argument('--pointers', type=Path, help='expected tool directory if bundled')
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        states = builder.catalog()
        assert sum(s['folder'] == 'finished' for s in states) == 32
        assert sum(s['folder'] == 'reactions' for s in states) == 16
        assert {s['id'] for s in states if not s.get('loop', True)} == {'joy', 'shy', 'brake', 'land'}
        builder.write_header(folder, states)
        target = folder/('motion.exe' if os.name == 'nt' else 'motion')
        subprocess.run([os.environ.get('CC', 'gcc' if os.name == 'nt' else 'cc'),
                        '-std=c11', '-Wall', '-Wextra', '-Wpedantic', '-Werror', '-O2',
                        '-I', str(folder), '-I', str(SOURCE),
                        str(ROOT/'tests/companion_win_logic.c'), '-lm', '-o', str(target)],
                       cwd=folder, check=True)
        subprocess.run([str(target)], cwd=folder, check=True)
    if args.zip:
        check_archive(args.zip, args.pointers, states)


if __name__ == '__main__':
    main()
