"""Render the alternate outfit lineup. The website uses the artwork in docs/share.jpg."""
from argparse import ArgumentParser
from io import BytesIO
from math import pi, sin
from pathlib import Path

from PIL import Image, ImageDraw
import resvg_py

from theme import ROOT
from compose import shrink
from pointer import vector
from showcase import gingham, brand, put, shadow, center, scallop, sparkle


def paint(cache, dest):
    card=gingham(1200,630,'#ffd1df','#ffedcc',36)
    d=ImageDraw.Draw(card)
    d.ellipse((667,45,1156,534),fill='#fff4df',outline='#fff9ee',width=5)
    for angle in range(0,360,4):
        d.arc((680,58,1143,521),angle,angle+2,fill='#ffffff',width=3)
    with Image.open(cache/'set/stage.png') as im:
        center(card,im.resize((786,491),Image.Resampling.LANCZOS),(910,351))
    scallop(card,611,26)
    brand(card,79,147,212)
    put(card,'title.svg',574,(346,283),2)
    for x,y,r,color in [(628,163,23,'#ffb61e'),(522,186,10,'#ffa7a3'),
                          (1145,240,27,'#faaf16'),(1095,281,12,'#f99582'),
                          (579,493,20,'#fffaf0'),(147,69,12,'#fffaf0')]:
        sparkle(card,x,y,r,color)
    shadow(card,(913,300),508,'arrow',4,folder=cache/'berry')
    with Image.open(cache/'berry/finished/arrow/004.png') as figure:
        center(card,shrink(figure,508),(913,300))
    for i,(outfit,state,frame) in enumerate([('daisy','shiver',11),('sailor','water',17),
                                             ('honey','snack',15),('lilac','shy',13)]):
        x=128+i*127
        y=451+round(sin(i*1.78)*10)
        d.ellipse((x-58,y-47,x+58,y+58),fill=('#fff8ef','#e4f5e0','#fffcf3','#f2e7fd')[i])
        shadow(card,(x,y-6),125,state,frame,folder=cache/outfit)
        with Image.open(cache/outfit/'reactions'/state/f'{frame:03}.png') as im:
            center(card,shrink(im,125),(x,y-6))
    for step in range(9):
        u=step/8
        x,y=563+125*u,419-76*u+18*sin(pi*u)
        d.ellipse((x-2.5,y-2.5,x+2.5,y+2.5),fill='#ed8190')
    raw=resvg_py.svg_to_bytes(svg_string=vector('arrow'),width=132,height=132,skip_system_fonts=True)
    with Image.open(BytesIO(raw)) as pointer:
        center(card,pointer,(701,285))
    card.save(dest,quality=95,subsampling=0,optimize=True)


if __name__=='__main__':
    cli=ArgumentParser()
    cli.add_argument('--cache',type=Path,default=ROOT/'build')
    cli.add_argument('--out',type=Path,default=ROOT/'dist/Snowberry-Lineup.jpg')
    args=cli.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    paint(args.cache,args.out)
