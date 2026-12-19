"""Package a standalone interactive gallery for a Cursor Kit theme.

Only the 96 px thumbnails are built here. The preview and individual file
downloads are reconstructed from the actual RIFF files at run time.
"""
import argparse
import json
from pathlib import Path
import re
from shutil import copyfile
from struct import unpack_from

from PIL import Image

from packets import build as packets
from theme import ROOT


def make(folder: Path, output: Path, title: str, archive: Path | None):
    info=json.loads((folder/'catalog.json').read_text(encoding='utf-8'))
    if not all(re.fullmatch('[a-z][a-z-]*',s['id']) for s in info['states']):
        raise ValueError('Invalid id in catalog')
    info['title']=title
    info['archive']=bool(archive)
    assets=output/'media'
    assets.mkdir(parents=True,exist_ok=True)
    copyfile(ROOT/'examples/gallery.html',output/'index.html')
    for name in ('native.js','mark.svg'):
        copyfile(ROOT/'web'/name,output/name)
    if archive:
        copyfile(archive,output/'Windows.zip')
    for state in info['states']:
        key=state['id']
        data=(folder/'static'/(key+'.cur')).read_bytes()
        n=max(info['sizes'])
        offset=unpack_from('<I',data,6+16*info['sizes'].index(n)+12)[0]+40
        frame=Image.frombytes('RGBA',(n,n),data[offset:offset+4*n*n],'raw','BGRA',0,-1)
        frame.save(assets/(key+'.png'))
    packets(folder,assets/'native',info['states'])
    (output/'catalog.js').write_text('window.Snowberry = '+json.dumps(info,ensure_ascii=True)+';\n',
                                    encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('windows',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--title',default='小草莓的指针图鉴')
    p.add_argument('--archive',type=Path,help='optional Windows distribution to link from the gallery')
    args=p.parse_args()
    make(args.windows,args.output,args.title,args.archive)
