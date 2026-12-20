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


def code(dest,pet_clips=()):
    text=(SOURCE/'model.html').read_text(encoding='utf-8')
    home=Path(__file__).with_name('index.html').read_text(encoding='utf-8')
    public_url=re.search(r'<link rel="canonical" href="(https://[^"]+/)">',home)[1]
    # Keep the incoming URL, including the requested pose, as the share
    # target. A canonical URL or og:url here would lose that query.
    description='转动雪美，慢放 48 段动作。挑一帧存成透明图，或做成 Windows、macOS 和 Linux 的鼠标指针。'
    preview=f'''  <meta name="description" content="{description}">
  <meta property="og:title" content="雪美的 3D 工坊 · Snowberry">
  <meta property="og:description" content="{description}">
  <meta property="og:type" content="website">
  <meta property="og:image" content="{public_url}media/studio.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="草莓装的雪美笑着送心，身旁的雪美穿着雏菊毛衣，脚下的弧形箭头表示可以转动模型。">
  <meta name="twitter:card" content="summary_large_image">'''
    text=text.replace('  <title>', preview+'\n  <title>')
    text=text.replace('href="index.html#collection"','href="index.html#actions"')
    for asset in ('mark.svg','logo.svg','berry-hat.svg','daisy-coat.svg'):
        text=text.replace('"'+asset+'"','"media/'+asset+'"')
    (dest/'studio.html').write_text(text,encoding='utf-8',newline='\n')
    for name in SCRIPT_NAMES:
        shutil.copyfile(SOURCE/name,dest/name)
    shutil.copyfile(Path(__file__).with_name('front.js'),dest/'front.js')
    # Clipboard links always point to the public site, even in an offline ZIP.
    data=dict(catalog(),columns=8,homepage=True,publicURL=public_url,petClips=sorted(pet_clips))
    for name,variable,value in [('data','window.Snowberry',data),
                                ('reactions','window.Snowberry.reactions',REACTIONS)]:
        encoded=json.dumps(value,ensure_ascii=False,separators=(',',':'))
        (dest/'media'/(name+'.js')).write_text(variable+' = '+encoded+';\n',encoding='utf-8')


def defer_tools(dest):
    """Keep the offline script order. Only the public viewer loads icons on demand."""
    page=dest/'studio.html'
    text=page.read_text('utf-8')
    text=text.replace('  <script src="media/tools.js" defer></script>\n','')
    text=text.replace('src="model.js"', 'src="model.js" data-tools="media/tools.js"')
    page.write_text(text,encoding='utf-8',newline='\n')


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
