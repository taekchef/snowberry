"""Compose a vertical film from a deterministic eight-way pointer replay.

The 60 Hz trace is sampled through the same motion.js driver as the public
page. Positions, orientation and pose indices all come from that run. This
is a simulated input path, not a recording of an operating system.
"""
from argparse import ArgumentParser
from functools import lru_cache
from io import BytesIO
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps
import resvg_py

from compose import shrink
from pointer import vector, hotspot
from showcase import brand, center, write, pill, shadow, sparkle, gingham, COCOA, BERRY, MINT
from theme import ROOT, LABELS, OUTFITS

DESCRIPTIONS={
    'arrow':('招招手','试试八个方向的移动'),
    'walk':('小碎步','步子跟着鼠标慢慢加快'),
    'run':('加速跑','迎着风，把小爪子背在身后'),
    'brake':('急停','先伸出脚，再把身体收回来'),
    'rise':('往上提','仰起脸，伸手够一够'),
    'dive':('向下探','低头看，爪子收回胸前'),
    'climb':('斜上扑','侧过身子往上扑腾'),
    'glide':('斜下滑','向下滑翔，张开双臂'),
    'grab':('按住','小爪子准备好啦'),
    'grabbing':('轻轻拖','先抱紧一颗小草莓'),
    'tug':('拖远一点','小脚悬空，跟着鼠标晃'),
    'land':('落地','弯一下腿，轻轻弹回来'),
    'joy':('点一下','跳起来，送你一颗心'),
}
SIZE=(1080,1350)
LEFT,TOP=56,151
GESTURES={
    'shiver':('来回晃两下','冷得缩成一团','daisy'),
    'love':('画一颗心','雪美回你一个飞吻','berry'),
    'sparkle':('画个圈','眼睛里亮起小星星','lilac'),
    'yawn':('写个 Z','捂着小嘴打哈欠','sailor'),
}


def scene(title):
    image=gingham(*SIZE,a='#ffd6df',b='#ffe9cf',stripe=42).convert('RGBA')
    pen=ImageDraw.Draw(image)
    pen.rounded_rectangle((18,18,1062,1332),58,fill='#fffaf0',outline='white',width=4)
    brand(image,69,85,206)
    write(image,(1009,86),title,38,COCOA,anchor='rm')
    pen.rounded_rectangle((44,138,1036,848),42,fill='#fee0d9')
    pen.rounded_rectangle((49,143,1031,843),39,fill='#387c72')
    for x in range(101,1000,23):
        for y in (161,825):
            pen.rounded_rectangle((x,y,x+11,y+3),1,fill='#75b1a1')
    for y in range(195,820,23):
        for x in (67,1011):
            pen.rounded_rectangle((x,y,x+3,y+11),1,fill='#75b1a1')
    for x,y,r in [(139,255,14),(180,277,6),(933,728,19),(876,750,8),(457,475,7)]:
        sparkle(image,x,y,r,'#91c3a9')
    pen.ellipse((75,896,444,1265),fill='#ffe5e0')
    return image


def movie(cache,out,look,still=False,gestures=False):
    script='gesture_path.mjs' if gestures else 'pointer_path.mjs'
    result=json.loads(subprocess.check_output(['node',str(ROOT/'tests'/script),'--json']))
    assert (result['width'],result['height'],result['edge'])==(484,342,64)
    steps=result['trace']
    heading='雪美的四个小暗号' if gestures else '雪美的八向跟随'
    bg=scene(heading)
    hand=Image.open(BytesIO(resvg_py.svg_to_bytes(
        svg_string=vector('arrow',compact=True),width=64,height=64,skip_system_fonts=True))).convert('RGBA')
    hx,hy=hotspot('arrow',32)

    @lru_cache(48)
    def card(key,flip,outfit):
        page=bg.copy()
        title,subtitle=GESTURES[key][:2] if gestures else DESCRIPTIONS[key]
        if key in ('climb','glide'):
            title=('向右' if flip else '向左')+title[1:]
        pill(page,(630,958),LABELS[outfit]+'  ·  64 px',25,bg=MINT,height=53)
        write(page,(485,1050),title,60,BERRY,'lm')
        write(page,(485,1131),subtitle,32,COCOA,'lm')
        note='不按键，画完停一下' if gestures else '网页模拟输入   /   局部放大'
        write(page,(487,1227),note,24,'#87675c','lm',bold=False)
        if gestures:
            write(page,(487,1271),'网页模拟输入   ·   每段独立演示',21,'#87675c','lm',bold=False)
        return page

    @lru_cache(110)
    def source(outfit,key,index,mirror):
        path=cache/outfit/('finished' if key in ('arrow','grab','grabbing') else 'reactions')/key
        with Image.open(path/f'{index:03}.png') as frame:
            mark=ImageOps.mirror(frame) if mirror else frame.convert('RGBA')
            return shrink(mark,128),shrink(mark,398)

    def frame(i):
        step=steps[i]
        key,flip=step['id'],step['flip']
        chapter=step.get('chapter')
        outfit=look
        if look=='all':
            if gestures:
                outfit=GESTURES[chapter][2]
            else:
                # Switch during quiet holds, never in midair or on a drag.
                outfit=('berry' if i<150 else 'sailor' if i<340 else 'daisy'
                        if i<559 else 'honey' if i<830 else 'lilac')
        image=card(chapter or key,False if gestures else flip,outfit).copy()
        pen=ImageDraw.Draw(image)
        def cursor(point):
            return LEFT+round(2*point['x']),TOP+round(2*point['y'])
        px,py=cursor(step)
        if gestures and i>=step['from']:
            points=[cursor(s) for s in steps[step['from']:min(i,step['through'])+1]]
            tint={'shiver':'#9ce8f9','love':'#ffb1c0','sparkle':'#ffe091','yawn':'#d4ccff'}[chapter]
            if len(points)>1:
                pen.line(points,fill='#295e57',width=10,joint='curve')
                pen.line(points,fill=tint,width=6,joint='curve')
            for x,y in points[::6]:
                pen.ellipse((x-5,y-5,x+5,y+5),fill='#fff7df')
        seen=[]
        for tick in range(i,i if gestures else max(-1,i-34),-1):
            x,y=cursor(steps[tick])
            if (x-px)**2+(y-py)**2<18**2: continue
            if seen and (x-seen[0])**2+(y-seen[1])**2<17**2: continue
            seen=[x,y]
            r=1+(36-i+tick)//9
            pen.ellipse((x-r,y-r,x+r,y+r),fill='#ffe098' if step['pressed'] else '#87cdb0')
        pet,large=source(outfit,key,step['frame'],flip)
        if step['pressed']:
            pen.ellipse((px-18,py-18,px+18,py+18),outline='#fff4b2',width=4)
        image.alpha_composite(pet,(LEFT+round(2*step['left']),TOP+round(2*step['top'])))
        image.alpha_composite(hand,(px-hx*2,py-hy*2))
        shadow(image,(259,1068),large.width,key,step['frame'],flip,folder=cache/outfit)
        center(image,large,(259,1068))
        return image.convert('RGB')

    out.parent.mkdir(parents=True,exist_ok=True)
    shot=('love',25) if gestures else ('tug',7)
    keyframe=next(i for i,s in enumerate(steps) if (s['id'],s['frame'])==shot)
    frame(keyframe+(0 if gestures else 72)).save(out.with_suffix('.jpg'),quality=95,subsampling=0)
    if still:
        return
    arg=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
         '-r',str(result['fps']),'-s','1080x1350','-i','-','-an','-c:v','libx264','-threads','2',
         '-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',
         '-metadata','title=Snowberry · '+heading,'-metadata','comment=Simulated pointer input',str(out)]
    with subprocess.Popen(arg,stdin=subprocess.PIPE) as movie:
        for i in range(len(steps)):
            movie.stdin.write(frame(i).tobytes())
    if movie.returncode:
        raise RuntimeError('FFmpeg failed')
    probe=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
                                   'stream=nb_frames','-of','csv=p=0',str(out)])
    assert int(probe)==len(steps)
    print(out,len(steps),'frames',len(steps)/result['fps'],'seconds')


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--cache',type=Path,default=ROOT/'build')
    p.add_argument('--out',type=Path)
    p.add_argument('--outfit',choices=['all',*OUTFITS],default='all')
    p.add_argument('--gestures',action='store_true')
    p.add_argument('--still',action='store_true')
    args=p.parse_args()
    target=args.out or ROOT/'dist'/('Snowberry-Gestures.mp4' if args.gestures else 'Snowberry-Flight.mp4')
    movie(args.cache,target,args.outfit,args.still,args.gestures)
