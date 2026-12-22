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

    def test_nap_settles_into_the_shoulder(self):
        # Both breaths should lower the head with the tilt, then lift clear.
        samples = [pose('nap', i/288) for i in range(288)]
        for a,b in ((0,144), (144,288)):
            low = max(samples[a:b], key=lambda p: p.neck_drop)
            self.assertIs(low,min(samples[a:b], key=lambda p: p.tilt))
            self.assertTrue(.017 < low.neck_drop < .044)
        self.assertLess(samples[144].neck_drop,.001)
        self.assertLess(max(abs(a.neck_drop-b.neck_drop)
                            for a,b in zip(samples,samples[1:]+samples[:1])),.001)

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
                if p.frown:
                    self.assertEqual(state['id'], 'unavailable')
                    self.assertFalse(p.pout)

    def test_smell_then_smile(self):
        n=next(s['frames'] for s in states if s['id']=='inspect')
        frames=[pose('inspect',i/n) for i in range(n)]
        shut=[i for i,p in enumerate(frames)
              if p.sleep and min(p.blink_l,p.blink_r)>=.785]
        dips=[i for i in shut if frames[i-1].pitch<frames[i].pitch>frames[i+1].pitch]
        self.assertEqual(len(dips),2)
        self.assertEqual(shut,list(range(shut[0],shut[-1]+1)))
        self.assertLess(frames[shut[0]-3].look_z,-.65)
        self.assertTrue(any(p.happy>.8 and not p.sleep and p.blink_l>.8
                            for p in frames[shut[-1]+1:]))

    def test_protest_then_look_down(self):
        # Pin the poses that can be shared as frames 13, 22, 28, and 37.
        poses = [pose('unavailable', i/40) for i in range(40)]
        arms, call, quiet = [poses[i] for i in (12, 21, 36)]
        self.assertGreater(arms.left[2], 1.25)
        self.assertGreater(arms.worry, .52)
        self.assertTrue(call.gasp and call.squeeze)
        self.assertGreater(min(call.blink_l, call.blink_r), .785)
        self.assertLess(call.pitch, -.18)
        worried = poses[27]
        self.assertTrue(worried.frown and worried.worry > .52)
        self.assertFalse(worried.startled or worried.gasp or worried.oh > .34)
        self.assertGreater(quiet.pitch, .15)
        self.assertLess(quiet.left[2], .8)
        self.assertLess(quiet.right[2], .8)
        # Hold the worried eyes over a closed W for at least a half-second.
        for p in poses[-9:]+poses[:1]:
            self.assertGreater(p.worry, .52)
            self.assertLess(max(p.blink_l, p.blink_r, p.oh, p.happy), .34)
            self.assertFalse(p.pout or p.frown or p.startled or p.gasp)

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
