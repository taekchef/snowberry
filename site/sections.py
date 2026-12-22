"""Compare 3.6 (--previous) and 3.7 (--current) head sections from local Snowberry GLBs."""
import argparse
from base64 import b64encode
import json
from pathlib import Path
import sys

import numpy as np

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
sys.path.insert(0, str(ROOT/'src'))
from mesh_probe import mesh, read_glb

# The profile and horizontal sections share a scale and model-space origin.
# Keep four decimals in the embedded data, with one slice per .01 model unit.
LEVELS = range(-80, 91)
SCALE = 10000


def intersect(edges, axis, at):
    """One point per intersected edge. An endpoint on the plane belongs to +."""
    above = edges[:, :, axis] >= at
    cuts = edges[above[:, 0] != above[:, 1]]
    if not len(cuts):
        raise ValueError(f'No mesh at {axis} = {at}')
    a = cuts[:, 0]
    v = cuts[:, 1] - a
    return a + ((at - a[:, axis])/v[:, axis])[:, None]*v


def section_data(xyz, faces):
    # Every seam must agree, not just the totals. Missing triangles on
    # opposite sides could otherwise look like a narrower cheek.
    a = faces.ravel()
    b = np.roll(faces, -1, axis=1).ravel()
    forward = a < b
    def keys(i, j):
        return np.sort(i.astype(np.int64)*len(xyz)+j)
    left = keys(a[forward], b[forward])
    right = keys(b[~forward], a[~forward])
    if not len(left) or not np.array_equal(left, right) or np.any(np.diff(left) == 0):
        raise ValueError('Expected a closed, consistently wound mesh')
    edges = xyz[np.column_stack((a[forward], b[forward]))]
    side = intersect(edges, 0, 0.)[:, [1, 2]]
    side[:, 0] *= -1
    side = np.unique(side.round(6), axis=0)
    side = side[np.argsort(np.arctan2(side[:, 1], side[:, 0]))]
    slices = []
    for level in LEVELS:
        points = intersect(edges, 2, level/100)
        # The front branch between the leftmost and rightmost vertices
        # is monotone in X. Ignore the back and sample at fixed lateral
        # coordinates so the two models can be subtracted directly.
        points[:, 1] *= -1
        loop = points[np.argsort(np.arctan2(points[:, 1], points[:, 0]))]
        lo = int(np.argmin(loop[:, 0]))
        hi = int(np.argmax(loop[:, 0]))
        arc = np.roll(loop, -hi, axis=0)[:(lo-hi) % len(loop)+1][::-1]
        if np.min(np.diff(arc[:, 0])) < -1.e-6:
            raise ValueError(f'Folded front branch at {level}')
        half = min(90, int(100*min(-arc[0, 0], arc[-1, 0])))
        if half < 45:
            raise ValueError(f'Not enough width at {level}')
        y = np.interp(np.arange(-half, half+1)/100, arc[:, 0], arc[:, 1])
        slices.append(np.rint(SCALE*y).astype(int).tolist())
    peak = side[side[:, 0].argmax()]
    drop = (side[:, 1].max()-peak[1])/np.ptp(side[:, 1])
    return dict(side=np.rint(side*SCALE).astype(int).tolist(), rows=slices,
                width=round(float(np.ptp(xyz[:, 0])), 5), peak=round(float(100*drop), 1))


def inspect(path):
    doc, read = read_glb(path)
    head, = (node for node in doc['nodes'] if node['name']=='CTRL · head')
    return section_data(*mesh(doc, read, head, 'Velvet')[:2])


def build(previous, current, out):
    if out.resolve() in (previous.resolve(),current.resolve()):
        raise ValueError('Choose a separate HTML file')
    doc = (SITE/'sections.html').read_text('utf8')
    for key in ['logo','mark']:
        data = b64encode((ROOT/'web'/(key+'.svg')).read_bytes()).decode()
        doc = doc.replace('@'+key+'@','data:image/svg+xml;base64,'+data)
    data = dict(shapes=[inspect(previous),inspect(current)], scale=SCALE,
                low=LEVELS.start, high=LEVELS.stop-1)
    html = doc.replace('@data@',json.dumps(data,separators=(',',':'),allow_nan=False))
    out.parent.mkdir(exist_ok=True, parents=True)
    out.write_text(html,'utf8')
    print(out, out.stat().st_size, 'bytes')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('previous','current','out'):
        parser.add_argument('--'+arg,type=Path,required=True)
    args = parser.parse_args()
    build(args.previous,args.current,args.out)
