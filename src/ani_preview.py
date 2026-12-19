"""Compose the two gallery previews directly from the released Windows ZIP.

The landscape GIF uses native 96 px images. The portrait MP4 magnifies those
same frames. Each clip keeps its own frame count and unmodified 20 Hz rate.
"""
import argparse
from pathlib import Path
from struct import unpack_from
import subprocess
import sys
from zipfile import ZipFile

from PIL import Image, ImageDraw
from theme import ROOT, STATES, FPS
from atlas import REPRESENTATIVE
from teaser import gif
import showcase as art

sys.path.insert(0, str(ROOT/'tests'))
from check_pixels import decode
from validate import chunks


def unpack(raw, count):
    assert raw[:4] == b'RIFF' and raw[8:12] == b'ACON'
    blocks = dict(chunks(memoryview(raw)[12:]))
    assert unpack_from('<9I', blocks[b'anih']) == (36,count,count,0,0,0,0,60//FPS,1)
    assert unpack_from(f'<{count}I',blocks[b'rate']) == (60//FPS,)*count
    assert blocks[b'LIST'][:4] == b'fram'
    images = []
    for tag, data in chunks(blocks[b'LIST'][4:]):
        assert tag == b'icon'
        bgra, _ = decode(data, 96)
        images.append(Image.frombytes('RGBA',(96,96),bgra.tobytes(),'raw','BGRA'))
    assert len(images) == count
    return images


def sequences(z, part, size):
    result = []
    for state in STATES:
        key = state['id']
        name = f'Snowberry-Windows/{part.capitalize()}/animated/{key}.ani'
        images = unpack(z.read(name),state['frames'])
        if size != 96:
            images = [frame.resize((size,size), art.LANCZOS) for frame in images]
        # Start partway through each loop to keep the first frame legible.
        offset = 11 if key == 'arrow' else round(REPRESENTATIVE.get(key, .28) * len(images))
        result.append(images[offset:]+images[:offset])
    return result


def panel(part, portrait):
    daisy = part == 'daisy'
    ink = art.MINT if daisy else art.BERRY
    tone = ('#bdeade','#fff2cd') if daisy else ('#ffdae1','#fff2d7')
    h = 1920 if portrait else 680
    w = 1080 if portrait else 1136
    top, step, cols, xstep, size, edge = ((182,207,4,252,168,34) if portrait
                                          else (92,134,8,136,96,20))
    paper = art.gingham(w,h,*tone, stripe=41 if portrait else 30)
    draw = ImageDraw.Draw(paper)
    icon = 'daisy-coat.svg' if daisy else 'berry-hat.svg'
    if portrait:
        art.brand(paper,49,48,166)
        art.put(paper,'title.svg',586,(w//2,111))
        art.put(paper, icon,56,(841,45))
        art.write(paper,(882,42),art.OUTFITS[part],30,ink,'lm')
        art.sparkle(paper,154,122,29,'#fffcf5')
        art.sparkle(paper,941,126,24,'#fca734')
    else:
        art.brand(paper,35,44,148)
        art.put(paper,'title.svg',405,(w//2,42))
        art.put(paper, icon,43,(894,43))
        art.write(paper,(928,41),art.OUTFITS[part]+'  ·  32 款',21,ink,'lm')
        art.sparkle(paper,299,43,18,'#fffcf5')
        art.sparkle(paper,817,44,15,'#fca734')
    slots = []
    for index, state in enumerate(STATES):
        cx = (w-(cols-1)*xstep)//2 + (index%cols)*xstep
        y = top + (index//cols)*step
        dx = xstep//2 - (6 if portrait else 4)
        radius = 24 if portrait else 17
        draw.rounded_rectangle((cx-dx,y+3,cx+dx,y+step-6),radius,fill='#edd4c2')
        draw.rounded_rectangle((cx-dx,y,cx+dx,y+step-9),radius,fill=art.WHITE)
        label = state['name']
        f = 26 if portrait else 16
        length = round(art.font(f).getlength(label))
        cy = y+(173 if portrait else 107)
        ix = cx - length//2 + f//3
        dot = art.MINT if state['role'] else art.MANGO
        x, r = ix - round(f*.56), round(f*.19)
        draw.ellipse((x-r,cy-r,x+r,cy+r),fill=dot)
        art.write(paper,(ix,cy-1),label,f,art.COCOA,'lm')
        slots.append((cx, y + size//2 - (2 if portrait else 0)))
    y = h - (44 if portrait else 27)
    f, r = (24,6) if portrait else (17,4)
    for j,(label,fill) in enumerate([('17 个系统位置',art.MINT),('15 个应用扩展',art.MANGO)]):
        x = edge + 15 + j*(216 if portrait else 157)
        draw.ellipse((x-r,y-r,x+r,y+r),fill=fill)
        art.write(paper,(x+r*3,y-1),label,f,art.COCOA,'lm')
    legend = 'ANI   /   96 px 放大显示   ·   20 帧/秒' if portrait else 'ANI   /   96 px   ·   20 帧/秒'
    art.write(paper,(w-edge-10,y-1),legend,f,art.SOFT,'rm')
    art.write(paper,(w//2,y-1),'非官方同人作品',f-3,art.SOFT,bold=False)
    return paper, slots, size


def renderer(z,portrait):
    pages = []
    for part in ('berry','daisy'):
        base,slots,size = panel(part,portrait)
        pages.append((base,slots,sequences(z,part,size)))
    segment = FPS*(6 if portrait else 3)
    def draw(t):
        k,i = divmod(t,segment)
        bg,slots,pictures = pages[k]
        img = bg.copy()
        for xy,frames in zip(slots,pictures,strict=True):
            art.center(img,frames[i%len(frames)],xy)
        return img
    return draw, segment*2


def mp4(path, draw, length):
    cmd = ['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920',
           '-r',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-crf','14','-threads','2',
           '-pix_fmt','yuv420p','-movflags','+faststart',str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for t in range(length):
            proc.stdin.write(draw(t).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('Unable to encode ANI preview')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('dist',type=Path)
    p.add_argument('--stills',action='store_true')
    args = p.parse_args()
    with ZipFile(args.dist/'Snowberry-Windows.zip') as archive:
        for portrait in [False,True]:
            painter, count = renderer(archive,portrait)
            if args.stills:
                for i,name in enumerate(('berry','daisy')):
                    painter(i*count//2).save(args.dist/f'preview-{name}-{portrait}.png')
            elif portrait:
                mp4(args.dist/'Snowberry-Grid.mp4',painter,count)
            else:
                gif(args.dist/'Snowberry-Grid.gif',count,painter)
            print('OK', 'portrait' if portrait else 'landscape', count,'frames')
            del painter
