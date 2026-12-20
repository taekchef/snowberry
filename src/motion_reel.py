"""A small storyboard in motion using the same poses as the desktop apps.

This is a choreographed demonstration, not a desktop recording. Positions
and click rings are generated here. All poses come from the actual 3D rig.
"""
from argparse import ArgumentParser
from io import BytesIO
from math import sin, cos, pi
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageOps
import resvg_py

from pointer import vector, hotspot
from showcase import brand, center, write, pill, shadow, sparkle, gingham, BERRY, MINT, MILK, COCOA, PINK
from theme import ROOT

SIZE = (1280, 720)
# (action, start index, length, initial center, final center, flip, label)
CUTS = [
    ('arrow', 0, 20, 260, 260, False, '招手'),
    ('walk', 0, 22, 260, 454, True, '慢移'),
    ('run', 0, 14, 454, 976, True, '快跑'),
    ('brake', 0, 14, 976, 994, True, '急停'),
    ('joy', 0, 22, 994, 994, False, '单击'),
    ('run', 0, 14, 994, 648, False, '快跑'),
    ('brake', 0, 14, 648, 621, False, '急停'),
    ('shy', 0, 32, 621, 621, False, '双击'),
    ('walk', 0, 22, 621, 434, False, '慢移'),
    ('walk', 0, 22, 434, 260, False, '慢移'),
]
LABELS = ['招手','慢移','快跑','急停','单击','双击']


def canvas():
    img = gingham(*SIZE,a='#ffd9df',b='#fff3d5',stripe=33).convert('RGBA')
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((14,14,1266,706),58,'#fffcf2','#fff',4)
    brand(img,63,75,197)
    write(img,(1210,74),'雪美的草莓指针   /   跟随动作试片',25,'#845347',anchor='rm')
    for x,y,r,c in [(160,364,14,'#ffd15a'),(735,179,17,'#ffcf55'),(1116,392,12,'#f88b85'),
                    (397,265,9,'#feaaa0'),(320,454,12,'#ffcc6b'),(876,454,9,'#89c6a7')]:
        sparkle(img,x,y,r,c)
    for x in range(66,1214,21):
        d.rounded_rectangle((x,572,x+9,575),1,fill='#f2d2bd')
    return img


def movie(output, folder, arrow):
    base = canvas()
    pen = Image.open(BytesIO(resvg_py.svg_to_bytes(svg_string=vector('arrow'),
                     width=88,height=88,skip_system_fonts=True))).convert('RGBA')
    hx,hy = hotspot('arrow',88)
    proc = subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-vcodec','rawvideo',
        '-pix_fmt','rgb24','-r','40','-s','1280x720','-i','-','-an','-c:v','libx264',
        '-threads','3','-pix_fmt','yuv420p','-crf','15','-movflags','+faststart',str(output)],
        stdin=subprocess.PIPE)
    try:
        for action, idx, count, start, end, flip, label in CUTS:
            for i in range(count):
                p = arrow if action=='arrow' else folder
                with Image.open(p/action/f'{i+idx:03}.png') as src:
                    pet = src.convert('RGBA').resize((418,418), Image.Resampling.LANCZOS)
                if flip:
                    pet = ImageOps.mirror(pet)
                for j in range(2):
                    shot = base.copy()
                    u = (i+j/2)/count
                    f = (1-(1-u)**5 if action=='brake' else
                         .64*u+.36*u*u if action=='run' else u)
                    x = round(start+(end-start)*f)
                    # The small offset models the separation between the
                    # hardware pointer and the decorative window.
                    target = x-198
                    height = round(161-23*sin(u*pi)) if action=='run' else 161
                    shadow(shot,(x,342),pet.width,action,i+idx,flip)
                    center(shot,pet,(x,342))
                    for at in ([0] if label=='单击' else [0,4] if label=='双击' else []):
                        delta = (i+.5*j-at)/10
                        if 0<=delta<1:
                            ring = Image.new('RGBA',SIZE)
                            v = ImageDraw.Draw(ring)
                            r = round(13+delta*35)
                            v.ellipse((target-r,height-r,target+r,height+r),
                                      outline=(229,65,91,int(255*(1-delta))),width=4)
                            shot.alpha_composite(ring)
                    shot.alpha_composite(pen,(target-hx,height-hy))
                    for k,title in enumerate(LABELS):
                        at = (195+178*k,635)
                        if title==label:
                            pill(shot,at,title,28,bg=MINT if label in ('慢移','快跑','急停') else PINK,
                                 height=60,pad=30)
                        else:
                            write(shot,at,title,27,COCOA)
                    if action=='joy' and i==8 and j==0:
                        shot.convert('RGB').save(output.with_suffix('.jpg'),quality=95,subsampling=0)
                    proc.stdin.write(shot.convert('RGB').tobytes())
    finally:
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('FFmpeg failed')


if __name__=='__main__':
    cli = ArgumentParser()
    cli.add_argument('--source', type=Path, default=ROOT/'build/berry/reactions')
    cli.add_argument('--arrow', type=Path, default=ROOT/'build/berry/finished')
    cli.add_argument('--out', type=Path, default=ROOT/'dist/Snowberry-Motion.mp4')
    args = cli.parse_args()
    args.out.parent.mkdir(exist_ok=True,parents=True)
    movie(args.out,args.source,args.arrow)
