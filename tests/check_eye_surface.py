"""Check both animated startled eyes against the matching head, without Blender.

    python tests/check_eye_surface.py build/model/daisy/Snowberry.glb
    python tests/check_eye_surface.py model.glb --art path/to/art --json

The neutral animation hides the startled eyes. The checks use their visible
unit scale and reproduce the vertex shader in head coordinates. The analytic
residual is the change in clearance along Y. A separate depth raster tests
the exported triangles, including the centre patch against the dark ring.
"""

import argparse
import ast
import json
from pathlib import Path
import sys
from types import ModuleType

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mesh_probe import mesh, read_glb

ART = ROOT / "art"
EYE = "CTRL · startled eye"
# Yaw, pitch, roll in degrees and inverse camera distance in local head units.
POSES = ((0, 0, 0, 0), (0, 2.5, 0, 0), (0, 14, 0, 0),
         (17.5, 24.3, -3.8, .145), (-17.5, -24.3, 3.8, .145))


def face_geometry(art):
    """Import only the analytic part of a trusted local art/face.py."""
    path = art / "face.py"
    tree = ast.parse(path.read_text(encoding="utf-8"), str(path))
    end = next(i for i, node in enumerate(tree.body)
               if isinstance(node, ast.FunctionDef) and node.name == "fur_color")
    tree.body = [node for node in tree.body[:end]
                 if not (isinstance(node, ast.ImportFrom) and node.module == "forms")]
    face = ModuleType("eye_test_geometry")
    exec(compile(tree, str(path), "exec"), face.__dict__)
    return face


def layers(xyz, triangles):
    """Connected components avoid depending on Blender's object sort order."""
    labels = np.arange(len(xyz))
    while True:
        old = labels.copy()
        np.minimum.at(labels, triangles, labels[triangles].min(axis=1)[:, None])
        labels = labels[labels]
        if np.array_equal(labels, old):
            break
    groups = [triangles[labels[triangles[:, 0]] == i] for i in np.unique(labels)]
    assert len(groups) == 3, "Expected ring, pale centre and lash"
    groups.sort(key=lambda t: np.ptp(xyz[t, 0]), reverse=True)
    return dict(zip(("ring", "inner", "lash"), groups))


def boundary(xyz, triangles):
    edges = np.vstack([triangles[:, [i, (i+1) % 3]] for i in range(3)])
    pairs, counts = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    outer = np.unique(pairs[counts == 1])
    # The innermost fan in the exported mesh has a microscopic opening.
    r = np.linalg.norm(xyz[outer][:, [0, 2]], axis=1)
    return outer[r > .5*r.max()]


def clearance(face, points):
    y = np.fromiter((face.front(x, z) for x, _, z in points), float, len(points))
    return y - points[:, 1]


def depth_grid(xyz, triangles, anchor, size=112):
    """Nearest Y on an XZ grid local to this eye. Sample triangle interiors."""
    pts = (xyz - anchor)[triangles]
    pts = pts[(pts[:, :, 1].min(axis=1) < .55)]
    xz = (pts[:, :, (0, 2)]/.60 + .5)*(size-1)
    low = np.maximum(0, np.ceil(xz.min(axis=1)).astype(int))
    high = np.minimum(size-1, np.floor(xz.max(axis=1)).astype(int))
    shape = np.maximum(0, high-low+1)
    counts = shape[:, 0]*shape[:, 1]
    ids = np.repeat(np.arange(len(pts)), counts)
    k = np.arange(ids.size) - (np.cumsum(counts)-counts)[ids]
    i = k % shape[ids, 0] + low[ids, 0]
    j = k // shape[ids, 0] + low[ids, 1]
    a, b, c = xz[ids].transpose(1, 2, 0)
    u, v, w = b-a, c-a, np.array([i, j])-a
    det = u[0]*v[1] - v[0]*u[1]
    # A few vertices at the fan's centre can collapse in float32.
    valid = np.abs(det) > 1e-12
    denom = np.where(valid, det, 1.)
    s = (w[0]*v[1] - v[0]*w[1])/denom
    t = (u[0]*w[1] - w[0]*u[1])/denom
    good = valid & (s >= -1e-7) & (t >= -1e-7) & (s+t <= 1.0000001)
    ya, yb, yc = pts[ids[good], :, 1].T
    values = ya + s[good]*(yb-ya) + t[good]*(yc-ya)
    grid = np.full((size, size), np.inf)
    np.minimum.at(grid, (j[good], i[good]), values)
    return grid


def min_gap(behind, ahead, contained=True):
    mask = np.isfinite(ahead)
    if contained:
        assert np.isfinite(behind[mask]).all(), "Paint extends outside its backing"
    mask &= np.isfinite(behind)
    assert mask.any(), "Detached eye layers"
    return float(np.min(behind[mask]-ahead[mask]))


def project(points, pose):
    yaw, pitch, roll, inv = pose
    rad = np.deg2rad((yaw, pitch, roll))
    a, b, c = np.cos(rad)
    s, t, r = np.sin(rad)
    x, y, z = points.T
    u = a*x - s*y
    v = -b*z - t*(s*x+a*y)
    depth = t*z - b*(s*x+a*y)
    return np.column_stack((c*u-r*v, r*u+c*v))/(1 - inv*depth[:, None])


def contour(projected, head_width):
    """Apparent size in percent of head width, plus normalized XY slant."""
    x, y = (projected - projected.mean(axis=0)).T
    matrix = np.column_stack((x*x, 2*x*y, y*y, x, y))
    a, b, c, _, _ = np.linalg.lstsq(matrix, np.ones(len(x)), rcond=None)[0]
    assert a*c > b*b, "Eye projection lost its ellipse"
    width, height = np.ptp(projected, axis=0)*100/head_width
    return dict(width=float(width), height=float(height), rho=float(-b/np.sqrt(a*c)))


def eye_report(doc, read, face, head, eye, poses):
    origin = np.asarray(eye["translation"])
    side = np.sign(origin[0])
    expected = [side*face.IRIS_X, face.front(side*face.IRIS_X, face.IRIS_Z), face.IRIS_Z]
    np.testing.assert_allclose(origin, expected, rtol=0, atol=1e-6,
                               err_msg="Eye anchor and art/face.py disagree")
    np.testing.assert_allclose(eye["rotation"], [0, 0, 0, 1], atol=1e-7)
    xyz, triangles, attrs = mesh(doc, read, eye, "Ink")
    coeff = read(attrs["_LID_PITCH"]).astype(float)
    assert xyz.shape == coeff.shape
    gain = float(-side * (xyz[:, 0] @ coeff[:, 0]) / (xyz[:, 0] @ xyz[:, 0]))
    assert gain > 0, "Missing or reversed pitch"
    np.testing.assert_allclose(coeff[:, 0], -side*gain*xyz[:, 0], atol=1e-7)
    parts = layers(xyz, triangles)
    rims = {k: boundary(xyz, parts[k]) for k in ("ring", "inner")}
    baseline = clearance(face, xyz + origin)
    assert np.min(baseline) > 0, "Eye starts below head surface"
    skin = depth_grid(*head, origin)
    results = []
    for pose in poses:
        tilt = float(np.clip(np.sin(np.deg2rad(pose[1]))*2.44, -1., 1.))
        points = xyz + origin
        points[:, 2] += tilt*coeff[:, 0]
        points[:, 1] += tilt*(coeff[:, 1]+tilt*coeff[:, 2])
        drift = np.abs(clearance(face, points)-baseline)
        # The quadratic is exact at both endpoints. Between them allow a
        # fraction of the ring's nominal .005 lift for interpolation error.
        assert drift.max() < (1e-6 if abs(tilt) == 1 else 5e-4), (pose, drift.max())
        depths = {k: depth_grid(points, t, origin) for k, t in parts.items()}
        gaps = {"skin_ring": min_gap(skin, depths["ring"]),
                "skin_lash": min_gap(skin, depths["lash"]),
                "ring_inner": min_gap(depths["ring"], depths["inner"]),
                "ring_lash": min_gap(depths["ring"], depths["lash"], False)}
        assert min(gaps[k] for k in ("skin_ring", "skin_lash", "ring_inner")) > 0, gaps
        head_width = np.ptp(project(head[0], pose)[:, 0])
        shapes = {k: contour(project(points[ids], pose), head_width) for k, ids in rims.items()}
        results.append(dict(pose=pose, tilt=tilt, max_drift=float(drift.max()),
                            inner_drift=float(drift[parts["inner"]].max()),
                            min_gaps=gaps, **shapes))
    return dict(gain=gain, poses=results)


def check(path, art=ART, poses=POSES):
    face = face_geometry(art)
    doc, read = read_glb(path)
    nodes = doc["nodes"]
    head, = (node for node in nodes if node["name"] == "CTRL · head")
    skin = mesh(doc, read, head, "Velvet")[:2]
    eyes = {i: nodes[i] for i in head["children"] if nodes[i]["name"].startswith(EYE)}
    assert len(eyes) == 2 and {np.sign(n["translation"][0]) for n in eyes.values()} == {-1, 1}
    # Default GLB scales hide these nodes. Confirm that the actual clips
    # contain a fully visible sample of each before testing at unit scale.
    visible = set()
    for clip in doc["animations"]:
        for channel in clip["channels"]:
            target = channel["target"]
            if target["node"] in eyes and target["path"] == "scale":
                scales = read(clip["samplers"][channel["sampler"]]["output"])
                if np.any(np.all(np.isclose(scales, 1), axis=1)):
                    visible.add(target["node"])
    assert visible == set(eyes), "No visible startled eye in animation"
    report = {n["name"]: eye_report(doc, read, face, skin, n, poses) for n in eyes.values()}
    assert np.ptp([d["gain"] for d in report.values()]) < 1e-6
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb", type=Path)
    parser.add_argument("--art", type=Path, default=ART)
    parser.add_argument("--pose", nargs=4, type=float, action="append",
                        metavar=("YAW", "PITCH", "ROLL", "INVERSE_DISTANCE"))
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = check(args.glb, args.art, args.pose or POSES)
    if args.json:
        print(json.dumps(result, indent=2, allow_nan=False))
        return
    for name, data in result.items():
        print(name, "gain", round(data["gain"], 5))
        print("pitch  tilt   drift/all   drift/inner  min gaps (skin/ring, skin/lash,"
              " ring/inner, ring/lash)   ring and inner (W%, H%, rho)")
        for row in data["poses"]:
            sizes = "  ".join(" ".join(f"{v:6.3f}" for v in row[k].values()) for k in ("ring", "inner"))
            print(f"{row['pose'][1]:5.1f} {row['tilt']:+.3f} {row['max_drift']:10.3g} {row['inner_drift']:11.3g}  ",
                  " ".join(f"{v:8.6f}" for v in row["min_gaps"].values()), "  ", sizes)


if __name__ == "__main__":
    main()
