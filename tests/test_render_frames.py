"""Mac frame fallback regression checks. No graphics driver or browser required."""
import copy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'companion/macos'))
import render_frames as rf


def png(sheet):
    handle = BytesIO()
    sheet.save(handle, format='PNG')
    return handle.getvalue()


def valid(side=12):
    im = Image.new('RGBA', (rf.COLS*side, side))
    for i, color in enumerate(['#d24467', '#64cbc1', '#e7bc66']):
        im.paste(color, (side*i+2, 2, side*(i+1)-2, side-2))
    return im


class Fallback(unittest.TestCase):
    def test_sheet_checks(self):
        self.assertEqual(rf.inspect(png(valid()), 'wave', 3, 12)[1], 2)
        with self.assertRaisesRegex(ValueError, 'stray pixels'):
            rf.inspect(png(valid()), 'wave', 2, 12)
        with self.assertRaisesRegex(ValueError, 'blank frame'):
            rf.inspect(png(valid()), 'wave', 4, 12)
        with self.assertRaisesRegex(ValueError, 'expected one'):
            rf.inspect(png(valid()), 'wave', 3, 48)
        im = valid()
        im.putpixel((12, 6), (25, 1, 19, 1))
        with self.assertRaisesRegex(ValueError, 'clipped frame 1'):
            rf.inspect(png(im), 'wave', 3, 12)
        im = valid()
        im.paste(rf.tile(im,12,0), (12,0))
        im.paste(rf.tile(im,12,0), (24,0))
        with self.assertRaisesRegex(ValueError, 'frozen'):
            rf.inspect(png(im), 'wave', 3, 12)

    def test_resume_and_verify(self):
        index = copy.deepcopy(rf.manifest())
        names = ['run','inspect','arrow']
        index['clips'] = {key: dict(frames=3, icon=i, poster=i) for i,key in enumerate(names)}
        with patch.object(rf, 'manifest', return_value=index), TemporaryDirectory() as temp:
            root = Path(temp)
            mesh = root/'mesh.js'
            mesh.write_bytes(b'renderer')
            model = root/'daisy'/'Snowberry.glb'
            model.parent.mkdir()
            model.write_bytes(b'test model')
            out = root/'out'
            rf.write(out/'frames.json', rf.index_data())
            folder, record = rf.paths(out, 'daisy')
            settings = dict(pitch=None, samples=2)
            data = png(valid(rf.EDGE))
            for name in names:
                rf.write(folder/f'{name}.png', data)
            checks = dict(source=rf.signature(model, mesh), settings=settings,
                          sha256={name:sha256(data).hexdigest() for name in names})
            rf.write(record, json.dumps(checks).encode())
            with self.assertRaisesRegex(ValueError,'incomplete'):
                rf.verify(out,root,mesh,['daisy'])
            rf.bake(None, out, root, mesh, 'daisy', names, settings)
            hashes = rf.verify(out, root, mesh, ['daisy'])
            self.assertEqual(set(hashes['daisy']), set(names)|{'menu'})
            path = folder/'arrow.png'
            path.write_bytes(b'bad')
            with self.assertRaisesRegex(ValueError,'checksum mismatch'):
                rf.verify(out,root,mesh,['daisy'])
            path.write_bytes(data)
            model.write_bytes(b'different model')
            with self.assertRaisesRegex(ValueError,'sources changed'):
                rf.verify(out,root,mesh,['daisy'])


if __name__ == '__main__':
    unittest.main()
