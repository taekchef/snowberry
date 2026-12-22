"""Bundle reviewed deliverables. Only explicit source paths enter the ZIPs."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import shutil
import json
import subprocess
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from package_windows import archive
from theme import LABELS, OUTFITS, ROOT, STATES

MODELS={key:'Snowberry' if key=='berry' else 'Snowberry-'+key.title() for key in OUTFITS}


def digest(path):
    h=sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):
            h.update(block)
    return h.hexdigest()


def copy_tree(src,dst):
    shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc','*.pyo',
                                                         '*.blend1','.*'),dirs_exist_ok=True)


def stage_immutable(source, dest):
    """Stage a finished file for read-only ZIP input without another full copy.

    Only used in a fresh private staging directory, never for generated notes
    or checksums. The directory is discarded once the ZIP has been verified.
    """
    if source.is_symlink() or not source.is_file():
        raise ValueError(f'Expected a regular release file: {source}')
    try:
        os.link(source, dest)
    except FileExistsError:
        raise
    except OSError:
        # Different volumes, or a filesystem without hard-link support.
        with source.open('rb') as stream, dest.open('xb') as target:
            shutil.copyfileobj(stream, target, length=1024*1024)


def zip_checked(folder,dest,prefix):
    archive(folder,dest,prefix+'/')
    with ZipFile(dest) as z:
        assert z.testzip() is None
        assert len(set(z.namelist()))==len(z.namelist())
        assert all(k.startswith(prefix+'/') and '..' not in Path(k).parts for k in z.namelist())
        print(dest.name,len(z.namelist()),'files',digest(dest),flush=True)


def bundle_viewer(tmp,dist):
    """Lightweight offline viewer with no downloaded textures or Web requests."""
    folder=tmp/'viewer'
    folder.mkdir()
    for src in [dist/'Snowberry-3D.html',ROOT/'LICENSE',ROOT/'art/NOTICE.txt']:
        shutil.copyfile(src,folder/src.name)
    (folder/'README.txt').write_text(
        'Snowberry · 雪美的 3D 工坊\n\n'
        '解压后双击 Snowberry-3D.html。模型和图标都在页面里，可离线使用。\n'
        '建议使用新版浏览器。三维旋转和本地导出需要 WebGL 2 与 DecompressionStream。\n\n'
        '选一套衣服和一个动作，拖动旋转，滚轮缩放。暂停后拖进度条可以逐帧看。\n'
        '想留一张透明图，点相机。想做指针，点「做成指针」，再挑用途和大小。\n'
        '例如选「悬空踢腿」配普通选择，先用标准大小，再试图标缩到 90%。\n'
        '预览倍速只影响浏览，导出时可以另选帧率。在「做成指针」里暂停预览，拖动进度条选择静态画面和动画起点。\n'
        'Windows 导出 ANI 或 CUR。macOS 导出单项 Mousecape 方案，Linux 导出 Xcursor 主题。\n'
        '应用前先记下原来的方案。导出的指针按时间循环，不会启动桌面跟随程序。\n\n'
        '非官方同人项目。MIT 许可仅限源代码，同人美术仅限非商业用途。详见 NOTICE.txt。\n'
        'https://github.com/taekchef/snowberry\n',
        encoding='utf-8-sig', newline='\r\n')
    zip_checked(folder,dist/'Snowberry-3D.zip','Snowberry-3D')


def bundle_source(tmp,build,dist):
    """Release exactly the public commit, without a working tree or caches."""
    target=dist/'Snowberry-Source.zip'
    subprocess.run(['git','archive','--format=zip','--prefix=Snowberry-Source/',
                    '-o',str(target),'HEAD'],cwd=ROOT,check=True)
    with ZipFile(target) as archive:
        assert archive.testzip() is None
        print(target.name,archive.comment.decode('ascii'),digest(target),flush=True)


def bundle_models(build,dist):
    """Add just the five GLBs to the public source snapshot, never the local cache."""
    source=dist/'Snowberry-Source.zip'
    target=dist/'Snowberry-Source-Models.zip'
    prefix='Snowberry-Source/'
    checks={}
    def append_model(out,name,data):
        item=ZipInfo(prefix+name,(2026,1,1,0,0,0))
        item.create_system=3
        item.external_attr=0o100644 << 16
        out.writestr(item,data,compress_type=ZIP_DEFLATED,compresslevel=6)
    with ZipFile(source) as src, ZipFile(target,'w') as out:
        out.comment=src.comment
        for entry in src.infolist():
            if not entry.filename.startswith(prefix) or '..' in Path(entry.filename).parts:
                raise ValueError('Expected a source archive created by bundle_source')
            data=src.read(entry)
            if not entry.is_dir():
                name=entry.filename[len(prefix):]
                if name.startswith('build/') or name=='SHA256SUMS.txt' or name in checks:
                    raise ValueError('Unexpected generated file in source archive')
                checks[name]=sha256(data).hexdigest()
            out.writestr(entry,data)
        for key in MODELS:
            path=build/'model'/key/'Snowberry.glb'
            if path.is_symlink() or not path.is_file():
                raise ValueError(f'Missing regular model file for {key}')
            data=path.read_bytes()
            if not data.startswith(b'glTF') or digest(dist/(MODELS[key]+'.glb'))!=sha256(data).hexdigest():
                raise ValueError(f'Distribution model mismatch for {key}')
            name=f'build/model/{key}/Snowberry.glb'
            append_model(out,name,data)
            checks[name]=sha256(data).hexdigest()
        listing=''.join(f'{checks[k]}  {k}\n' for k in sorted(checks))
        append_model(out,'SHA256SUMS.txt',listing.encode('utf-8'))
    with ZipFile(target) as saved:
        assert saved.testzip() is None
        for path,checksum in checks.items():
            assert sha256(saved.read(prefix+path)).hexdigest()==checksum
        print(target.name,saved.comment.decode('ascii'),digest(target),flush=True)


def bundle_cache(tmp,cache,dist):
    stash=tmp/'cache'
    stash.mkdir()
    motions=[(s['id'],s['frames']) for s in STATES]
    extra=[(s['id'],s['frames']) for s in json.loads((ROOT/'art/reactions.json').read_text('utf-8'))]
    lengths=motions+[(k,48) for k in ['spin','clay','wire']]
    for key in MODELS:
        for section,loops in [('finished',lengths),('small',motions),('reactions',extra),
                              ('film',[('link',40),('arrow',60)])]:
            for name,n in loops:
                dest=stash/key/section/name
                dest.mkdir(parents=True)
                for i in range(n):
                    filename=f'{i:03}.png'
                    stage_immutable(cache/key/section/name/filename,dest/filename)
    (stash/'set').mkdir()
    for k in ['stage','berry','flower']:
        stage_immutable(cache/'set'/(k+'.png'),stash/'set'/(k+'.png'))
    shutil.copyfile(ROOT/'art/NOTICE.txt',stash/'NOTICE.txt')
    zip_checked(stash,dist/'Snowberry-Renders.zip','Snowberry-Renders')


def reaction_loop(source, state, dest):
    """Encode each body-only take at 20 fps and check the decoded pixels."""
    from PIL import Image
    from compose import shrink
    frames = []
    for i in range(state['frames']):
        with Image.open(source/state['id']/f'{i:03}.png') as img:
            frames.append(shrink(img,256))
    frames[0].save(dest,format='WEBP',save_all=True,append_images=frames[1:],
                   duration=50,loop=0,background=(0,0,0,0),lossless=True,method=3)
    with Image.open(dest) as animation:
        source_index=0
        for i in range(animation.n_frames):
            animation.seek(i)
            pixels=animation.convert('RGBa').tobytes()
            repeat,remainder=divmod(animation.info['duration'],50)
            assert repeat>0 and remainder==0
            for _ in range(repeat):
                assert pixels==frames[source_index].convert('RGBa').tobytes(),(state['id'],i)
                source_index+=1
        assert source_index==len(frames)


def bundle_loops(tmp,build,dist,cache,chosen=None):
    folder=tmp/'animations'
    reactions=json.loads((ROOT/'art/reactions.json').read_text(encoding='utf-8'))
    looks=[chosen] if chosen else OUTFITS
    for outfit in looks:
        tag=outfit.title()+' '+LABELS[outfit]
        output=folder/tag
        output.mkdir(parents=True)
        for i,state in enumerate(STATES,1):
            name=f"{i:02} {state['name']} - {state['action']}.webp"
            if any(c in name for c in '<>:"/\\|?*'):
                raise ValueError('Use a Windows-compatible label')
            media=build/'studio'/'media'/outfit/'loops'
            shutil.copyfile(media/(state['id']+'.webp'),output/name)
        follow=folder/'跟随动作'/tag
        follow.mkdir(parents=True)
        for i,state in enumerate(reactions,1):
            name=f"{i:02} {state['name']} - {state['action']}.webp"
            reaction_loop(cache/outfit/'reactions',state,follow/name)
    note=('Snowberry  ·  雪美的草莓指针\r\n\r\n'
          f'共 {len(looks)*(len(STATES)+len(reactions))} 段透明 WebP，按每秒 20 帧的原始速度循环播放。\r\n'
          '每套服装有 32 款指针动画，尺寸为 192 × 192 像素。\r\n'
          '「跟随动作」每套另有 16 段跟随与 16 段表情动画，尺寸为 256 × 256 像素。\r\n'
          'WebP 会合并相同姿势。提取帧时请保留每帧时长。\r\n'
          '拖入浏览器播放。要按移动和点击触发动作，请使用跟随程序或官网。\r\n\r\n')
    note+=(ROOT/'art/NOTICE.txt').read_text(encoding='utf8').replace('\n','\r\n')
    (folder/'先读我.txt').write_bytes(note.encode('utf-8-sig'))
    file=f'Snowberry-{chosen.title()}-WebP.zip' if chosen else 'Snowberry-WebP.zip'
    zip_checked(folder,dist/file,'Snowberry-WebP')


def bundle_all(tmp,build,dist):
    folder=tmp/'full'
    copy_tree(build/'studio',folder)
    for filename in ['Snowberry-CursorKit.zip', *(f'Snowberry-{k.title()}.zip' for k in OUTFITS),
                     *(f'{name}.blend' for name in MODELS.values())]:
        assert digest(folder/filename)==digest(dist/filename),filename
    for filename in ['Snowberry-Source.zip','Snowberry-32.jpg','Snowberry-Daisy-32.jpg',
                     'Snowberry-Showcase.mp4','Snowberry-Actions.gif','Snowberry-Spin.gif',
                     *(f'{model}.glb' for model in MODELS.values()),'Snowberry-3D.html','Snowberry-Views.png',
                     'Snowberry-Turntable.gif']:
        stage_immutable(dist/filename,folder/filename)
    copy_tree(dist/'Snowberry-Album',folder/'Snowberry-Album')
    for name in ('Snowberry-Grid.gif','Snowberry-Grid.mp4','Snowberry-Motion.mp4',
                 'Snowberry-Preview.zip','Snowberry-X11.mp4','Snowberry-Wine.mp4',
                 'Snowberry-Flight.mp4','Snowberry-Wine-Flight.mp4','Snowberry-Reactions.webp',
                 'Snowberry-Guide.pdf','Snowberry-Guide.png','Snowberry-Expressions.png',
                 'Snowberry-Pointers-Windows.zip','Snowberry-Pointers-macOS.zip',
                 'Snowberry-Pointers-Linux.tar.gz',
                 'Snowberry-Fit.png','Snowberry-Fit.webp','Snowberry-WebP.zip',
                 'Snowberry-Linux.tar.gz','Snowberry-macOS.zip',
                 'Snowberry-Companion-Windows.zip','Snowberry-Companion-macOS.zip',
                 'Snowberry-Companion-Linux.tar.gz',
                 *(f'{model}-Front.png' for model in MODELS.values()),'Snowberry-Pixels.png',
                 'Snowberry-Reading.png','Snowberry-Daisy-Reading.png','Snowberry-Daisy-Hug.png',
                 'Snowberry-Tug.png','Snowberry-Daisy-Tug.png'):
        if (dist/name).is_file():
            stage_immutable(dist/name,folder/name)
    (folder/'先读我.txt').write_bytes((ROOT/'docs/START.txt').read_text(
        encoding='utf-8').replace('\n','\r\n').encode('utf-8-sig'))
    checksums(folder)
    zip_checked(folder,dist/'Snowberry-Complete.zip','Snowberry')


def checksums(dist):
    with (dist/'SHA256SUMS.txt').open('w',encoding='utf-8',newline='\n') as f:
        for path in sorted(dist.rglob('*')):
            if path.is_file() and path.name!='SHA256SUMS.txt' and not path.name.startswith('.'):
                f.write(f'{digest(path)}  {path.relative_to(dist).as_posix()}\n')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('targets',nargs='+',choices=['studio','source','source-models','viewer','complete','renders','album','webp','sums'])
    p.add_argument('--build',type=Path,default=ROOT/'build')
    p.add_argument('--dist',type=Path,default=ROOT/'dist')
    p.add_argument('--cache',type=Path,help='folder containing all outfits and set')
    p.add_argument('--outfit',choices=OUTFITS,help='limit the transparent WebP archive to one outfit')
    a=p.parse_args()
    if a.outfit and a.targets!=['webp']:
        p.error('--outfit is for a single webp target')
    build=a.build.resolve()
    dist=a.dist.resolve()
    build.mkdir(parents=True, exist_ok=True)
    dist.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=build) as stage:
        tmp=Path(stage)
        if {'source','source-models'}.intersection(a.targets):
            bundle_source(tmp,build,dist)
        if 'source-models' in a.targets:
            bundle_models(build,dist)
        if 'viewer' in a.targets:
            bundle_viewer(tmp,dist)
        if 'studio' in a.targets:
            zip_checked(build/'studio',dist/'Snowberry-Studio.zip','Snowberry-Studio')
        if 'album' in a.targets:
            zip_checked(dist/'Snowberry-Album',dist/'Snowberry-Album.zip','Snowberry-Album')
        if 'webp' in a.targets: bundle_loops(tmp,build,dist,(a.cache or build).resolve(),a.outfit)
        if 'renders' in a.targets: bundle_cache(tmp,(a.cache or build).resolve(),dist)
        if 'complete' in a.targets: bundle_all(tmp,build,dist)
    if 'sums' in a.targets: checksums(dist)
