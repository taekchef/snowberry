"""Check the final, user-facing ZIPs in isolation, including nested binaries."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
from zipfile import ZipFile

from PIL import Image

LOOKS = ('berry', 'daisy', 'sailor', 'honey', 'lilac')


def validate_names(z,top):
    names=z.namelist()
    assert len(names)==len(set(names))
    for name in names:
        assert name.startswith(top+'/') and '\\' not in name
        assert not set(PurePosixPath(name).parts)&{'..','.git','__pycache__'}
    assert z.testzip() is None


def picture(raw,expected):
    with Image.open(BytesIO(raw)) as im:
        assert im.size==expected,im.size
        im.verify()


def movie(path):
    result=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams',
                                               '-of','json',str(path)]))
    v,a=result['streams']
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
    assert (v['width'],v['height'],v['avg_frame_rate'],v['nb_frames'])==(1080,1440,'20/1','480')
    assert a['codec_name']=='aac' and a['channels']==2 and a['sample_rate']=='44100'
    assert abs(float(result['format']['duration'])-24)<.03
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','null','-'],check=True)


def verify(root,renders):
    checked=set()
    for line in (root/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
        digest,name=line.split('  ',1)
        assert sha256((root/name).read_bytes()).hexdigest()==digest,name
        checked.add(name)
    expected={f.relative_to(root).as_posix() for f in root.rglob('*')
              if f.is_file() and not f.name.startswith('.') and f.name!='SHA256SUMS.txt'}
    assert checked==expected,checked^expected
    with ZipFile(root/'Snowberry-Windows.zip') as combined:
        validate_names(combined,'Snowberry-Windows')
        for outfit in (key.title() for key in LOOKS):
            with ZipFile(root/f'Snowberry-{outfit}.zip') as bundle:
                validate_names(bundle,'Snowberry-Windows')
                assert sum(k.endswith('.ani') for k in bundle.namelist())==32
                assert sum(k.endswith('.cur') for k in bundle.namelist())==32
                for name in bundle.namelist():
                    path='Snowberry-Windows/'+outfit+'/'+name.split('/',1)[1]
                    assert bundle.read(name)==combined.read(path),path
                cmd=bundle.read('Snowberry-Windows/Install.cmd').decode('utf-8')
                assert 'Flurry'+outfit+'-v2' in cmd
                assert 'Snowberry - Flurry'+outfit+' (Animated)' in cmd
        assert 'Snowberry-Windows/先读我.txt' in combined.namelist()
    print('OK: all five costumes and combined Windows download',flush=True)
    with ZipFile(root/'Snowberry-Complete.zip') as z, ZipFile(root/'Snowberry-Studio.zip') as site:
        validate_names(z,'Snowberry')
        validate_names(site,'Snowberry-Studio')
        for file in site.namelist():
            assert z.read('Snowberry/'+file.split('/',1)[1])==site.read(file),file
        if (root/'Snowberry-WebP.zip').is_file():
            with ZipFile(root/'Snowberry-WebP.zip') as loops:
                validate_names(loops,'Snowberry-WebP')
                assert len(loops.namelist())==64*len(LOOKS)+1
                assert z.read('Snowberry/Snowberry-WebP.zip')==(root/'Snowberry-WebP.zip').read_bytes()
                reactions=json.loads((Path(__file__).resolve().parents[1]/'art/reactions.json').read_text('utf-8'))
                for name in LOOKS:
                    tag=name.capitalize()
                    bundle=[loops.read(f) for f in loops.namelist()
                            if f.startswith('Snowberry-WebP/'+tag+' ') and f.endswith('.webp')]
                    web=[site.read(f) for f in site.namelist()
                         if f.startswith('Snowberry-Studio/media/'+name+'/loops/') and f.endswith('.webp')]
                    assert len(bundle)==len(web)==32 and sorted(web)==sorted(bundle)
                    takes=sorted(f for f in loops.namelist() if f.startswith('Snowberry-WebP/跟随动作/'+tag+' '))
                    assert len(takes)==len(reactions)==32
                    for file,clip in zip(takes,reactions):
                        assert file.endswith(clip['action']+'.webp')
                        with Image.open(BytesIO(loops.read(file))) as im:
                            assert im.size==(256,256) and im.mode=='RGBA' and im.info['loop']==0
                            duration=0
                            for i in range(im.n_frames):
                                im.seek(i)
                                assert im.getchannel('A').getextrema()==(0,255)
                                duration+=im.info['duration']
                            assert duration==50*clip['frames']
        for data in [*(f'Snowberry-{key.title()}.zip' for key in LOOKS),'Snowberry-CursorKit.zip',
                     'Snowberry-Source.zip', 'Snowberry.blend', 'Snowberry.glb',
                     *(f'Snowberry-{key.title()}.{ext}' for key in LOOKS[1:] for ext in ('blend','glb')),
                     'Snowberry-3D.html',
                     'Snowberry-32.jpg','Snowberry-Daisy-32.jpg','Snowberry-Showcase.mp4',
                     'Snowberry-Actions.gif','Snowberry-Views.png','Snowberry-Spin.gif',
                     'Snowberry-Maker.html','Snowberry-Turntable.gif',
                     'Snowberry-Linux.tar.gz','Snowberry-macOS.zip','Snowberry-Preview.zip',
                     'Snowberry-Companion-Linux.tar.gz','Snowberry-Companion-Windows.zip',
                     'Snowberry-Companion-macOS.zip']:
            assert z.read('Snowberry/'+data)==(root/data).read_bytes(),data
        sums=z.read('Snowberry/SHA256SUMS.txt').decode('utf-8').splitlines()
        assert len(sums)==len(z.namelist())-1
        for line in sums:
            digest,name=line.split('  ',1)
            assert sha256(z.read('Snowberry/'+name)).hexdigest()==digest,name
        for name in ('Snowberry-Guide.pdf','Snowberry-Guide.png','Snowberry-Expressions.png',
                     'Snowberry-Pointers-Windows.zip','Snowberry-Pointers-macOS.zip',
                     'Snowberry-Pointers-Linux.tar.gz'):
            if (root/name).is_file():
                data=z.read('Snowberry/'+name)
                assert data==(root/name).read_bytes(),name
                if name.endswith('.pdf'):
                    assert data.startswith(b'%PDF-') and b'%%EOF' in data[-100:]
                elif name.endswith('.png'):
                    with Image.open(BytesIO(data)) as image:
                        assert image.format=='PNG' and min(image.size)>=960
                        image.verify()
        with ZipFile(root/'Snowberry-Album.zip') as album:
            validate_names(album,'Snowberry-Album')
            assert len(album.namelist())==5
            for file in album.namelist():
                picture(album.read(file),(1080,1440))
                assert z.read('Snowberry/'+file)==album.read(file)
        picture(z.read('Snowberry/Snowberry-32.jpg'),(2400,1800))
        picture(z.read('Snowberry/Snowberry-Daisy-32.jpg'),(2400,1800))
        picture(z.read('Snowberry/Snowberry-Views.png'),(2200,1520))
        if (root/'Snowberry-Fit.webp').is_file():
            for suffix in ('png','webp'):
                name='Snowberry-Fit.'+suffix
                raw=z.read('Snowberry/'+name)
                assert raw==(root/name).read_bytes()
                picture(raw,(1240,920))
            with Image.open(BytesIO(raw)) as guide:
                assert guide.info['loop']==0 and guide.n_frames>=110
                duration=0
                for i in range(guide.n_frames):
                    guide.seek(i)
                    guide.load()
                    duration+=guide.info['duration']
                assert duration==5800
        if (root/'Snowberry-Grid.gif').is_file():
            for suffix in ('gif','mp4'):
                name='Snowberry-Grid.'+suffix
                assert z.read('Snowberry/'+name)==(root/name).read_bytes()
            with Image.open(root/'Snowberry-Grid.gif') as grid:
                assert grid.size==(1136,680) and grid.n_frames==120 and grid.info['loop']==0
                for i in range(grid.n_frames):
                    grid.seek(i)
                    assert grid.info['duration']==50
                    grid.load()
            path=root/'Snowberry-Grid.mp4'
            probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams',
                                                      '-of','json',str(path)]))
            stream,=probe['streams']
            assert stream['codec_name']=='h264' and stream['pix_fmt']=='yuv420p'
            assert (stream['width'],stream['height'])==(1080,1920)
            assert (stream['avg_frame_rate'],stream['nb_frames'])==('20/1','240')
            subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','null','-'],check=True)
            print('OK: concurrent ANI previews, both costumes, desktop and portrait',flush=True)
        if (root/'Snowberry-Pixels.png').is_file():
            proof=z.read('Snowberry/Snowberry-Pixels.png')
            assert proof==(root/'Snowberry-Pixels.png').read_bytes()
            with Image.open(BytesIO(proof)) as bitmap:
                assert bitmap.format=='PNG' and bitmap.size==(1000,640)
                assert bitmap.n_frames==120 and bitmap.info['loop']==0
                for i in range(bitmap.n_frames):
                    bitmap.seek(i)
                    assert bitmap.info['duration']==50
                    bitmap.load()
        for file in ('Snowberry-Front.png','Snowberry-Daisy-Front.png',
                     'Snowberry-Reading.png','Snowberry-Daisy-Reading.png','Snowberry-Daisy-Hug.png',
                     'Snowberry-Tug.png','Snowberry-Daisy-Tug.png'):
            if (root/file).is_file():
                data=z.read('Snowberry/'+file)
                assert data==(root/file).read_bytes()
                with Image.open(BytesIO(data)) as pic:
                    size=1536 if file.endswith('-Front.png') else 1600
                    assert pic.mode=='RGBA' and pic.size==(size,size)
                    assert pic.getchannel('A').getextrema()==(0,255)
                    assert min(pic.getbbox()[:2])>0 and max(pic.getbbox()[2:])<size
        with Image.open(BytesIO(z.read('Snowberry/Snowberry-Actions.gif'))) as gif:
            assert gif.n_frames==120 and gif.info['loop']==0
            for i in range(gif.n_frames):
                gif.seek(i)
                assert gif.info['duration']==50
                gif.load()
        with Image.open(BytesIO(z.read('Snowberry/Snowberry-Spin.gif'))) as gif:
            assert gif.n_frames==48 and gif.info['loop']==0
            for i in range(gif.n_frames):
                gif.seek(i)
                assert gif.info['duration']==80
                gif.load()
        with Image.open(BytesIO(z.read('Snowberry/Snowberry-Turntable.gif'))) as gif:
            assert gif.n_frames==48 and gif.info['loop']==0
            for i in range(gif.n_frames):
                gif.seek(i)
                assert gif.info['duration']==80
                gif.load()
        html=z.read('Snowberry/Snowberry-3D.html').decode('utf-8')
        assert '<script src=' not in html and 'window.Snowberry.scenes=' in html
        assert 'window.Snowberry.toolAtlas=' in html
    print('OK: complete ZIP, album, catalog, SHA-256 lists and offline site',flush=True)
    if (root/'Snowberry-3D.zip').is_file():
        with ZipFile(root/'Snowberry-3D.zip') as z:
            validate_names(z,'Snowberry-3D')
            assert len(z.namelist())==4
            assert z.read('Snowberry-3D/Snowberry-3D.html')==(root/'Snowberry-3D.html').read_bytes()
            assert z.read('Snowberry-3D/README.txt') and z.read('Snowberry-3D/NOTICE.txt')
    with ZipFile(root/'Snowberry-Source.zip') as src:
        validate_names(src,'Snowberry-Source')
        assert re.fullmatch(rb'[a-f0-9]{40}',src.comment)
        assert not any(n.endswith(('.report.json','.glb','.blend','.exe','.pyc')) or
                       '/build/' in n or '/.git/' in n for n in src.namelist())
        for file in ('art/build.py','art/gltf.py','art/reactions.py','src/icons.py',
                     'src/linux.py','src/macos.py','src/ani.py','LICENSE',
                     'site/build.py','site/app.js','site/motion.js','site/index.html',
                     'companion/linux/snowberry.py','companion/macos/Snowberry.swift',
                     'art/outfits.json','art/tailoring.py','art/sailor.py','art/honey.py','art/lilac.py',
                     'src/wardrobe.py','companion/windows/main.c'):
            assert src.read('Snowberry-Source/'+file)
        for page in ('README.md','docs/ENGINE.md'):
            name=PurePosixPath('Snowberry-Source')/page
            for target in re.findall(r'\]\(([^)]+)\)',src.read(str(name)).decode('utf-8')):
                if not target.startswith('https://'):
                    from posixpath import normpath
                    local=normpath(str(name.parent/target))
                    assert local in src.namelist() or local+'/' in src.namelist(),local
    with ZipFile(root/'Snowberry-CursorKit.zip') as kit:
        validate_names(kit,'Snowberry-CursorKit')
        for file in kit.namelist():
            if file.endswith('examples/preview.png'):continue
            assert not file.endswith(('.png','.webp','.blend','.glb','.ani','.cur','.jpg','.mp4','.exe'))
            text=kit.read(file).decode('utf-8')
            assert not re.search(r'Flurry|雪美|动物森友会',text,re.I),file
        license_text=kit.read('Snowberry-CursorKit/LICENSE')
        note,body=license_text.split(b'\n\n',1)
        assert note.startswith(b'NOTE') and len(note.splitlines())==3
        assert b'source code' in note and b'fan artwork' in note
        assert body.startswith(b'MIT License\n')
        assert kit.read('Snowberry-CursorKit/Snowberry-Maker.html')==(root/'Snowberry-Maker.html').read_bytes()
    print('OK: commit archive, model and cursor source and isolated MIT toolkit',flush=True)
    movie(root/'Snowberry-Showcase.mp4')
    print('OK: complete H.264/AAC decode, 480 video frames at 20 fps',flush=True)
    if renders:
        with ZipFile(root/'Snowberry-Renders.zip') as cache:
            validate_names(cache,'Snowberry-Renders')
            assert len(cache.namelist())==len(LOOKS)*(1504+100+1360+1176)+3+1
            for name in cache.namelist():
                if name.endswith('.png'):
                    with Image.open(BytesIO(cache.read(name))) as pic:
                        assert pic.mode=='RGBA',name
                        if '/film/' in name: assert pic.size==(896,896)
                        pic.verify()
        print('OK:', len(cache.namelist())-1, 'PNG images and notice in optional cache')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('dist',type=Path)
    p.add_argument('--renders',action='store_true')
    a=p.parse_args()
    verify(a.dist,a.renders)
