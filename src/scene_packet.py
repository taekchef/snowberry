"""Offline transport for the standalone GLB. Fetched on first interaction."""
import argparse
import base64
import gzip
from pathlib import Path


def build(scene, script, outfit):
    data=scene.read_bytes()
    if data[:4]!=b'glTF' or outfit not in {'berry','daisy'}:
        raise ValueError('Expected a binary character file and valid outfit')
    encoded=base64.b64encode(gzip.compress(data, compresslevel=7, mtime=0)).decode('ascii')
    script.parent.mkdir(parents=True,exist_ok=True)
    script.write_text(f'window.Snowberry.modelData("{outfit}","{encoded}");\n',encoding='ascii')


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('scene',type=Path)
    ap.add_argument('script',type=Path)
    ap.add_argument('outfit',choices=['berry','daisy'])
    args=ap.parse_args()
    build(args.scene,args.script,args.outfit)
