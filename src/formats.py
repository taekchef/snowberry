"""Small deterministic Windows CUR and RIFF ACON writer.

Each animation frame is a complete CUR with straight BGRA pixels and a
bottom-up 1-bit AND mask. All sizes share one timebase of 60 jiffies/sec.
"""
from collections.abc import Mapping, Sequence
from struct import pack

import numpy as np
from PIL import Image


def dib(image: Image.Image) -> bytes:
    width, height = image.size
    if not (1 <= width <= 256 and 1 <= height <= 256):
        raise ValueError("CUR dimensions must be in [1, 256]")
    rows = image.convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    xor = rows.tobytes("raw", "BGRA")
    mask = np.zeros((height, ((width+31)//32)*32), dtype=np.uint8)
    mask[:, :width] = np.asarray(rows.getchannel('A')) == 0
    and_bits = np.packbits(mask, axis=1, bitorder="big").tobytes()
    head = pack("<IiiHHIIiiII", 40, width, height*2, 1, 32, 0, len(xor), 0, 0, 0, 0)
    return head+xor+and_bits


def cur(sizes: Mapping[int, Image.Image], points: Mapping[int, tuple[int, int]]) -> bytes:
    if not sizes or set(sizes) != set(points):
        raise ValueError("One hotspot is required per cursor size")
    directory = bytearray(pack("<HHH", 0, 2, len(sizes)))
    data = bytearray()
    start = 6+len(sizes)*16
    for n, image in sizes.items():
        x, y = points[n]
        if image.size != (n, n) or not 0 <= x < n or not 0 <= y < n:
            raise ValueError("Bad dimensions or hotspot")
        bitmap = dib(image)
        directory += pack("<BBBBHHII", n % 256, n % 256, 0, 0, x, y,
                          len(bitmap), start+len(data))
        data += bitmap
    return bytes(directory+data)


def chunk(tag: bytes, data: bytes) -> bytes:
    if len(tag) != 4:
        raise ValueError("RIFF uses FourCC chunk IDs")
    return tag+pack('<I', len(data))+data+(b'\0' if len(data)%2 else b'')


def ani(frames: Sequence[bytes], jiffies: int = 3) -> bytes:
    n = len(frames)
    if n < 2 or not 1 <= jiffies <= 3600:
        raise ValueError("Expected at least two frames and a finite step time")
    # AF_ICON = 1; AF_SEQUENCE is unset, so each frame plays once in order.
    # Zero dimensions indicate that each embedded CUR supplies its own sizes.
    header = pack("<9I", 36, n, n, 0, 0, 0, 0, jiffies, 1)
    images = b''.join(chunk(b"icon", frame) for frame in frames)
    return chunk(b'RIFF', b'ACON'+chunk(b'anih', header)
                 +chunk(b'rate', pack('<I', jiffies)*n)+chunk(b'LIST', b'fram'+images))
