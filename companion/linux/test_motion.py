"""Run with python3 companion/linux/test_motion.py, no active desktop needed."""
import json
from itertools import product
from math import cos, sin, tau
from pathlib import Path
import unittest

if __package__:
    from .motion import FPS, CURSORS, GAPS, REACTIONS, SENSITIVITY, SIZES, TOOLS, Motion, Position
else:
    from motion import FPS, CURSORS, GAPS, REACTIONS, SENSITIVITY, SIZES, TOOLS, Motion, Position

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
        self.assertTrue(self.sample(.12, 153, 156).mirror)
        self.assertEqual(self.sample(.16, 152, 193).name, 'dive')
        self.motion.reset()
        self.sample(0, 0, 0)
        self.assertTrue(self.sample(.02, 6, 0).mirror)
        for i in range(1, 4):
            self.assertTrue(self.sample(.02+i*.02, 6-i*10, 0).mirror)
        self.assertFalse(self.sample(.10, -34, 0).mirror)

    def test_all_octants_and_fast_stops(self):
        cases = {(1, 0): 'walk', (1, 1): 'glide', (0, 1): 'dive', (-1, 1): 'glide',
                 (-1, 0): 'walk', (-1, -1): 'climb', (0, -1): 'rise', (1, -1): 'climb'}
        for (dx, dy), expected in cases.items():
            for step in (4, 20):
                with self.subTest(step=step, dx=dx, dy=dy):
                    self.motion.reset()
                    self.sample(0, 0, 0)
                    for i in range(1, 13):
                        pose = self.sample(i/60, i*step*dx, i*step*dy)
                    fast = step == 20
                    name = 'run' if fast and expected == 'walk' else expected
                    self.assertEqual((pose.name, pose.mirror), (name, dx > 0))
                    rest = self.sample(.30, 12*step*dx, 12*step*dy)
                    stop = ('brake' if dx else 'land') if fast else 'arrow'
                    self.assertEqual((rest.name, rest.mirror), (stop, fast and dx > 0))

    def test_diagonal_restart_faces_travel_on_its_first_step(self):
        for dx, dy, twitch, step in product((-1, 1), (-1, 1), (0, 1, 2), (1, 2, 4)):
            m = Motion(FRAMES)
            m.sample(0, 20*dx, 0)
            m.sample(.04, 0, 0)
            m.sample(.16, 0, 0)
            m.sample(.24, -twitch*dx, 0)
            expected = 'climb' if dy < 0 else 'glide'
            for i in range(1, 13):
                p = m.sample(.24+i/60, (step*i-twitch)*dx, step*i*dy)
                if i == 1 and p.name == 'arrow':
                    continue
                self.assertEqual((p.name, p.mirror), (expected, dx > 0), (dx, dy, twitch, step, i))

    def test_slow_vertical_steps_ignore_one_pixel_sideways_jitter(self):
        # All 81 four-sample patterns, including oscillation and a steady offset.
        for dt, dy, noise in product((.016, 1/60), (-2, -1, 1, 2), product((-1, 0, 1), repeat=4)):
            m = Motion(FRAMES)
            m.sample(0, 0, 0)
            expected = 'rise' if dy < 0 else 'dive'
            for i in range(1, 25):
                p = m.sample(i*dt, noise[(i-1) % 4], dy*i)
                if i < 5 and p.name == 'arrow':
                    continue
                self.assertEqual((p.name, p.mirror), (expected, False), (dt, dy, noise, i))

    def test_jitter_after_travel_allows_rest_and_wake(self):
        for dx, dy in ((0, -4), (4, 0), (-3, 3)):
            m = Motion(FRAMES)
            for i in range(11):
                pose = m.sample(i*.016, dx*i, dy*i)
            self.assertIn(pose.name, ('rise', 'walk', 'glide'))
            x, y = dx*10, dy*10
            for i in range(1, 1301):
                pose = m.sample((10+i)*.016, x+i%2, y)
                if .22 <= i*.016 <= 5.9:
                    self.assertEqual(pose.name, 'arrow')
            self.assertEqual(pose.name, 'nap')
            self.assertGreater(pose.idle, 20)
            # A real pause makes even a one-pixel nudge a wake-up.
            self.assertEqual(m.sample(21.1, x, y).name, 'nap')
            wake = m.sample(21.116, x+1, y)
            self.assertEqual((wake.name, wake.idle), ('arrow', 0.))

    def test_slow_progress_and_buttons_through_jitter(self):
        # Moving one pixel at a time should still carry the stride.
        for i in range(1, 100):
            pose = self.sample(i*.016, 140+i, 120+i%2)
            if i > 5:
                self.assertEqual((pose.name, pose.mirror), ('walk', True))
        for i in range(100, 130):
            pose = self.sample(i*.016, 240+i%2, 120)
        self.assertEqual(pose.name, 'arrow')
        self.sample(2.08, 240, 120, True)
        click = self.sample(2.13, 241, 120)
        self.assertEqual((click.name, click.idle), ('joy', 0.))
        self.sample(2.2, 240, 120, True)
        for i in range(1, 36):
            tug = self.sample(2.2+i*.016, 264+i%2, 120, True)
            self.assertEqual((tug.name, tug.idle), ('tug', 0.))
        self.assertEqual(self.sample(2.8, 264, 120).name, 'land')

    def test_slow_diagonal_and_coast(self):
        # Ease down to one pixel per axis every three samples (~29 px/s).
        m = Motion(FRAMES)
        m.sample(0, 0, 0)
        for i in range(1, 101):
            p = 2*i if i <= 10 else 20+(i-10)//3
            pose = m.sample(i*.016, p, p)
            self.assertEqual(pose.name, 'glide')
        self.assertEqual(m.sample(1.685, p, p).name, 'glide')
        self.assertEqual(m.sample(1.687, p, p).name, 'arrow')

    def test_sector_boundaries_and_jitter(self):
        for dy, action in ((41, 'run'), (42, 'glide'), (241, 'glide'), (242, 'dive')):
            self.motion.reset()
            self.sample(0, 0, 0)
            self.assertEqual(self.sample(.1, 100, dy).name, action)
        self.motion.reset()
        self.sample(0, 0, 0)
        for i in range(1, 81):
            self.assertEqual(self.sample(i/100, i % 2, 0).name, 'arrow')
        for i in range(1, 81):
            self.assertEqual(self.sample(.8+i/60, i % 2, 5*i).name, 'dive')
        self.motion.reset()
        self.sample(0, 0, 0)
        self.assertEqual(self.sample(.02, 10, 3).name, 'walk')
        for i in range(1, 61):
            pose = self.sample(.02+i*.02, 10+10*i, 3+5*i)
            self.assertEqual(pose.name, 'walk')  # 26.6° remains inside the 6° margin

    def test_phase_survives_gait_and_direction_changes(self):
        self.motion.reset()
        self.sample(0, 0, 0)
        x = y = tick = 0
        seen = set()
        for dx, dy in ((5, 0), (28, 0), (14, -14), (0, -8), (-6, -6), (-5, 0)):
            for _ in range(18):
                x, y, tick = x+dx, y+dy, tick+1
                previous = self.motion.phase
                pose = self.sample(tick/60, x, y)
                seen.add(pose.name)
                self.assertIn(pose.index, range(FRAMES[pose.name]))
                if tick > 1:
                    advance = (self.motion.phase-previous) % 1
                    self.assertTrue(.010 < advance < .032, advance)
        self.assertTrue({'walk', 'run', 'rise', 'climb'}.issubset(seen))

    def test_cadence_and_sensitivity(self):
        for speed, expected in ((45, .78), (560, 1.2), (1650, 1.26), (2500, 1.26)):
            self.motion.reset()
            for i in range(121):
                self.sample(i/60, speed*i/60, 0)
            self.assertAlmostEqual(self.motion.tempo, expected, places=3)
        for key, limit in zip(SENSITIVITY, (875, 700, 560)):
            motion = Motion(FRAMES, key)
            x = t = 0.
            motion.sample(t, x, 0)
            leave = 445*limit/700
            for speed, expected in ((limit-5, 'walk'), (limit+5, 'run'),
                                    (leave+5, 'run'), (leave-5, 'walk')):
                for _ in range(60):
                    t, x = t+1/60, x+speed/60
                    pose = motion.sample(t, x, 0)
                self.assertEqual(pose.name, expected, (key, speed))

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

    def test_tug_latches_until_release_then_lands_once(self):
        self.sample(.1, 140, 120, True)
        self.assertEqual(self.sample(.19, 140, 120, True).name, 'arrow')
        self.assertEqual(self.sample(.20, 140, 120, True).name, 'grab')
        self.assertEqual(self.sample(.351, 140, 120, True).name, 'grabbing')
        self.assertEqual(self.sample(.37, 163, 120, True).name, 'grabbing')
        tug = self.sample(.39, 164, 120, True)
        self.assertEqual((tug.name, tug.mirror), ('tug', True))
        self.assertEqual(self.sample(.41, 140, 120, True, role='text').name, 'tug')
        land = self.sample(.43, 140, 120)
        self.assertEqual((land.name, land.index, land.mirror), ('land', 0, False))
        self.assertEqual(self.sample(.82, 140, 120).name, 'land')
        self.assertEqual(self.sample(1.19, 140, 120).index, FRAMES['land']-1)
        self.assertEqual(self.sample(1.25, 140, 120).name, 'arrow')

    def test_tug_turns_preserve_the_swing_and_clock(self):
        for sign in (-1, 1):
            m = Motion(FRAMES)
            m.sample(0, 0, 0)
            m.sample(.05, 0, 0, True)
            x = 24*sign
            sides = []
            # Reverse twice near opposite extremes of the pendulum.
            for i in range(94):
                if i:
                    x += 4*sign*(-1 if 13 <= i < 47 else 1)
                p = m.sample(.067+i/60, x, 0, True)
                if not sides or sides[-1] != p.mirror:
                    sides.append(p.mirror)
                offset = 12 if p.mirror != (sign > 0) else 0
                self.assertEqual((p.name, p.index), ('tug', (i//3+offset) % 24))
            self.assertEqual(sides, [sign > 0, sign < 0, sign > 0])
            land = m.sample(.067+94/60, x, 0)
            self.assertEqual((land.name, land.index, land.mirror), ('land', 0, False))

    def test_tool_drags_keep_their_pose(self):
        for role in ('text', 'vertical-text', 'zoom-in', 'zoom-out', 'ew', 'picker', 'pen'):
            self.motion.reset()
            self.sample(0, 0, 0, role=role)
            self.sample(.03, 0, 0, True, role=role)
            for i in range(1, 8):
                self.assertEqual(self.sample(.03+i*.02, i*15, i, True, role=role).name, role)
            # Some applications restore the arrow on button-up.
            self.assertEqual(self.sample(.20, 105, 7, role=None).name, 'person')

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

    def test_idle_changes_only_between_sessions(self):
        seen = []
        for session in range(5):
            poses = []
            for i in range(22*FPS):
                pose = self.sample(22*session+i/FPS, 140+session*30, 120)
                if not poses or poses[-1] != pose.name:
                    poses.append(pose.name)
            self.assertEqual(poses[-1], 'nap')
            self.assertLessEqual(len(poses), 9)
            seen.append(poses)
        self.assertIn('sweep', seen[1])
        self.assertIn('clap', seen[2])
        self.assertIn('shiver', seen[3])
        self.assertEqual(seen[0], seen[4][1:] if seen[4][0] in ('run', 'walk') else seen[4])

    @staticmethod
    def strokes(size=72, ticks=7, count=4, vertical=False):
        samples = [(0., 0.)]*60
        for n in range(count):
            for i in range(1, ticks+1):
                offset = size*(1-i/ticks if n % 2 else i/ticks)
                samples.append((0., offset) if vertical else (offset, 0.))
        return samples

    def test_shake_shivers_then_settles_once(self):
        for sign, vertical, size in product((-1, 1), (False, True), (24, 72, 120)):
            motion = Motion(FRAMES)
            trace = self.strokes(size*sign, vertical=vertical)
            output = [motion.sample(i/60, x+610, y+350)
                      for i, (x, y) in enumerate(trace+[(0., 0.)]*180)]
            stop = output[len(trace)-1:]
            self.assertNotIn('shiver', [p.name for p in stop[:6]])
            for n in (6, 20, 60, 129):
                self.assertEqual(stop[n].name, 'shiver', (sign, vertical, size, n))
            self.assertEqual(stop[-1].name, 'arrow')
            self.assertNotIn('brake', [p.name for p in stop])
            self.assertEqual([p.index for p in stop if p.name == 'shiver' and p.index == 0],
                             [0, 0, 0])
            self.assertEqual({p.index for p in stop if p.name == 'shiver'}, set(range(48)))

    def test_shake_rejects_jitter_drag_warps_and_circles(self):
        for trace, kwargs in [
                (self.strokes(size=6), {}), (self.strokes(size=23), {}),
                (self.strokes(ticks=20), {}), (self.strokes(count=2), {}),
                (self.strokes(count=3), {}), (self.strokes(size=300, ticks=1), {}),
                (self.strokes(), {'held': True}), (self.strokes(), {'secondary': True}),
                (self.strokes(), {'gestures': False}),
                ([(i*6, 0) for i in range(54)], {}),
                *[([(radius*cos(tau*i/16), radius*sin(tau*i/16)) for i in range(48)], {})
                  for radius in (12, 16, 50, 80)]]:
            motion = Motion(FRAMES)
            for i, (x, y) in enumerate(trace+[trace[-1]]*40):
                pose = motion.sample(i/60, x+610, y+350, **kwargs)
                self.assertNotEqual(pose.name, 'shiver', (trace[:3], i))

    def test_shake_cancel_and_cooldown(self):
        for interrupt, name in [((12, 0, False), ('walk', 'run')), ((0, 0, True), ('arrow',))]:
            motion = Motion(FRAMES)
            trace = self.strokes()+[(0, 0)]*12
            for i, point in enumerate(trace):
                pose = motion.sample(i/60, *point)
            self.assertEqual(pose.name, 'shiver')
            start = len(trace)
            self.assertIn(motion.sample(start/60, *interrupt).name, name)
            for i, point in enumerate(self.strokes()+[(0, 0)]*200, start+1):
                self.assertNotEqual(motion.sample(i/60, *point).name, 'shiver')
            for i, point in enumerate(trace, i+1):
                pose = motion.sample(i/60, *point)
            self.assertEqual(pose.name, 'shiver')

    def test_slow_hearts_and_ellipses_wait_for_a_real_stop(self):
        for hz, shape, reverse in product((30, 60, 90, 120), ('love', 'sparkle'), (-1, 1)):
            motion = Motion(FRAMES)
            count = round(2.25*hz)
            for i in range(count+1):
                angle = tau*(.528+reverse*i/count)
                if shape == 'love':
                    # At the two cusps the pointer can reverse within 3 px.
                    x = sin(angle)**3
                    y = (-13*cos(angle)+5*cos(2*angle)+2*cos(3*angle)+cos(4*angle))/16
                else:
                    x, y = cos(angle), sin(angle)
                px, py = round(520+39*x), round(200+37*y)
                self.assertNotIn(motion.sample(i/hz, px, py).name, ('love', 'sparkle', 'shiver'))
            for t in (.15, .32, .5):
                self.assertEqual(motion.sample(count/hz+t, px, py).name, shape)
            self.assertEqual(motion.drawing.points, [])
            self.assertNotEqual(motion.sample(count/hz+.52, px+12, py).name, shape)

    def test_z_direction_press_opt_out_and_shared_cooldown(self):
        vertices = [(20, 50), (160, 50), (20, 170), (160, 170)]
        path = [(x+(u-x)*i/20, y+(v-y)*i/20) for (x, y), (u, v)
                in zip(vertices, vertices[1:]) for i in range(20)]+[vertices[-1]]
        for line, kwargs in [(path[::-1], {}), (path, {'held': True}),
                             (path, {'gestures': False}), (path, {})]:
            motion = Motion(FRAMES)
            for i, point in enumerate(line+[line[-1]]*12):
                pose = motion.sample(i/60, *point, **kwargs)
            self.assertEqual(pose.name == 'yawn', line == path and not kwargs)
            self.assertFalse(motion.drawing.points)
        self.assertNotEqual(motion.sample(1.22, *path[-1], held=True).name, 'yawn')
        for i, point in enumerate(self.strokes()+[(0, 0)]*20, 75):
            self.assertNotEqual(motion.sample(i/60, *point).name, 'shiver')

    def test_sparkle_keeps_exact_clip_length_at_60_hz(self):
        points = [(320+round(82*cos(tau*i/64)), 270+round(72*sin(tau*i/64))) for i in range(65)]
        motion = Motion(FRAMES)
        poses = [motion.sample(i/60, *p) for i, p in enumerate([points[0]]*20+points+[points[-1]]*160)]
        self.assertEqual([p.index for p in poses if p.name == 'sparkle'],
                         [i//3 for i in range(3*FRAMES['sparkle'])])

    def test_drawing_is_relative_bounded_and_cleared(self):
        m = Motion(FRAMES)
        for i in range(500):
            m.sample(i/300, 5500+4*i, -1200)
            self.assertLessEqual(len(m.drawing.points), 256)
        self.assertEqual(m.drawing.points[0], (0., 0.))
        self.assertEqual(m.drawing.points[-1], (1996., 0.))
        m.sample(1.81, 7496, -1200)
        self.assertEqual(m.drawing.points, [])
        for held, enabled in ((True, True), (False, False)):
            m.reset()
            m.sample(2, 100, 125)
            m.sample(2.1, 140, 125)
            self.assertTrue(m.drawing.points)
            m.sample(2.2, 140, 125, held=held, gestures=enabled)
            self.assertFalse(m.drawing.points)
        m.reset()
        for t, x in [(3, 50), (3.04, 80), (3.08, 300), (3.12, 310)]:
            m.sample(t, x, 80)
        self.assertFalse(m.drawing.points)
        m.reset()
        self.assertFalse(m.drawing.wait)

    def test_ids_and_20_fps(self):
        self.assertEqual((len(REACTIONS), len(CURSORS + TOOLS)), (32, 32))
        self.assertEqual(set(REACTIONS + CURSORS + TOOLS), set(FRAMES))
        seen = {self.sample(i/60, 140, 120).index for i in range(60)}
        self.assertEqual(seen, set(range(FPS)))

    def test_named_roles_and_fallback(self):
        for i, role in enumerate(TOOLS, 1):
            self.assertEqual(self.sample(i*.04, 140, 120, role=role).name, role)
        self.assertEqual(self.sample(1.2, 140, 120, role='other').name, 'arrow')
        self.assertEqual(self.sample(1.3, 140, 120, role=None).name, 'arrow')

    def test_named_role_motion_click_and_drag_priority(self):
        self.assertEqual(self.sample(.04, 201, 120, role='link').name, 'run')
        self.assertEqual(self.sample(.14, 201, 120, role='link').name, 'brake')
        self.sample(.53, 201, 120, role='link')
        self.assertEqual(self.sample(.9, 201, 120, role='link').name, 'link')
        self.sample(.94, 201, 120, True, role='link')
        self.assertEqual(self.sample(.99, 201, 120, role='link').name, 'joy')
        self.sample(1.1, 201, 120, True, role='text')
        self.assertEqual(self.sample(1.2, 230, 113, True, role='text').name, 'text')
        self.assertEqual(self.sample(1.3, 230, 113, True, role='ew').name, 'ew')
        self.assertEqual(self.sample(1.4, 230, 113, True, role='no-drop').name, 'no-drop')
        self.assertEqual(self.sample(1.5, 230, 113, True).name, 'tug')


class GeometryTests(unittest.TestCase):
    def trace(self, points, bounds, size, gap, fps=60):
        """Check every displayed frame, including the two corners of a detour."""
        left, top, width, height = bounds
        place = Position(gap).place
        path = []
        for i, (x, y, action) in enumerate(points):
            px, py = place(i/fps, x, y, size, bounds, pose=action)
            self.assertTrue(left <= px <= left+width-size and top <= py <= top+height-size)
            self.assertTrue(px >= x+gap or px+size <= x-gap or py >= y+gap or py+size <= y-gap)
            if path:
                dx, dy = px-path[-1][0], py-path[-1][1]
                self.assertLessEqual(max(abs(dx), abs(dy)), 16, (i, x, y, action, dx, dy))
            path.append((px, py))
        return path

    def test_tug_into_both_lower_corners_and_back(self):
        # The old route changed sides at x=1295 in the 64 px, gap 8 case.
        # Also traverse a second monitor above and to the left of the origin.
        for size, gap, direction in product(SIZES, GAPS, (-1, 0, 1)):
            with self.subTest(size=size, gap=gap, direction=direction):
                left, top = (-1366, -768) if direction < 0 else (0, 0)
                bounds = left, top, 1366, 768
                points = []
                for d in range(280, -1, -2):
                    x = 1365-d if direction > 0 else d if direction < 0 else 683
                    points.append((left+x, top+767-d, 'tug'))
                # Let the normal follow lag settle before checking the anchor.
                returning = points[-2::-1]
                points += [points[-1]]*20
                turn = len(points)-1
                points += returning + [points[0]]*20
                path = self.trace(points, bounds, size, gap)
                x, y, _ = points[turn]
                self.assertEqual(path[turn], (min(max(x-size//2, left), left+1366-size),
                                              y-size-gap))
                x, y, _ = points[-1]
                self.assertEqual(path[-1][0], x-size//2)
                self.assertGreaterEqual(path[-1][1], y+gap)
                for indexes in (range(turn), range(turn, len(points))):
                    sides = set()
                    for i in indexes:
                        x, y, _ = points[i]
                        px, py = path[i]
                        if py-gap < y < py+size+gap:
                            sides.add(1 if px >= x+gap else -1)
                    self.assertEqual(len(sides), 1)
                    if direction:
                        self.assertEqual(sides, {-direction})

    def test_reverse_or_release_mid_swing(self):
        bounds = 0, 0, 1366, 768
        for size, gap in product(SIZES, GAPS):
            with self.subTest(size=size, gap=gap):
                down = [(1365-d, 767-d, 'tug') for d in range(240, -1, -2)]
                path = self.trace(down, bounds, size, gap)
                middle = [i for i, ((_, y, _), (_, py)) in enumerate(zip(down, path))
                          if py-gap < y < py+size+gap]
                i = middle[len(middle)//2]
                x, y, _ = down[i]
                # Neither a reversal nor a one-frame pause should restart
                # the crossing from its original side.
                self.trace(down[:i+1] + down[i::-1], bounds, size, gap)
                points = down[:i+1] + [(x, y, 'land')]*48 + [(x, y, 'arrow')]*40
                released = self.trace(points, bounds, size, gap)
                self.assertEqual(released[i+1:i+49], [path[i]]*48)

    def test_corner_drag_handoff_and_edge_retreat(self):
        for size, gap in product(SIZES, GAPS):
            with self.subTest(size=size, gap=gap):
                start = size+gap+16
                points = [(1365-d, 767-d, 'grabbing' if start-d < 12 else 'tug')
                          for d in range(start, -1, -2)]
                points += [(1365, 767, 'land')]*8
                points += [(1365-d, 767-d, 'arrow') for d in range(0, 280, 2)]
                self.trace(points, (0, 0, 1366, 768), size, gap)

    def test_drag_becomes_suspended_during_a_bottom_turn(self):
        # At x=850 switching lanes on suspension used to cause a 66 px
        # sideways jump while the pointer moved 6 px straight down.
        for x, y, dx, dy, size, gap in ((850, 655, 0, 6, 64, 8), (1250, 648, 0, 10, 64, 8),
                                        (1246, 655, 6, 6, 64, 8), (1180, 593, 6, 6, 96, 16)):
            with self.subTest(x=x, y=y, dx=dx, dy=dy, size=size, gap=gap):
                sample = Motion(FRAMES).sample
                points = []
                for i in range(130):
                    if 10 <= i < 45:
                        x, y = min(1365, x+dx), min(767, y+dy)
                    pose = sample(i*.016, x, y, held=0 < i < 45)
                    points.append((x, y, pose.name))
                self.assertEqual([points[i][2] for i in (9, 10, 16, 45, 129)],
                                 ['grab', 'grabbing', 'tug', 'land', 'arrow'])
                self.trace(points, (0, 0, 1366, 768), size, gap, fps=1/.016)

    def test_horizontal_retreat_along_top_and_bottom(self):
        for y, action in product((-768, -1), ('arrow', 'tug')):
            with self.subTest(y=y, action=action):
                points = [(x, y, action) for x in range(-301, 0, 2)]
                points += points[-2::-1]
                self.trace(points, (-1366, -768, 1366, 768), 96, 16)

    def test_release_while_crossing_then_reverse_or_stop(self):
        # Use the same button, motion and placement sequence as the X11 timer.
        # The last two paths return from the corner and stop during landing.
        bounds = 0, 0, 1366, 768
        for size, gap, release, reverse in ((64, 8, 86, True), (96, 16, 130, True),
                                             (40, 4, 102, False), (40, 16, 128, False)):
            with self.subTest(size=size, gap=gap):
                sample = Motion(FRAMES).sample
                place = Position(gap).place
                drag = range(300, release, -2) if reverse else range(0, release, 2)
                after = [release+2*j if reverse else release for j in range(72)]
                x, y = 1365-drag[0], 767-drag[0]
                sample(0., x, y)
                last = place(0., x, y, size, bounds)
                for i, d in enumerate([*drag, *after]):
                    t, x, y = (i+1)/60, 1365-d, 767-d
                    pose = sample(t, x, y, held=i < len(drag))
                    px, py = place(t, x, y, size, bounds, pose=pose.name)
                    if i == len(drag):
                        self.assertEqual(pose.name, 'land')
                    if i >= len(drag):
                        limit = 2 if pose.name == 'land' else 16
                        self.assertLessEqual(max(abs(px-last[0]), abs(py-last[1])), limit)
                        self.assertTrue(px >= x+gap or px+size <= x-gap
                                        or py >= y+gap or py+size <= y-gap)
                    last = px, py
                self.assertNotEqual(pose.name, 'land')

    def test_suspension_landing_and_return(self):
        p = Position()
        bounds = 0, 0, 800, 600
        self.assertEqual(p.place(0, 200, 200, 64, bounds), (208, 216))
        # A vertical stop also plays land, but has no preceding long drag.
        self.assertEqual(p.place(.02, 200, 200, 64, bounds, pose='land'), (208, 216))
        for i in range(2, 20):
            xy = p.place(i*.016, 200, 200, 64, bounds, pose='tug')
        self.assertEqual(xy, (168, 218))
        for i in range(20, 70):
            self.assertEqual(p.place(i*.016, 201, 199, 64, bounds, pose='land'), xy)
        points = [p.place(i*.016, 200, 200, 64, bounds) for i in range(70, 101)]
        self.assertLess(xy[0], points[0][0])
        self.assertLess(points[0][0], 180)
        self.assertTrue(all(0 <= b[0]-a[0] <= 10 for a, b in zip(points, points[1:])))
        self.assertEqual(points[-1], (208, 216))

    def test_hanging_edges_and_moving_pointer(self):
        bounds = -400, -200, 800, 600
        for size in SIZES:
            for gap in GAPS:
                p = Position(gap)
                for i, (x, y) in enumerate(((-400, -200), (399, -200), (399, 399),
                                             (200, 397), (0, 25), (-350, 377), (-400, 399))):
                    px, py = p.place(i*.016, x, y, size, bounds, pose='tug')
                    self.assertTrue(-400 <= px <= 400-size)
                    self.assertTrue(-200 <= py <= 400-size)
                    self.assertTrue(py >= y+gap or py+size <= y-gap)
                self.assertLess(py+size, 399)

    def test_fast_drag_cannot_hide_the_hotspot(self):
        p = Position()
        bounds = 0, 0, 800, 600
        for i in range(600):
            x, y = i*79 % 800, i*97 % 600
            action = ('arrow', 'tug', 'tug', 'land', 'arrow')[i % 5]
            px, py = p.place(i/60, x, y, 64, bounds, pose=action)
            self.assertTrue(px >= x+8 or px+64 <= x-8 or py >= y+8 or py+64 <= y-8)

    def test_slow_crossing_near_bottom_edge(self):
        for action in ('arrow', 'tug'):
            p = Position()
            previous = None
            for i, y in enumerate((*range(490, 551), *range(550, 464, -1))):
                px, py = p.place(i/60, 400, y, 64, (0, 0, 800, 600), pose=action)
                self.assertTrue(px >= 408 or px+64 <= 392 or py >= y+8 or py+64 <= y-8)
                if previous:
                    self.assertLess(abs(px-previous[0]), 20)
                    self.assertLess(abs(py-previous[1]), 20)
                previous = px, py

    def test_gap_choices_and_edge_safety(self):
        self.assertEqual(SIZES, (40, 48, 64, 80, 96))
        self.assertEqual(Position().gap, 8)
        bounds = 0, 0, 800, 500
        for gap in GAPS:
            for size in SIZES:
                p = Position(gap)
                self.assertEqual(p.place(0, 200, 200, size, bounds)[0], 200+gap)
                for i, x in enumerate((1, 799, 798, 717, 716, 200, 0), 1):
                    px, py = p.place(i*.016, x, 0, size, bounds)
                    self.assertTrue(px >= x+gap or px+size <= x-gap)
                    self.assertTrue(0 <= px <= 800-size and 0 <= py <= 500-size)

    def test_live_cursor_sizes_leave_room_above_and_below(self):
        # Required clearances from the 50% alpha edges of the native
        # cursors and companion silhouettes at 1× and 2×.
        bounds = 0, 0, 1200, 900
        self.assertEqual(Position().place(0, 200, 200, 64, bounds, cursor_size=32), (208, 216))
        for cursor, size, gap, pose in product((32, 48, 64, 96), SIZES, GAPS, ('arrow', 'tug')):
            index = SIZES.index(size)
            if cursor == 32:
                if pose == 'tug':
                    required = (21, 20, 19, 18, 17)[index]
                else:
                    required = (22, 21, 17 if gap == 4 else 16, 14, 9)[index]
            else:
                required = {48: 35, 64: 46, 96: 70}[cursor]
            for y in (250, 899):
                px, py = Position(gap).place(0, 500, y, size, bounds, pose=pose, cursor_size=cursor)
                self.assertEqual(px, 500-size//2 if pose == 'tug' else 500+gap)
                room = py-y if y == 250 else y-py-size
                self.assertGreaterEqual(room, required, (cursor, size, gap, pose, y))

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

    def test_short_work_area_keeps_controls_clear(self):
        panel = 20, 12, 448, 339
        self.assertEqual(Position().place(0, 200, 200, 64, (0, 0, 512, 500), panel)[1], 359)
        self.assertIsNone(Position().place(0, 200, 200, 64, (0, 0, 512, 384), panel))
        self.assertIsNotNone(Position().place(0, 490, 200, 64, (0, 0, 512, 384), panel))


if __name__ == '__main__':
    unittest.main()
