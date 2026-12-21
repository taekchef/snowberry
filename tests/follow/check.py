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


def shake(name, *, vertical=False, distance=72, ticks=7, strokes=4, pressed=False, trigger=False):
    """Four strokes then a quiet hold. Timing is independent of the renderer."""
    path = [(610, 350, 0)]*HZ
    for stroke in range(strokes):
        for tick in range(1, ticks+1):
            step = round(distance*(tick if not stroke % 2 else ticks-tick)/ticks)
            x, y = (0, step) if vertical else (step, 0)
            path.append((610+x, 350+y, int(pressed)))
    stop = len(path)-1
    path += [(*path[-1][:2], 0)]*(3*HZ+1)
    expected = {stop+3*HZ:'arrow'}
    if trigger:
        expected.update({stop+n:'shiver' for n in (20, 60, 129)})
    return Trace('shake-'+name, path, expected)


def gesture(shape,n=76,width=176,height=148,reverse=False,phase=0,px=606,py=290):
    pts=[]
    for i in range(n+1):
        t=i/n
        a=tau*(t+phase)
        if shape=='heart':
            x=sin(a)**3
            y=-(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))/16
        elif shape=='circle':
            x,y=cos(a),sin(a)
        elif shape=='z':
            k=min(2,int(3*t))
            f=3*t-k
            x=(2*f-1)*(1 if k!=1 else -1)
            y=(-1,2*f-1,1)[k]
        elif shape=='square':
            k=min(3,int(4*t))
            f=8*t-2*k-1
            x,y=((f,-1),(1,f),(-f,1),(-1,-f))[k]
        elif shape=='spiral':
            x,y=t*cos(2*a),t*sin(2*a)
        elif shape=='eight':
            x,y=sin(2*a),sin(a)
        pts.append((round(px+width*x/2),round(py+height*y/2)))
    return pts[::-1] if reverse else pts


def shapes():
    # Real click-free 60 Hz samples include the quiet interval before and
    # after each gesture. A press should suppress the entire drawing.
    for shape, label, extra, reaction in [
        ('heart','heart',{},'love'),
        ('heart','backward',dict(reverse=True,phase=.5),'love'),
        ('circle','round',dict(phase=.71),'sparkle'),
        ('circle','oval',dict(reverse=True,width=95,height=136),'sparkle'),
        ('z','zed',dict(n=69),'yawn'),
        ('z','reverse-z',dict(reverse=True),None),
        ('square','rectangle',{},None),
        ('heart','tiny',dict(width=38,height=37),None),
        ('circle','tiny-oval',dict(width=46,height=42),None),
        ('circle','pressed',{},None),
        ('spiral','spiral',{},None),
        ('eight','eight',{},None),
        ('circle','too-slow',dict(n=220),None),
    ]:
        points=gesture(shape,**extra)
        track=[(*points[0],0)]*HZ
        track.extend((x,y,int(label=='pressed')) for x,y in points)
        stop=len(track)-1
        track.extend([(*points[-1],0)]*(3*HZ+1))
        expected={stop+3*HZ:'arrow'}
        if reaction:
            expected.update({stop+n:reaction for n in (20,54,113)})
        yield Trace('draw-'+('yes-' if reaction else 'no-')+label,track,expected)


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
    yield shake('across', trigger=True)
    yield shake('vertical', vertical=True, trigger=True)
    yield shake('negative-jitter', distance=6)
    yield shake('negative-slow', ticks=20)
    yield shake('negative-once', strokes=2)
    yield shake('negative-drag', pressed=True)
    circle = [(652,350,0)]*HZ + [(610+round(42*cos(i*tau/19)), 350+round(42*sin(i*tau/19)), 0)
                                    for i in range(1,39)] + [(652,350,0)]*HZ
    yield Trace('shake-negative-circle', circle, {})
    yield from shapes()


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
        manifest = mac.manifest()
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
        if q.name.startswith('shake-negative'):
            assert all(p[0] != 'shiver' for p in frames), (engine, q.name, 'false positive')
        elif q.name.startswith('shake-'):
            hits = [i for i,p in enumerate(frames) if p[0]=='shiver']
            assert len(hits) >= 139 and hits[-1]-hits[0]+1 == len(hits), (engine,q.name,hits)
            assert {p[1] for p in frames if p[0]=='shiver'}==set(range(COUNTS['shiver'])), (engine,q.name)
        if q.name.startswith('draw-no-'):
            assert not {p[0] for p in frames} & {'love','sparkle','yawn','shiver'}, (engine,q.name)
        if q.name.startswith('draw-yes-'):
            match=next(clip for clip in q.expected.values() if clip!='arrow')
            hits=[i for i,p in enumerate(frames) if p[0]==match]
            assert len(hits)>=COUNTS[match]*3-4 and hits[-1]-hits[0]+1==len(hits), (engine,q.name,hits)
            assert {p[1] for p in frames if p[0]==match}==set(range(COUNTS[match])), (engine,q.name)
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
