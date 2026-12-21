import json
import struct
import sys
import unittest
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from pathlib import Path
from io import BytesIO
from PIL import Image

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
import formats
import package_windows
from icons import ANCHOR, symbol
from theme import SIZES, STATES, WINDOWS_ORDER, points, tool_catalog


class EngineTest(unittest.TestCase):
    def test_plain_catalog(self):
        before = json.dumps(STATES)
        data = tool_catalog()
        self.assertNotIn('outfits',data)
        self.assertEqual(len(data['states']),32)
        self.assertEqual(before,json.dumps(STATES))
        for row in data['states']:
            self.assertNotIn('action',row)
            self.assertNotIn('cue',row)
            self.assertEqual(row['hotspots'],points(row['id']))

    def test_packaging(self):
        with TemporaryDirectory() as tmp:
            base=Path(tmp)
            src=base/'source'
            (src/'.git').mkdir(parents=True)
            (src/'.git'/'config').write_text('ignored')
            (src/'.gitignore').write_text('build/')
            (src/'README.md').write_text('docs')
            with self.assertRaises(ValueError):
                package_windows.archive(src,src/'inner.zip')
            for path in [base/'one.zip',base/'two.zip']:
                package_windows.archive(src,path,'Kit/')
                with ZipFile(path) as opened:
                    self.assertEqual(opened.namelist(),['Kit/.gitignore','Kit/README.md'])
            self.assertEqual((base/'one.zip').read_bytes(),(base/'two.zip').read_bytes())
            for invalid in ('','with spaces','A&B','C%TEMP%','|abc','a"b','../tmp'):
                with self.assertRaises(ValueError): package_windows.finish(src,key=invalid)
            with self.assertRaises(FileNotFoundError):
                package_windows.finish(src,key='Test')

    def test_catalog(self):
        ids = {s['id'] for s in STATES}
        self.assertEqual(ids,set(ANCHOR))
        self.assertEqual(32, len(ids))
        roles = [s['role'] for s in STATES if s['role']]
        self.assertCountEqual(roles,WINDOWS_ORDER)
        self.assertEqual(17,len(roles))
        self.assertTrue(all(2<=s['frames']<=120 for s in STATES))

    def test_dib_layout_on_odd_width(self):
        im = Image.new('RGBA',(3,2))
        im.putpixel((0,0),(241,108,65,255))
        im.putpixel((1,1),(34,17,3,168))
        dib = formats.dib(im)
        self.assertEqual(struct.unpack_from('<IiiHH',dib),(40,3,4,1,32))
        self.assertEqual(dib[44:48],bytes([3,17,34,168]))
        self.assertEqual(dib[52:56],bytes([65,108,241,255]))
        self.assertEqual(dib[-8:],b'\xa0\0\0\0\x60\0\0\0')

    def test_image_roundtrip(self):
        im = Image.new('RGBA',(32,32))
        im.putpixel((15,2),(255,140,24,192))
        raw = formats.cur({32:im},{32:(15,2)})
        self.assertEqual(struct.unpack_from('<HH',raw,10),(15,2))
        with Image.open(BytesIO(raw)) as reopened:
            self.assertEqual(reopened.size,im.size)
            self.assertEqual(reopened.convert('RGB').getpixel((15,2)),(255,140,24))

    def test_256_and_invalid_images(self):
        im = Image.new('RGBA',(256,256))
        raw = formats.cur({256:im},{256:(255,0)})
        self.assertEqual(raw[6:8],b'\0\0')
        with self.assertRaises(ValueError): formats.cur({256:im},{256:(256,1)})
        with self.assertRaises(ValueError): formats.cur({32:im},{})
        with self.assertRaises(ValueError): formats.cur({32:im},{32:(1,1)})
        with self.assertRaises(ValueError): formats.cur({},{})
        with self.assertRaises(ValueError): formats.dib(Image.new('RGBA',(257,1)))
        with self.assertRaises(ValueError): formats.ani([raw])
        with self.assertRaises(ValueError): formats.ani([raw]*2,0)
        self.assertEqual(formats.chunk(b'odd ',b'abc'),b'odd \x03\0\0\0abc\0')

    def test_glyph_padding(self):
        for state in STATES:
            name = state['id']
            for small in (True,False):
                # Both rotating symbols have internal symmetry, but test the full cycle.
                for i in range(state['frames'] if name in ('wait','progress') else 1):
                    glyph = symbol(name,384,i/state['frames'],small)
                    x,y,r,b = glyph.getbbox()
                    self.assertTrue(x>0 and y>0 and r<194 and b<292, (name,small,i,(x,y,r,b)))
                    for edge,(hx,hy) in points(name).items():
                        if small == (edge<=48):
                            sample = glyph.resize((edge,edge), Image.Resampling.LANCZOS)
                            self.assertGreaterEqual(sample.getpixel((hx,hy))[3],65, (name,edge,i))
            for n,(x,y) in points(name).items():
                self.assertTrue(0<=x<n and 0<=y<n)
                self.assertLess(abs((x+.5)/n-ANCHOR[name][0]/100), .501/n)
                self.assertLess(abs((y+.5)/n-ANCHOR[name][1]/100), .501/n)


if __name__ == '__main__':
    unittest.main()
