"""Fast Mousecape tests with synthetic data. See check_macos.py for release QA."""
from io import BytesIO
from pathlib import Path
import sys
import unittest

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from macos import cursor, identifiers, sample_indices


class MousecapeTests(unittest.TestCase):
    def test_phases(self):
        for count in range(1, 241):
            indices = sample_indices(count)
            self.assertEqual(indices[0], 0)
            self.assertEqual(len(indices), min(count, 24))
            self.assertEqual(sorted(set(indices)), indices)
            self.assertLess(indices[-1], count)
            for i, k in enumerate(indices):
                self.assertLessEqual(abs(i*count/len(indices)-k), .5)
        with self.assertRaises(ValueError):
            sample_indices(0)

    def test_strip_and_fractional_hotspot(self):
        def source(n):
            data = np.full((60, n, n, 4), 255, dtype='u1')
            data[:, 0, :, 0] = np.arange(60, dtype='u1')[:, None]
            return data

        pair = {32: (source(32), (7, 10), 33), 64: (source(64), (15, 20), 33)}
        value = cursor(pair, 32)
        self.assertEqual((value['HotSpotX'], value['HotSpotY']), (7.5, 10.))
        self.assertAlmostEqual(value['FrameCount']*value['FrameDuration'], 2.)
        for n, blob in zip((32, 64), value['Representations']):
            with Image.open(BytesIO(blob)) as im:
                self.assertEqual(im.size, (n, n*24))
                self.assertEqual([im.getpixel((0, n*i))[0] for i in range(24)], sample_indices(60))
        pair[64] = source(64), (16, 20), 33
        with self.assertRaises(ValueError):
            cursor(pair, 32)

    def test_alias_scope(self):
        legacy, tahoe = identifiers(False), identifiers(True)
        for key in ('com.apple.coregraphics.Arrow', 'com.apple.coregraphics.IBeam'):
            self.assertNotIn(key+'S', legacy)
            self.assertEqual(tahoe[key+'S'], legacy[key])
        for slots in (legacy, tahoe):
            self.assertNotIn('com.apple.coregraphics.Empty', slots)
            self.assertNotIn('com.apple.coregraphics.Wait', slots)
            self.assertEqual(slots['com.apple.cursor.4'], 'wait')


if __name__ == '__main__':
    unittest.main()
