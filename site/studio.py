"""Pack the optional 3D page using the same rig and WebPs as the gallery.

Only the separate 3D viewer requests a model. The normal homepage remains
independent of WebGL and does not download either scene on startup.
"""
from pathlib import Path
import json
import re
import shutil

from theme import ROOT, catalog
from model_view import REACTIONS, tools
from scene_packet import build as scene_packet

SOURCE=ROOT/'web'
SCRIPT_NAMES=('mesh.js','model.js','model.css','cursor-encode.js','cape-encode.js','xcursor-encode.js','compositor.js','workshop.js')


def code(dest):
    text=(SOURCE/'model.html').read_text(encoding='utf-8')
    text=text.replace('href="index.html#collection"','href="index.html#actions"')
    for asset in ('mark.svg','logo.svg','berry-hat.svg','daisy-coat.svg'):
        text=text.replace('"'+asset+'"','"media/'+asset+'"')
    (dest/'studio.html').write_text(text,encoding='utf-8',newline='\n')
    for name in SCRIPT_NAMES:
        shutil.copyfile(SOURCE/name,dest/name)
    shutil.copyfile(Path(__file__).with_name('front.js'),dest/'front.js')
    # Clipboard links always point to the public site, even in an offline ZIP.
    home=Path(__file__).with_name('index.html').read_text(encoding='utf-8')
    public_url=re.search(r'<link rel="canonical" href="(https://[^"]+/)">',home)[1]
    data=dict(catalog(),columns=8,homepage=True,publicURL=public_url)
    for name,variable,value in [('data','window.Snowberry',data),
                                ('reactions','window.Snowberry.reactions',REACTIONS)]:
        encoded=json.dumps(value,ensure_ascii=False,separators=(',',':'))
        (dest/'media'/(name+'.js')).write_text(variable+' = '+encoded+';\n',encoding='utf-8')


def assets(build,dest):
    for outfit in ('berry','daisy'):
        file=build/'model'/outfit/'Snowberry.glb'
        if not file.is_file():
            raise ValueError('Run python make.py glb before building the homepage')
        scene_packet(file,dest/'media'/outfit/'scene.js',outfit)
    tools(dest)


def offline(source,target):
    for name in [*SCRIPT_NAMES,'studio.html','front.js']:
        shutil.copyfile(source/name,target/name)
    for name in ['berry/scene.js','daisy/scene.js','data.js','reactions.js','tools.js']:
        shutil.copyfile(source/'media'/name,target/'media'/name)
