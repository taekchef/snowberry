"""Build Snowberry. See README.md and docs/VERIFY.md for dependencies and targets."""
from argparse import ArgumentParser
from ctypes.util import find_library
from pathlib import Path
import os
import json
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from theme import LABELS, STATES
from package_windows import archive, as_windows

OUTFITS = {
    key: ('Flurry'+key.title(), '雪美 '+name, f'Snowberry-{key.title()}.zip',
          'Snowberry' if key=='berry' else 'Snowberry-'+key.title())
    for key, name in LABELS.items()
}


def run(*args):
    cmd = list(map(str,args))
    print('>',subprocess.list2cmdline(cmd),flush=True)
    subprocess.run(cmd,cwd=ROOT,check=True)


def python(file,*args):
    run(sys.executable,file,*args)


def main():
    parser=ArgumentParser(description=__doc__)
    choices=['model','garden','webgl','render','reactions','optical','film','portrait','windows','studio',
             'showcase','kit','verify','all','glb','linux','macos','pointers','homepage','companions','live_macos','viewer']
    parser.add_argument('targets',nargs='+',choices=choices)
    parser.add_argument('--build',type=Path,default=ROOT/'build',help='intermediate outputs')
    parser.add_argument('--dist',type=Path,default=ROOT/'dist',help='delivery directory')
    parser.add_argument('--cache',type=Path,help='directory with the rendered outfits and set/')
    parser.add_argument('--blender',default=os.getenv('BLENDER','blender'))
    parser.add_argument('--threads',type=int,default=0,help='Cycles CPU threads, 0 for automatic')
    parser.add_argument('--resume',action='store_true',help='skip existing renders, sheets and cursor files')
    parser.add_argument('--no-denoise',action='store_true',help='use raw Cycles frames without OIDN')
    parser.add_argument('--saved-scene',type=Path,help='use this edited scene for the selected outfit loops')
    parser.add_argument('--outfit',choices=['all','both',*OUTFITS],default='all',
                        help='build one outfit or the whole wardrobe (the older alias both also builds all)')
    opt=parser.parse_args()
    if opt.outfit == 'both':
        opt.outfit = 'all'
    if opt.saved_scene and (opt.outfit=='all' or not opt.saved_scene.is_file()):
        parser.error('Pass an existing .blend and select a single --outfit')
    if opt.saved_scene and 'optical' in opt.targets:
        parser.error('Optical size is generated from the procedural rig. Omit optical for a custom scene.')
    if opt.outfit!='all' and set(opt.targets)&{'studio','verify','all','showcase','linux','macos','homepage','companions','live_macos','viewer'}:
        parser.error('This package or check uses all outfits')
    build, release = opt.build.resolve(), opt.dist.resolve()
    cache=(opt.cache or build).resolve()
    for folder in (build,release,cache):
        folder.mkdir(parents=True,exist_ok=True)
    site=build/'studio'
    portable=release/'Snowberry-CursorKit.zip'
    resume=['--resume'] if opt.resume else []
    variants = list(OUTFITS) if opt.outfit=='all' else [opt.outfit]
    others=[s['id'] for s in STATES if s['id']!='arrow']
    reactive=json.loads((ROOT/'art/reactions.json').read_text(encoding='utf-8'))

    def blender(file,*args,scene=None):
        source=[scene] if scene else ['--factory-startup']
        run(opt.blender,'-b','--disable-autoexec',*source,'-t',opt.threads,
            '--python-exit-code',1,'-P',ROOT/'art'/file,'--',*args)

    def clean(raw,dest):
        if opt.no_denoise:
            shutil.copytree(raw,dest,dirs_exist_ok=True)
        else:
            python('src/finish.py',raw,dest,*resume)

    def loops(outfit,dest,edge,samples,keys):
        if opt.resume and all((dest/s['id']/f'{i:03}.png').is_file()
                              for s in STATES+reactive if s['id'] in keys for i in range(s['frames'])):
            return
        args=['--out',dest,'--size',edge,'--samples',samples,'--states',*keys,*resume]
        if opt.saved_scene:
            blender('render_saved.py',*args,scene=opt.saved_scene.resolve())
        else:
            blender('build.py','--costume',outfit,*args)

    def model():
        for outfit in variants:
            target=build/'model'/outfit
            file=target/'Snowberry.blend'
            if opt.saved_scene:
                target.mkdir(parents=True,exist_ok=True)
                if opt.saved_scene.resolve()!=file:
                    shutil.copyfile(opt.saved_scene,file)
            else:
                blender('build.py','--costume',outfit,'--out',target,
                        '--size',1080,'--samples',64,'--bake')
                run(opt.blender,'-b','--disable-autoexec',file,'-t',opt.threads,
                    '--python-exit-code',1,'-P',ROOT/'tests/check_blend.py')
            shutil.copyfile(file,release/(OUTFITS[outfit][3]+'.blend'))

    def glb():
        for outfit in variants:
            folder=build/'model'/outfit
            blender('gltf.py','--costume',outfit,'--out',folder)
            file=folder/'Snowberry.glb'
            python('tests/check_gltf.py',file)
            blender('../tests/check_neck.py',file)
            shutil.copyfile(file,release/(OUTFITS[outfit][3]+'.glb'))

    def render():
        for outfit in variants:
            raw=build/outfit/'raw'
            dest=cache/outfit/'finished'
            loops(outfit,raw,640,22,['arrow'])
            loops(outfit,raw,480,18,others)
            clean(raw,dest)
            blender('build.py','--costume',outfit,'--out',raw,'--size',640,
                    '--samples',20,'--neutral','--spin',48,*resume)
            clean(raw/'spin',dest/'spin')
            for mode,edge,samples in [('clay',576,14),('wire',672,24)]:
                blender('turntable.py','--costume',outfit,'--out',raw,'--mode',mode,
                        '--size',edge,'--samples',samples,*resume)
                clean(raw/mode,dest/mode)
        garden()

    def webgl():
        """Bake all 64 clips directly from the live GLBs into a clean cache."""
        if cache != build or opt.saved_scene:
            parser.error('WebGL renders read the exported GLBs in --build/model and use --build as cache')
        python('src/render_webgl.py','--build',build,'--outfits',*variants,*resume)
        for outfit in variants:
            folder = build/outfit
            python('tests/check_renders.py',folder/'finished','--mode','webgl')
            python('tests/check_renders.py',folder/'reactions','--mode','reactions')
            shutil.copyfile(folder/'portrait/portrait.png',release/(OUTFITS[outfit][3]+'-Front.png'))

    def garden():
        """Render just the scenery for a WebGL build or a full Cycles build."""
        for prop,edge,samples in [('stage',1536,40),('berry',576,32),('flower',432,28)]:
            if opt.resume and (build/'garden_raw'/(prop+'.png')).is_file():
                continue
            blender('garden.py','--out',build/'garden_raw','--prop',prop,
                    '--size',edge,'--samples',samples)
        clean(build/'garden_raw',cache/'set')

    def optical():
        """Second pass for 32/48 px. Keep this out of the high-resolution atlas."""
        for outfit in variants:
            blender('build.py','--costume',outfit,'--out',cache/outfit/'small',
                    '--size',384,'--samples',16,'--small','--states','all',*resume)

    def reactions():
        """Extra animations for the desktop companions and the interactive page."""
        for outfit in variants:
            raw=build/outfit/'react_raw'
            loops(outfit,raw,512,20,[s['id'] for s in reactive])
            clean(raw,cache/outfit/'reactions')

    def linux():
        package=release/'Snowberry-Linux.tar.gz'
        python('src/linux.py','--build',build,'--out',package)
        if sys.platform=='linux' and find_library('Xcursor'):
            python('tests/check_linux.py','--build',build,'--archive',package)

    def macos():
        package=release/'Snowberry-macOS.zip'
        python('src/macos.py','--build',build,'--out',package)
        python('tests/check_macos.py','--build',build,'--archive',package)

    def pointers():
        tools=build/'pointer'
        archive=release/'Snowberry-Pointers-Windows.zip'
        python('src/pointer.py','--windows',tools,'--out',archive)
        python('tests/validate.py',tools,'--archive',archive)
        for exporter, filename in [('macos','macOS.zip'),('linux','Linux.tar.gz')]:
            python('src/'+exporter+'.py','--windows',tools,'--name','Strawberry',
                   '--out',release/('Snowberry-Pointers-'+filename))

    def live_macos():
        frames = build/'mac-frames'
        models = build/'model'
        themes = release/'Snowberry-Pointers-macOS.zip'
        if not themes.is_file():
            parser.error('Run the pointers target before live_macos')
        for script in ('render_frames', 'render_icon'):
            python('companion/macos/'+script+'.py','--models',models,'--out',frames)
        python('companion/macos/live_build.py','--release','--pointers',themes,
               '--models',models,'--frames',frames,'--out',release/'Snowberry-Companion-macOS.zip')
        python('companion/macos/check.py','--build',build,'--dist',release,'--frames',frames,
               '--pointers',themes)

    def companions():
        """Package the pointer and the follower together for each desktop."""
        tools = {
            'windows': build/'pointer',
            'linux': release/'Snowberry-Pointers-Linux.tar.gz',
            'macos': release/'Snowberry-Pointers-macOS.zip',
        }
        for platform, tool in tools.items():
            if not tool.exists():
                parser.error('Run the pointers target before companions')
            if platform=='macos':
                live_macos()
                continue
            options=['--native',build] if platform=='linux' else []
            python(f'companion/{platform}/build.py','--build',cache,'--dist',release,'--pointers',tool,*options)
        python('tests/companion_win.py','--zip',release/'Snowberry-Companion-Windows.zip',
               '--pointers',tools['windows'],'--build',cache)
        python('companion/linux/test_motion.py')
        python('companion/linux/check_package.py',release/'Snowberry-Companion-Linux.tar.gz',
               '--build',cache,'--native',build,'--pointers',tools['linux'])

    def homepage():
        """Build both the static site and an offline double-clickable ZIP."""
        folder=build/'homepage'
        python('site/build.py','--cache',cache,'--build',build,'--out',folder,
               '--offline',release/'Snowberry-Preview.zip',*resume)
        python('tests/check_homepage.py',folder,'--cache',cache,'--build',build)

    def film():
        for outfit in variants:
            raw=build/outfit/'film_raw'
            loops(outfit,raw,896,28,['arrow','link'])
            clean(raw,cache/outfit/'film')

    def portrait():
        """Full-size transparent neutral turnarounds at the front camera."""
        for outfit in variants:
            raw=build/outfit/'portrait_raw'
            folder=build/outfit/'portrait'
            if not (opt.resume and (raw/'portrait.png').is_file()):
                blender('build.py','--costume',outfit,'--out',raw,
                        '--size',1536,'--samples',48,'--neutral')
            clean(raw,folder)
            shutil.copyfile(folder/'portrait.png',release/(OUTFITS[outfit][3]+'-Front.png'))

    def windows():
        for outfit in variants:
            key,label,filename,_=OUTFITS[outfit]
            win=build/outfit/'windows'
            tiny=cache/outfit/'small'
            options=['--small',tiny] if tiny.is_dir() and not opt.saved_scene else []
            python('src/export.py',cache/outfit/'finished',win,'--vectors',build/'svg',*options,*resume)
            python('src/package_windows.py',win,release/filename,'--key',key,'--label',label,
                   '--notice','art/NOTICE.txt')
            python('tests/validate.py',win,'--archive',release/filename)
        if opt.outfit=='all':
            with TemporaryDirectory(dir=build) as temp:
                base=Path(temp)
                for outfit in variants:
                    shutil.copytree(build/outfit/'windows',base/outfit.capitalize())
                as_windows(base/'先读我.txt',(ROOT/'docs/INSTALL.txt').read_text('utf-8'),bom=True)
                archive(base,release/'Snowberry-Windows.zip','Snowberry-Windows/')

    def kit():
        from kit import build as copy_kit
        with TemporaryDirectory(dir=build) as stage:
            copy_kit(Path(stage))
            shutil.copyfile(Path(stage)/'Snowberry-Maker.html',release/'Snowberry-Maker.html')
            archive(Path(stage),portable,'Snowberry-CursorKit/')

    def viewer():
        """Standalone offline viewer, without the extra Cycles studio passes."""
        from model_view import thumbnails, tools, pack, REACTIONS
        from atlas import static_files
        from scene_packet import build as write_scene
        with TemporaryDirectory(dir=build) as temp:
            stage=Path(temp)
            shutil.copytree(ROOT/'web',stage,dirs_exist_ok=True)
            media=stage/'media'
            static_files(media)
            (media/'reactions.js').write_text('window.Snowberry.reactions='+
                json.dumps(REACTIONS,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
            thumbnails(cache,stage)
            for part in variants:
                write_scene(build/'model'/part/'Snowberry.glb',media/part/'scene.js',part)
            tools(stage)
            pack(stage,release/'Snowberry-3D.html')
        python('src/release.py','viewer','--build',build,'--dist',release)

    def studio():
        if not all((build/'model'/part/'Snowberry.blend').is_file() for part in variants):
            model()
        if not all((build/'model'/part/'Snowberry.glb').is_file() for part in variants):
            glb()
        if not all((release/OUTFITS[part][2]).is_file() for part in variants):
            windows()
        kit()
        python('art/lettering.py')
        shutil.copytree(ROOT/'web',site,dirs_exist_ok=True)
        shutil.copyfile(portable,site/portable.name)
        shutil.copyfile(release/'Snowberry-Maker.html',site/'Snowberry-Maker.html')
        for part in variants:
            _,_,filename,prefix=OUTFITS[part]
            win=build/part/'windows'
            media=site/'media'/part
            python('src/atlas.py',cache/part/'finished',media,'--spin','--outfit',part,*resume)
            python('src/packets.py',win,media/'native','--namespace',part)
            for ext in ('blend','glb'):
                file=prefix+'.'+ext
                shutil.copyfile(build/'model'/part/('Snowberry.'+ext),release/file)
                if ext=='blend':
                    shutil.copyfile(release/file,site/file)
                else:
                    python('src/scene_packet.py',release/file,media/'scene.js',part)
            shutil.copyfile(release/filename,site/filename)
            python('tests/validate.py',win,'--archive',release/filename,
                   '--site',site,'--outfit',part)
        python('src/atlas.py',cache/'berry/finished',site/'media','--garden',cache/'set','--common')
        python('src/model_view.py',cache,site,release/'Snowberry-3D.html')
        python('src/mix.py',site/'media/scheme.js')
        archive(site,release/'Snowberry-Studio.zip','Snowberry-Studio/')

    def showcase():
        python('src/teaser.py',cache,release)
        python('src/showcase.py','--out',release,'--media',site/'media',
               '--poster','--movie','--album','--cache',cache)

    def verify():
        python('-m','unittest','discover','-s','tests','-p','test_*.py')
        for part in variants:
            win=build/part/'windows'
            python('tests/validate.py',win,'--archive',release/OUTFITS[part][2],
                   '--site',site,'--outfit',part)
            python('tests/check_packets.py',win,site/'media'/part/'native','--namespace',part)
            python('tests/check_renders.py',cache/part/'finished')
            for mode in ('small','reactions'):
                if (cache/part/mode).exists():
                    python('tests/check_renders.py',cache/part/mode,'--mode',mode)
            python('tests/check_gltf.py',build/'model'/part/'Snowberry.glb')
            if sys.platform=='linux' and find_library('gdk_pixbuf-2.0'):
                python('tests/gdk.py',win)
        python('tests/check_front.py',site,build/'model','--standalone',release/'Snowberry-3D.html')
        node=shutil.which('node')
        if node and int(subprocess.check_output([node,'-p','process.versions.node.split(".")[0]']))>=18:
            run(node,'tests/check_pose_bounds.js',build/'model')

    tasks={fn.__name__:fn for fn in (model,garden,webgl,live_macos,render,reactions,optical,film,portrait,windows,
                                     linux,macos,pointers,viewer,studio,showcase,kit,verify,glb,homepage,companions)}
    order=['model','glb','render','reactions','optical','film','portrait','windows','linux',
           'macos','pointers','companions','homepage','studio','verify','showcase']
    for key in (order if 'all' in opt.targets else opt.targets):
        tasks[key]()


if __name__=='__main__':
    main()
