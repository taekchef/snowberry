"""Meaningful beats, prop visibility and timing in all sixteen new reactions."""
from math import isfinite
from pathlib import Path
import json
import sys
import unittest

ART=Path(__file__).resolve().parents[1]/'art'
sys.path.insert(0,str(ART))
from motion import performance, pose

EXTRA=json.loads((ART/'reactions.json').read_text(encoding='utf8'))[16:]


def sequence(key):
    n=next(row['frames'] for row in EXTRA if row['id']==key)
    return [pose(key,i/n) for i in range(n)]


def shown(p,key,threshold=.1):
    return p.props.get(key,(None,None,0))[2]>threshold


class Acting(unittest.TestCase):
    def test_clips(self):
        self.assertEqual(len(EXTRA),16)
        self.assertEqual(sum(s['frames'] for s in EXTRA),680)
        self.assertEqual(len({s['id'] for s in EXTRA}),16)
        for spec in EXTRA:
            key=spec['id']
            with self.subTest(clip=key):
                self.assertIs(spec['loop'],False)
                frames=sequence(key)
                for p in frames:
                    self.assertEqual(bool(p.scowl),key=='pout' and p.scowl)
                    self.assertFalse(p.twinkle and (p.startled or p.scowl or p.worry>.52))
                    self.assertTrue(all(isfinite(v) for v in (*p.left,*p.right,p.yaw,p.tilt,p.pitch)))
                    self.assertLessEqual(abs(p.lean),.45)
                    self.assertIn(p.chatter,(0,1,2))
                for p in [frames[0],frames[-1]]:
                    self.assertLess(p.jump,.02)
                    self.assertFalse(p.chatter or p.twinkle or p.scowl)
                    self.assertFalse(any(shown(p,k) for k in p.props))

    def test_prop_holds(self):
        # Interpolating to an unused prop's object origin can flash a speck
        # across the face. Hidden keys hold the nearest visible transform.
        for spec in EXTRA:
            clean=sequence(spec['id'])
            baked=performance(spec)
            for i,(src,dst) in enumerate(zip(clean,baked)):
                for key,transform in src.props.items():
                    self.assertEqual(dst.props[key],transform)
                for key in dst.props.keys()-src.props.keys():
                    near=next(clean[n].props[key] for n in (i-1,i+1)
                              if 0<=n<len(clean) and key in clean[n].props)
                    self.assertEqual(dst.props[key],(*near[:2],.00001))
                for n in [i-1,i+1]:
                    if 0<=n<len(clean):
                        self.assertTrue(clean[n].props.keys()<=dst.props.keys())

    def test_two_shivers_and_recovery(self):
        seq=sequence('shiver')
        chill=[i for i,p in enumerate(seq) if all(shown(p,'chill'+str(j),.2) for j in range(4))]
        self.assertEqual(sum(1 for i in chill if i-1 not in chill),2)
        for group in (seq[7:20],seq[26:39]):
            self.assertEqual({p.chatter for p in group},{1,2})
            self.assertGreaterEqual(sum(a.chatter!=b.chatter for a,b in zip(group,group[1:])),4)
            self.assertTrue(all(p.worry>.52 and p.jump==0 for p in group))
            self.assertGreater(max(p.tilt for p in group)-min(p.tilt for p in group),.06)
            self.assertTrue(all(max(p.left[1],p.right[1])<-.8 for p in group))
        self.assertGreater(seq[11].foot_l,seq[11].foot_r)
        self.assertGreater(seq[31].foot_r,seq[31].foot_l)
        self.assertTrue(seq[22].squeeze and seq[22].blink_l>.78)
        self.assertTrue(seq[41].sleep and seq[41].blink_l>.78)
        self.assertFalse(seq[-1].chatter or seq[-1].props)

    def test_clap_timing(self):
        seq=sequence('clap')
        width=[p.right[0]-p.left[0] for p in seq]
        contacts=[i for i in range(1,len(seq)-1)
                  if width[i]<.35 and width[i-1]>width[i]<width[i+1]]
        self.assertEqual(len(contacts),4)
        gaps=[b-a for a,b in zip(contacts,contacts[1:])]
        self.assertGreater(gaps[-1],gaps[0])
        self.assertGreater(min(width),.21)

    def test_expressions(self):
        self.assertGreater(sum(p.twinkle for p in sequence('sparkle')),8)
        self.assertGreater(sum(p.scowl for p in sequence('pout')),8)
        for key,prop in [('sneeze','puff0'),('yawn','puff1'),('idea','bulb'),
                ('cry','tear0'),('love','heart'),('sweep','choreBroom')]:
            self.assertTrue(any(shown(p,prop) for p in sequence(key)),key)
        self.assertGreater(max(p.jump for p in sequence('surprise')),.16)

    def test_growing_and_eating(self):
        water=sequence('water')
        first=lambda key:next(i for i,p in enumerate(water) if shown(p,key,.4))
        order=[first(k) for k in ['chorePot','choreDrop0','choreStem','choreBloom']]
        self.assertEqual(order,sorted(set(order)))
        self.assertFalse(shown(water[39],'choreCan'))
        self.assertTrue(shown(water[39],'choreBloom'))
        snack=sequence('snack')
        self.assertGreater(snack[12].props['strawberry'][2],snack[19].props['strawberry'][2])
        self.assertTrue(snack[28].startled and snack[28].blush)
        self.assertFalse(shown(snack[28],'strawberry'))


if __name__=='__main__':
    unittest.main()
