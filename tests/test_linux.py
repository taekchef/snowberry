"""Small cross-platform Xcursor tests. No display, native libraries or render cache."""
from pathlib import Path
from struct import unpack_from
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from linux import xcursor


class CursorTests(unittest.TestCase):
    def setUp(self):
        self.sizes = {}
        for n in (3, 2):
            frames = np.zeros((2, n, n, 4), np.uint8)
            frames[:, 0, 0] = [255, 127, 1, 128]
            frames[:, 0, 1] = [255, 255, 255, 0]
            self.sizes[n] = (frames, (1, 0), 50)

    def test_static_tools_are_single_images(self):
        raw = xcursor(self.sizes, pointer_only=True)
        self.assertEqual(unpack_from('<4sIII', raw), (b'Xcur', 16, 0x10000, 2))
        self.assertEqual(unpack_from('<3I', raw, 16), (0xfffd0002, 2, 40))
        self.assertEqual(unpack_from('<3I', raw, 28), (0xfffd0002, 3, 92))
        self.assertEqual(unpack_from('<9I', raw, 40), (36, 0xfffd0002, 2, 1, 2, 2, 1, 0, 0))
        self.assertEqual(unpack_from('<2I', raw, 76), (0x80804001, 0))

    def test_never_discard_non_tool_frames(self):
        raw = xcursor(self.sizes)
        self.assertEqual(unpack_from('<I', raw, 12)[0], 4)
        self.assertEqual(unpack_from('<I', raw, 64+32)[0], 50)

    def test_preserve_motion_in_any_resolution(self):
        self.sizes[3][0][1, 1, 1, 3] = 1
        self.assertEqual(xcursor(self.sizes, pointer_only=True), xcursor(self.sizes))

    def test_preserve_longer_loops(self):
        three = {n: (arr[[0, 0, 0]], xy, ms) for n, (arr, xy, ms) in self.sizes.items()}
        self.assertEqual(xcursor(three, pointer_only=True), xcursor(three))

    def test_invalid_frames(self):
        arr = self.sizes[2][0]
        for sample in ({}, {2: (arr, (2, 0), 50)}, {2: (arr, (0, 0), 0)}, {3: (arr, (1, 1), 50)}):
            for flag in (True, False):
                with self.assertRaises(ValueError):
                    xcursor(sample, pointer_only=flag)


if __name__ == '__main__':
    unittest.main()
