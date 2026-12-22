"""Regress the shape of the head without requiring Blender or reference images."""
from math import cos, radians, sin, sqrt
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
        ratio = face['radius'](-.33)/face['radius'](.067)
        self.assertTrue(1.064 < ratio < 1.077)
        rows = [k/100 for k in range(-85, 41)]
        tip = max(rows, key=lambda z: forward(0,z))
        self.assertTrue(-.48 < tip < -.44)
        self.assertTrue(.24 < relief(0,tip) < .259)
        # A compact muzzle projects from the brow, never a long cone.
        self.assertTrue(.229 < forward(0,tip)-forward(0,.07) < .247)
        # Full lower lip turns gradually into the chin in profile.
        self.assertTrue(.198 < relief(0,-.75) < .213)
        self.assertGreater(relief(0,-.55), relief(0,-.75) + .04)
        self.assertGreater(relief(0,-.75), relief(0,-.89) + .04)
        self.assertGreater(forward(0,tip), forward(0,-.49))
        self.assertGreater(forward(0,-.49), forward(0,-.75))

    def test_eye_beds_and_cheek_pads(self):
        # The bridge dips just under the analytic ellipsoid. On either
        # side the cheek catches up with the corner of the eye.
        self.assertAlmostEqual(relief(0,.064), -.0065, delta=.004)
        for x in (-.43,.43):
            self.assertAlmostEqual(relief(x,.064), .009, delta=.005)
            self.assertAlmostEqual(relief(x,-.37), .179, delta=.009)
            self.assertGreater(relief(x,-.37)-relief(x,-.06), .123)
        for x in (-.72,.72):
            self.assertGreater(relief(x,.064), .037)
            self.assertGreater(relief(x,-.40), .252)
        for z in (-.78,-.52,-.37,-.18,-.05,.06,.24,.48):
            self.assertAlmostEqual(forward(-.56,z),forward(.56,z))

    def test_bridge_leads_into_a_lower_round_muzzle(self):
        # A single bulge across the whole face gives a horizontal band
        # below the eyes. The side cheek should turn before the muzzle.
        def peak(x):
            return max(range(-64, -19), key=lambda j: forward(x, j/100))
        self.assertGreaterEqual(peak(.72)-peak(0), 6)
        center = [forward(0, k/100) for k in range(-45, 36)]
        self.assertTrue(all(a>b for a,b in zip(center,center[1:])))
        self.assertGreater(forward(0,-.32)-forward(0,-.18),
                           1.7*(forward(0,.06)-forward(0,.20)))
        # Reduce the step between the bridge and the two eye beds.
        step = forward(0,.067)-forward(.43,.067)
        self.assertTrue(.067 < step < .084)

    def test_cheek_wrap_at_temple(self):
        # An ellipse can reproduce the outline facing forward but makes
        # the cheek vanish on a turn. Check its off-axis projection too.
        for x in (-.75, -.60, .60, .75):
            pad = .235 if abs(x)==.60 else .272
            self.assertAlmostEqual(relief(x,-.4), pad, delta=.008)
            self.assertAlmostEqual(relief(x,.335), .007, delta=.004)
        # The nape carries more volume below the eye line. A second
        # cheek at the rear makes the head look wedge-shaped in profile.
        def back(z):
            return face['occiput'](z)-face['cheek_shift'](z)
        peak = max(range(-70, 81), key=lambda i: back(i/100))
        self.assertTrue(-6 <= peak <= 0)
        self.assertTrue(.070 < back(0)-back(-.4) < .086)
        self.assertTrue(.027 < back(-.55)-back(.55) < .043)
        rows = [back(i/100) for i in range(-80, 81)]
        self.assertTrue(all(a+c < 2*b for a,b,c in zip(rows, rows[1:], rows[2:])))

    def test_nape_has_one_continuous_arc(self):
        # Concavity alone still admits a central bulge with two flat spots.
        # Bound both curvature and how quickly it changes from crown to nape.
        def rear(z):
            return face['occiput'](z)-face['cheek_shift'](z)
        width = 2*face['radius'](-.326)
        for z, fraction in ((.78,.321), (.55,.407), (0,.491), (-.58,.410), (-.75,.334)):
            self.assertAlmostEqual(rear(z)/width, fraction, delta=.006)
        step = .04
        curvature = []
        for i in range(-20, 24):
            z = i*step
            left, mid, right = rear(z-step), rear(z), rear(z+step)
            slope = (right-left)/(2*step)
            k = (2*mid-left-right)/(step**2*(1+slope**2)**1.5)
            self.assertTrue(.69 < k < 1.23, (z,k))
            curvature.append(k)
        self.assertLess(max(abs(a-b) for a,b in zip(curvature,curvature[1:])), .09)

    def test_frontal_landmarks(self):
        # The eye line to crown measures about 46.5% of the head width.
        # Measure the mesh in its own domain, never extrapolate the spline.
        pitch = .043
        eye = face['IRIS_Z']
        def height(h, y):
            return h*cos(pitch)+y*sin(pitch)
        level = height(eye, face['front'](face['IRIS_X'], eye))
        width = 2*face['radius'](-.326)
        crown = max(height(z, face['occiput'](z)-face['cheek_shift'](z))
                    for z in (face['Z'][-1]-i*.001 for i in range(137)))
        self.assertAlmostEqual((crown-level)/width, .465, delta=.005)
        brow = face['BROW_Z']
        brow_top = height(brow,face['front'](face['BROW_X'], brow))
        self.assertAlmostEqual((brow_top-level)/width, .202, delta=.005)
        for row, fraction in ((.33,.645),(.25,.751),(.2,.796),(.10,.873),
                              (0,.946),(-.15,1.),(-.30,.916)):
            z=(level+row*width)/cos(pitch)
            self.assertAlmostEqual(2*face['radius'](z)/width, fraction, delta=.009)

    def test_rounded_dome_through_a_turn(self):
        # Measure both silhouettes, including the rear and the lifted
        # cheek. A front projection alone missed the pointy side profile.
        rows = [[face['head_point'](i/192,j/136) for i in range(192)]
                for j in range(137)]
        h = face['Z'][-1]-face['Z'][0]
        for angle,ratio in ((0,.914),(35,.884),(55,.869),(70,.880),(90,.871)):
            a,b=cos(radians(angle)),sin(radians(angle))
            spans = [[a*x-b*y for x,y,_ in row] for row in rows]
            width = max(map(max, spans))-min(map(min, spans))
            upper = [span for span,row in zip(spans,rows) if row[0][2]>.61]
            cap_width = max(map(max, upper))-min(map(min, upper))
            self.assertAlmostEqual(h/width,ratio,delta=.006,msg=f'{angle}°')
            cap = {0:.733, 35:.704, 55:.692, 70:.703, 90:.698}
            self.assertAlmostEqual(cap_width/width, cap[angle], delta=.007, msg=f'{angle}°')

    def test_oblique_eye_plane(self):
        # Two chords through the same eye bed. Turning the head should
        # keep the near eye round without pinching off the far eye.
        a = radians(38)
        span = .195
        width = 2*face['radius'](-.326)
        for z in (0., face['IRIS_Z'], .14):
            for side in (-1, 1):
                x = side*face['IRIS_X']

                def project(u):
                    return u*cos(a)-forward(u,z)*sin(a)

                diameter = (project(x+span)-project(x-span))/width
                if side > 0:
                    self.assertTrue(.188 < diameter < .199, (z, diameter))
                else:
                    self.assertTrue(.079 < diameter < .09, (z, diameter))

    def test_oblique_brow_outline(self):
        # A horizontal slice of the actual mesh projects to a single
        # support value. The forehead should not fold inwards between
        # consecutive slices as the head turns away from the camera.
        rows = []
        for j in range(68, 123):
            row = [face['head_point'](i/192, j/136) for i in range(49)]
            z = row[0][2]
            if .22 <= z <= .825:
                rows.append((z, row))
        self.assertGreater(len(rows), 24)
        for angle in (20, 35, 45, 55, 70, 90):
            a, b = cos(radians(angle)), -sin(radians(angle))
            profile = [(z, max(a*x+b*y for x,y,_ in row)) for z,row in rows]
            dent = max(y0+(y2-y0)*(z1-z0)/(z2-z0)-y1
                       for i,(z0,y0) in enumerate(profile)
                       for j,(z1,y1) in enumerate(profile[i+1:], i+1)
                       for z2,y2 in profile[j+1:])
            self.assertLess(dent, .0015, f'{angle}°')

    def test_rear_cheek_turns_up_without_denting(self):
        point = face['head_point']
        for v in (.16, .2, .24, .28):
            mid = point(0, v)[2]
            # Leave the central chin alone. Raise the rounded corner at
            # the back of each cheek as it approaches the shirt collar.
            self.assertAlmostEqual(point(.5, v)[2], mid)
            for side in (-1, 1):
                turn = point(.37*side, v)[2]-mid
                target = {.16:.044, .2:.058, .24:.066, .28:.064}
                self.assertAlmostEqual(turn,target[v],delta=.005)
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
