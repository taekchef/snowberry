"""Decode the local WebGL and Cycles resources used to make custom cursors."""
import argparse
from base64 import b64decode
import gzip
from io import BytesIO
import json
from pathlib import Path
import re
from PIL import Image


def payload(path, prefix, suffix='");\n'):
    s=path.read_text(encoding='ascii')
    assert s.startswith(prefix) and s.endswith(suffix),path
    encoded=s[len(prefix):-len(suffix)]
    return b64decode(encoded,validate=True)


def sheet(raw,edge,count,cols=8,*,strict=True):
    with Image.open(BytesIO(raw)) as image:
        assert image.format=='WEBP' and image.mode=='RGBA'
        assert image.size==(cols*edge,((count-1)//cols+1)*edge)
        alpha=image.getchannel('A')
        for i in range((image.height//edge)*cols):
            x=(i%cols)*edge
            y=(i//cols)*edge
            bbox=alpha.crop((x,y,x+edge,y+edge)).point(lambda n: 255 if n>55 else 0).getbbox()
            if i>=count:
                assert not bbox,i
                continue
            assert bbox and bbox[2]-bbox[0]>edge*.12 and bbox[3]-bbox[1]>edge*.12,(i,bbox)
            if strict:
                assert min(bbox[:2])>0 and max(bbox[2:])<edge,(i,bbox)
    return count


def verify(site,models,standalone):
    media=site/'media'
    info=(media/'data.js').read_text(encoding='utf-8')
    assert info.startswith('window.Snowberry = ') and info.endswith(';\n')
    states=json.loads(info.split(' = ',1)[1][:-2])['states']
    assert len(states)==32
    raw=payload(media/'tools.js','window.Snowberry.toolAtlas="data:image/webp;base64,','";\n')
    sheet(raw,192,128,strict=False)
    n=0
    if standalone:
        html=standalone.read_text(encoding='utf-8')
        assert not re.search(r'<(?:link|script|img)\b[^>]*(?:src|href)="(?!data:)',html,re.I)
        assert (media/'tools.js').read_text(encoding='ascii') in html
        from base64 import b64encode
    for key in ('berry','daisy'):
        root=media/key
        data=payload(root/'scene.js',f'window.Snowberry.modelData("{key}","')
        assert gzip.decompress(data)==(models/key/'Snowberry.glb').read_bytes()
        moves=(root/'moves.webp').read_bytes()
        sheet(moves,192,len(states))
        if standalone:
            for body in (data,moves):
                assert b64encode(body).decode('ascii') in html,key
        files={s['id']+'.js' for s in states}
        assert {p.name for p in (root/'front').glob('*.js')}==files
        for state in states:
            key_id=state['id']
            with Image.open(root/'loops'/(key_id+'.webp')) as loop:
                assert loop.is_animated and loop.n_frames==state['frames'],key_id
                assert loop.info['loop']==0 and loop.size==(192,192) and loop.mode=='RGBA'
                for i in range(loop.n_frames):
                    loop.seek(i)
                    loop.load()
                    assert (loop.info['duration'],loop.info['timestamp'])==(50,50*i),(key_id,i)
                    assert loop.getchannel('A').getextrema()==(0,255),(key_id,i)
            p=root/'front'/(key_id+'.js')
            encoded=payload(p,f'window.Snowberry.front.add("{key}/{key_id}","')
            try:
                n+=sheet(encoded,240,state['frames'])
            except AssertionError as exc:
                raise AssertionError((p,exc)) from exc
    assert n==2720
    print(f'OK: 2 models, 64 thumbnails, 64 animated WebPs, {n} Cycles frames and 128 tool cells decoded.')


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('site',type=Path)
    ap.add_argument('models',type=Path)
    ap.add_argument('--standalone',type=Path)
    a=ap.parse_args()
    verify(a.site,a.models,a.standalone)
