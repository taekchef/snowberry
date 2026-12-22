"""Project an evaluated pose onto the named pivots and soft leg hooks."""
from mathutils import Quaternion, Vector
from body import SHOULDER, FOOT
from face import ear_angles, front, smooth, CENTER, BROW_X, BROW_Z, IRIS_X, IRIS_Z
from props import Props


def surface_normal(x, z):
    """Outward normal of the painted face, where y = front(x, z)."""
    h = .0005
    return Vector((front(x+h, z)-front(x-h, z), -2*h,
                   front(x, z+h)-front(x, z-h))).normalized()


def place_brow(brow, x, z, angle, pinch):
    # After the expressive tilt, align the patch with the new forehead
    # tangent. Translation alone cuts the inner edge off a raised brow.
    tilt = Quaternion((0., 1., 0.), angle)
    normal = tilt @ surface_normal(x, BROW_Z)
    align = normal.rotation_difference(surface_normal(x, z))
    # The wider optical brow spans two curvatures. When the tips slope
    # down steeply, give the fading rim a little more room to turn.
    lift = .022*max(0., abs(angle)-.306)+.0065*pinch
    lift += .0026*smooth((abs(angle)-.124)/.185)*(1.-.56*pinch)
    # A full-width tilted brow spans the steepest part of the temple.
    # Keep its outermost feathered vertices clear between the keys too.
    lift += .0073*smooth((abs(angle)-.063)/.135)*(1.-pinch)
    brow.scale = (1.-.205*pinch,)*3
    brow.location = (x, front(x, z)-.0015-lift, z)
    brow.rotation_euler = (align @ tilt).to_euler()


def show(node, visible):
    node.scale = (1.,)*3 if visible else (.00001,)*3


class Rig:
    def __init__(self, model):
        self.f = model
        self.props = Props(model)
        self.controls = [model.root, model.body, model.neck, model.head, model.skirt, model.collar,
                         *model.ears, *model.arms, *model.feet, model.smile,
                         model.mouth, model.oh, model.pout, model.frown, model.gasp, model.blush,
                         *self.props.nodes.values(), self.props.rotor, *model.chattering,
                         *model.scowls,*model.star_eyes]
        if model.hat:
            self.controls.extend((model.hat, model.top))
        for eye in model.eyes:
            self.controls.extend(eye)
        for arm in model.arms:
            arm.rotation_mode = 'QUATERNION'

    def apply(self, p, turn=0):
        f = self.f
        f.root.location = (p.dx, p.depth, p.jump)
        f.root.rotation_euler = (0, 0, turn+p.turn)
        f.body.scale = (1/p.squash**.32, 1/p.squash**.15, p.squash)
        f.body.rotation_euler = (p.forward, p.lean, 0)
        f.skirt.rotation_euler = (0, .161*p.curl, p.swing*.21)
        f.collar.rotation_euler = (0, .059*p.swing, 0)
        f.head.rotation_euler = (p.pitch, p.tilt, p.yaw)
        # Keep most of the squash in the torso. Counter-scale in the
        # hips' axes, before the head rotates, so a sideways glance cannot
        # shear the cheeks. Keep the pivot attached to the upper neck.
        rebound = p.squash**.8
        f.neck.scale = (rebound**.32, rebound**.15, 1/rebound)
        f.neck.location = (0., -.013, CENTER-.703+.009*(p.happy+p.oh)-p.neck_drop)
        f.head.location = f.head.rotation_euler.to_matrix() @ Vector((0, 0, .703))
        if f.hat:
            f.hat.rotation_euler = (.044+.096*p.curl, -.21*p.curl, p.swing*.21)
            f.top.rotation_euler = (0, .4*p.flutter+.49*p.curl, .41*p.swing)
        for i, s in enumerate((-1, 1)):
            f.ears[i].rotation_euler = ear_angles(s, p.flutter, p.curl)
            lid, curved, brow, glance, lowered, rest, wide, tight, worried = f.eyes[i]
            shut = p.blink_l if s == -1 else p.blink_r
            open_eye = shut < .34 and not p.startled and not p.scowl
            show(f.scowls[i], shut < .34 and p.scowl)
            show(f.star_eyes[i], p.twinkle)
            show(glance, not p.twinkle)
            show(lid, open_eye and p.worry <= .52)
            show(worried, open_eye and p.worry > .52)
            show(wide, shut < .34 and p.startled)
            show(lowered, .34 <= shut < .785)
            show(curved, shut >= .785 and not (p.sleep or p.squeeze))
            show(rest, shut >= .785 and p.sleep and not p.squeeze)
            show(tight, shut >= .785 and p.squeeze)
            bx = BROW_X*s
            # Concern draws the two round markings into shorter sloped
            # strokes. Keep their inside corners clear of the eyelids.
            pinch = smooth((p.worry-.49)/.20)
            bz = BROW_Z+.68*p.brow+.014*shut+.018*p.worry*s
            bz += pinch*(.026-.021*s)
            angle = .262*p.worry+.239*max(0., p.worry)-.412*p.brow
            place_brow(brow, bx, bz, s*(angle+.146*pinch), pinch)
            x = .027*p.look
            z = .024*p.look_z
            glance.location = (x, front(s*IRIS_X+x, IRIS_Z+z)-front(s*IRIS_X, IRIS_Z), z)
            arm = f.arms[i]
            target = Vector(p.left if i == 0 else p.right)
            arm.location = (SHOULDER[0]*s, SHOULDER[1]-max(0, -target.y-.32)*.499, SHOULDER[2])
            ray = target-arm.location
            arm.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(ray)
            arm.scale = (1, 1, min(1.49, max(.807, ray.length/.659)))
            foot = f.feet[i]
            lift = p.foot_l if i == 0 else p.foot_r
            kick = p.kick_l if i == 0 else p.kick_r
            foot.location = (FOOT[0]*s, FOOT[1]+kick, FOOT[2]+lift)
            foot.rotation_euler = (kick*.79, -.364*s*p.jump, 0.)
        gasp = p.startled or p.gasp
        round_mouth = not gasp and p.oh > .34
        pout = not (gasp or round_mouth) and p.pout
        frown = not (gasp or round_mouth or pout) and p.frown
        smiling = not (gasp or round_mouth or pout or frown or p.chatter)
        for shape, node in enumerate(f.chattering, 1):
            show(node, p.chatter == shape)
        show(f.smile, smiling)
        show(f.mouth, smiling and p.happy >= .34)
        show(f.oh, round_mouth)
        show(f.pout, pout)
        show(f.frown, frown)
        show(f.gasp, gasp)
        show(f.blush, p.blush)
        for name, node in self.props.nodes.items():
            pos, angles, scale = p.props.get(name, ((0, 0, .802), (0, 0, 0), .00001))
            node.location, node.rotation_euler = pos, angles
            node.scale = (scale,)*3
        self.props.rotor.rotation_euler.y = p.rotor
