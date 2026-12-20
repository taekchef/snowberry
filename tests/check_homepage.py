"""Check the static gallery, its actual sprite pixels, and its download targets."""
from argparse import ArgumentParser
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree
from urllib.parse import urlsplit
import base64
import hashlib
import json
import re
import shutil
import subprocess
import sys

from PIL import Image, ImageChops
import numpy as np

from check_front import sheet

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(ROOT / 'site'))
from asset_urls import art_revision
from compose import shrink
from pointer import hotspot
from theme import STATES
from ani import load as read_ani
from scene_packet import decode as unpack_scene

REACTIONS = json.loads((ROOT/'art/reactions.json').read_text('utf-8'))
SMALL = {s['id'] for s in REACTIONS} | {'arrow','grab','grabbing','context','person','text','help','link'}
BIG = {s['id'] for s in REACTIONS}
DETAIL = {'text','link','no-drop','unavailable'}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.refs = set()
        self.anchors = set()
        self.urls = set()
        self.platforms = set()
        self.choices = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids, a['id']
            self.ids.add(a['id'])
        if 'aria-labelledby' in a:
            self.anchors.update(a['aria-labelledby'].split())
        if 'data-os' in a:
            self.platforms.add(a['data-os'])
        if 'data-platform' in a:
            self.choices.add(a['data-platform'])
            assert tag=='a' and a['href']=='?os='+a['data-platform']+'#get'
        if tag == 'img':
            assert 'alt' in a, attrs
        for key in ('href','src','poster'):
            if key not in a:
                continue
            url = urlsplit(a[key])
            if url.netloc or url.scheme:
                if tag == 'link' and a.get('rel') == 'canonical':
                    assert a[key] == 'https://taekchef.github.io/snowberry/'
                    continue
                assert url.scheme == 'https' and tag == 'a', (tag,a)
                self.urls.add(a[key])
            elif url.path:
                self.refs.add(url.path)
            else:
                self.anchors.add(url.fragment)


def check_studio(folder, build):
    page = Page()
    html=(folder/'studio.html').read_text('utf-8')
    page.feed(html)
    assert '<meta property="og:image" content="https://taekchef.github.io/snowberry/media/studio.jpg">' in html
    assert 'property="og:url"' not in html and 'rel="canonical"' not in html
    with Image.open(folder/'media/studio.jpg') as card:
        assert card.size==(1200,630) and card.format=='JPEG'
        card.verify()
    for name in ('mesh.js','model.js','model.css','cursor-encode.js','cape-encode.js','xcursor-encode.js','compositor.js','workshop.js','front.js'):
        source=ROOT/('site' if name=='front.js' else 'web')/name
        assert (folder/name).read_bytes()==source.read_bytes(), name
        assert name in page.refs, name
    assert not (page.anchors-page.ids), page.anchors-page.ids
    for ref in page.refs:
        assert (folder/ref).is_file() and (folder/ref).resolve().is_relative_to(folder), ref
    for name in ('data','reactions'):
        js=(folder/'media'/(name+'.js')).read_text('utf-8')
        data=json.loads(js.split(' = ',1)[1].removesuffix(';\n'))
        if name=='data':
            assert data['homepage'] and data['columns']==8
            assert data['publicURL']=='https://taekchef.github.io/snowberry/'
            assert [s['id'] for s in data['states']]==[s['id'] for s in STATES]
        else:
            assert [s['id'] for s in data]==[s['id'] for s in REACTIONS]
    for look in ('berry','daisy'):
        js=(folder/'media'/look/'scene.js').read_text('ascii')
        payload=js.removeprefix(f'window.Snowberry.modelData("{look}","').removesuffix('");\n')
        scene=unpack_scene(base64.b64decode(payload,validate=True))
        assert scene.startswith(b'glTF') and int.from_bytes(scene[8:12],'little')==len(scene), look
        if build:
            assert scene==(build/'model'/look/'Snowberry.glb').read_bytes(),look
    print('3D studio, 48 animation choices and both GLB packets OK.')


def check_page(folder, dist):
    app = (folder/'app.js').read_text('utf-8')
    html = (folder/'index.html').read_text('utf-8')
    css = (folder/'style.css').read_text('utf-8')
    assert '<dialog' not in html and '<details' not in html
    assert 'showModal(' not in app and 'alert(' not in app
    assert 'https://taekchef.github.io/snowberry/media/share.jpg' in html
    assert '<link rel="canonical" href="https://taekchef.github.io/snowberry/">' in html
    page = Page()
    page.feed(html)
    media = art_revision(folder)
    for name in ('index.html','studio.html','app.js','motion.js','style.css'):
        text = (folder/name).read_text('utf-8')
        stamp = f' data-media="{media}"'
        if name.endswith('.html'):
            assert text.count(stamp)==1, name
        if name in ('index.html','studio.html','app.js'):
            refs = re.findall(r'''(?:="|from '\./)([\w./-]+\.(?:css|js|webp|jpg|mp4))([^"']*)["']''', text)
            assert refs, name
            for ref, query in refs:
                expected = media if ref.startswith('media/') else hashlib.sha256((folder/ref).read_bytes()).hexdigest()[:12]
                assert query == '?v='+expected, (name,ref,query,expected)
        if name!='studio.html':
            original = re.sub(r'\?v=[0-9a-f]{12}', '', text.replace(stamp, ''))
            assert original == (ROOT/'site'/name).read_text('utf-8'), name
    for ref in re.findall(r'''url\(['"]?([^)"']+)''',css):
        page.refs.add(ref)
    for node in re.findall(r'''(?<!\w)\$\('([\w-]+)'\)''', app):
        page.anchors.add(node)
    assert not (page.anchors - page.ids), (page.anchors-page.ids)
    for ref in page.refs:
        assert (folder/ref).is_file() and (folder/ref).resolve().is_relative_to(folder), ref
    assert page.choices == page.platforms == {'Windows','Linux','macOS'}
    dl = re.search(r"const dl = '(https://[^']+)';", app).group(1)
    assert dl+'Snowberry-Source.zip' in page.urls
    assert dl+'Snowberry-Preview.zip' in page.urls
    for reel in ('flight','wine','x11'):
        assert f'data-video="{reel}"' in html
        assert (folder/'media'/(reel+'.mp4')).read_bytes()==(ROOT/'docs'/(reel+'.mp4')).read_bytes()
        poster = folder/'media'/(reel+'.jpg')
        assert poster.read_bytes() == (ROOT/'docs'/poster.name).read_bytes(), reel
        with Image.open(poster) as pic:
            assert pic.format=='JPEG' and pic.width>=480, (reel, pic.size)
            assert abs(pic.width/pic.height-{'flight':4/5,'wine':16/9,'x11':1460/1120}[reel])<.01, reel
            pic.verify()
    assert (folder/'media/share.jpg').read_bytes() == (ROOT/'docs/share.jpg').read_bytes()
    with Image.open(folder/'media/share.jpg') as card:
        assert card.size==(1200,630)
        card.verify()
    if dist:
        sums = {p: h for h,p in (line.split('  ',1) for line in
                (dist/'SHA256SUMS.txt').read_text('utf-8').splitlines())}
        names = ['Snowberry-Source.zip','Snowberry-Preview.zip']
        for os in sorted(page.choices):
            ext = '.tar.gz' if os=='Linux' else '.zip'
            names += [f'Snowberry-{type_}{os}{ext}' for type_ in ('','Companion-')]
        for name in names:
            assert sums[name] == hashlib.sha256((dist/name).read_bytes()).hexdigest(), name
        print('All six platform packages, preview and source match local SHA-256.')
    if shutil.which('node'):
        for name in ['app.js','motion.js','media/actions.js','mesh.js','model.js','front.js',
                     'cursor-encode.js','cape-encode.js','xcursor-encode.js','compositor.js','workshop.js','media/tools.js']:
            subprocess.run(['node','--input-type=module','--check'],check=True,
                           input=(folder/name).read_bytes())
    for p in folder.rglob('*'):
        assert not p.is_symlink() and not p.name.startswith('.'), p
        if p.is_file():
            assert p.suffix in {'.svg','.webp','.png','.js','.css','.html','.mp4','.jpg'}, p
            assert 0 < p.stat().st_size < 5*1024**2, p
            if p.suffix=='.svg':
                assert ElementTree.parse(p).getroot().tag.endswith('svg')
                assert '<script' not in p.read_text('utf-8')
    print('Page, static links, IDs, platforms, controls and local resources OK.')


def check_sheet(path, edge, n, cache):
    try:
        total = sheet(path.read_bytes(),edge,n,strict=edge>128)
    except AssertionError as error:
        raise AssertionError(f'{path}: {error}') from error
    # WebP's alpha channel is lossless. Check every frame against the input
    # to catch stale exports, swapped outfits, reversed frame order or drift.
    if cache is not None:
        with Image.open(path) as file:
            alpha = file.getchannel('A')
            for i in range(n):
                with Image.open(cache/f'{i:03}.png') as source:
                    original = shrink(source, edge).getchannel('A')
                x,y = i % 8 * edge, i // 8 * edge
                diff = ImageChops.difference(alpha.crop((x,y,x+edge,y+edge)),original)
                assert not diff.getbbox(), (path,i)
    return total


def check_cursor(folder,clip,build):
    key = clip['id']
    points = clip['points']
    assert set(points) == {'32','48','64','96'}, key
    files = read_ani(build/'animated'/(key+'.ani')) if build else None
    pixels = 0
    for size, hot in points.items():
        n = int(size)
        assert len(hot)==2 and 0<=min(hot)<=max(hot)<n, (key,hot)
        count = clip['frames']
        image = folder/f'{key}-{size}.webp'
        with Image.open(image) as src:
            assert src.mode=='RGBA' and src.size==(8*n,((count+7)//8)*n)
            strip=np.array(src).reshape(-1,n,8,n,4).transpose(0,2,1,3,4).reshape(-1,n,n,4)
        assert not strip[count:].any(), image
        assert (strip[:count,:,:,3].max(axis=(1,2))>200).all(), image
        if files:
            original, pos, delay=files[n]
            assert list(pos)==hot and delay==50
            assert np.array_equal(strip[:count],original), image
        pixels+=count
    return pixels


def check_assets(folder, cache, build):
    root = folder/'media'
    data = (root/'actions.js').read_text('utf-8')
    clips = json.loads(data.removeprefix('export default ').removesuffix(';\n'))
    assert len(clips)==len(set(s['id'] for s in clips))==48
    for clip, row in zip(clips, REACTIONS+STATES, strict=True):
        key = row['id']
        for field in ('id','frames','action'):
            assert clip[field]==row[field], (key,field)
        assert 0<=clip['still']<row['frames'] and clip['cue'] and clip['name'], key
        tracks=[(clip['ground'],clip['frames'])]
        if key=='arrow':
            tracks.append((clip['spinGround'],48))
        for track, count in tracks:
            assert len(track)==count
            for spots in track:
                assert len(spots)==9
                for x,y,a in zip(spots[0::3],spots[1::3],spots[2::3]):
                    assert 0<=x<=1000 and 900<y<=1000 and 0<=a<=100, (key,spots)
        if row in REACTIONS:
            assert clip['group']=='跟随'
        else:
            assert clip['group']==row['group'] and clip['hotspot']==list(hotspot(key,32))
            assert (root/'tools'/(key+'.svg')).is_file(), key
    for key in ('arrow','grab','grabbing','link','text','move'):
        with Image.open(root/'tools'/(key+'.png')) as image:
            assert image.size==(32,32) and image.mode=='RGBA' and image.getbbox(),key
    for name in ('berry','flower','stage'):
        with Image.open(root/(name+'.webp')) as prop:
            assert prop.getbbox() and prop.mode=='RGBA', name
    for outfit in ('berry','daisy'):
        frames = small = native = 0
        origin = root/outfit
        sheet((origin/'thumbs.webp').read_bytes(),144,48,cols=8,strict=False)
        sheet((origin/'cover.webp').read_bytes(),448,1,cols=1)
        for clip in clips:
            key,n = clip['id'], clip['frames']
            size = 448 if key=='arrow' else 384 if key in BIG else 352 if key in DETAIL else 288
            source = cache/outfit/('reactions' if clip['group']=='跟随' else 'finished')/key if cache else None
            frames += check_sheet(origin/(key+'.webp'),size,n,source)
            if key in SMALL:
                small += check_sheet(origin/(key+'-pet.webp'),128,n,source)
            if 'points' in clip:
                inputs=build/outfit/'windows' if build else None
                native+=check_cursor(origin/'native',clip,inputs)
        assert frames==1856 and small==sum(c['frames'] for c in clips if c['id'] in SMALL)
        assert native==1360*4 and len(list((origin/'native').glob('*.webp')))==128
        spin_input = cache/outfit/'finished/spin' if cache else None
        check_sheet(origin/'spin.webp',384,48,spin_input)
        assert len(list(origin.glob('*.webp')))==48+len(SMALL)+3
        print(f'{outfit}: {frames} large, {small} follower, {native} native, 48 thumbnails, 48 angles OK.',flush=True)


if __name__=='__main__':
    cli = ArgumentParser()
    cli.add_argument('folder',type=Path)
    cli.add_argument('--cache',type=Path,help='Compare every frame against the render cache')
    cli.add_argument('--build',type=Path,help='Compare all cursor sizes against the Windows ANI files')
    cli.add_argument('--dist',type=Path,help='Check downloads against SHA256SUMS.txt')
    args = cli.parse_args()
    check_page(args.folder.resolve(),args.dist)
    check_studio(args.folder.resolve(),args.build)
    check_assets(args.folder.resolve(),args.cache,args.build)
