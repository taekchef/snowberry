"""Portable tests for the Windows companion. Native tests are in companion_win_smoke.c."""
import importlib.util
from io import BytesIO
import os
from argparse import ArgumentParser
from pathlib import Path
from struct import pack, unpack_from
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'companion/windows'
spec = importlib.util.spec_from_file_location('companion_build', SOURCE/'build.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def resources(exe, pe):
    """Extract ID-based PE resources directly, without launching the app."""
    opt = pe + 24
    first = opt + unpack_from('<H', exe, pe+20)[0]
    count = unpack_from('<H', exe, pe+6)[0]
    sections = [unpack_from('<4I', exe, first+40*i+8) for i in range(count)]

    def file_offset(rva):
        for _, start, size, offset in sections:
            if start <= rva < start+size:
                return offset+rva-start
        raise AssertionError(f'Unknown resource address {rva}')

    base = file_offset(unpack_from('<I', exe, opt+112+8*2)[0])
    result = {}

    def visit(offset, parts):
        assert len(parts) < 3
        named, ids = unpack_from('<HH', exe, offset+12)
        assert not named
        for i in range(ids):
            key, child = unpack_from('<II', exe, offset+16+8*i)
            if child & 0x80000000:
                visit(base+(child & 0x7fffffff), (*parts, key))
            else:
                assert len(parts) == 2 and parts not in result
                rva, size = unpack_from('<II', exe, base+child)
                pos = file_offset(rva)
                result[parts] = memoryview(exe)[pos:pos+size]
                assert len(result[parts]) == size

    visit(base, ())
    return result


def compare_strips(data, states, build):
    import numpy as np
    from PIL import Image
    sys.path.insert(0, str(ROOT/'src'))
    worst = (0., '')
    peak = total = 0
    for costume, key in enumerate(builder.OUTFITS):
        for index, clip in enumerate(states):
            png = data[10, 1000+costume*len(states)+index]
            folder = build/key/clip['folder']/clip['id']
            with Image.open(BytesIO(png)) as image:
                decoded = np.array(image.convert('RGBA').convert('RGBa'), dtype=np.int16)
            for n in range(clip['frames']):
                file = folder/f'{n:03d}.png'
                with Image.open(file) as source:
                    reference = np.array(builder.sprite(source).convert('RGBa'), dtype=np.int16)
                samples = decoded[builder.EDGE*n:builder.EDGE*(n+1)]
                filled = reference[:, :, 3] > 0
                assert not samples[~filled].any(), f'Stray pixels outside the silhouette: {file}'
                error = np.abs(reference[filled]-samples[filled])
                mean = float(error.mean())
                assert mean <= 3.2, f'Unexpected image error {mean:.3f} in {file}'
                worst = max(worst, (mean, f'{key}/{clip["id"]}/{n:03d}'))
                peak = max(peak, int(error.max()))
                total += 1
        print(f'Compared every {key} frame with the original renders.', flush=True)
    print(f'{total} frames, worst visible RGBa mean error {worst[0]:.3f} at {worst[1]}, '
          f'peak channel error {peak}, all transparent backgrounds clean.')


def check_version(data):
    """Check both versions shown by Windows Explorer against the app manifest."""
    manifest = (SOURCE/'manifest.xml').read_bytes()
    assert bytes(data[24, 1]) == manifest
    identity = ElementTree.fromstring(manifest).find('{urn:schemas-microsoft-com:asm.v1}assemblyIdentity')
    version = identity.attrib['version']
    major, minor, patch, revision = map(int, version.split('.'))
    expected = (major << 16 | minor, patch << 16 | revision)
    info = bytes(data[16, 1])
    # VS_FIXEDFILEINFO starts on a DWORD boundary following the UTF-16 key.
    key = 'VS_VERSION_INFO\0'.encode('utf-16le')
    assert info[6:6+len(key)] == key
    start = (6+len(key)+3) & ~3
    fixed = unpack_from('<6I', info, start)
    assert fixed[0] == 0xFEEF04BD and fixed[2:4] == fixed[4:6] == expected
    assert info.count((version+'\0').encode('utf-16le')) == 2
    print('Windows manifest, file and product versions:', version)


def check_artwork(exe, pe, pointers, states, build):
    data = resources(exe, pe)
    check_version(data)
    count = len(builder.OUTFITS)
    assert count == 5
    faces = {3000+costume*len(states)+index for costume in range(count)
             for index, clip in enumerate(states) if clip['id'] in builder.EXPRESSION_FRAMES}
    assert len(faces) == 80
    assert {i for typ, i in data if typ == 14} == faces | {
        base+i for base in (101, 201) for i in range(count)}
    for rid in faces:
        group = data[14, rid]
        assert unpack_from('<HHH', group) == (0, 1, len(builder.EXPRESSION_SIZES))
        for i, side in enumerate(builder.EXPRESSION_SIZES):
            pos = 6 + i*14
            assert unpack_from('BB', group, pos) == (side, side)
            leaf = unpack_from('<H', group, pos+12)[0]
            icon = data[3, leaf]
            assert icon[:8] == b'\x89PNG\r\n\x1a\n'
            assert unpack_from('>II', icon, 16) == (side, side)
    assert {i for typ, i in data if typ == 10} == set(range(1000, 1000+count*len(states)))
    for costume in range(count):
        for index, clip in enumerate(states):
            png = data[10, 1000+costume*len(states)+index]
            assert png[:8] == b'\x89PNG\r\n\x1a\n'
            assert unpack_from('>II', png, 16) == (builder.EDGE, builder.EDGE*clip['frames'])
    expected = builder.pointer_files(pointers, states) if pointers else {}
    assert {i for typ, i in data if typ in (12, 21)} == set(expected)
    for rid, (name, original) in expected.items():
        if name.endswith('.ani'):
            assert data[21, rid] == original
            continue
        group = data[12, rid]
        assert unpack_from('<HHH', group) == unpack_from('<HHH', original) == (0, 2, 4)
        for n in range(4):
            slot = 6+16*n
            x, y, size, pos = unpack_from('<HHII', original, slot+4)
            leaf = unpack_from('<H', group, 6+14*n+12)[0]
            # RT_CURSOR stores hotspot coordinates in front of its DIB.
            assert data[1, leaf] == pack('<HH', x, y)+original[pos:pos+size], (name, n)
    print(f'Windows artwork: {count} outfits, {count*len(states)} strips, {len(faces)} expressions, '
          f'{len(expected)} embedded cursor resources.')
    if build:
        compare_strips(data, states, build)


def check_archive(path, pointers, states, build=None):
    assert path.stat().st_size <= 95 * (1 << 20), 'Companion package exceeds 95 MiB'
    prefix = 'Snowberry-Companion/'
    expected = {prefix+s for s in (builder.EXE, 'Readme.txt', 'LICENSE.txt', 'NOTICE.txt')}
    if pointers:
        expected.add(prefix+'Snowberry-Guide.png')
    with ZipFile(path) as archive:
        assert sorted(archive.namelist()) == sorted(expected)
        assert archive.testzip() is None
        for file, source in [('LICENSE.txt', ROOT/'LICENSE'), ('NOTICE.txt', ROOT/'art/NOTICE.txt')]:
            assert archive.read(prefix+file) == source.read_text('utf-8').replace('\n', '\r\n').encode('utf-8-sig')
        readme = archive.read(prefix+'Readme.txt')
        source = SOURCE/('Readme.txt' if pointers else 'Readme-follow.txt')
        assert readme == source.read_text('utf-8').replace('\n', '\r\n').encode('utf-8-sig')
        help_text = readme.decode('utf-8-sig')
        assert all(s in help_text for s in (builder.EXE, '全部提取', '换装', '退出雪美',
                                            '星星眼', '飞吻', '哈欠', '相对移动', '记住设置'))
        assert ('Snowberry-Guide.png' in help_text) == bool(pointers)
        assert ('草莓指针' in help_text) == bool(pointers)
        assert '来源可信' in help_text and 'SHA-256' in help_text
        assert '发布页' not in help_text and '://' not in help_text
        if pointers:
            guide = archive.read(prefix+'Snowberry-Guide.png')
            assert guide == (ROOT/'docs/guide-Windows.png').read_bytes()
            assert guide[:8] == b'\x89PNG\r\n\x1a\n'
            width, height = unpack_from('>II', guide, 16)
            assert min(width, height) >= 320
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
    check_artwork(binary, pe, pointers, states, build)
    for root in (ROOT, Path.cwd(), Path.home()):
        if len(str(root)) > 7:
            for encoding in ('utf-8', 'utf-16le'):
                assert str(root).encode(encoding) not in binary, 'Local path found in release'
    print(f'Companion: {len(expected)} files, x64 GUI, normal privileges and archive checks passed.')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--zip', type=Path, help='also check a built ZIP')
    parser.add_argument('--pointers', type=Path, help='expected tool directory if bundled')
    parser.add_argument('--build', type=Path, help='also compare each embedded frame with its source render')
    args = parser.parse_args()
    if (args.build or args.pointers) and not args.zip:
        parser.error('--build and --pointers require --zip')
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        states = builder.catalog()
        assert sum(s['folder'] == 'finished' for s in states) == 32
        assert sum(s['folder'] == 'reactions' for s in states) == 32
        emotes = {s['id'] for s in states if s.get('group') == '表情'}
        assert emotes == set(('shiver sneeze yawn stretch clap laugh surprise idea cry '
                              'pout sigh love sparkle sweep water snack').split())
        assert {'发抖', '星星眼', '飞吻', '哈欠'} <= {s['name'] for s in states if s['id'] in emotes}
        assert sum(s['frames'] for s in states) == 2536
        assert {s['id'] for s in states if not s.get('loop', True)} == (
            {'joy', 'shy', 'brake', 'land'} | emotes)
        builder.write_header(folder, states)
        target = folder/('motion.exe' if os.name == 'nt' else 'motion')
        subprocess.run([os.environ.get('CC', 'gcc' if os.name == 'nt' else 'cc'),
                        '-std=c11', '-Wall', '-Wextra', '-Wpedantic', '-Werror', '-O2',
                        '-I', str(folder), '-I', str(SOURCE),
                        str(ROOT/'tests/companion_win_logic.c'), '-lm', '-o', str(target)],
                       cwd=folder, check=True)
        subprocess.run([str(target)], cwd=folder, check=True)
    if args.zip:
        check_archive(args.zip, args.pointers, states, args.build)


if __name__ == '__main__':
    main()
