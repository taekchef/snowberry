"""Bake floor projections for the website and films without loading 3D data.

Positions are thousandths of the square crop. Only the shadow uses these
samples. No colour, transparency or cursor hotspot is modified.
"""
from functools import lru_cache
import json
from math import atan2, cos, sin, tau
from pathlib import Path
import sys

ART = Path(__file__).resolve().parents[1]/'art'
sys.path.insert(0, str(ART))
from motion import Pose, pose

# Orthographic crop, aim height and pitch in art/build.py and web/mesh.js.
BLENDER = (4.31, 2.065, atan2(3.04-2.065, 14))
WEBGL = (4.66, 2.02, .069)


def framing(folder):
    return WEBGL if (folder/'webgl-checks.json').is_file() else BLENDER


COUNTS = {s['id']:s['frames'] for file in ('states','reactions')
          for s in json.loads((ART/(file+'.json')).read_text('utf-8'))}
COUNTS['spin'] = 48


def project(p, camera=BLENDER):
    """Project the body and each ankle at floor height after the rig transforms."""
    width, aim, pitch = camera
    scale = 1000 / width
    spots = []
    for side, lift, kick in ((0,0,0), (-1,p.foot_l,p.kick_l), (1,p.foot_r,p.kick_r)):
        # The body is scaled before the X and Y rotations, then turned in Z.
        x = side*.399 / p.squash**.32
        y = (kick-.036 if side else 0) / p.squash**.15
        z = (.156+lift if side else 0)*p.squash
        y, z = y*cos(p.forward)-z*sin(p.forward), y*sin(p.forward)+z*cos(p.forward)
        x, z = x*cos(p.lean)+z*sin(p.lean), z*cos(p.lean)-x*sin(p.lean)
        x, y = p.dx+x*cos(p.turn)-y*sin(p.turn), p.depth+x*sin(p.turn)+y*cos(p.turn)
        height = p.jump+z-(.156 if side else 0)
        opacity = max(0., min(1., 1-height*(5 if side else 1.8)))
        spots.extend((round(500+scale*x), round(500+scale*(aim*cos(pitch)-y*sin(pitch))),
                      round(100*opacity)))
    return spots


@lru_cache(None)
def footprints(key, count, camera=BLENDER):
    if count != COUNTS[key]:
        raise ValueError(f'{key} has {COUNTS[key]} frames, received {count}')
    return [project(Pose(turn=tau*i/count) if key=='spin' else pose(key, i/count), camera)
            for i in range(count)]


def supports(key, index, mirror=False, camera=BLENDER):
    """Return floor centres and opacities in crop units for the three spots."""
    points = footprints(key, COUNTS[key], camera)[index]
    for i in (0,3,6):
        x,y,alpha = points[i:i+3]
        yield (1000-x if mirror else x)/1000, y/1000, alpha/100
