"""Pack Snowberry's separate, self-contained real-time 3D viewer."""
import argparse
import base64
import json
from pathlib import Path
import re
from PIL import Image
from atlas import REPRESENTATIVE
from theme import STATES
from maker import tool_data


def tools(root):
    """Workbook of original drawing tools. Two symbols have a 48-frame cycle."""
    image=tool_data()
    (root/'media/tools.js').write_text('window.Snowberry.toolAtlas="data:image/webp;base64,'+
                                      image+'";\n',encoding='ascii')


def thumbnails(cache,root):
    sample=dict(REPRESENTATIVE,arrow=.19,grabbing=.203,ew=.014,ns=.447,
                scroll=.161,cell=.353,copy=.394,alias=.47,erase=.175)
    for outfit in ('berry','daisy'):
        frames=cache/outfit/'finished'
        path=root/'media'/outfit/'moves.webp'
        path.parent.mkdir(parents=True,exist_ok=True)
        sheet=Image.new('RGBA',(8*192,4*192))
        for i,s in enumerate(STATES):
            key=s['id']
            index=int(sample.get(key,.076)*s['frames'])
            with Image.open(frames/key/f'{index:03}.png') as img:
                thumb=img.convert('RGBA').resize((192,192),Image.Resampling.LANCZOS)
                sheet.paste(thumb,((i%8)*192,(i//8)*192))
        sheet.save(path,quality=93,method=6)


def pack(site,output):
    def read(file):
        return (site/file).read_text(encoding='utf-8')
    def url(file):
        mime='image/svg+xml' if file.endswith('.svg') else 'image/webp'
        return 'data:'+mime+';base64,'+base64.b64encode((site/file).read_bytes()).decode('ascii')
    page=read('model.html')
    for shape in ['mark.svg','logo.svg','berry-hat.svg','daisy-coat.svg']:
        page=page.replace('"'+shape+'"','"'+url(shape)+'"')
    page=page.replace('<link rel="stylesheet" href="model.css">','<style>'+read('model.css')+'</style>')
    page=re.sub(r'<script [^>]+></script>','',page)
    payload,images={},{}
    for outfit in ['berry','daisy']:
        s=read(f'media/{outfit}/scene.js')
        m=re.fullmatch(r'window\.Snowberry\.modelData\("([a-z]+)","([A-Za-z0-9+/=]+)"\);\n',s)
        if not m or m[1]!=outfit:
            raise ValueError('Scene name does not match package')
        payload[outfit]=m[2]
        images[outfit]=url(f'media/{outfit}/moves.webp')
    script='\n'.join([read('media/data.js'),'window.Snowberry.scenes='+json.dumps(payload)+';',
                      'window.Snowberry.thumbnails='+json.dumps(images)+';',
                      read('media/tools.js'),
                      read('mesh.js'),read('front.js'),read('cursor-encode.js'),
                      read('compositor.js'),read('workshop.js'),read('model.js')])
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
    tools(args.site)
    pack(args.site,args.output)
