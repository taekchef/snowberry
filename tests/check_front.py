"""Decode the local WebGL and Cycles resources used to make custom cursors."""
import argparse
from base64 import b64decode
import sys
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import struct
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from scene_packet import decode as unpack_scene
from theme import LABELS, OUTFITS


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
    catalog=json.loads(info.split(' = ',1)[1][:-2])
    assert tuple(catalog['outfits'])==OUTFITS
    for name, attr in [('index','costume'), ('model','costume'), ('mix','outfit')]:
        page=(site/f'{name}.html').read_text(encoding='utf-8')
        buttons=re.findall(f'<button data-{attr}="([a-z]+)"[^>]+title="([^"]+)"><img src="([^"]+)"',page)
        assert [(key,title) for key,title,image in buttons]==list(LABELS.items()),name
        icons=[(site/image).read_bytes() for key,title,image in buttons]
        assert len(set(icons))==len(OUTFITS),name
    states=catalog['states']
    assert len(states)==32 and 'reactions' not in catalog
    assert set(catalog['anchors'])=={s['id'] for s in states}
    assert catalog['columns']==8 and catalog['fps']==20
    for state in states:
        anchor=catalog['anchors'][state['id']]
        for size in catalog['sizes']:
            assert [int(v*size/100) for v in anchor]==state['hotspots'][str(size)]
    extra=(media/'reactions.js').read_text(encoding='utf-8')
    prefix='window.Snowberry.reactions='
    assert extra.startswith(prefix) and extra.endswith(';\n')
    reactions=json.loads(extra[len(prefix):-2])
    source=Path(__file__).resolve().parents[1]/'art/reactions.json'
    assert reactions==json.loads(source.read_text(encoding='utf-8'))
    clips=states+reactions
    assert len(clips)==len({s['id'] for s in clips})==64
    assert sum(s['frames'] for s in clips)==2536
    for target in ('model.html','mix.html'):
        assert 'src="media/reactions.js"' in (site/target).read_text(encoding='utf-8')
    raw=payload(media/'tools.js','window.Snowberry.toolAtlas="data:image/webp;base64,','";\n')
    sheet(raw,192,128,strict=False)
    n=0
    if standalone:
        html=standalone.read_text(encoding='utf-8')
        assert not re.search(r'<(?:link|script|img)\b[^>]*(?:src|href)="(?!data:)',html,re.I)
        assert (media/'tools.js').read_text(encoding='ascii') in html
        assert extra in html and info in html
        from base64 import b64encode
    outfits_seen=set()
    for key in OUTFITS:
        root=media/key
        data=payload(root/'scene.js',f'window.Snowberry.modelData("{key}","')
        glb=unpack_scene(data)
        assert glb==(models/key/'Snowberry.glb').read_bytes()
        length,kind=struct.unpack_from('<I4s',glb,12)
        assert glb[:4]==b'glTF' and kind==b'JSON'
        doc=json.loads(glb[20:20+length])
        assert doc['extras']['outfit']==key and doc['extras']['fps']==catalog['fps']
        assert len(doc['animations'])==len(clips)
        for anim,clip in zip(doc['animations'],clips):
            assert anim['name']==clip['id']
            meta=anim['extras']
            assert meta['frames']==clip['frames'] and meta['label']==clip['action'],clip
            assert meta['loop']==clip.get('loop',True),clip
        moves=(root/'moves.webp').read_bytes()
        sheet(moves,192,len(states))
        poses=(root/'poses.webp').read_bytes()
        sheet(poses,192,len(clips))
        assert sha256(poses).digest() not in outfits_seen, ('Reused outfit sheet',key)
        outfits_seen.add(sha256(poses).digest())
        with Image.open(BytesIO(moves)) as mixer, Image.open(BytesIO(poses)) as viewer:
            assert mixer.getchannel('A').tobytes()==viewer.crop((0,0,*mixer.size)).getchannel('A').tobytes()
        if standalone:
            for body in (data,poses):
                assert b64encode(body).decode('ascii') in html,key
        files={s['id']+'.js' for s in clips}
        assert {p.name for p in (root/'front').glob('*.js')}==files
        assert {p.stem for p in (root/'loops').glob('*.webp')}=={s['id'] for s in states}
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
        seen={}
        for state in clips:
            key_id=state['id']
            p=root/'front'/(key_id+'.js')
            encoded=payload(p,f'window.Snowberry.front.add("{key}/{key_id}","')
            digest=sha256(encoded).digest()
            assert digest not in seen,('Duplicate front animation',key,seen[digest],key_id)
            seen[digest]=key_id
            try:
                n+=sheet(encoded,240,state['frames'])
            except AssertionError as exc:
                raise AssertionError((p,exc)) from exc
    count=len(OUTFITS)
    assert n==count*2536
    print(f'OK: {count} models, {count*len(clips)} viewer thumbnails, {count*32} cursor loops, {n} Cycles frames and 128 tool cells.')


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('site',type=Path)
    ap.add_argument('models',type=Path)
    ap.add_argument('--standalone',type=Path)
    a=ap.parse_args()
    verify(a.site,a.models,a.standalone)
