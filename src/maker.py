"""Build a portable image-sequence cursor workshop with no external dependencies at run time."""
import argparse
import base64
from functools import lru_cache
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image
import resvg_py

from theme import ROOT,STATES,tool_catalog
from icons import symbol


def encode(im,**args):
    with BytesIO() as out:
        im.save(out,format='WEBP',**args)
        return base64.b64encode(out.getvalue()).decode('ascii')


@lru_cache(1)
def tool_data():
    side=192
    sheet=Image.new('RGBA',(8*side,16*side))
    for i in range(128):
        if i<32:
            key,phase=STATES[i]['id'],0
        else:
            key,phase=('wait' if i<80 else 'progress'),(i-32)%48/48
        icon=symbol(key,side*2,phase).resize((side,side),Image.Resampling.LANCZOS)
        sheet.paste(icon,(side*(i%8),side*(i//8)))
    return encode(sheet,lossless=True,method=5)


def sample():
    berry=runpy.run_path(str(ROOT/'examples/berry.py'))['berry']
    atlas=Image.new('RGBA',(8*260,5*260))
    for i in range(40):
        png=resvg_py.svg_to_bytes(svg_string=berry(i/40),width=260,height=260,skip_system_fonts=True)
        with Image.open(BytesIO(png)) as src:
            atlas.paste(src,(i%8*260,i//8*260))
    return encode(atlas,lossless=True,method=4)


def build(out):
    template=(ROOT/'examples/maker.html').read_text(encoding='utf-8')
    mark='data:image/svg+xml;base64,'+base64.b64encode((ROOT/'web/mark.svg').read_bytes()).decode('ascii')
    data=tool_catalog()
    data['demo']='data:image/webp;base64,'+sample()
    data['toolAtlas']='data:image/webp;base64,'+tool_data()
    source=['window.Snowberry='+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';']
    for src in ('web/cursor-encode.js','web/cape-encode.js','web/xcursor-encode.js','web/compositor.js', 'web/workshop.js','examples/maker.js'):
        source.append((ROOT/src).read_text(encoding='utf-8'))
    script='\n'.join(source)
    assert '</script>' not in script.lower()
    html=template.replace('@MARK@',mark).replace('@SCRIPT@',script)
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(html,encoding='utf-8',newline='\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    build(args.output)
    print(args.output,args.output.stat().st_size,'bytes')
