"""Lossless, lazy-loaded copies of the native files for the browser inspector.

The WebP thumbnails favor quick high-resolution previews. For pixel checks
and single-file downloads, carry the exact ANI including all four sizes.
A one-frame delta makes small movements compress well. The script transport
keeps this working when index.html is opened off disk without a server.
"""
import argparse
import base64
import gzip
from pathlib import Path
import struct

import numpy as np

from theme import select


def encode(path: Path, frames: int):
    source = path.read_bytes()
    if source[:4]!=b'RIFF' or source[8:12]!=b'ACON':
        raise ValueError('Expected a Snowberry ANI file')
    first = source.index(b'framicon')+4
    stride = 8+struct.unpack_from('<I',source,first+4)[0]
    if first+frames*stride != len(source):
        raise ValueError('Expected a uniform sequence of CUR images')
    data = np.frombuffer(source,dtype=np.uint8)
    delta = data.copy()
    delta[first+stride:] -= data[first:-stride]
    return base64.b64encode(gzip.compress(delta.tobytes(),compresslevel=6,mtime=0)).decode('ascii')


def build(folder,output,states,namespace=''):
    if namespace and not (namespace.isascii() and namespace.isalnum()):
        raise ValueError('Namespace must be ASCII letters and digits')
    prefix=namespace+'/' if namespace else ''
    output.mkdir(parents=True,exist_ok=True)
    for state in states:
        key = state['id']
        payload = encode(folder/'animated'/(key+'.ani'),state['frames'])
        (output/(key+'.js')).write_text(f'window.Snowberry.loadPacket("{prefix}{key}","{payload}");\n',
                                        encoding='ascii',newline='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('windows',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--states',nargs='+')
    parser.add_argument('--namespace',default='')
    args = parser.parse_args()
    build(args.windows,args.output,select(args.states),args.namespace)
