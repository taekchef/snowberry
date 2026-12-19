"""Pure timing and positioning for the X11 companion. No window or input APIs."""
from dataclasses import dataclass
from math import exp, hypot

FPS = 20
SIZES = (48, 64, 96)
OUTFITS = ('berry', 'daisy')
WALK = ('walk', 'run')
DIRECTIONAL = (*WALK, 'brake')
REACTIONS = ('walk', 'run', 'brake', 'joy', 'shy', 'nap', 'curious', 'dance', 'inspect', 'sing')
CURSORS = ('arrow', 'grab', 'grabbing', 'person', 'context')


@dataclass(frozen=True)
class Pose:
    name: str
    index: int
    mirror: bool
    idle: float


class Motion:
    """Convert local pointer samples into 20 fps poses.

    Distances are logical display pixels. The fractional stride carries over
    between walk and run. No pointer samples leave this object.
    """

    def __init__(self, frames):
        self.frames = frames
        self.reset()

    def reset(self):
        self.last = None
        self.name = 'arrow'
        self.facing_right = False
        self.direction_delta = 0.
        self.speed = 0.
        self.running = self.walking = False
        self.fast_at = -1.
        self.fast_distance = 0.
        self.ignore_buttons = self.secondary = False
        self.pressed = None
        self.dragging = False
        self.previous_click = None
        self.response = None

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
            self.moved = None
        if self.pressed:
            stamp, start_x, start_y = self.pressed
            if hypot(x-start_x, y-start_y) >= 6 or now-stamp >= .32:
                self.dragging = True
                self.previous_click = self.response = None
            if not held:
                if self.dragging:
                    self.response = now, x, y, 'person'
                else:
                    self._click(now, x, y)
                self.pressed = None
                self.dragging = False
        if self.response:
            stamp, start_x, start_y, name = self.response
            if now-stamp >= self.frames[name]/FPS or hypot(x-start_x, y-start_y) > 12:
                self.response = None

    def _travel(self, dt, dx, dy, now):
        distance = hypot(dx, dy)
        # Smooth a noisy trackpad, but react immediately to a single fast flick.
        instant = distance/dt
        self.speed += (min(instant, 3600)-self.speed) * (1-exp(-dt/.042))
        if not distance:
            if self.moved is not None and now-self.moved >= .086:
                self.running = self.walking = False
                self.speed = 0.
            return
        self.moved = now
        sudden = distance > 12 and instant > 1080
        self.running = self.speed > (445 if self.running else 700) or sudden
        self.walking = self.speed > (20 if self.walking else 44) or sudden
        if self.running:
            if now-self.fast_at >= .175:
                self.fast_distance = 0.
            self.fast_distance += distance
            self.fast_at = now
        if self.direction_delta*dx < 0:
            self.direction_delta = 0
        self.direction_delta += dx
        if abs(self.direction_delta) >= 4:
            self.facing_right = self.direction_delta > 0
            self.direction_delta = 0.

    def _rest(self, idle):
        # Two hello loops, then a set of idle beats ending in a quiet nap.
        if idle < 6:
            return 'arrow'
        elapsed = idle-6
        for name in ('curious', 'inspect', 'sing', 'dance', 'arrow'):
            length = self.frames[name]/FPS
            if elapsed < length:
                return name
            elapsed -= length
        return 'nap'

    def _action(self, now, idle):
        if self.dragging:
            return 'grabbing'
        if self.pressed and now-self.pressed[0] >= .09:
            return 'grab'
        if self.secondary:
            return 'context'
        if self.response:
            return self.response[-1]
        if self.running:
            return 'run'
        if self.walking:
            return 'walk'
        if (self.fast_distance > 38 and now-self.fast_at < .175
                and self.moved is not None and now-self.moved >= .086):
            self.fast_distance = 0.
            return 'brake'
        if self.name == 'brake' and now-self.entered < self.frames['brake']/FPS:
            return 'brake'
        return self._rest(idle)

    def sample(self, now, x, y, held=False, secondary=False):
        if self.last is not None and now-self.last[0] > .45:
            # Ignore jumps after suspend or a display reconfiguration.
            self.reset()
        if self.last is None:
            self.entered = self.active_at = now
            self.moved = None
            self.ignore_buttons = held or secondary
            self.last = now, x, y
        stamp, prev_x, prev_y = self.last
        self.last = now, x, y
        dt = max(1/1000, now-stamp)
        dx, dy = x-prev_x, y-prev_y
        if dx or dy or held or self.pressed or secondary or self.secondary:
            self.active_at = now
        idle = now-self.active_at
        self._travel(dt, dx, dy, now)
        self._buttons(now, x, y, held, secondary)
        name = self._action(now, idle)
        if self.response and self.response[0] == now:
            self.entered = now
        if name != self.name:
            offset = 0
            if name in WALK and self.name in WALK:
                phase = (now-self.entered)*FPS/self.frames[self.name] % 1
                offset = phase*self.frames[name]/FPS
            self.entered = now-offset
            self.name = name
        frame = int((now-self.entered)*FPS + 1e-8)
        if name in ('joy', 'shy', 'brake'):
            index = min(frame, self.frames[name]-1)
        else:
            index = frame % self.frames[name]
        return Pose(name, index, name in DIRECTIONAL and self.facing_right, idle)


def clamp(value, a, b):
    return min(max(value, a), b)


class Position:
    """Follow above the hotspot with a short tail and hysteresis near the edge."""

    def __init__(self):
        self.last = None
        self.on_right = True

    def place(self, now, x, y, size, bounds, panel=None):
        sx, sy, width, height = bounds
        right = sx+width-size
        bottom = sy+height-size
        if right < sx or bottom < sy:
            return None
        gap, hysteresis = 8, 18
        old_side = self.on_right
        if self.on_right and x+gap > right:
            self.on_right = False
        elif not self.on_right and x+gap+hysteresis <= right:
            self.on_right = True
        if not self.on_right and x-size-gap < sx and x+gap <= right:
            self.on_right = True
        ideal_x = x+gap if self.on_right else x-size-gap
        ideal_y = y-size*.90
        tx, ty = ideal_x, ideal_y
        if self.last and old_side == self.on_right:
            stamp, px, py = self.last
            damping = exp(-max(0., now-stamp)/.038)
            limit = size*.35
            tx += clamp((px-tx)*damping, -limit, limit)
            ty += clamp((py-ty)*damping, -limit, limit)
        # Keep the whole image inside the active monitor and clear of the
        # pointer. On unusually narrow outputs use vertical separation.
        tx = max(tx, ideal_x) if self.on_right else min(tx, ideal_x)
        tx, ty = round(clamp(tx, sx, right)), round(clamp(ty, sy, bottom))
        if tx-gap < x < tx+size+gap and ty-gap < y < ty+size+gap:
            if y-size-gap >= sy:
                ty = y-size-gap
            elif y+gap <= bottom:
                ty = y+gap
            else:
                return None
        # While using the controls, let the pet sit alongside the panel.
        if panel:
            ax, ay, w, h = panel
            if ax <= x < ax+w and ay <= y < ay+h:
                if ax+w+gap <= right:
                    tx = ax+w+gap
                elif ax-gap-size >= sx:
                    tx = ax-gap-size
        self.last = now, tx, ty
        return tx, ty
