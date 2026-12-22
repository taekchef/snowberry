"""Check that a change to the projection cannot masquerade as a mesh change."""
from io import BytesIO
import json
from pathlib import Path
import runpy
import struct
import sys
import unittest
from unittest.mock import patch

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
with patch.object(sys, 'path', sys.path.copy()):
    viewer = runpy.run_path(str(ROOT/'site/sections.py'))


def pyramid():
    # A closed double pyramid with the tip of the nose below the midline.
    xyz = np.array([(-2, 0, -.35), (0, -1.55, -.35), (2, 0, -.35), (0, 1, -.35),
                    (0, 0, 1.5), (0, 0, -1.125)])
    faces = [(4, i, (i+1) % 4) for i in range(4)]
    faces += [(5, (i+1) % 4, i) for i in range(4)]
    return xyz, np.array(faces)


class Sections(unittest.TestCase):
    def test_exact_front_and_shared_coordinates(self):
        data = viewer['section_data'](*pyramid())
        self.assertEqual(data['width'], 4)
        self.assertEqual(data['peak'], 70.5)
        self.assertIn([15500, -3500], data['side'])
        self.assertEqual(len(data['rows']), 171)
        for level, row in zip(viewer['LEVELS'], data['rows']):
            # Allow one quantization unit at a half-way rounding boundary.
            np.testing.assert_allclose(row, row[::-1], rtol=0, atol=1)
            r = (1.5-level/100)/1.85 if level >= -35 else (level/100+1.125)/.775
            mid = len(row)//2
            for offset in [0, 43]:
                expected = 1.55*(r-offset/200)
                self.assertAlmostEqual(row[mid+offset]/viewer['SCALE'], expected, delta=.000051)

    def test_closed_mesh_required_even_with_balanced_edge_totals(self):
        xyz, faces = pyramid()
        faces[0] = faces[1]
        with self.assertRaisesRegex(ValueError, 'closed'):
            viewer['section_data'](xyz, faces)

    def test_plane_crossing_a_vertex_owns_it_once(self):
        edges = np.array([[[0., 1, -1], [0, 2, 0]], [[0, 2, 0], [0, 3, 1]]])
        np.testing.assert_array_equal(viewer['intersect'](edges, 2, 0), [[0, 2, 0]])
        with self.assertRaisesRegex(ValueError, 'No mesh'):
            viewer['intersect'](edges, 2, 1.1)

    def test_strided_buffer_and_truncation(self):
        xyz, faces = pyramid()
        data = np.pad(xyz, ((0, 0), (1, 0))).astype('<f4').tobytes()
        indices = faces.astype('<u2').tobytes()
        doc = dict(
            accessors=[dict(type='VEC3', componentType=5126, count=6, byteOffset=4, bufferView=0),
                       dict(type='SCALAR', componentType=5123, count=24, bufferView=1)],
            bufferViews=[dict(byteLength=len(data), byteStride=16),
                         dict(byteOffset=len(data), byteLength=len(indices))],
            meshes=[dict(primitives=[dict(attributes={'POSITION': 0}, indices=1, material=0)])],
            materials=[dict(name='Velvet')])
        meta = json.dumps(doc).encode()
        meta += b' '*(-len(meta) % 4)
        buf = data+indices
        header = struct.pack('<4sIII4s', b'glTF', 2, 28+len(meta)+len(buf), len(meta), b'JSON')
        glb = header + meta + struct.pack('<I4s', len(buf), b'BIN\0') + buf
        class Local(BytesIO):
            def read_bytes(self):
                return self.getvalue()
        doc, read = viewer['read_glb'](Local(glb))
        actual, tris, _ = viewer['mesh'](doc, read, {'mesh': 0}, 'Velvet')
        np.testing.assert_allclose(actual, xyz)
        np.testing.assert_array_equal(tris, faces)
        doc['bufferViews'][0]['byteLength'] -= 1
        with self.assertRaisesRegex(ValueError, 'bounds'):
            read(0)
        with self.assertRaisesRegex(ValueError, 'header'):
            viewer['read_glb'](Local(glb[:-1]))


if __name__ == '__main__':
    unittest.main()
