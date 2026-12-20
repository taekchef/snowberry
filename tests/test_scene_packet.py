"""Lossless website transport, including odd-sized and legacy payloads."""
from pathlib import Path
import gzip
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from scene_packet import encode, decode


def sample(blob):
    doc = b'{}  '
    header = struct.pack('<4sIII4s', b'glTF', 2, 28+len(doc)+len(blob), len(doc), b'JSON')
    return header + doc + struct.pack('<I4s', len(blob), b'BIN\0') + blob


class ScenePacketTest(unittest.TestCase):
    def test_round_trip(self):
        source = bytes(range(255, -1, -1))*14
        for n in (0, 4, 8, 12, 16, 3000, 3004, 3008):
            with self.subTest(n=n):
                glb = sample(source[:n])
                packet = encode(glb)
                self.assertEqual(gzip.decompress(packet)[:4], b'SB12')
                self.assertEqual(decode(packet), glb)

    def test_legacy(self):
        glb = sample(bytes(range(96)))
        self.assertEqual(decode(gzip.compress(glb)), glb)

    def test_bad_header(self):
        glb = sample(bytes(range(12)))
        for data in (glb[:10], glb[:-4], b'xxxx'+glb[4:], glb.replace(b'BIN', b'???'),
                     glb.replace(b'JSON', b'test'), glb[:24]+bytes(4)+glb[28:]):
            with self.assertRaises(ValueError):
                encode(data)
            with self.assertRaises(ValueError):
                decode(gzip.compress(data))


if __name__ == '__main__':
    unittest.main()
