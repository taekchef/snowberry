"""Check loop boundaries without starting Blender."""
import json
import sys
import unittest
from dataclasses import asdict
from pathlib import Path

art = Path(__file__).resolve().parents[1]/'art'
sys.path.insert(0,str(art))
from motion import pose

states = json.loads((art/'states.json').read_text(encoding='utf-8'))
states += json.loads((art/'reactions.json').read_text(encoding='utf-8'))


class PoseTests(unittest.TestCase):
    def test_closure(self):
        for state in states:
            if not state.get('loop', True):
                continue
            k = state['id']
            first, last = [asdict(pose(k,t)) for t in (0.,1.)]
            for key,value in first.items():
                if key == 'rotor':
                    # Two complete turns, expressed as a continuous angle.
                    import math
                    self.assertAlmostEqual(math.cos(value),math.cos(last[key]))
                elif key == 'props':
                    self.assertEqual(value.keys(),last[key].keys())
                    for name,(xyz,r,size) in value.items():
                        xyz2,r2,size2 = last[key][name]
                        for a,b in zip((*xyz,*r,size),(*xyz2,*r2,size2)):
                            self.assertAlmostEqual(a,b)
                elif isinstance(value,tuple):
                    for a,b in zip(value,last[key]):
                        self.assertAlmostEqual(a,b)
                else:
                    self.assertAlmostEqual(value,last[key],msg=(k,key))

    def test_distinct(self):
        # Compare a few evenly distributed pose samples per clip.
        def signature(k):
            return tuple(repr(pose(k,t/8)) for t in range(8))
        self.assertEqual(len({signature(s['id']) for s in states}),len(states))

    def test_source_bounds(self):
        for state in states:
            for i in range(state['frames']):
                p = pose(state['id'], i/state['frames'])
                self.assertGreaterEqual(p.jump,0)
                self.assertTrue(.85<p.squash<1.1)
                self.assertTrue(0<=p.blink_l<=1 and 0<=p.blink_r<=1)

    def test_distinct_gaits_and_ground_contact(self):
        for i in range(14):
            p=pose('run',i/14)
            self.assertGreater(p.forward,.29)
            self.assertGreater(min(p.left[1],p.right[1]),.4)
            self.assertGreater(p.jump,.105)
        self.assertLess(pose('walk',0).left[1],0)
        self.assertTrue(pose('brake',2/14).startled)
        self.assertTrue(pose('brake',7/14).squeeze)
        self.assertFalse(pose('brake',13/14).startled)

if __name__=='__main__':
    unittest.main()
