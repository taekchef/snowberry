"""Pack Snowberry's separate, self-contained real-time 3D viewer."""
import argparse
import base64
import json
import math
from pathlib import Path
import re
from PIL import Image
from atlas import COLUMNS, REPRESENTATIVE, reaction_front
from theme import OUTFITS, ROOT, STATES
from maker import tool_data

REACTIONS=json.loads((ROOT/'art/reactions.json').read_text(encoding='utf-8'))
CLIPS=STATES+REACTIONS
THUMB=192
WARDROBE_ICONS=tuple({'berry':'berry-hat','daisy':'daisy-coat'}.get(outfit,outfit)+'.svg' for outfit in OUTFITS)
ICONS=('mark.svg','logo.svg',*WARDROBE_ICONS)


def tools(root):
    """Workbook of original drawing tools. Two symbols have a 48-frame cycle."""
    image=tool_data()
    (root/'media/tools.js').write_text('window.Snowberry.toolAtlas="data:image/webp;base64,'+
                                      image+'";\n',encoding='ascii')


def thumbnails(cache,root):
    sample=dict(REPRESENTATIVE,arrow=.19,grabbing=.203,ew=.014,ns=.447,
                scroll=.161,cell=.353,copy=.394,alias=.47,erase=.175,
                walk=.227,run=.143,brake=.29,joy=.41,shy=.426,nap=.313,
                curious=.29,dance=.367,inspect=.424,sing=.625,
                rise=.25,dive=.313,climb=.25,glide=.688,tug=.25,land=.25)
    for outfit in OUTFITS:
        dest=root/'media'/outfit
        dest.mkdir(parents=True,exist_ok=True)
        sheet=Image.new('RGBA',(COLUMNS*THUMB,math.ceil(len(CLIPS)/COLUMNS)*THUMB))
        for i,s in enumerate(CLIPS):
            frames=cache/outfit/('finished' if i<len(STATES) else 'reactions')
            key=s['id']
            point=sample.get(key,.076)*s['frames']
            # Use the same rounded frame as the public gallery for emotes.
            index=round(point) if i>=len(STATES)+16 else int(point)
            with Image.open(frames/key/f'{index:03}.png') as img:
                thumb=img.convert('RGBA').resize((THUMB,THUMB),Image.Resampling.LANCZOS)
                sheet.paste(thumb,((i%COLUMNS)*THUMB,(i//COLUMNS)*THUMB))
        # Retain the 32-tool asset for readers of earlier offline bundles.
        moves=sheet.crop((0,0,sheet.width,math.ceil(len(STATES)/COLUMNS)*THUMB))
        moves.save(dest/'moves.webp',quality=93,method=6)
        sheet.save(dest/'poses.webp',quality=93,method=6)


def reactions(cache,root):
    """Offer every companion clip in the full studio, including without WebGL."""
    media=root/'media'
    media.mkdir(parents=True,exist_ok=True)
    data=json.dumps(REACTIONS,ensure_ascii=False,separators=(',',':'))
    (media/'reactions.js').write_text('window.Snowberry.reactions='+data+';\n',encoding='utf-8')
    for outfit in OUTFITS:
        for clip in REACTIONS:
            reaction_front(cache/outfit/'reactions',media/outfit,clip,outfit)


def pack(site,output):
    def read(file):
        return (site/file).read_text(encoding='utf-8')
    def url(file):
        mime='image/svg+xml' if file.endswith('.svg') else 'image/webp'
        return 'data:'+mime+';base64,'+base64.b64encode((site/file).read_bytes()).decode('ascii')
    page=read('model.html')
    for shape in ICONS:
        page=page.replace('"'+shape+'"','"'+url(shape)+'"')
    page=page.replace('<link rel="stylesheet" href="model.css">','<style>'+read('model.css')+'</style>')
    page=re.sub(r'<script [^>]+></script>','',page)
    payload,images={},{}
    for outfit in OUTFITS:
        s=read(f'media/{outfit}/scene.js')
        m=re.fullmatch(r'window\.Snowberry\.modelData\("([a-z]+)","([A-Za-z0-9+/=]+)"\);\n',s)
        if not m or m[1]!=outfit:
            raise ValueError('Scene name does not match package')
        payload[outfit]=m[2]
        images[outfit]=url(f'media/{outfit}/poses.webp')
    script='\n'.join([read('media/data.js'),read('media/reactions.js'),
                      'window.Snowberry.scenes='+json.dumps(payload)+';',
                      'window.Snowberry.thumbnails='+json.dumps(images)+';',
                      read('media/tools.js'),
                      read('mesh.js'),read('front.js'),read('cursor-encode.js'),
                      read('cape-encode.js'),read('xcursor-encode.js'),read('compositor.js'),read('workshop.js'),read('model.js')])
    assert '</script>' not in script.lower()
    page=page.replace('</body>','<script>'+script+'</script>\n</body>')
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(page,encoding='utf-8')
    print('Standalone real-time viewer:',output,output.stat().st_size)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('cache',type=Path)
    p.add_argument('site',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    thumbnails(args.cache,args.site)
    reactions(args.cache,args.site)
    tools(args.site)
    pack(args.site,args.output)
