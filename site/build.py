"""Compile the public Snowberry page with local WebP pose sheets.

No login, tracking, third-party CDN or server-side runtime is needed.
"""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
import json
import re
import shutil
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image
import resvg_py

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
sys.path.insert(0,str(ROOT/'src'))

from theme import OUTFITS, STATES
from pointer import vector, hotspot
from atlas import REPRESENTATIVE
from compose import shrink
from package_windows import archive
from ani import load as read_ani
import studio
import studio_card
import asset_urls
import getting_started
from contact import WEBGL, footprints, framing

RESPONSES = json.loads((ROOT/'art/reactions.json').read_text(encoding='utf-8'))
NOTES = {
    'walk':'轻轻移动鼠标，雪美跟着迈小步。',
    'run':'鼠标移得快，她就向前倾，把两只小爪子背到身后。',
    'brake':'跑起来再突然停住，她会吃惊地晃一下。',
    'joy':'点一下，她会跳起来，送你一颗心。',
    'shy':'连点两下，她就红着脸，悄悄捧住脸颊。',
    'nap':'安静一会儿，雪美会闭上眼睛打个盹。',
    'curious':'小蝴蝶飞过耳边，雪美追着它转过头来。',
    'dance':'连点三下，雪美会踩着拍子跳舞。',
    'inspect':'她低下头，闻一闻刚摘的小雏菊。',
    'sing':'听不见的旋律，藏在飘起来的小音符里。',
    'rise':'往上提鼠标，她仰起头，轮流伸出两只小爪子。',
    'dive':'垂直向下移，她会朝下看，双爪收回胸前。',
    'climb':'向左上或右上方移动，她会侧身向上扑腾。',
    'glide':'斜着往下滑，她会展开双臂顺风滑翔。',
    'tug':'按住拖远一点，她就悬在指针下，晃着脚丫。',
    'land':'长拖后松开，或竖直快移后停下，看她轻轻弹回来。',
    'shiver':'左右或上下来回晃两次，停下看她打哆嗦。',
    'sneeze':'吸一口气，啊嚏！',
    'yawn':'不按键画个 Z，停下看她打哈欠。',
    'stretch':'伸伸胳膊，抖抖耳朵。',
    'clap':'拍拍爪子，给你鼓鼓掌。',
    'laugh':'笑得直不起腰。',
    'surprise':'吓了一跳，耳朵都竖起来了。',
    'idea':'头顶的小灯泡亮了。',
    'cry':'眼泪一颗颗往下掉。',
    'pout':'皱起眉头跺跺脚。',
    'sigh':'垂下肩膀，叹一口气。',
    'love':'不按键画个爱心，她回你一个飞吻。',
    'sparkle':'不按键画一圈，看她眼里冒出星星。',
    'sweep':'握紧小扫帚，扫扫院子。',
    'water':'给小花苗浇点水。',
    'snack':'捧着草莓咬一口。',
}
# Every follow reaction can fill the large hero while the pointer is moving.
# Use a separate light atlas for the live pointer so its clock never waits
# for the higher-resolution preview. Keep fine expression details in the
# close-up book, heart and worried-eye poses, too.
HERO = set(NOTES) | {'arrow'}
DETAIL = {'text','link','no-drop','unavailable'}
PET = set(NOTES) | {'arrow','context','grab','grabbing','person','link','help','text'}
THUMB = dict(REPRESENTATIVE, arrow=.067, link=.4375, text=.377,
             walk=.136, run=.286, brake=.214, joy=.393, shy=.415, nap=.08,
             rise=.25, dive=.65, climb=.26, glide=.41, tug=.25, land=.25,
             # Match the shared close-ups of the sniff and the downcast gaze.
             curious=.226, dance=.42, inspect=20/56, sing=.61,
             unavailable=36/40, **{'no-drop':.42})
CUES = {
    **{state['id']:state['name'] for state in RESPONSES},
    'walk':'小碎步', 'run':'快跑', 'brake':'急停', 'joy':'送爱心', 'shy':'害羞',
    'nap':'打盹', 'curious':'追蝴蝶', 'dance':'跳舞', 'inspect':'闻花香', 'sing':'唱歌',
    'rise':'往上提','dive':'往下探','climb':'斜上扑','glide':'斜下滑','tug':'悬空踢腿','land':'弹落地',
}


def write_sheet(source, target, size, n, thumb, quality):
    count = (n+7)//8
    sheet = Image.new('RGBA',(size*8,size*count))
    pick = None
    for i in range(n):
        with Image.open(source/f'{i:03}.png') as frame:
            if frame.width != frame.height or frame.mode != 'RGBA':
                raise ValueError(f'Non-square or opaque frame at {source}/{i:03}.png')
            small = shrink(frame,size)
            if i==thumb:
                pick = small
            sheet.paste(small,((i%8)*size,(i//8)*size))
    sheet.save(target,quality=quality,method=4)
    return pick


def graphic(out, key):
    (out/'tools'/(key+'.svg')).write_text(vector(key),encoding='utf-8')
    # A CSS cursor has a real, fixed hotspot. The companion uses a separate
    # canvas and never intercepts the pointer.
    if key in ('arrow','grab','grabbing','link','text','move'):
        png = resvg_py.svg_to_bytes(svg_string=vector(key,compact=True),
                                   width=32,height=32,skip_system_fonts=True)
        with Image.open(BytesIO(png)) as pict:
            pict.save(out/'tools'/(key+'.png'))


def native_sheets(windows, out, item, resume):
    """Keep all four native DIB sizes and the original cursor hotspots."""
    key = item['id']
    poses = read_ani(windows/'animated'/(key+'.ani'))
    points = {}
    if set(poses)!={32,48,64,96}:
        raise ValueError(f'Missing cursor sizes in {key}')
    for edge, (frames, point, delay) in poses.items():
        if len(frames)!=item['frames'] or delay!=50:
            raise ValueError(f'Changed timing for {key}')
        points[str(edge)]=list(point)
        filename=out/f'{key}-{edge}.webp'
        if resume and filename.exists():
            continue
        sheet = Image.new('RGBA',(8*edge,edge*((len(frames)+7)//8)))
        for i, rgba in enumerate(frames):
            sheet.paste(Image.fromarray(rgba),(i%8*edge,i//8*edge))
        # Quality selects encoder effort in lossless mode. Keep even the
        # hidden RGB of each ANI pixel for a byte-for-byte comparison.
        sheet.save(filename,lossless=True,quality=90,method=6,exact=True)
    if item.setdefault('points',points)!=points:
        raise ValueError(f'Hotspots differ between outfits for {key}')


def assets(cache, build, out, resume, native_only=False):
    for name in (*OUTFITS,'tools'):
        (out/name).mkdir(parents=True,exist_ok=True)
    for name in ('logo.svg','title.svg','mark.svg','clouds.svg','berry-hat.svg','daisy-coat.svg',
                 'sailor.svg','honey.svg','lilac.svg'):
        shutil.copyfile(ROOT/'web'/name,out/name)
    for name in ('flight.mp4', 'flight.jpg'):
        shutil.copyfile(ROOT/'docs'/name,out/name)
    studio_card.paint(cache,out/'studio.jpg')
    for prop in ('stage','flower','berry'):
        with Image.open(cache/'set'/(prop+'.png')) as picture:
            picture.save(out/(prop+'.webp'), quality=92, method=5)
    cameras = {framing(cache/outfit) for outfit in OUTFITS}
    if len(cameras) != 1:
        raise ValueError('All outfits must use the same camera for shared shadow tracks')
    camera = cameras.pop()
    items = []
    for state in RESPONSES+STATES:
        name = state['id']
        extra = name in NOTES
        count = state['frames']
        still = round(count*THUMB.get(name,.26))%count
        item = dict(id=name, name=CUES[name] if extra else state['name'], action=state['action'],
                    group='跟随' if extra else state['group'],
                    cue=NOTES[name] if extra else state['cue'], frames=count, still=still)
        item['ground'] = footprints(name, count, camera)
        if name=='arrow':
            item['groundCamera'] = 'webgl' if camera == WEBGL else 'cycles'
            item['spinGround'] = footprints('spin', 48, camera)
        if not extra:
            graphic(out,name)
            item.update(hotspot=hotspot(name,32))
        items.append(item)
    for outfit in OUTFITS:
        thumbsheet = Image.new('RGBA',(144*8,144*((len(items)+7)//8)))
        native=out/outfit/'native'
        native.mkdir(exist_ok=True)
        for index, item in enumerate(items):
            name, count, still = item['id'],item['frames'],item['still']
            if item['group']!='跟随':
                native_sheets(build/outfit/'windows',native,item,resume)
            if native_only:
                continue
            origin = cache/outfit/('reactions' if item['group']=='跟随' else 'finished')/name
            target = out/outfit/(name+'.webp')
            size = 448 if name=='arrow' else 384 if name in HERO else 352 if name in DETAIL else 288
            if resume and target.exists():
                with Image.open(origin/f'{still:03}.png') as img:
                    frame=shrink(img,size)
            else:
                frame = write_sheet(origin,target,size,count,still,90 if name in HERO else 85)
            thumbsheet.paste(shrink(frame,144), (144*(index%8),144*(index//8)))
            if name=='arrow':
                frame.save(out/outfit/'cover.webp',quality=95,method=5)
            if name in PET:
                file = out/outfit/(name+'-pet.webp')
                if not (resume and file.exists()):
                    write_sheet(origin,file,128,count,still,84)
            print(outfit,name,flush=True)
        if native_only:
            continue
        thumbsheet.save(out/outfit/'thumbs.webp',quality=92,method=5)
        spin = out/outfit/'spin.webp'
        if not (resume and spin.exists()):
            write_sheet(cache/outfit/'finished'/'spin',spin,384,48,0,90)
    (out/'actions.js').write_text('export default '+json.dumps(items,ensure_ascii=False,
                                  separators=(',',':'))+';\n',encoding='utf-8')


def runtime(out):
    """Bundle once so both Pages and its source ZIP work with a double click."""
    app=(out/'app.js').read_text('utf-8')
    imports="import {createMascot, turntable, followerOffsets} from './motion.js';\nimport clips from './media/actions.js';\n"
    assert app.startswith(imports)
    catalog=(out/'media/actions.js').read_text('utf-8')
    assert catalog.startswith('export default ')
    data='const clips = '+catalog.removeprefix('export default ')
    motion=(out/'motion.js').read_text('utf-8')
    assert motion.count('export function ')==3
    motion=motion.replace('export function ','function ')
    # No model is loaded until the first follow gesture. Keeping the small
    # renderer here lets the offline package run from file:// as well.
    def table(name):
        return json.loads((ROOT/'art'/(name+'.json')).read_text('utf8'))
    cfg=dict(states=table('states'),reactions=table('reactions'),outfits=list(OUTFITS))
    rig='window.Snowberry='+json.dumps(cfg,ensure_ascii=False,separators=(',',':'))+';\n'
    rig+='\n'.join(path.read_text('utf8') for path in
                   (ROOT/'web/mesh.js', ROOT/'web/live.js', SITE/'rig.js'))
    body="(function(){\n'use strict';\n"+rig+'\n'+data+motion+'\n'+app.removeprefix(imports)+'\n})();\n'
    return body


def pages(out):
    # Versioned card for link previews. Keep the old URL valid for shared links.
    for name in ('share-flight.jpg', 'share.jpg'):
        shutil.copyfile(ROOT/'docs/share.jpg', out/'media'/name)
    for name in ('style.css','app.js','index.html','motion.js'):
        shutil.copyfile(SITE/name,out/name)
    (out/'runtime.js').write_text(runtime(out), encoding='utf-8', newline='\n')
    studio.code(out,PET)
    getting_started.write(out)


def local_preview(folder, bundled=False):
    """Point a private copy at the matching local build, never a future release."""
    home=folder/'index.html'
    attr='../' if bundled else ''
    html=home.read_text('utf-8')
    assert html.count('<html lang="zh-Hans">')==1
    html=html.replace('<html lang="zh-Hans">',f'<html lang="zh-Hans" data-local="{attr}">')
    html=re.sub(r'(<a\b[^>]*?\bdata-public\b[^>]*?) href="[^"]*"',r'\1 hidden',html)
    html=re.sub(r'<noscript>.*?</noscript>', '<noscript>本地预览需要 JavaScript。</noscript>',html)
    assert '/v3.7.0' not in html
    home.write_text(html,encoding='utf-8',newline='\n')
    # Hide the public share button in the matching private copy of the studio.
    data=folder/'media/data.js'
    prefix='window.Snowberry = '
    catalog=json.loads(data.read_text('utf-8').removeprefix(prefix).removesuffix(';\n'))
    catalog.pop('publicURL',None)
    data.write_text(prefix+json.dumps(catalog,ensure_ascii=False,separators=(',',':'))+';\n',
                    encoding='utf-8',newline='\n')
    getting_started.write(folder,local=True,bundled=bundled)


def offline(out, target, edition='public'):
    """Ship the same script and pictures with a compact file list for direct file:// use."""
    with TemporaryDirectory() as work:
        folder=Path(work)
        html=(out/'index.html').read_text('utf-8')
        tag='<script defer src="runtime.js"></script>'
        assert html.count(tag)==1
        html=html.replace(tag,'<script defer src="snowberry.js"></script>')
        (folder/'index.html').write_text(html,encoding='utf-8',newline='\n')
        body=(out/'runtime.js').read_text('utf-8')
        (folder/'snowberry.js').write_text(body,encoding='utf-8',newline='\n')
        shutil.copyfile(out/'style.css',folder/'style.css')
        getting_started.write(folder)
        media=out/'media'
        for path in sorted(media.rglob('*')):
            if path.is_file() and not path.is_symlink() and path.suffix in {'.svg','.webp','.png','.mp4','.jpg'}:
                dest=folder/path.relative_to(out)
                dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(path,dest)
        studio.offline(out,folder)
        for name in ('play.html','moves.html'):
            if (out/name).is_file():
                shutil.copyfile(out/name,folder/name)
        private=edition in ('local','bundled')
        if private:
            local_preview(folder,edition=='bundled')
        shutil.copyfile(ROOT/'art/NOTICE.txt',folder/'NOTICE.txt')
        shutil.copyfile(ROOT/'LICENSE',folder/'LICENSE')
        desktop = ('在「带她回家」中按系统查看使用图解。'+
                   ('桌面包在 Snowberry-Preview 文件夹旁。' if edition=='bundled' else
                    '请使用另外保存的同版本桌面包。')+'\n本地评审版不含公开分享链接。\n' if private else
                   '「复制试用链接」会保留服装、大小、间距和灵敏度。链接指向在线官网，不含本地文件路径。\n'
                   '平台下载与 GitHub 链接需要联网。\n')
        (folder/'README.txt').write_text(
            'Snowberry · 雪美的草莓指针\n\n'
            '请先完整解压，然后用浏览器打开 index.html。\n'
            '换装、动作图鉴、跟随体验和演示视频都可以离线使用。\n'
            '在动作图鉴的跟随动作下直接调整大小、间距和起跑灵敏度，点击试试跟随。\n'
            '拖动进度条逐帧看动作。手机上左右滑动大图可以换动作，暂停时切回会保留选好的姿势。\n'
            '选择「指针」后切换尺寸，在双色背景上试点。\n'
            '试试斜着滑动、按住拖远再松手，以及单击、双击和三击。\n'
            '跟随时不按键，画爱心、圆圈、Z 或者快速晃两下。画完停一下，两次手势间隔四秒。\n'
            '打开 studio.html 旋转模型、截取透明图片、调整角色与图标大小，导出适用于 Windows、macOS 或 Linux 的指针。\n'
            '离线 3D 工坊需要支持 WebGL 2 和 DecompressionStream 的浏览器。\n'
            '按 Esc 退出跟随。触摸屏可以在雪美身上滑动。\n\n'
            +desktop+'预览不会安装任何指针或后台程序。\n'
            '本项目为非官方同人作品，同人美术仅限非商业用途。详见 NOTICE.txt。\n',
            encoding='utf-8-sig',newline='\r\n')
        archive(folder,target,'Snowberry-Preview/')
        with ZipFile(target) as bundle:
            assert bundle.testzip() is None
            assert bundle.read('Snowberry-Preview/snowberry.js')==body.encode()
        print('Offline preview',target.name,round(target.stat().st_size/1048576,2),'MiB')


def main():
    cli=ArgumentParser()
    cli.add_argument('--cache', type=Path,default=ROOT/'build')
    cli.add_argument('--build', type=Path,default=ROOT/'build',help='Folder with all Windows outputs')
    cli.add_argument('--out', type=Path,default=ROOT/'build/homepage')
    cli.add_argument('--resume',action='store_true',help='Use only if the source frames are unchanged')
    cli.add_argument('--pages-only',action='store_true',help='Keep previously compiled motion assets')
    cli.add_argument('--native-only',action='store_true',help='Refresh the pixel previews in an existing build')
    cli.add_argument('--offline',type=Path,help='Also write a portable, double-clickable preview ZIP')
    cli.add_argument('--sampler',type=Path,help='Include the interactive theatre and gesture guide from Snowberry-Play.html')
    cli.add_argument('--edition',choices=('public','local','bundled'),default='public',
                     help='Offline ZIP links: published, separate local downloads, or packages beside the folder')
    opt=cli.parse_args()
    out=opt.out.resolve()
    if out==ROOT or out==SITE or out in ROOT.parents or SITE in out.parents:
        cli.error('Use a separate directory for the static site')
    if opt.offline and (opt.offline.suffix!='.zip' or opt.offline.resolve().is_relative_to(out)):
        cli.error('Write the optional preview ZIP outside the static site')
    if opt.edition!='public' and not opt.offline:
        cli.error('--edition applies to a separate --offline ZIP')
    if (opt.native_only and opt.pages_only) or ((opt.pages_only or opt.native_only) and not (out/'media/actions.js').is_file()):
        cli.error('Use only one partial update after a full build')
    out.mkdir(parents=True,exist_ok=True)
    if not opt.pages_only:
        assets(opt.cache.resolve(),opt.build.resolve(),out/'media',opt.resume,opt.native_only)
        if not opt.native_only:
            studio.assets(opt.build.resolve(),out)
    pages(out)
    if opt.sampler:
        from theatre import publish
        publish(opt.sampler, out)
    if opt.offline:
        offline(out,opt.offline.resolve(),opt.edition)
    studio.defer_tools(out)
    asset_urls.stamp(out)
    print('Static site size',round(sum(p.stat().st_size for p in out.rglob('*') if p.is_file())/1048576,2),'MiB')


if __name__=='__main__':
    main()
