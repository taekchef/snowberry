"""Pure timing and positioning for the X11 companion. No window or input APIs."""
from dataclasses import dataclass
from math import atan2, degrees, exp, hypot

if __package__:
    from .gestures import Drawing
else:
    from gestures import Drawing

FPS = 20
COAST = .086
SIZES = (40, 48, 64, 80, 96)
GAPS = (4, 8, 16)
SENSITIVITY = {'calm': 1.25, 'normal': 1., 'quick': .8}
# Clockwise, in X11 coordinates with positive Y down.
OCTANTS = ('walk', 'glide', 'dive', 'glide', 'walk', 'climb', 'rise', 'climb')
STRIDES = ('walk', 'run', 'climb', 'glide', 'rise', 'dive')
DIRECTIONAL = ('walk', 'run', 'climb', 'glide', 'tug', 'brake')
GESTURES = ('shiver', 'sparkle', 'love', 'yawn')
EMOTES = ('shiver', 'sneeze', 'yawn', 'stretch', 'clap', 'laugh', 'surprise', 'idea',
          'cry', 'pout', 'sigh', 'love', 'sparkle', 'sweep', 'water', 'snack')
REACTIONS = ('walk', 'run', 'brake', 'joy', 'shy', 'nap', 'curious', 'dance', 'inspect', 'sing',
             'rise', 'dive', 'climb', 'glide', 'tug', 'land') + EMOTES
RESTS = (
    ('curious', 'inspect', 'sing', 'dance', 'arrow'),
    ('curious', 'sweep', 'water', 'snack', 'yawn', 'arrow'),
    ('stretch', 'clap', 'laugh', 'love', 'sparkle', 'arrow'),
    ('surprise', 'shiver', 'sneeze', 'idea', 'sparkle', 'arrow'),
)
CURSORS = ('arrow', 'grab', 'grabbing', 'person', 'context')
TOOLS = ('text', 'link', 'wait', 'progress', 'move', 'ew', 'ns', 'nwse', 'nesw',
         'unavailable', 'help', 'precision', 'no-drop', 'zoom-in', 'zoom-out',
         'pen', 'alternate', 'location', 'copy', 'alias', 'vertical-text', 'cell',
         'col', 'row', 'scroll', 'picker', 'erase')
NAMED = (*TOOLS, 'grab', 'grabbing', 'context', 'person')
POINTER_ROLES = ('arrow', *NAMED)
DRAG_TOOLS = ('text', 'vertical-text', 'precision', 'move', 'ew', 'ns', 'nwse', 'nesw',
              'no-drop', 'unavailable', 'col', 'row', 'copy', 'alias', 'cell',
              'zoom-in', 'zoom-out', 'pen', 'picker', 'erase', 'scroll')


@dataclass(frozen=True)
class Pose:
    name: str
    index: int
    mirror: bool
    idle: float


class Shake:
    """Recognize four strokes on one axis using only extrema, never a path."""

    def __init__(self):
        self.clear()

    def clear(self):
        self.started = self.ready = None
        self.x = self.y = 0.
        self.bounds = self.extreme = None

    def sample(self, now, x, y, previous):
        stamp, px, py = previous
        step = hypot(x-px, y-py)
        if now-stamp > .25 or step > 160:
            self.clear()
            return False
        dx, dy = x-px, y-py
        if self.ready:
            stop, cx, cy = self.ready
            if hypot(self.x+dx-cx, self.y+dy-cy) <= 4:
                self.x += dx
                self.y += dy
                if now-stop >= .090:
                    self.clear()
                    return True
                return False
            self.ready = None
        if self.started is not None and (now-self.started > .75 or now-self.last_move > .25):
            self.clear()
        if not step:
            return False
        self.x += dx
        self.y += dy
        x, y = self.x, self.y
        if self.started is None:
            self.started = stamp
            self.bounds = [0., 0., 0., 0.]
            self.strokes = 0
        self.last_move = now
        point = x, y
        for i in range(2):
            self.bounds[i] = min(self.bounds[i], point[i])
            self.bounds[i+2] = max(self.bounds[i+2], point[i])
        if not self.strokes:
            distance = abs(x), abs(y)
            if max(distance) < 24:
                return False
            self.axis = int(distance[1] > distance[0])
            self.direction = 1 if point[self.axis] > 0 else -1
            self.extreme = point[self.axis]
            self.strokes = 1
        else:
            value = point[self.axis]
            projected = (value-self.extreme)*self.direction
            if projected > 0:
                self.extreme = value
            elif projected <= -24:
                self.direction *= -1
                self.extreme = value
                self.strokes += 1
        # A small natural wobble is fine. A circle or a path that keeps
        # changing axes is not a deliberate back-and-forth gesture.
        span = [self.bounds[i+2]-self.bounds[i] for i in range(2)]
        if span[1-self.axis] > min(32, .70*span[self.axis]):
            self.clear()
        elif self.strokes >= 4:
            self.ready = now, x, y
        return False


class Motion:
    """Convert local pointer samples into 20 fps poses.

    Distances are logical display pixels. One fractional stride carries over
    between gaits and directions. No pointer samples leave this object.
    """

    def __init__(self, frames, sensitivity='normal'):
        self.frames = frames
        self.sensitivity = sensitivity
        self.shake = Shake()
        self.drawing = Drawing()
        self.gesture_after = -1.
        self.reset()

    def reset(self):
        self.last = None
        self.name = 'arrow'
        self.facing_right = False
        self.direction = self.pending = self.moved = None
        self.vector = 0., 0.
        self.phase, self.tempo = 0., 1.
        self.speed = 0.
        self.running = self.walking = False
        self.fast_at = -1.
        self.fast_distance = 0.
        self.ignore_buttons = self.secondary = False
        self.pressed = None
        self.dragging = self.tugging = False
        self.previous_click = None
        self.response = None
        self.role = None
        self.clear_gestures()
        self.next_rest = 0
        self.rest_choice = None

    def clear_gestures(self):
        self.shake.clear()
        self.drawing.clear()

    def _gesture(self, now, x, y, previous, blocked):
        if self.response and self.response[-1] in GESTURES:
            stamp, sx, sy, clip = self.response
            if (not blocked and now-stamp+1e-9 < self.frames[clip]/FPS
                    and hypot(x-sx, y-sy) < 12):
                return True
            self.response = None
            self.name = 'arrow'
            self.entered = now
        if blocked or now < self.gesture_after:
            self.clear_gestures()
            return False
        stamp, px, py = previous
        clip = ('shiver' if self.shake.sample(now, x, y, previous)
                else self.drawing.sample(now, x-px, y-py, now-stamp))
        if clip not in self.frames:
            return False
        self.clear_gestures()
        self.gesture_after = now+4
        self.response = now, x, y, clip
        self.previous_click = self.direction = self.pending = self.moved = None
        self.fast_distance = self.speed = 0.
        self.running = self.walking = False
        self.vector = 0., 0.
        return True

    def _click(self, now, x, y):
        count = 1
        if self.previous_click:
            stamp, start_x, start_y, old = self.previous_click
            if now-stamp <= .36 and hypot(x-start_x, y-start_y) < 9:
                count = old % 3 + 1
        self.previous_click = now, x, y, count
        name = ('joy', 'shy', 'dance')[count-1]
        self.response = now, x, y, name

    def _buttons(self, now, x, y, held, secondary):
        if self.previous_click and now-self.previous_click[0] > .36:
            self.previous_click = None
        if self.ignore_buttons:
            self.ignore_buttons = held or secondary
            return
        if secondary and not self.secondary and not held:
            self.previous_click = None
            self.response = now, x, y, 'context'
        self.secondary = secondary
        if held and self.pressed is None:
            self.pressed = now, x, y
        if self.pressed or secondary:
            self.running = self.walking = False
            self.fast_distance = self.speed = 0
        if self.pressed:
            stamp, start_x, start_y = self.pressed
            distance = hypot(x-start_x, y-start_y)
            if distance >= 6 or now-stamp >= .25:
                self.dragging = True
                self.previous_click = self.response = None
            if held and distance >= 24 and self.role not in DRAG_TOOLS:
                self.tugging = True
            if not held:
                if self.dragging:
                    self.response = now, x, y, 'land' if self.tugging else 'person'
                else:
                    self._click(now, x, y)
                self.pressed = None
                self.dragging = self.tugging = False
        if self.response:
            stamp, start_x, start_y, name = self.response
            if now-stamp >= self.frames[name]/FPS or hypot(x-start_x, y-start_y) > 12:
                self.response = None

    def _heading(self, dx, dy, now):
        # Sum recent displacement with a short exponential tail. A few pixels
        # of jitter near vertical or 22.5° boundaries should not turn her.
        gap = now-self.moved if self.moved is not None else COAST
        px, py = self.vector
        active = self.walking or self.tugging
        # Discard a tentative, isolated sideways twitch before a fresh start.
        twitch = (not px and py*dy < 0) or (not py and px*dx < 0)
        if gap >= COAST or (not active and twitch):
            self.pending = None
            px, py = 0., 0.
            if not self.tugging:
                self.direction = None
        fade = exp(-gap/.042)
        self.vector = vx, vy = px*fade+dx, py*fade+dy
        # A one-pixel wobble beside a two-pixel step needs a second sample.
        if hypot(vx, vy) < (1.8 if px or py else 2.25):
            self.pending = None
            return
        # Average successive vectors to cancel alternating pixel noise. Drop
        # one weak axis only when the other carries a clear direction.
        horizontal = 0. if abs(vx) < 1.5 <= abs(vy) else vx+px
        vertical = 0. if abs(vy) < 1.5 <= abs(vx) else vy+py
        angle = degrees(atan2(vertical, horizontal))
        sector = round(angle/45) % 8
        if self.direction is not None and active:
            delta = abs((angle-45*self.direction+180) % 360-180)
            if delta <= 22.5+6:
                self.pending = None
                return
            if not self.pending or self.pending[0] != sector:
                self.pending = sector, now
            # Require a sustained reversal before mirroring an active step.
            flip = sector not in (2, 6) and (sector in (7, 0, 1)) != self.facing_right
            if now-self.pending[1] < (.045 if flip or delta >= 135 else .016):
                return
        self.pending = None
        self.direction = sector
        if sector not in (2, 6):
            self.facing_right = sector in (7, 0, 1)

    def _travel(self, dt, dx, dy, now):
        distance = hypot(dx, dy)
        if now-self.active_at >= .2:
            # Keep sampling noise so it cannot look like a fresh start.
            if distance:
                self.moved = now
            self.running = self.walking = False
            self.direction = self.pending = None
            self.vector = 0., 0.
            self.speed = 0.
            return
        # Smooth a noisy trackpad, but react immediately to a single fast flick.
        instant = distance/dt
        self.speed += (min(instant, 3600)-self.speed) * (1-exp(-dt/.042))
        if not distance:
            if self.moved is not None and now-self.moved >= COAST:
                self.running = self.walking = False
                self.speed = 0.
            return
        self._heading(dx, dy, now)
        self.moved = now
        if self.direction is None:
            # Alternating one-pixel noise can have speed but no net travel.
            self.running = self.walking = False
            return
        factor = SENSITIVITY[self.sensitivity]
        sudden = distance > 12 and instant > 1080*factor
        self.running = self.speed > (445 if self.running else 700)*factor or sudden
        self.walking = self.speed > (20 if self.walking else 44) or sudden
        if self.running:
            if now-self.fast_at >= .175:
                self.fast_distance = 0.
            self.fast_distance += distance
            self.fast_at = now

    def _stride(self, name, dt):
        # Integrate elapsed time and preserve the fractional step
        # across 22-frame walking, 14-frame running and 16-frame climbs.
        if self.running:
            rate = .90 + .36*clamp((self.speed-445)/(1650-445), 0., 1.)
        else:
            rate = .78 + .42*clamp((self.speed-45)/(560-45), 0., 1.)
        if self.name not in STRIDES:
            self.phase, self.tempo = 0., rate
        else:
            stride_speed = self.tempo/self.frames[self.name]
            self.phase = (self.phase + dt*FPS*stride_speed) % 1.
            # Smooth cycles per second even when the new clip has fewer frames.
            self.tempo = stride_speed*self.frames[name]
            self.tempo += (rate-self.tempo)*(1-exp(-dt/.07))
        return int(self.phase*self.frames[name]) % self.frames[name]

    def _rest(self, idle):
        # Two hello loops, then a set of idle beats ending in a quiet nap.
        if idle < 6:
            return 'arrow'
        elapsed = idle-6
        if self.rest_choice is None:
            self.rest_choice = self.next_rest
            self.next_rest = (self.next_rest+1) % len(RESTS)
        for name in RESTS[self.rest_choice]:
            if name not in self.frames:
                continue
            length = self.frames[name]/FPS
            if elapsed < length:
                return name
            elapsed -= length
        return 'nap'

    def _action(self, now, idle):
        if self.tugging:
            return 'tug'
        if self.pressed:
            if self.role in DRAG_TOOLS:
                return self.role
            if self.dragging:
                return 'grabbing'
            # Keep the previous pose through a light tap.
            return 'grab' if now-self.pressed[0] >= .10 else self.name
        if self.secondary:
            return 'context'
        if self.response:
            return self.response[-1]
        if self.walking or self.running:
            step = OCTANTS[self.direction] if self.direction is not None else 'walk'
            return 'run' if self.running and step == 'walk' else step
        if (not self.shake.ready and not self.drawing.pending
                and self.fast_distance > 38 and now-self.fast_at < .175
                and self.moved is not None and now-self.moved >= COAST):
            self.fast_distance = 0.
            return 'land' if self.direction in (2, 6) else 'brake'
        if self.name in ('brake', 'land') and now-self.entered < self.frames[self.name]/FPS:
            return self.name
        if self.role and (self.role in ('wait', 'progress') or idle < 6 or now-self.role_at < 6):
            return self.role
        return self._rest(idle)

    def sample(self, now, x, y, held=False, secondary=False, role=None, gestures=True):
        if self.last is not None and now-self.last[0] > .45:
            # Ignore jumps after suspend or a display reconfiguration.
            self.reset()
        if self.last is None:
            self.entered = self.active_at = now
            self.ignore_buttons = held or secondary
            self.anchor_x, self.anchor_y = x, y
            self.last = now, x, y
        stamp, prev_x, prev_y = self.last
        self.last = now, x, y
        dt = max(1/1000, now-stamp)
        dx, dy = x-prev_x, y-prev_y
        # Count net travel separately from raw samples. A nudge after a
        # pause wakes her immediately, but a vibrating pen can still rest.
        progress = (dx or dy) and (
            self.moved is None or now-self.moved >= COAST or role != self.role
            or hypot(x-self.anchor_x, y-self.anchor_y) >= 4)
        if progress or held or self.pressed or secondary or self.secondary:
            self.anchor_x, self.anchor_y = x, y
            self.active_at = now
            self.rest_choice = None
        idle = now-self.active_at
        if role != self.role:
            self.role = role if role in NAMED and role in self.frames else None
            self.role_at = now
        blocked = not gestures or held or secondary or self.pressed or self.secondary or self.ignore_buttons
        if not self._gesture(now, x, y, (stamp, prev_x, prev_y), blocked):
            self._travel(dt, dx, dy, now)
        self._buttons(now, x, y, held, secondary)
        name = self._action(now, idle)
        if name != self.name or self.response and self.response[0] == now:
            self.entered = now
        frame = int((now-self.entered)*FPS + 1e-8)
        if name == 'tug':
            # Mirroring reverses the swing. The opposite half-cycle keeps the
            # body on its current arc, even after several turns in one drag.
            if self.name != 'tug':
                self.tug_start_right = self.facing_right
            if self.tug_start_right != self.facing_right:
                frame += self.frames[name]//2
        if name in STRIDES:
            index = self._stride(name, dt)
        elif name in ('joy', 'shy', 'brake', 'land') or name in EMOTES:
            index = min(frame, self.frames[name]-1)
        else:
            index = frame % self.frames[name]
        self.name = name
        return Pose(name, index, name in DIRECTIONAL and self.facing_right, idle)


def clamp(value, a, b):
    return min(max(value, a), b)


def ease(t):
    t = clamp(t, 0., 1.)
    return t*t*(3-2*t)


class Position:
    """Follow beside the pointer, hang under it during a tug, then ease back."""

    HANDOFF = .25
    ARC_SPEED = 440

    def __init__(self, gap=8):
        self.gap = gap
        self.last = None
        self.on_right = self.below = True
        self.hanging = False
        self.slide_until = 0.
        self.arc = None
        self.paused_arc = False

    def _detour(self, start, end, size, side):
        # Offsets are relative to the pointer, so a drag can keep moving and
        # even reverse mid-swing. Turn a corner only on a clear axis.
        x, y = start
        target_y = end[1]
        lo, hi = -size-self.gap, self.gap
        corners = [start]
        if (target_y <= lo < y) or (target_y >= hi > y):
            if lo < y < hi:
                # A reversal during the vertical leg must stay on that side.
                side = hi if x >= hi else lo
            corners.extend(((side, y), (side, target_y)))
        corners.append(end)
        return corners

    def _follow_arc(self, now, room, closing):
        start, path = self.arc
        # Finish the sideways leg before the vertical gap closes. Spread
        # any extra travel over the available ticks instead of snapping.
        if len(path) == 4 and closing > 0:
            stamp = self.last[0]
            ticks = 1+max(0, room)/closing
            remaining = abs(path[1][0]-path[0][0])/self.ARC_SPEED - (stamp-start)
            start -= max(0., remaining/ticks - (now-stamp))
            self.arc = start, path
        distance = max(0., now-start)*self.ARC_SPEED
        for (x, y), (end_x, end_y) in zip(path, path[1:]):
            length = hypot(end_x-x, end_y-y)
            if distance < length:
                p = ease(distance/length)
                return x+(end_x-x)*p, y+(end_y-y)*p
            distance -= length
        self.arc = None
        return path[-1]

    def place(self, now, x, y, size, bounds, panel=None, pose='arrow', cursor_size=0):
        sx, sy, width, height = bounds
        right = sx+width-size
        bottom = sy+height-size
        if right < sx or bottom < sy:
            return None
        gap, hysteresis = self.gap, 18
        pointer = x, y, size, bounds
        continuous = False
        if self.last:
            stamp, px, py, previous = self.last
            old_x, old_y, old_size, old_bounds = previous
            continuous = (old_size == size and old_bounds == bounds and 0 <= now-stamp < .09
                          and hypot(x-old_x, y-old_y) <= size/2)
        if not continuous:
            self.arc = None
            self.paused_arc = False
        hanging = pose == 'tug' or (pose == 'land' and self.hanging)
        changed = self.hanging != hanging
        if changed:
            self.slide_until = now+self.HANDOFF
            self.hanging = hanging
        sliding = now < self.slide_until
        # Keep the landing exactly where the last suspended frame appeared,
        # unless a monitor change or a moving pointer needs the space.
        if self.last and hanging and pose == 'land':
            if continuous and px-gap < x < px+size+gap and py-gap < y < py+size+gap:
                # A release can freeze the middle of a turn. If a small
                # reversal closes the gap, move just enough to restore it.
                edges = ((x+gap, py), (x-size-gap, py), (px, y+gap), (px, y-size-gap))
                clear = [(u, v) for u, v in edges if sx <= u <= right and sy <= v <= bottom]
                if clear:
                    px, py = min(clear, key=lambda p: hypot(p[0]-px, p[1]-py))
            if (sx <= px <= right and sy <= py <= bottom
                    and (py >= y+gap or py+size <= y-gap
                         or px >= x+gap or px+size <= x-gap)):
                # Remember an interrupted turn so we can restart it from
                # the point where the landing animation finishes.
                self.paused_arc = self.paused_arc or self.arc is not None
                self.arc = None
                self.last = now, px, py, pointer
                return round(px), round(py)

        old_side = self.on_right
        # Near the bottom-right corner, let the normal side switch finish
        # while the sprite can still pass underneath the pointer.
        near_bottom = y+size*1.5-bottom
        margin = 0 if hanging else clamp(near_bottom, 0, size*.75)
        if self.on_right and x+gap+margin > right:
            self.on_right = False
        elif not self.on_right and x+gap+margin+hysteresis <= right:
            self.on_right = True
        if not self.on_right and x-size-gap < sx and x+gap <= right:
            self.on_right = True
        # Leave room for the strawberry tip. A 32 px pointer pairs well
        # with the three smaller sizes and a 48 px one with the larger two.
        clearance = max(gap+size//8, 18 if size < 64 else 12)
        if size >= 80:
            clearance = max(clearance, 20)
        suspension = max(gap+round(size*5/32), 24 if size >= 80 else 18)
        above = gap
        if cursor_size:
            # Allow for the whole live pointer in logical pixels, including
            # off-center tips such as copy, hand, pen and location. The
            # smallest companions have less transparent margin at the ears.
            if cursor_size <= 32:
                normal = 22 if size < 64 else (17 if gap < 8 else 16)
                below = 21 if size < 64 else 19
                above = max(gap, 24 if hanging else normal)
            else:
                normal = below = (3*cursor_size+3)//4
                above = normal+2
            clearance = max(clearance, normal)
            suspension = max(suspension, below)
        lower = max(clearance, suspension)
        # Allow time to move sideways before the bottom clips the gap.
        # On a short monitor preserve the upper anchor and its hysteresis.
        reserve = min(max(16, size/3), max(0, height-2*size-above-lower-hysteresis))
        threshold = lower + reserve
        old_below = self.below
        if self.below and y+threshold > bottom:
            self.below = False
        elif not self.below and y+threshold+hysteresis <= bottom:
            self.below = True
        if y-size-above < sy and y+lower <= bottom:
            self.below = True
        side = x+gap if self.on_right else x-size-gap
        ideal_x = x-size/2 if hanging else side
        pad = suspension if hanging else clearance
        ideal_y = y+pad if self.below else y-size-above
        tx, ty = ideal_x, ideal_y
        if self.last and (old_side == self.on_right or hanging):
            damping = exp(-max(0., now-stamp)/(.065 if sliding and not hanging else .038))
            limit = size if sliding else size*(.20 if hanging else .35)
            tx += clamp((px-tx)*damping, -limit, limit)
            ty += clamp((py-ty)*damping, -limit, limit)
        # A short horizontal glide is safe under the pointer. Keep clear of
        # its hotspot even on fast diagonals and very narrow displays.
        if not hanging and not sliding:
            tx = max(tx, ideal_x) if self.on_right else min(tx, ideal_x)
        ty = max(ty, ideal_y) if self.below else min(ty, ideal_y)
        switching = old_below != self.below or (not hanging and old_side != self.on_right)
        handoff = changed and (near_bottom > 0 or self.arc)
        if continuous and (switching or self.paused_arc or handoff):
            # Pick the roomier lane for the whole swing, never reselect it
            # while a diagonal drag crosses the ordinary side threshold.
            via = side-x
            if hanging:
                through_right = x <= sx+width/2
                if sliding and not self.below:
                    # A new tug can start halfway through a bottom turn.
                    # Keep the nearer lane if it will stay open long enough.
                    near_right = px+size/2 > old_x
                    room = right-x-gap if near_right else x-size-gap-sx
                    approach = x-old_x if near_right else old_x-x
                    if room >= max(0., approach)*self.HANDOFF/max(.001, now-stamp):
                        through_right = near_right
                via = gap if through_right else -size-gap
            path = self._detour((px-old_x, py-old_y), (ideal_x-x, ideal_y-y), size, via)
            self.arc = stamp, path
            self.paused_arc = False
        if self.arc:
            # Keep the planned side if a fast flick consumes the reserve.
            _, path = self.arc
            side = x+path[1][0]
            room = y-size-gap-sy if self.below else bottom-y-gap
            closing = old_y-y if self.below else y-old_y
            dx, dy = self._follow_arc(now, room, closing)
            tx, ty = x+dx, y+dy
        tx, ty = clamp(tx, sx, right), clamp(ty, sy, bottom)
        if tx-gap < x < tx+size+gap and ty-gap < y < ty+size+gap:
            if self.arc and sx <= side <= right and (side >= x+gap or side+size <= x-gap):
                tx = side
            elif y-size-gap >= sy:
                ty = y-size-gap
            elif y+gap <= bottom:
                ty = y+gap
            elif x+gap <= right:
                tx = x+gap
            elif x-size-gap >= sx:
                tx = x-size-gap
            else:
                return None
        # While using the controls, let the pet sit alongside the panel.
        if panel and not hanging:
            ax, ay, w, h = panel
            if ax <= x < ax+w and ay <= y < ay+h:
                if ax+w+gap <= right:
                    tx = ax+w+gap
                elif ax-gap-size >= sx:
                    tx = ax-gap-size
                elif ay+h+gap <= bottom:
                    ty = ay+h+gap
                elif ay-gap-size >= sy:
                    ty = ay-gap-size
                else:
                    return None
        self.last = now, tx, ty, pointer
        return round(tx), round(ty)
