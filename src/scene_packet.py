"""Losslessly pack the same GLB for the website and offline viewer."""
import argparse
import base64
import gzip
from pathlib import Path
from struct import unpack_from

import numpy as np
from theme import OUTFITS


def _binary_start(data, magic):
    """Check the two-chunk layout written by the character exporter."""
    if len(data) >= 28:
        tag, version, length, size, kind = unpack_from('<4sIII4s', data)
        start = 28 + size
        if (tag == magic and version == 2 and length == len(data)
                and kind == b'JSON' and start <= length and start % 4 == 0
                and unpack_from('<I4s', data, start-8) == (length-start, b'BIN\0')):
            return start
    raise ValueError('Invalid Snowberry scene')


def _planes(data, *, restore):
    """A 12-byte stride groups adjacent XYZ floats and triangle indices.

    Keep JSON, headers and the incomplete last row intact. Store each byte
    lane as first differences modulo 256 so gzip can find long equal runs.
    This is a transport encoding only. No vertex or key is quantized.
    """
    source, dest = (b'SB12', b'glTF') if restore else (b'glTF', b'SB12')
    start = _binary_start(data, source)
    end = len(data) - (len(data)-start) % 12
    raw = np.frombuffer(data, dtype=np.uint8, count=end-start, offset=start)
    if restore:
        body = np.cumsum(raw.reshape(12, -1), axis=1, dtype=np.uint8).T
    else:
        rows = raw.reshape(-1, 12)
        body = rows.T.copy()
        body[:, 1:] -= rows[:-1].T
    return dest + data[4:start] + body.tobytes() + data[end:]


def encode(glb):
    return gzip.compress(_planes(glb, restore=False), compresslevel=7, mtime=0)


def decode(packet):
    data = gzip.decompress(packet)
    if data[:4] == b'glTF':
        _binary_start(data, b'glTF')
        return data
    return _planes(data, restore=True)


def build(scene, script, outfit):
    data=scene.read_bytes()
    if data[:4]!=b'glTF' or outfit not in OUTFITS:
        raise ValueError('Expected a binary character file and valid outfit')
    encoded=base64.b64encode(encode(data)).decode('ascii')
    script.parent.mkdir(parents=True,exist_ok=True)
    script.write_text(f'window.Snowberry.modelData("{outfit}","{encoded}");\n',encoding='ascii')


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('scene',type=Path)
    ap.add_argument('script',type=Path)
    ap.add_argument('outfit',choices=OUTFITS)
    args=ap.parse_args()
    build(args.scene,args.script,args.outfit)
