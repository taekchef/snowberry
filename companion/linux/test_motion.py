"""Run with python3 companion/linux/test_motion.py, no active desktop needed."""
import json
from pathlib import Path
import unittest

if __package__:
    from .motion import FPS, CURSORS, REACTIONS, SIZES, Motion, Position
else:
    from motion import FPS, CURSORS, REACTIONS, SIZES, Motion, Position

ART = Path(__file__).resolve().parents[2]/'art'
FRAMES = {s['id']: s['frames'] for path in ('states', 'reactions')
          for s in json.loads((ART/(path+'.json')).read_text(encoding='utf-8'))}


class AnimationTests(unittest.TestCase):
    def setUp(self):
        self.motion = Motion(FRAMES)
        self.sample = self.motion.sample
        self.sample(0, 140, 120)

    def test_slow_walk_and_no_brake(self):
        for i in range(1, 19):
            frame = self.sample(i/60, 140-i*3, 120)
            self.assertEqual(frame.name, 'walk')
            self.assertFalse(frame.mirror)
        self.assertEqual(self.sample(.46, 86, 120).name, 'arrow')

    def test_tiny_movements_and_short_flick(self):
        self.assertEqual(self.sample(.015, 141, 120).name, 'arrow')
        self.assertEqual(self.sample(.029, 159, 120).name, 'run')
        self.assertEqual(self.sample(.12, 159, 120).name, 'arrow')

    def test_run_and_single_brake(self):
        for i in range(1, 13):
            frame = self.sample(i/60, 140+i*16, 120)
        self.assertEqual(frame.name, 'run')
        self.assertTrue(frame.mirror)
        self.assertEqual(self.sample(.24, 332, 120).name, 'run')
        stop = self.sample(.3, 332, 120)
        self.assertEqual((stop.name, stop.index, stop.mirror), ('brake', 0, True))
        self.assertEqual(self.sample(.64, 332, 120).name, 'brake')
        self.assertEqual(self.sample(.99, 332, 120).index, FRAMES['brake']-1)
        self.assertEqual(self.sample(1.01, 332, 120).name, 'arrow')
        self.assertEqual(self.sample(1.20, 332, 120).name, 'arrow')

    def test_slowing_before_stop(self):
        self.assertEqual(self.sample(.05, 240, 120).name, 'run')
        for i in range(1, 21):
            frame = self.sample(.05+i*.02, 240+i*2, 120)
        self.assertEqual(frame.name, 'walk')
        self.assertEqual(self.sample(.56, 280, 120).name, 'arrow')

    def test_easing_and_reversal(self):
        self.assertTrue(self.sample(.07, 160, 120).mirror)
        self.assertTrue(self.sample(.09, 159, 133).mirror)
        self.assertFalse(self.sample(.12, 153, 156).mirror)
        self.assertFalse(self.sample(.16, 152, 193).mirror)

    def test_click_chain_then_cancel_on_move(self):
        for i, expected in enumerate(('joy', 'shy', 'dance')):
            pressed = self.sample(.1+i*.16, 140, 120, True)
            self.assertEqual(pressed.name, ('arrow', 'joy', 'shy')[i])
            pose = self.sample(.15+i*.16, 140, 120, False)
            self.assertEqual((pose.name, pose.index), (expected, 0))
        self.assertEqual(self.sample(.5, 140, 120).name, 'dance')
        self.assertEqual(self.sample(.53, 126, 120).name, 'walk')

    def test_different_targets_and_timeout(self):
        for stamp, x in ((.05, 140), (.20, 130), (.64, 130)):
            self.sample(stamp, x, 120, True)
            self.assertEqual(self.sample(stamp+.04, x, 120).name, 'joy')
        for i in range(1, 13):
            pose = self.sample(.68+i*.1, 130, 120)
        self.assertEqual(pose.name, 'arrow')
        self.assertIsNone(self.motion.previous_click)

    def test_press_drag_and_release(self):
        self.sample(.1, 140, 120, True)
        self.assertEqual(self.sample(.18, 149, 123, True).name, 'grabbing')
        self.assertEqual(self.sample(.22, 140, 120, True).name, 'grabbing')
        self.assertEqual(self.sample(.25, 140, 120, False).name, 'person')
        self.sample(.4, 140, 120, True)
        self.assertEqual(self.sample(.56, 140, 120, True).name, 'grab')
        self.assertEqual(self.sample(.73, 140, 120, True).name, 'grabbing')
        self.assertEqual(self.sample(.76, 140, 120, False).name, 'person')

    def test_secondary_and_held_at_start(self):
        self.assertEqual(self.sample(.1, 140, 120, secondary=True).name, 'context')
        self.assertEqual(self.sample(.3, 140, 120).name, 'context')
        self.assertEqual(self.sample(.33, 190, 120).name, 'run')
        self.motion.reset()
        self.assertEqual(self.sample(.36, 190, 120, True).name, 'arrow')
        self.assertEqual(self.sample(.44, 190, 120, False).name, 'arrow')

    def test_all_idle_phases_and_wake(self):
        seen = []
        for i in range(1, 31*FPS):
            frame = self.sample(i/FPS, 140, 120)
            if not seen or frame.name != seen[-1]:
                seen.append(frame.name)
            self.assertTrue(0 <= frame.index < FRAMES[frame.name])
        self.assertEqual(seen, ['arrow', 'curious', 'inspect', 'sing', 'dance', 'arrow', 'nap'])
        self.assertEqual(self.sample(31, 144, 119).name, 'walk')
        self.assertEqual(self.sample(95, 1000, 590).name, 'arrow')

    def test_ids_and_20_fps(self):
        self.assertEqual(len(set(REACTIONS + CURSORS)), 15)
        seen = {self.sample(i/60, 140, 120).index for i in range(60)}
        self.assertEqual(seen, set(range(FPS)))


class GeometryTests(unittest.TestCase):
    def test_corners_and_monitor_changes(self):
        locator = Position()
        stamp = 0
        for size in SIZES:
            for area in ((0, 0, 1920, 1080), (-1100, -270, 1100, 1600), (1920, -55, 1280, 800)):
                left, top, width, height = area
                for x in range(left, left+width, 9):
                    for y in (top, top+35, top+height//2, top+height-1):
                        stamp += 1/60
                        px, py = locator.place(stamp, x, y, size, area)
                        self.assertTrue(left <= px <= left+width-size)
                        self.assertTrue(top <= py <= top+height-size)
                        self.assertTrue(px >= x+8 or px+size <= x-8)
                self.assertIsNone(locator.place(stamp, 0, 0, size, (0, 0, 32, 32)))

    def test_edge_hysteresis_and_panel(self):
        p = Position()
        bounds = (0, 0, 800, 600)
        self.assertGreater(p.place(.0, 727, 230, 64, bounds)[0], 727)
        self.assertLess(p.place(.1, 730, 230, 64, bounds)[0], 730)
        self.assertLess(p.place(.2, 724, 230, 64, bounds)[0], 724)
        self.assertGreater(p.place(.3, 708, 230, 64, bounds)[0], 708)
        self.assertGreater(p.place(.4, 270, 220, 64, bounds, (200, 40, 200, 350))[0], 400)


if __name__ == '__main__':
    unittest.main()
