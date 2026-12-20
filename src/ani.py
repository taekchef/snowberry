"""Decode Snowberry's own fixed-rate ACON / multi-resolution CUR format.

The native exporters all consume the exact same RGBA pixels and hotspots.
We deliberately reject unsupported frames rather than guess their timing.
"""
from pathlib import Path
from struct import unpack_from

import numpy as np


def _chunks(data):
    offset = 0
    while offset < len(data):
        if len(data)-offset < 8:
            raise ValueError("Incomplete RIFF chunk header")
        tag, size = unpack_from('<4sI', data, offset)
        start = offset + 8
        offset = start + size + (size & 1)
        if offset > len(data):
            raise ValueError("RIFF chunk exceeds its parent")
        yield tag, data[start:start+size]


def _animation(data):
    if data[:4] != b'RIFF':
        return [data], 0
    if len(data) < 12 or data[8:12] != b'ACON' or unpack_from('<I', data, 4)[0]+8 != len(data):
        raise ValueError("Invalid ACON header")
    parts = dict(_chunks(data[12:]))
    header = parts.get(b'anih', b'')
    images = parts.get(b'LIST', b'')
    if len(header) != 36 or images[:4] != b'fram' or b'seq ' in parts:
        raise ValueError("Expected an ACON icon list without a custom sequence")
    length, count, steps, _, _, _, _, rate, flags = unpack_from('<9I', header)
    if length != 36 or not count or steps != count or flags != 1 or not 1 <= rate <= 3600:
        raise ValueError("Unsupported ANI timing or flags")
    frames = list(_chunks(images[4:]))
    if len(frames) != count or any(tag != b'icon' for tag, _ in frames):
        raise ValueError("ANI icon count does not match header")
    if b'rate' in parts:
        rates = np.frombuffer(parts[b'rate'], dtype='<u4')
        if rates.size != count or np.any(rates != rate):
            raise ValueError("Only fixed-duration frames can be converted")
    return [content for _, content in frames], round(rate*1000/60)


def _cursor(data):
    if len(data) < 6:
        raise ValueError("Incomplete cursor header")
    reserved, kind, count = unpack_from('<HHH', data)
    end = 6+16*count
    if reserved or kind != 2 or not count or end > len(data):
        raise ValueError("Invalid cursor directory")
    seen = set()
    for slot in range(6, end, 16):
        w, h, _, _, x, y, size, start = unpack_from('<4BHHII', data, slot)
        n = w or 256
        if w != h or n in seen or max(x, y) >= n:
            raise ValueError("Bad cursor resolution or hotspot")
        seen.add(n)
        if start < end or size != 40 + 4*n*n + n*((n+31)//32)*4 or start+size > len(data):
            raise ValueError("Bad cursor bitmap bounds")
        if unpack_from('<IiiHHI', data, start) != (40, n, 2*n, 1, 32, 0):
            raise ValueError("Expected an uncompressed 32-bit DIB")
        bgra = np.frombuffer(data, np.uint8, n*n*4, start+40).reshape(n, n, 4)
        yield n, (x, y), bgra[::-1]


def load(path: Path) -> dict[int, tuple[np.ndarray, tuple[int, int], int]]:
    return decode(Path(path).read_bytes())


def decode(data: bytes) -> dict[int, tuple[np.ndarray, tuple[int, int], int]]:
    """Return {side: (top-down uint8 RGBA [frames, H, W, 4], hotspot, delay_ms)}."""
    frames, step = _animation(memoryview(data))
    output = {}
    for i, frame in enumerate(frames):
        found = set()
        for n, xy, pixels in _cursor(frame):
            if i == 0:
                output[n] = np.empty((len(frames), n, n, 4), np.uint8), xy, step
            elif n not in output or output[n][1] != xy:
                raise ValueError("Inconsistent dimensions or moving cursor hotspot")
            target = output[n][0][i]
            target[:, :, :3] = pixels[:, :, 2::-1]
            target[:, :, 3] = pixels[:, :, 3]
            found.add(n)
        if found != output.keys():
            raise ValueError("Missing resolution in cursor frame")
    return output
