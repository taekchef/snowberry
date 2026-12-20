"""Regress the shape of the head without requiring Blender or reference images."""
from math import sqrt
from pathlib import Path
import runpy
import sys
from types import ModuleType
import unittest
from unittest.mock import patch


# Evaluate only the meridian and surface functions. The drawing helpers import
# bpy, which is unnecessary here. The patch is scoped to this module load.
helpers = ModuleType('forms')
for name in 'ZERO grid lathe mix pivot rgb surface'.split():
    setattr(helpers, name, None)
with patch.dict(sys.modules, forms=helpers):
    face = runpy.run_path(str(Path(__file__).resolve().parents[1]/'art/face.py'))


def forward(x, z):
    return -face['front'](x, z)


def relief(x, z):
    base = face['depth'](z)*sqrt(face['radius'](z)**2-x*x)
    return forward(x, z)-base


class ProfileTests(unittest.TestCase):
    def test_pear_and_muzzle(self):
        # The widest row is below the eyes. The snout rounds out above the
        # mouth line, then recedes to a plump chin before meeting the collar.
        self.assertGreater(face['radius'](-.33), 1.08*face['radius'](.067))
        rows = [k/100 for k in range(-85, 41)]
        tip = max(rows, key=lambda z: forward(0,z))
        self.assertTrue(-.43 < tip < -.33)
        self.assertGreater(relief(0,tip), .18)
        self.assertTrue(.105 < relief(0,-.75) < .15)
        self.assertGreater(forward(0,tip), forward(0,-.49))
        self.assertGreater(forward(0,-.49), forward(0,-.75))

    def test_eye_beds_and_cheek_pads(self):
        self.assertGreater(relief(0,.064), .018)
        for x in (-.43,.43):
            self.assertLess(relief(x,.064), -.002)
            self.assertGreater(relief(x,-.37), .073)
            self.assertGreater(relief(x,-.37)-relief(x,-.06), .075)
        for x in (-.60,.60):
            self.assertGreater(relief(x,-.40), .05)
        for z in (-.78,-.52,-.37,-.18,-.05,.06,.24,.48):
            self.assertAlmostEqual(forward(-.56,z),forward(.56,z))

    def test_rear_cheek_turns_up_without_denting(self):
        point = face['head_point']
        for v in (.16, .2, .24, .28):
            mid = point(0, v)[2]
            # Leave the central chin alone. Raise the rounded corner at
            # the back of each cheek as it approaches the shirt collar.
            self.assertAlmostEqual(point(.5, v)[2], mid)
            for side in (-1, 1):
                turn = point(.37*side, v)[2]-mid
                self.assertGreater(turn, .023)
                self.assertLess(turn, .046)
        # Each horizontal ring should get wider toward the cheek. At a
        # fixed azimuth its rise per unit radius increases monotonically.
        for u in (.29, .33, .37, .41, .45, .49):
            points = [point(u, j/136) for j in range(8, 43)]
            rows = [(sqrt(x*x+y*y), z) for x, y, z in points]
            slopes = []
            for (r, z), (rr, zz) in zip(rows, rows[1:]):
                self.assertGreater(rr, r)
                slopes.append((zz-z)/(rr-r))
            self.assertEqual(slopes, sorted(slopes))

    def test_paint_and_mesh_share_one_surface(self):
        point = face['head_point']
        for i in range(-45,46,3):
            for j in range(13,125,5):
                x,y,z = point(i/192,j/136)
                self.assertAlmostEqual(-y, forward(x,z))
        # Compare the two hemispheres at the same height, without ears.
        for j, fuller_front in [(48,True),(72,False)]:
            nose, back = point(0,j/136),point(.5,j/136)
            self.assertAlmostEqual(nose[2],back[2])
            self.assertEqual(-nose[1] > back[1],fuller_front)


if __name__=='__main__':
    unittest.main()
