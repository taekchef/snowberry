"""Encode whole animation strips with one shared RGBA palette per clip.

This is a build-time tool. The three apps use the OS's own PNG decoder.
Keeping one palette across the loop limits color changes on stationary
features. Quantization takes place after the final premultiplied resize.
"""
from io import BytesIO

import numpy as np
from PIL import Image


def png_bytes(atlas):
    """Encode a full-size transparent atlas without reducing its frame rate."""
    if atlas.mode != 'RGBA' or min(atlas.size) < 1:
        raise ValueError('Expected a nonempty RGBA atlas')
    try:
        from imagequant import quantize_raw_rgba_bytes
    except ImportError as exc:
        raise RuntimeError('Install requirements-render.txt to build the desktop packages') from exc

    pixels, palette = quantize_raw_rgba_bytes(
        atlas.tobytes(), *atlas.size, dithering_level=.30, max_colors=256)
    indices = np.frombuffer(pixels, dtype=np.uint8).copy()
    colors = np.array(palette, dtype=np.uint8).reshape(-1, 4)
    empty = np.asarray(atlas.getchannel('A')).ravel() == 0
    if empty.any():
        # Error diffusion must never leave a speck outside the silhouette.
        # Only consider valid palette entries. libimagequant can pad the rest.
        used = np.bincount(indices, minlength=len(colors))
        clear = np.flatnonzero((colors[:, 3] == 0) & (used > 0))
        if not len(clear):
            raise ValueError('Missing transparent background in the sprite palette')
        colors[clear, :3] = 0
        indices[empty] = clear[0]

    image = Image.frombytes('P', atlas.size, indices.tobytes())
    image.putpalette(colors.tobytes(), rawmode='RGBA')
    result = BytesIO()
    image.save(result, format='PNG', compress_level=8)
    return result.getvalue()
