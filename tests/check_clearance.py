"""Audit cursor composition at the actual raster sizes, before packaging.

    python tests/check_clearance.py --cache build
    python tests/check_clearance.py --cache build --outfit berry --regular
    python tests/check_clearance.py --cache build/daisy/small --states pen picker

Use --webgl only when the exporter takes all four sizes from finished/.
The default path requires separate optical renders.
A pixel belongs to a shape at >= 50% opacity. Small white antialiasing fringes
of the tool itself are counted separately from the character and its outline.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
import compose
import icons
from theme import OUTFITS, SIZES, STATES, points, select


# Frozen before per-tool scaling. These are logical click points in a 100×100
# canvas, independent of the current placement and anchor calculations.
REFERENCE = {
    'arrow': (4.9818, 20.8518), 'link': (14.9975, 23.79), 'text': (24.35, 48.3),
    'precision': (22.578, 44.65), 'move': (22.951, 45.218), 'wait': (22.951, 45.218),
    'unavailable': (22.951, 45.218), 'help': (4.5968, 25.4468), 'ew': (22.951, 45.218),
    'ns': (26.5, 48.3), 'nwse': (22.951, 45.218), 'nesw': (22.951, 45.218),
    'grab': (22.138, 46.206), 'grabbing': (22.138, 46.206),
    'zoom-in': (17.538, 37.81), 'zoom-out': (17.538, 37.81),
    'progress': (4.5968, 21.4468), 'pen': (5.2186, 65.277), 'alternate': (25.425, 24.65),
    'location': (21.678, 63.19), 'person': (4.5968, 25.4468), 'copy': (4.5968, 25.4468),
    'alias': (4.5968, 25.4468), 'context': (4.5968, 25.4468), 'vertical-text': (24.094, 47.184),
    'cell': (24.094, 47.184), 'col': (22.578, 44.65), 'row': (24.094, 47.184),
    'scroll': (22.951, 45.218), 'no-drop': (22.138, 46.206),
    'picker': (5.4142, 65.766), 'erase': (5.512, 57.942),
}


def check_tips():
    if set(REFERENCE) != {s['id'] for s in STATES} or tuple(SIZES) != (32, 48, 64, 96):
        raise AssertionError('Unexpected state or resolution list')
    for key, xy in REFERENCE.items():
        scale, x, y = icons.position(key)
        u, v = icons.TOOL_POINTS[key]
        actual = round(x+scale*u, 5), round(y+scale*v, 5)
        pixels = {n: tuple(int(z*n/100) for z in xy) for n in SIZES}
        if actual != xy or icons.anchor(key) != xy or points(key) != pixels:
            raise AssertionError(f'{key} moved from {xy} to {actual}, expected pixels {pixels}')


def layers(image, key, tiny):
    """Keep the body alone and the fully rendered companion for separate tests."""
    edge = compose.MASTER
    ratio, cx = compose.placement(key)
    side = round(edge*ratio)
    dx, dy = round(cx*edge-side/2), round(.492*edge-side/2)
    alpha = image.getchannel('A').resize((side, side), compose.RESAMPLE)
    # Check the unpasted layer. A cropped ear cannot be detected reliably by
    # looking only for fully opaque pixels along the final downsampled edge.
    bounds = alpha.getbbox()
    if not bounds:
        raise AssertionError('empty body')
    left, top, right, bottom = bounds
    if min(dx+left, dy+top, edge-dx-right, edge-dy-bottom) < 0:
        raise AssertionError('body clipped before downsampling')
    body = Image.new('L', (edge, edge))
    body.paste(alpha, (dx, dy))
    sticker = compose.companion(image, tiny=tiny, ratio=ratio, cx=cx)
    return body, sticker


def rim(array):
    return np.concatenate((array[0], array[-1], array[1:-1, 0], array[1:-1, -1]))


def tile(alpha, n):
    # shrink() changes RGB sharpness for small sizes but leaves alpha alone.
    return np.asarray(alpha.resize((n, n), compose.RESAMPLE))


def blank_pixels(symbol, coated):
    """Number of blank pixels on the shortest 8-neighbour path between masks."""
    zone=symbol
    for gap in range(len(symbol)):
        vertical=zone.copy()
        vertical[1:] |= zone[:-1]
        vertical[:-1] |= zone[1:]
        zone=vertical.copy()
        zone[:,1:] |= vertical[:,:-1]
        zone[:,:-1] |= vertical[:,1:]
        if np.any(zone & coated):
            return gap
    raise AssertionError('empty mask in gap measurement')


def measure(body, sticker, final, rgba, hot):
    x, y = hot
    tool = rgba[..., 3]
    char = body >= 128
    coated = sticker >= 128
    symbol = tool >= 128
    hits = int(np.count_nonzero(char & symbol))
    stroke_hits = int(np.count_nonzero(coated & ~char & symbol))
    body_edge = int(rim(body).max())
    sticker_edge = int(rim(sticker).max())
    tool_edge = rim(rgba)
    visible = tool_edge[:, 3] >= 128
    if hits or stroke_hits or max(body_edge, sticker_edge) >= 128:
        raise AssertionError(f'tool over body {hits}px, over outline {stroke_hits}px, '
                             f'edge alpha body {body_edge}, with outline {sticker_edge}')
    if not symbol.any() or not char.any() or not coated.any():
        raise AssertionError('empty tool or companion')
    if min(tool[y, x], final[y, x]) < 128 or coated[y, x]:
        raise AssertionError(f'invalid hotspot {hot} with alpha {tool[y, x]}, {final[y, x]}')
    # Antialiasing may reach the outer column. The visible stroke must not.
    if int(rim(final).max()) >= 128 or visible.any():
        raise AssertionError('visible composite or tool outline at the canvas edge')
    ys, xs = np.nonzero(coated)
    margin = int(min(xs.min(), ys.min(), len(body)-1-max(xs.max(), ys.max())))
    rows, cols = np.nonzero(symbol)
    longest = int(max(np.ptp(rows), np.ptp(cols))) + 1
    height = int(np.ptp(np.nonzero(char)[0])) + 1
    return (margin, int(tool_edge[:, 3].max()), int(tool[y, x]), height, longest, body_edge,
            sticker_edge, blank_pixels(symbol,coated),blank_pixels(symbol,char))


def audit(folder, states, tiny):
    sizes = [n for n in SIZES if (n <= 48) == tiny]
    readings = defaultdict(list)
    for state in states:
        key, count = state['id'], state['frames']
        hot = points(key)
        previous = None
        for i in range(count):
            path = folder/key/f'{i:03}.png'
            try:
                with Image.open(path) as image:
                    if image.width != image.height or image.mode != 'RGBA':
                        raise AssertionError('expected square RGBA source')
                    body, sticker = layers(image, key, tiny)
                # symbol() reuses immutable static tiles. Evaluate each phase
                # so changing hands, spinners and the hourglass are covered.
                glyph = icons.symbol(key, compose.MASTER, i/count, tiny)
                if glyph is not previous:
                    tools = {n: np.asarray(compose.shrink(glyph, n, tiny=tiny)) for n in sizes}
                    previous = glyph
                coated = sticker.getchannel('A')
                sticker.alpha_composite(glyph)
                final = sticker.getchannel('A')
                for n in sizes:
                    try:
                        info = measure(tile(body, n), tile(coated, n), tile(final, n), tools[n], hot[n])
                    except AssertionError as error:
                        raise AssertionError(f'{n}px {error}') from error
                    readings[n].append(info)
            except AssertionError as error:
                raise AssertionError(f'{path} {error}') from error
    results = {}
    for n, rows in readings.items():
        margin, edge_alpha, tip_alpha, height, longest, body_edge, sticker_edge, gap, inner = np.asarray(rows).T
        results[n] = dict(frames=len(rows), min_margin=int(margin.min()),
                          min_body_gap=int(inner.min()), min_outline_gap=int(gap.min()),
                          adjacent_outlines=int((gap==0).sum()),
                          tool_fringe_frames=int((edge_alpha >= 128).sum()),
                          peak_tool_edge_alpha=int(edge_alpha.max()), min_hotspot_alpha=int(tip_alpha.min()),
                          peak_body_edge_alpha=int(body_edge.max()), peak_sticker_edge_alpha=int(sticker_edge.max()),
                          tool_long_side=[int(longest.min()), int(longest.max())],
                          median_body_to_tool=round(float(np.median(height/longest)), 3),
                          body_height=[int(height.min()), int(height.max())])
    return results


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--cache', type=Path, default=ROOT/'build', help='Cache root, outfit folder or a single pass')
    cli.add_argument('--outfit', choices=[*OUTFITS, 'all', 'both'])
    passes = cli.add_mutually_exclusive_group()
    passes.add_argument('--regular', action='store_true', help='64 and 96 px from finished/')
    passes.add_argument('--small', action='store_true', help='32 and 48 px from small/')
    passes.add_argument('--webgl', action='store_true', help='Check both size groups from the same WebGL frames')
    cli.add_argument('--states', nargs='+', choices=[s['id'] for s in STATES])
    cli.add_argument('--json', type=Path, help='Write the summary after all checks pass')
    args = cli.parse_args()
    base = args.cache
    outfits = OUTFITS if args.outfit in (None, 'all', 'both') else [args.outfit]
    stages = ['finished'] if args.regular else ['small'] if args.small else ['finished', 'small']
    if base.name in ('finished', 'small') and base.parent.name in OUTFITS:
        if base.name not in stages:
            cli.error('Selected pass conflicts with --cache')
        stages, base = [base.name], base.parent
    if base.name in OUTFITS:
        if args.outfit and args.outfit != base.name:
            cli.error('Selected outfit conflicts with --cache')
        outfits, base = [base.name], base.parent
    states = select(args.states)
    paths = [(outfit, stage, base/outfit/('finished' if args.webgl else stage))
             for outfit in outfits for stage in stages]
    if args.webgl and (len(stages) != 2 or any(not (base/key/'webgl-checks.json').is_file() or
                                              (base/key/'small').is_dir() for key in outfits)):
        cli.error('--webgl needs a WebGL outfit folder without a separate small/ pass')
    for _, _, path in paths:
        for state in states:
            for i in range(state['frames']):
                frame = path/state['id']/f'{i:03}.png'
                if not frame.is_file():
                    cli.error(f'Missing source {frame}. Use --regular or --small to test a single pass.')
    check_tips()
    results = defaultdict(dict)
    for outfit, stage, folder in paths:
        group = audit(folder, states, stage == 'small')
        results[outfit].update(group)
        for n, stats in group.items():
            print(f"{outfit} {n}px · {stats['frames']} frames · body height {stats['body_height']} · "
                  f"tool long side {stats['tool_long_side']} · median ratio {stats['median_body_to_tool']} · "
                  f"canvas margin {stats['min_margin']}px · tool to body {stats['min_body_gap']}px · "
                  f"outline gap {stats['min_outline_gap']}px · {stats['tool_fringe_frames']} white fringe frames · "
                  f"peak tool edge alpha {stats['peak_tool_edge_alpha']} · min tip alpha {stats['min_hotspot_alpha']}",
                  flush=True)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(results, indent=2)+'\n', encoding='utf-8')
    print('OK · fixed hotspots, no tool / character overlaps, no clipped character or tool ink')


if __name__ == '__main__':
    main()
