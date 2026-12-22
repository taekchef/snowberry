"""Check the projected contact spots shared by the website and videos."""
from pathlib import Path
import sys
import unittest

import numpy as np
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from contact import BLENDER, WEBGL, COUNTS, footprints, project, supports
from motion import Pose
from showcase import falloff, shadow


class GroundTests(unittest.TestCase):
    def test_contacts(self):
        self.assertEqual(project(Pose())[2::3], [100,100,100])
        one=project(Pose(foot_l=.25))
        self.assertEqual(one[2::3], [100,0,100])
        air=project(Pose(jump=.3))
        self.assertEqual(air[2::3], [46,0,0])
        self.assertEqual(air[:2],one[:2])
        self.assertEqual(air[3:5],one[3:5])

    def test_projection_uses_render_camera(self):
        # A web frame has more padding above and below than the Cycles pass.
        self.assertEqual(project(Pose(), WEBGL), [500,932,100,414,933,100,586,933,100])
        self.assertEqual(project(Pose(), BLENDER)[:2], [500,978])
        self.assertEqual(footprints('spin',48,WEBGL)[0], project(Pose(),WEBGL))
        self.assertEqual(footprints('spin',48)[0], project(Pose(),BLENDER))

    def test_flip(self):
        for name,count in COUNTS.items():
            self.assertEqual(len(footprints(name,count)),count)
            for i in range(count):
                poses=list(supports(name,i))
                self.assertEqual(len(poses),3)
                for (x,y,a),(xf,yf,af) in zip(poses,supports(name,i,True)):
                    self.assertAlmostEqual(x+xf,1.)
                    self.assertEqual((y,a),(yf,af))
                    self.assertTrue(0<=a<=1)
        with self.assertRaises(ValueError):
            footprints('spin',49)

    def test_no_box_or_cross_frame_contamination(self):
        for w,h in [(300,54),(95,17),(47,9),(24,5)]:
            alpha=np.array(falloff(w,h))[...,3]
            self.assertFalse(alpha[[0,-1],:].any() or alpha[:,[0,-1]].any())
            self.assertGreater(alpha.max(),200)
            np.testing.assert_array_equal(alpha,alpha[::-1,::-1])
        def layer(clip,frame):
            canvas=Image.new('RGBA',(320,320))
            shadow(canvas,(160,142),280,clip,frame)
            return np.array(canvas)
        first=layer('spin',0)
        self.assertGreater(first[...,3].max(),95)
        layer('tug',7)
        np.testing.assert_array_equal(first,layer('spin',0))
