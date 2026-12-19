"""Shared catalog and build settings."""
import json
from pathlib import Path
from icons import ANCHOR, hotspot

ROOT = Path(__file__).resolve().parent.parent
STATES = json.loads((ROOT/'art/states.json').read_text(encoding='utf-8'))
SIZES = (32, 48, 64, 96)
FPS = 20
WINDOWS_ORDER = ('Arrow', 'Help', 'AppStarting', 'Wait', 'Crosshair', 'IBeam', 'NWPen',
                 'No', 'SizeNS', 'SizeWE', 'SizeNWSE', 'SizeNESW', 'SizeAll', 'UpArrow',
                 'Hand', 'Pin', 'Person')


def select(ids):
    if not ids:
        return STATES
    if set(ids)-{s['id'] for s in STATES}:
        raise ValueError("Unknown cursor ID")
    return [s for s in STATES if s['id'] in ids]


def points(name, sizes=SIZES):
    return {n: hotspot(name, n) for n in sizes}


def catalog():
    return { 'fps': FPS, 'sizes': SIZES, 'anchors': ANCHOR,
             'states': [dict(state, hotspots=points(state['id'])) for state in STATES] }
