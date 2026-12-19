"""Generate an original little strawberry mascot to test the entire toolchain.

No Blender or third-party art required. Replace these generated frames with
your own RGBA PNG sequences when making a new theme.
"""
from math import cos, sin, tau
from pathlib import Path
import argparse
import sys

import resvg_py

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from theme import select


def berry(phase):
    s, c = sin(tau*phase), cos(tau*phase)
    body = f'translate(160 {169+6*c:.3f}) rotate({5*s:.3f})'
    blink = 'M-46 6q11 -11 22 0M24 6q11 -11 22 0'
    pupils = '''<g fill="#442638" stroke="none">
      <ellipse cx="-35" cy="1" rx="10" ry="13"/>
      <ellipse cx="35" cy="1" rx="10" ry="13"/>
      <circle cx="-38" cy="-4" r="3.6" fill="white"/>
      <circle cx="32" cy="-4" r="3.6" fill="white"/></g>'''
    eyes = f'<path d="{blink}" stroke-width="7"/>' if c < -.925 else pupils
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="320" height="320" viewBox="0 0 320 320">
      <defs><linearGradient id="r" x1="0" y1="0" x2="0.3" y2="1">
        <stop stop-color="#ff8f96"/><stop offset="1" stop-color="#df244b"/>
      </linearGradient></defs>
      <g transform="{body}" stroke="#542739" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">
        <path fill="url(#r)" d="M0 -68 Q90 -92 82 0 Q77 73 0 108 Q-77 73 -82 0Q-90 -92 0 -68Z"/>
        <g transform="rotate({-7*s:.3f} 0 -72)">
          <path fill="#5dc389" d="M-62 -78Q-39 -108 -13 -88Q-12 -116 2 -125 Q19 -116 18 -88 Q53 -104 64 -77Q36 -61 21 -65 Q19 -43 0 -37 Q-21 -47 -22 -65Q-42 -65 -62 -78Z"/>
        </g>
        <path d="M-56 20h6M51 20h6" stroke="#ffcca9" stroke-width="10"/>
        <path d="M-38 51l2 6 M-1 68v6 M33 53l-2 6" stroke="#ffe68b" stroke-width="7"/>
        <path fill="none" d="M-12 18Q0 35 12 18" stroke-width="6"/>
        <g fill="none">{eyes}</g>
      </g>
    </svg>'''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--states',nargs='+')
    args = parser.parse_args()
    cache = {}
    for state in select(args.states):
        folder = args.output/state['id']
        folder.mkdir(parents=True, exist_ok=True)
        for i in range(state['frames']):
            t = i/state['frames']
            if t not in cache:
                cache[t] = resvg_py.svg_to_bytes(svg_string=berry(t),skip_system_fonts=True)
            (folder/f'{i:03}.png').write_bytes(cache[t])


if __name__=='__main__':
    main()
