"""Exercise preview and public Mac ZIPs with tiny models, without WebKit."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
import plistlib
import struct
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'companion/macos'))
import live_build as live
import render_frames as frames
import render_icon as icons


def model(index):
    data = bytes([index])*24
    doc = b'{}  '
    return (struct.pack('<4sIII4s', b'glTF', 2, 28+len(doc)+len(data), len(doc), b'JSON')
            + doc + struct.pack('<I4s', len(data), b'BIN\0') + data)


class MacPreview(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.base, self.out = root/'base.zip', root/'preview.zip'
        self.art, self.models = root/'frames', root/'models'
        index = live.manifest()
        self.clips = ['run', 'inspect', 'arrow']
        index['clips'] = {key:dict(frames=3, icon=i, poster=i) for i,key in enumerate(self.clips)}
        for module in (live, frames):
            patched = patch.object(module, 'manifest', return_value=index)
            patched.start()
            self.addCleanup(patched.stop)
        self.files = {'Resources/frames.json': json.dumps(index).encode(),
                      'Resources/Snowberry.icns': b'old app icon', 'README.md': b'old guide'}
        for i,look in enumerate(live.OUTFITS):
            frames.write(self.models/look/'Snowberry.glb', model(i))
            for clip in [*self.clips, 'menu']:
                self.files[f'Resources/assets/{look}/{clip}.png'] = b'old sheet'
        for mac, label in [('macOS-15-and-earlier','classic'), ('macOS-26-and-later','tahoe')]:
            for style in ('Animated', 'Static'):
                for pt in (32, 48):
                    identifier = f'io.github.taekchef.snowberry.strawberry.{style.lower()}.{label}.p{pt}'
                    name = f'Resources/Pointers/{mac}/{style}/Strawberry-{pt}pt.cape'
                    self.files[name] = plistlib.dumps(dict(Identifier=identifier))

    def package(self, prefix, fault=None):
        files = self.files.copy()
        if prefix == live.PREVIEW:
            files['Resources/Stage/berry.html'] = b'old stage'
        sums = [f'{sha256(data).hexdigest()}  {name}\n' for name,data in files.items()]
        if fault == 'bad hash':
            files['README.md'] = b'tampered'
        elif fault == 'missing':
            sums.pop()
        elif fault == 'duplicate':
            sums.append(sums[0])
        with ZipFile(self.base, 'w') as base:
            for name,data in files.items():
                base.writestr(prefix+'/'+name, data)
            base.writestr(prefix+'/SHA256SUMS', ''.join(sums))

    def make_art(self):
        frames.write(self.art/'frames.json', frames.index_data())
        side = frames.EDGE
        sheet = Image.new('RGBA', (frames.COLS*side, side))
        for i,color in enumerate(['#d24467', '#64cbc1', '#e7bc66']):
            sheet.paste(color, (side*i+12, 12, side*(i+1)-12, side-12))
        png = BytesIO()
        sheet.save(png, format='PNG')
        for look in live.OUTFITS:
            folder, record = frames.paths(self.art, look)
            digest = sha256(png.getvalue()).hexdigest()
            source = frames.signature(self.models/look/'Snowberry.glb', frames.MESH)
            settings = dict(pitch=None, samples=2)
            for name in self.clips:
                frames.write(folder/f'{name}.png', png.getvalue())
            meta = dict(source=source, settings=settings, sha256=dict.fromkeys(self.clips, digest))
            frames.write(record, json.dumps(meta).encode())
            with redirect_stdout(StringIO()):
                frames.bake(None, self.art, self.models, frames.MESH, look, self.clips, settings)
        icon = BytesIO()
        frames.tile(sheet, side, 0).save(icon, format='PNG')
        data = icons.icon(icon)
        frames.write(self.art/'Snowberry.icns', data)
        checks = dict(source=icons.sources(self.models, frames.MESH, 'berry'),
                      sha256=sha256(data).hexdigest())
        frames.write(self.art/'checks/icns.json', json.dumps(checks).encode())

    def test_both_bases_with_and_without_frames(self):
        self.make_art()
        for prefix in live.NAME, live.PREVIEW:
            self.package(prefix)
            for art in None, self.art:
                with self.subTest(prefix=prefix, frames=bool(art)), redirect_stdout(StringIO()):
                    live.assemble(self.base, self.models, self.out, art)
                    with ZipFile(self.out) as result:
                        root = live.checked_prefix(result)
                        self.assertEqual(root, live.PREVIEW+'/')
                        info = plistlib.loads(result.read(root+'Info.plist'))
                        self.assertEqual(info['CFBundleShortVersionString'], '3.7.0')
                        self.assertEqual(info['CFBundleVersion'], '30700.1')
                        command = result.getinfo(root+'Snowberry.command')
                        self.assertTrue((command.external_attr >> 16) & 0o111)
                        self.assertIn(b'-D SNOWBERRY_LIVE', result.read(command))
                        version = '3.7' if art else '3.2'
                        self.assertIn(version+' 的逐帧动画', result.read(root+'README.md').decode())
                        for look in live.OUTFITS:
                            self.assertIn(b'window.Snowberry=', result.read(root+f'Resources/Stage/{look}.html'))
                        for name,old in self.files.items():
                            if not name.startswith('Resources/'):
                                continue
                            expected = old
                            if art and not name.endswith('.cape'):
                                expected = (art/name.split('/', 1)[1]).read_bytes()
                                self.assertNotEqual(expected, old)
                            self.assertEqual(result.read(root+name), expected, name)

    def pointers(self):
        path = self.base.with_name('Snowberry-Pointers-macOS.zip')
        with ZipFile(path, 'w') as archive:
            sums = []
            for key, blob in self.files.items():
                if key.endswith('.cape'):
                    name = key.removeprefix('Resources/Pointers/')
                    archive.writestr('Snowberry-macOS/'+name, blob)
                    sums.append(f'{sha256(blob).hexdigest()}  {name}\n')
            archive.writestr('Snowberry-macOS/SHA256SUMS.txt', ''.join(sums))
        return path

    def test_release_routes_agree_and_unapproved_inputs_are_rejected(self):
        self.package(live.NAME)
        self.make_art()
        public = self.base.with_name(live.NAME+'.zip')
        themes = self.pointers()
        with redirect_stdout(StringIO()):
            live.assemble(self.base, self.models, self.out, self.art)
            with self.assertRaisesRegex(ValueError, 'approved'):
                live.assemble(self.out, self.models, public, release=True)
            self.assertFalse(public.exists())
            digest = sha256(self.out.read_bytes()).hexdigest()
            with patch.object(live, 'APPROVED_SHA256', digest):
                live.assemble(self.out, self.models, public, release=True)
                promoted = public.read_bytes()
                with ZipFile(self.out) as src, ZipFile(public) as dst:
                    base, root = live.checked_prefix(src), live.checked_prefix(dst)
                    self.assertEqual(root, live.NAME+'/')
                    info = plistlib.loads(dst.read(root+'Info.plist'))
                    self.assertEqual(info['CFBundleShortVersionString'], '3.7.0')
                    self.assertEqual(info['CFBundleVersion'], '30700.2')
                    guide = dst.read(root+'README.md').decode()
                    self.assertNotIn('试用', guide)
                    self.assertNotIn('本地', guide)
                    self.assertIn('未经签名或公证', guide)
                    self.assertIn('实时 3D', guide)
                    for name in src.namelist():
                        relative = name.removeprefix(base)
                        if relative not in ('README.md', 'Info.plist', 'SHA256SUMS'):
                            self.assertEqual(src.read(name), dst.read(root+relative), relative)
                glb = self.models/'berry'/'Snowberry.glb'
                original = glb.read_bytes()
                glb.write_bytes(model(99))
                with self.assertRaisesRegex(ValueError, 'scene changed'):
                    live.assemble(self.out, self.models, public, release=True)
                self.assertEqual(public.read_bytes(), promoted)
                glb.write_bytes(original)
            live.assemble(None, self.models, public, self.art, release=True, pointers=themes)
        self.assertEqual(public.read_bytes(), promoted)

    def test_release_requires_matching_inputs_and_public_name(self):
        public = self.base.with_name(live.NAME+'.zip')
        with self.assertRaisesRegex(ValueError, 'filename'):
            live.assemble(self.base, self.models, self.out, release=True)
        with self.assertRaisesRegex(ValueError, 'frames'):
            live.assemble(None, self.models, public, release=True, pointers=self.pointers())
        with self.assertRaisesRegex(ValueError, 'frames'):
            live.assemble(self.base, self.models, public, self.art, release=True)
        with self.assertRaisesRegex(ValueError, 'Previews require'):
            live.assemble(None, self.models, self.out, self.art, pointers=self.pointers())
        self.assertFalse(public.exists())

    def test_bad_checksums_leave_previous_output_intact(self):
        self.out.write_bytes(b'prior output')
        for fault in ('bad hash', 'missing', 'duplicate'):
            with self.subTest(fault=fault):
                self.package(live.PREVIEW, fault)
                with self.assertRaisesRegex(ValueError, '(?i)checksum'):
                    live.assemble(self.base, self.models, self.out)
                self.assertEqual(self.out.read_bytes(), b'prior output')
        with self.assertRaisesRegex(ValueError, 'original'):
            live.assemble(self.base, self.models, self.base)

    def test_damaged_refresh_never_silently_uses_old_assets(self):
        self.package(live.NAME)
        self.make_art()
        with redirect_stdout(StringIO()):
            for item in ('assets/daisy/run.png', 'assets/berry/menu.png', 'Snowberry.icns', 'frames.json'):
                with self.subTest(path=item):
                    path = self.art/item
                    data = path.read_bytes()
                    path.write_bytes(data+b'!')
                    with self.assertRaisesRegex(ValueError, 'checksum|icon|catalog'):
                        live.assemble(self.base, self.models, self.out, self.art)
                    self.assertFalse(self.out.exists())
                    path.write_bytes(data)


if __name__ == '__main__':
    unittest.main()
