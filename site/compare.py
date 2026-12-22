"""Compare a trusted Snowberry source ZIP, directory or 3.2 site to a new build.

Use the original renderer, live controls and models on the left. The file is
self-contained and does not include third-party screenshots or footage.
"""
from contextlib import contextmanager
from pathlib import Path
import argparse
import json
import sys
import base64
import re
import zipfile

SITE=Path(__file__).resolve().parent
ROOT=SITE.parent
WEB=ROOT/'web'
CURRENT='3.7'
sys.path.insert(0,str(ROOT/'src'))
from scene_packet import encode
from pointer import vector


@contextmanager
def baseline(path):
    """Use the same read-only interface for packaged and unpacked builds."""
    def project(root):
        bundle=root/'Snowberry-Motion'
        return bundle if bundle.is_dir() else root

    if path.is_dir():
        yield project(path)
    else:
        with zipfile.ZipFile(path) as archive:
            yield project(zipfile.Path(archive))


def baseline_version(root, live, supplied):
    # Read the metadata as text. Never import or run the old build script.
    metadata=root/'companion/macos/live_build.py'
    detected=None if live else '3.2'
    if live and metadata.is_file():
        pattern=r'''CFBundleShortVersionString\s*=\s*['"]([0-9]+\.[0-9]+)(?:\.[0-9]+)?['"]'''
        match=re.search(pattern, metadata.read_text(encoding='utf-8'))
        if match:
            detected=match[1]
    if supplied is not None:
        if not re.fullmatch(r'[0-9]+\.[0-9]+', supplied):
            raise ValueError('Use a major.minor version, e.g. 3.5')
        if detected and supplied!=detected:
            raise ValueError(f'Expected baseline {supplied}, found {detected}')
    # Original 3.3 comparison directories contained just web/ and build/.
    return detected or supplied or '3.3'


def build(previous, models, target, looks, previous_version=None):
    def encoded(data):
        return base64.b64encode(data).decode()
    def data(file):
        return json.loads((ROOT/'art'/(file+'.json')).read_text('utf8'))
    def svg(payload):
        return 'data:image/svg+xml;base64,'+encoded(payload)
    names=data('outfits')
    if not looks or not set(looks).issubset(names):
        raise ValueError(looks)
    app=dict(outfits=looks,labels=names,states=data('states'),reactions=data('reactions'))
    app['arrow']=svg(vector('arrow').encode())
    with baseline(previous) as root:
        live=(root/'web/live.js').is_file()
        version=baseline_version(root,live,previous_version)
        def old(name):
            if live:
                return encoded(encode((root/'build/model'/name/'Snowberry.glb').read_bytes()))
            bits=(root/'media'/name/'scene.js').read_text(encoding='utf-8')
            match=re.fullmatch(r'window\.Snowberry\.modelData\("'+name+r'","([A-Za-z0-9+/=]+)"\);\s*',bits)
            if not match:
                raise ValueError(f'Invalid scene for {name}')
            return match[1]
        app['version']=version
        app['scenes']={k:old(k) for k in looks}
        entries=['window.Snowberry='+json.dumps(app,ensure_ascii=False)+';']
        scripts=('web/mesh.js','web/live.js') if live else ('mesh.js',)
        entries.extend((root/script).read_text(encoding='utf-8') for script in scripts)
    entries.append('window.baseline=Snowberry;')
    app['version']=CURRENT
    app['scenes']={k:encoded(encode((models/k/'Snowberry.glb').read_bytes())) for k in looks}
    entries.append('window.Snowberry='+json.dumps(app,ensure_ascii=False)+';')
    entries.extend((WEB/name).read_text() for name in ('mesh.js','live.js'))
    motion=(SITE/'motion.js').read_text()
    base=motion[:motion.index('function trimSheets()')]
    recognizer=motion[motion.index('function axis()'):motion.index('/**\n * A stationary hero')]
    entries.extend(['(()=>{',base,recognizer.replace('export function ','function '),
                    (SITE/'compare.js').read_text(), '})();'])
    text='\n'.join(entries)
    assert '</script>' not in text.lower()
    html=(SITE/'compare.html').read_text().replace('@old@',version).replace('@new@',CURRENT)
    for name in ('mark','logo'):
        html=html.replace('@'+name+'@',svg((WEB/(name+'.svg')).read_bytes()))
    html=html.replace('@pointer@',app['arrow']).replace('@script@',text)
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(html,encoding='utf-8')
    print(target,target.stat().st_size)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--previous',type=Path,required=True,help='Previous source ZIP, unpacked project or 3.2 site')
    p.add_argument('--previous-version',help='Check or specify the baseline version, e.g. 3.5')
    p.add_argument('--models',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--looks',nargs='+',default=['daisy','berry'])
    args=p.parse_args()
    build(args.previous,args.models,args.out,args.looks,args.previous_version)
