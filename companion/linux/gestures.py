"""Classify a single click-free drawing in relative screen coordinates."""
from math import hypot


def classify(path):
    """Normalize the observed bounds so size, speed and start angle can vary."""
    if len(path) < 10:
        return None
    xx, yy = zip(*path)
    left, top = min(xx), min(yy)
    width, height = max(xx)-left, max(yy)-top
    if min(width, height) < 52 or max(width, height) > 620 or not .56 <= width/height <= 1.8:
        return None
    points = [((x-left)/width, (y-top)/height) for x, y in path]
    first, last = points[0], points[-1]
    gap = hypot(first[0]-last[0], first[1]-last[1])
    length = sum(hypot(x-u, y-v) for (x, y), (u, v) in zip(points, points[1:]))
    if first[0] < .18 and first[1] < .18 and last[0] > .82 and last[1] > .82:
        # Z must visit the two remaining corners in order, with most
        # points on the two bars or their connecting diagonal.
        stage = 0
        error = 0.
        for x, y in points:
            if stage == 0 and x > .8 and y < .195:
                stage = 1
            elif stage == 1 and x < .2 and y > .805:
                stage = 2
            error += min(y, 1-y, abs(x+y-1)*.7071)
        if stage == 2 and 2.85 <= length <= 4.12 and error/len(points) < .093:
            return 'yawn'
    if gap > .23 or not 2.65 <= length+gap <= 4.22:
        return None
    # A heart has a notch between two upper lobes and a lower tip.
    pairs = zip(points, points[1:]+points[:1])
    area = .5*abs(sum(x*v-u*y for (x, y), (u, v) in pairs))
    dip = any(.392 < x < .608 and .147 < y < .451 for x, y in points)
    if dip:
        lobes = all(any(a <= x <= b and y < .11 for x, y in points)
                    for a, b in ((.08, .375), (.625, .92)))
        tip = any(.32 < x < .68 and y > .922 for x, y in points)
        if .4 < area < .78 and lobes and tip:
            return 'love'
    elif .618 < area < .887:
        radius = [hypot(x-.5, y-.5) for x, y in points]
        if min(radius) > .295 and sum(abs(r-.5) for r in radius)/len(radius) < .086:
            return 'sparkle'
    return None


class Drawing:
    """Only relative displacements for the current gesture, discarded at rest."""

    def __init__(self):
        self.clear()

    def clear(self):
        self.points = []
        self.x = self.y = 0.
        self.started = self.last = self.moved = self.pending = None
        self.checked = self.wait = False

    def discard(self, now):
        self.clear()
        self.last = now
        self.wait = True

    def sample(self, now, dx, dy, elapsed):
        if elapsed > .25 or hypot(dx, dy) > 160:
            self.discard(now)
            return None
        if self.wait:
            if dx or dy:
                self.last = now
            elif now-self.last >= .130:
                self.clear()
            return None
        if not self.points:
            if not (dx or dy):
                return None
            self.started = self.last = now
            self.points.append((0., 0.))
        if dx or dy:
            self.moved = now
        self.x += dx
        self.y += dy
        u, v = self.points[-1]
        if hypot(self.x-u, self.y-v) >= 3:
            if now-self.started > 2.5:
                self.discard(now)
                return None
            if len(self.points) >= 256:
                self.points = self.points[::2]+self.points[-1:]
            self.points.append((self.x, self.y))
            self.pending = None
            self.checked = False
            self.last = now
        still = now-self.last
        # Recognize just before the usual brake. A drawing must still
        # come to a full stop before the character responds.
        if still >= .075 and not self.checked:
            self.checked = True
            if .18 <= self.last-self.started <= 2.5:
                self.pending = classify(self.points)
        # At the two cusps of a slowly drawn heart, the pointer may reverse
        # without crossing 3 px for more than 130 ms. Check the last actual
        # motion, with a 250 ms cap for a pointer that jitters in place.
        if now-self.moved >= .130 or still >= .25:
            result = self.pending
            self.clear()
            return result
        return None
