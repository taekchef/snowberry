"""Verify all browser byte streams against ANI and CUR without the JS loader."""
import base64
import gzip
import json
from pathlib import Path
import re
import argparse

import numpy as np


def check(folder: Path, packets: Path, namespace=''):
    catalog=json.loads((folder/'catalog.json').read_text(encoding='utf-8'))
    for state in catalog['states']:
        name=state['id']
        packet=(packets/(name+'.js')).read_text(encoding='ascii')
        match=re.fullmatch(r'window\.Snowberry\.loadPacket\("([a-z0-9/-]+)","([A-Za-z0-9+/=]+)"\);\n',packet)
        assert match and match[1]==(namespace+'/' if namespace else '')+name
        delta=bytearray(gzip.decompress(base64.b64decode(match[2],validate=True)))
        off=delta.index(b'framicon')+4
        n=state['frames']
        parts=np.frombuffer(delta,offset=off,dtype=np.uint8).reshape(n,-1)
        np.cumsum(parts,axis=0,dtype=np.uint8,out=parts)
        assert delta==(folder/'animated'/(name+'.ani')).read_bytes(),name
        assert parts[0,8:].tobytes()==(folder/'static'/(name+'.cur')).read_bytes(),name
    print('OK: all native web packets reproduce the 64 Windows files byte for byte.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    parser.add_argument('packets',type=Path)
    parser.add_argument('--namespace',default='')
    args=parser.parse_args()
    check(args.folder,args.packets,args.namespace)
