"""Replay identical 60 Hz samples through the four production motion controllers.

No GUI, Blender, rendered frames, real pointer, captured input or desktop required.
Run python tests/follow/check.py --help for options.
"""
import argparse
from dataclasses import dataclass
import json
from math import cos, hypot, pi, sin, tau
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from companion.linux.motion import Motion, Position
from companion.windows import build as windows

WIDTH, HEIGHT, HZ = 1366, 768, 60
CLIPS = windows.catalog()
COUNTS = {c['id']: c['frames'] for c in CLIPS}
ENGINES = ('windows', 'macos', 'linux', 'web')


@dataclass
class Trace:
    name: str
    samples: list
    expected: dict
    edge: int = 64
    gap: int = 8

    def payload(self):
        header = f'{len(self.samples)} {WIDTH} {HEIGHT} {self.edge} {self.gap} {HZ}\n'
        return header + ''.join(f'{x} {y} {held}\n' for x, y, held in self.samples)


def drag(name, start, path, hold=12, edge=64, gap=8):
    samples = [(*start, 0)]*5 + [(*start, 1)]*9 + [(*p, 1) for p in path]
    samples += [(*path[-1], 1)]*hold
    release = len(samples)
    samples += [(*path[-1], 0)]*74
    return Trace(name, samples, {release-1: 'tug', release: 'land', release+73: 'arrow'}, edge, gap)


def traces():
    # The transition into suspension used to jump a full width on a slow pull.
    yield drag('bottom', (850, 680), [(850, 680+2*i) for i in range(1, 43)])
    yield drag('corner', (1246, 655), [(min(1365, 1246+6*i), min(767, 655+6*i))
                                       for i in range(1, 21)], hold=35)
    yield drag('lift', (624, 134), [(624-round(18*sin(i*pi/60)), 134-2*i)
                                     for i in range(1, 61)], hold=28)
    yield drag('swing', (532, 328), [(616-round(84*cos(i*tau/78)), 328-round(14*sin(i*tau/78)))
                                      for i in range(1, 119)])
    for edge, gap in ((40, 4), (48, 8), (80, 8), (96, 16)):
        x, y = WIDTH-edge-gap-42, HEIGHT-edge-gap-30
        yield drag(f'corner-{edge}', (x, y), [(min(WIDTH-1, x+3*i), min(HEIGHT-1, y+4*i))
                                               for i in range(1, 39)], edge=edge, gap=gap)

    # Progress at one unit on each axis every 50 ms must keep the stride.
    offsets = [2*i if i < 15 else 30+(i-15)//3 for i in range(136)]
    slow = [(603+p, 327+p, 0) for p in offsets] + [(673, 397, 0)]*44
    yield Trace('coast', slow, {12: 'glide', 90: 'glide', 132: 'glide', 160: 'arrow'})
    # A small alternating displacement with no net progress must let her rest.
    jitter = [(850, 406-4*i, 0) for i in range(11)]
    jitter += [(850+2*(i % 2), 366, 0) for i in range(100)] + [(851, 366, 0)]*40
    yield Trace('tremor', jitter, {10: 'rise', 62: 'arrow', 110: 'arrow'})
    taps = [(812, 343, int(10 <= i < 15 or 29 <= i < 34 or 48 <= i < 53)) for i in range(185)]
    yield Trace('taps', taps, {20: 'joy', 40: 'shy', 80: 'dance'})
    for name, dx, dy, clip in [('right', 1, 0, 'walk'), ('down-right', 1, 1, 'glide'),
                               ('down', 0, 1, 'dive'), ('down-left', -1, 1, 'glide'),
                               ('left', -1, 0, 'walk'), ('up-left', -1, -1, 'climb'),
                               ('up', 0, -1, 'rise'), ('up-right', 1, -1, 'climb')]:
        path = [(650+2*dx*i, 350+2*dy*i, 0) for i in range(70)]
        yield Trace(name, path, {24: clip, 48: clip})


def linux_rows(paths):
    for q in paths:
        motion, window = Motion(COUNTS), Position(q.gap)
        for j, (x, y, pressed) in enumerate(q.samples):
            pose = motion.sample(j/HZ, x, y, held=bool(pressed))
            u, v = window.place(j/HZ, x, y, q.edge, (0, 0, WIDTH, HEIGHT), pose=pose.name)
            yield pose.name, pose.index, int(pose.mirror), u, v


def command(engine, work):
    if engine == 'web':
        return ['node', HERE/'web.mjs']
    binary = work/('probe.exe' if sys.platform == 'win32' else 'probe')
    source = ROOT/'companion'/engine
    if engine == 'windows':
        windows.write_header(work, CLIPS)
        compiler = ['cc', '-std=c11', '-O2', '-I', work, '-I', source, HERE/'windows.c', '-lm']
    else:
        from companion.macos import build as mac
        manifest = dict(fps=mac.FPS, edge=mac.EDGE, menuEdge=mac.MENU_EDGE,
                        columns=mac.COLS, clips=mac.catalog())
        (work/'frames.json').write_text(json.dumps(manifest), encoding='utf-8')
        compiler = ['swiftc', '-swift-version', '5', '-parse-as-library']
        if sys.platform.startswith('linux') and shutil.which('ld.lld'):
            compiler.append('-use-ld=lld')
        compiler.extend([source/'Motion.swift', HERE/'macOS.swift'])
    subprocess.run(compiler + ['-o', binary], cwd=work, check=True)
    return [binary]


def replay(engine, paths):
    if engine == 'linux':
        yield from linux_rows(paths)
        return
    with tempfile.TemporaryDirectory() as temp:
        data = ''.join(q.payload() for q in paths)
        result = subprocess.run(command(engine, Path(temp)), input=data, cwd=temp,
                                check=True, stdout=subprocess.PIPE, text=True)
    for row in result.stdout.splitlines():
        key, index, mirror, x, y = row.split()
        if engine == 'windows':
            key = CLIPS[int(key)]['id']
        yield key, int(index), int(mirror), float(x), float(y)


def verify(engine, paths):
    rows = replay(engine, paths)
    report = {}
    for q in paths:
        frames = []
        for j, (px, py, _) in enumerate(q.samples):
            pose = next(rows)
            key, index, mirror, x, y = pose
            where = (engine, q.name, j, px, py, pose)
            assert 0 <= index < COUNTS[key] and mirror in (0, 1), where
            assert 0 <= x <= WIDTH-q.edge and 0 <= y <= HEIGHT-q.edge, where
            assert max(x-px, px-x-q.edge, y-py, py-y-q.edge) >= 2-1e-6, where
            if j in q.expected:
                assert key == q.expected[j], (where, q.expected[j])
            frames.append(pose)
        shifts = [(abs(b[3]-a[3]), abs(b[4]-a[4])) for a, b in zip(frames, frames[1:])]
        jump = max(hypot(dx, dy) for dx, dy in shifts)
        assert jump <= .5*q.edge, (engine, q.name, jump)
        if q.name == 'swing':
            assert {p[2] for p in frames if p[0] == 'tug'} == {0, 1}, engine
        report[q.name] = dict(frames=frames, maxX=max(x for x, y in shifts), peak=jump)
    assert next(rows, None) is None, 'unexpected samples'
    for a, b in [('right', 'left'), ('up-right', 'up-left'), ('down-right', 'down-left')]:
        assert report[a]['frames'][48][2] != report[b]['frames'][48][2], (engine, a, b)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engines', nargs='+', choices=ENGINES, default=ENGINES)
    parser.add_argument('--json', action='store_true', help='Write trajectories and samples as JSON to stdout')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Run without -O to enable all checks.')
    paths = list(traces())
    results = {e: verify(e, paths) for e in args.engines}
    if args.json:
        print(json.dumps(dict(screen=[WIDTH, HEIGHT], hz=HZ,
                              fields=['clip', 'frame', 'mirror', 'left', 'top'],
                              traces=[vars(p) for p in paths], results=results)))
    else:
        print(f'{len(paths)} paths, {sum(len(p.samples) for p in paths)} samples per engine at {HZ} Hz')
        for name, result in results.items():
            print(f"{name:8} passed. Largest horizontal step at bottom {result['bottom']['maxX']:.2f}, "
                  f"corner {result['corner']['maxX']:.2f}")


if __name__ == '__main__':
    main()
