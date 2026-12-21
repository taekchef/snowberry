"""The pixel palette is an optional rendering dependency, never a runtime one."""
import importlib.util
from io import BytesIO
import json
from pathlib import Path
import sys
import unittest

import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from wardrobe import png_bytes
from theme import LABELS, OUTFITS


class Wardrobe(unittest.TestCase):
    def test_manifest(self):
        self.assertEqual(OUTFITS,('berry','daisy','sailor','honey','lilac'))
        self.assertEqual(LABELS,json.loads((ROOT/'art/outfits.json').read_text(encoding='utf-8')))
        self.assertEqual(len(set(LABELS.values())),len(OUTFITS))
        for name in OUTFITS:
            icon={'berry':'berry-hat','daisy':'daisy-coat'}.get(name,name)
            self.assertTrue((ROOT/'web'/(icon+'.svg')).is_file())

    def test_require_alpha(self):
        with self.assertRaises(ValueError):
            png_bytes(Image.new('RGB',(12,12)))

    @unittest.skipUnless(importlib.util.find_spec('imagequant'),'requires imagequant')
    def test_clear_palette_and_geometry(self):
        x,y=np.meshgrid(np.arange(96),np.arange(48))
        radius=np.hypot(x%48-23.5,y-23.5)
        rgba=np.stack((x*2,y*4,(x+y)*1.5,np.clip((22-radius)*110,0,255)),axis=-1).astype(np.uint8)
        raw=png_bytes(Image.fromarray(rgba))
        with Image.open(BytesIO(raw)) as im:
            self.assertEqual((im.mode,im.size),('P',(96,48)))
            self.assertIn('transparency',im.info)
            decoded=np.asarray(im.convert('RGBA'))
        empty=rgba[:,:,3]==0
        self.assertFalse(decoded[empty].any())
        rgb=decoded.astype(float)[:,:,:3]
        visible=radius<18
        self.assertLess(np.abs(rgb[visible]-rgba[:,:,:3][visible]).mean(),8)
        self.assertGreater(int(decoded[:,:,3][visible].min()),240)

    @unittest.skipUnless(importlib.util.find_spec('imagequant'),'requires imagequant')
    def test_blank_and_solid(self):
        for color in [(23,67,130,0),(247,38,81,255)]:
            with Image.open(BytesIO(png_bytes(Image.new('RGBA',(32,32),color)))) as img:
                decoded=img.convert('RGBA')
                self.assertEqual(decoded.getpixel((15,15)),color if color[-1] else (0,)*4)


if __name__=='__main__':
    unittest.main()
