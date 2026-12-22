"""A phone-friendly 4:5 contact sheet of the new performances at source speed.

Use actual RGBA renders, synchronized with the original three-point foot
projections. Only the framing, interval between chapters and labels are new.
"""
from argparse import ArgumentParser
from functools import lru_cache
from pathlib import Path
import json
import subprocess
from PIL import Image, ImageDraw

from atlas import REPRESENTATIVE
from compose import shrink
from showcase import brand, center, gingham, shadow, sparkle, write
from theme import ROOT, FPS, OUTFITS

SIZE=(1080,1350)
SIDE=435
GROUP=4
TICKS=52
CAST=('berry','lilac','honey','sailor',
      'daisy','berry','sailor','lilac',
      'honey','daisy','lilac','berry',
      'sailor','daisy','honey','lilac')
SHOTS=json.loads((ROOT/'art/reactions.json').read_text('utf-8'))[16:]
PLACES=((286,390),(794,390),(286,930),(794,930))
COLORS=(
    ('#d4efe9','#ecf6d3','#2b6654','#80b77a'),
    ('#ffdfde','#ffeedc','#964757','#ee989a'),
    ('#ffebbd','#fff4d8','#8a5336','#edb14a'),
    ('#e3dffc','#f8eaf8','#665287','#b793d3'))
BACK='#fffaf0'
INK='#57342e'


def label(panel,xy,position,title):
    x,y=xy
    bg,land,ink,dot=COLORS[position]
    d=ImageDraw.Draw(panel)
    box=(x-242,y-222,x+242,y+296)
    d.rounded_rectangle(box,45,fill=BACK)
    # Clip the landscape to the top of a continuous cream caption strip.
    card=Image.new('RGB',(472,431),bg)
    pen=ImageDraw.Draw(card)
    for i in (0,1):
        shift=(0 if i else 412) + (-41 if position in (0,3) else 80)
        pen.ellipse((shift-490,358+26*i,shift+490,362+165+26*i),fill=land)
    for dx,dy,r in [(50,357,5),(401,400,6),(418,397,3),(59,415,4)]:
        pen.ellipse((dx-r,dy-r,dx+r,dy+r),fill=dot)
    for px,py in [(46,51),(425,75)]:
        sparkle(card,px,py,10,'#fffdf7')
    mask=Image.new('L',card.size,0)
    m=ImageDraw.Draw(mask)
    m.rounded_rectangle((0,0,471,430),40,fill=255)
    m.rectangle((0,340,471,430),fill=255)
    panel.paste(card,(x-236,y-216),mask)
    write(panel,(x,y+251),title,37,ink)


@lru_cache(4)
def frame_base(chapter,total):
    panel=gingham(*SIZE,a='#ffddd5',b='#fff3d7',stripe=42).convert('RGBA')
    d=ImageDraw.Draw(panel)
    d.rounded_rectangle((44,37,1036,137),47,fill=BACK)
    brand(panel,74,87,201)
    write(panel,(593,85),'雪美的小剧场',48,INK)
    number=f'{chapter+1:02d} / {total:02d}'
    write(panel,(949,87),number,29,'#9c4353')
    for j,xy in enumerate(PLACES):
        label(panel,xy,j,SHOTS[chapter*GROUP+j]['name'])
    d.rounded_rectangle((48,1259,1032,1318),29,fill=BACK)
    write(panel,(79,1288),'Snowberry 3.7    ·    非官方同人作品',24,'#805446','lm',bold=False)
    return panel


def draw(cache,chapter,total,tick,look):
    image=frame_base(chapter,total).copy()
    for j,xy in enumerate(PLACES):
        k=GROUP*chapter+j
        outfit=look if look!='all' else CAST[k]
        key=SHOTS[k]['id']
        count=SHOTS[k]['frames']
        lead=(TICKS-count)//2
        index=round(REPRESENTATIVE[key]*count) if tick is None else min(max(0,tick-lead),count-1)
        shadow(image,xy,SIDE,key,index,folder=cache/outfit)
        with Image.open(cache/outfit/'reactions'/key/f'{index:03}.png') as src:
            if src.mode!='RGBA' or src.size not in ((480,480),(512,512)):
                raise ValueError(f'Unexpected render {outfit}/{key}/{index}')
            center(image,shrink(src,SIDE),xy)
    # A small four-step clock, keeping the rest of the card still.
    pen=ImageDraw.Draw(image)
    bar=(423-(total-1)*10)//total
    for j in range(total):
        x=570+j*(bar+10)
        pen.rounded_rectangle((x,1282,x+bar,1294),6,fill='#f6dfd8')
        p=1 if j<chapter or (j==chapter and tick is None) else (
            (tick+1)/TICKS if j==chapter else 0)
        if p:
            pen.rounded_rectangle((x,1282,x+max(12,round(p*bar)),1294),6,fill='#d03a56')
    return image.convert('RGB')


def render(cache,out,look,count,stills):
    assert len(CAST)==len(SHOTS)==16 and max(item['frames'] for item in SHOTS)<TICKS
    out.parent.mkdir(parents=True,exist_ok=True)
    for chapter in range(count):
        cover=draw(cache,chapter,count,None,look)
        cover.save(out.with_name(f'{out.stem}-{chapter+1}.jpg'),quality=95,subsampling=0,optimize=True)
    if stills:
        return
    args=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
          '-s','1080x1350','-r',str(FPS),'-i','-','-an','-c:v','libx264','-threads','2',
          '-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
    with subprocess.Popen(args,stdin=subprocess.PIPE) as proc:
        for chapter in range(count):
            for tick in range(TICKS):
                proc.stdin.write(draw(cache,chapter,count,tick,look).tobytes())
        proc.stdin.close()
        code=proc.wait()
        if code:
            raise subprocess.CalledProcessError(code,args)
    print(out, TICKS*count, 'frames at',FPS,'fps',flush=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path,default=ROOT/'build')
    p.add_argument('--out',type=Path,default=ROOT/'dist/Snowberry-Acting.mp4')
    p.add_argument('--outfit',choices=['all',*OUTFITS],default='all')
    p.add_argument('--chapters',type=int,choices=range(1,len(SHOTS)//GROUP+1),default=4)
    p.add_argument('--stills',action='store_true')
    a=p.parse_args()
    render(a.cache,a.out,a.outfit,a.chapters,a.stills)
