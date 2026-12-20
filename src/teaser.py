"""Small, self-contained review clips made from the same frames as the cursors."""
from pathlib import Path
from zipfile import ZipFile
import argparse
import subprocess
from PIL import Image, ImageDraw
import showcase as art
from ani import decode
from compose import compose, variants, shrink
from theme import FPS


def gif(path, length, draw,interval=1000//FPS):
    path.parent.mkdir(parents=True, exist_ok=True)
    first = draw(0)
    first.save(path.with_suffix('.png'), optimize=True)
    filters = ('split[a][b];[a]palettegen=max_colors=256:stats_mode=full:'
               'reserve_transparent=1[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle')
    cmd = ['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
           '-video_size',f'{first.width}x{first.height}','-framerate','1000/'+str(interval),
           '-i','pipe:0','-filter_complex',filters,'-loop','0',str(path)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as process:
        for j in range(length):
            process.stdin.write((first if j==0 else draw(j)).convert('RGB').tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError('GIF encode failed')
    with Image.open(path) as check:
        assert check.n_frames==length and check.info.get('loop')==0
        for i in range(length):
            check.seek(i)
            assert check.info['duration']==interval


def portrait(image, center, floor, width, where, key, index):
    sz = round(image.height*width/image.width)
    part = image.resize((width,sz),art.LANCZOS)
    xy=(center,round(floor-.48*sz))
    art.shadow(where,xy,width,key,index)
    art.center(where,part,xy)


def base_card(w, h):
    card=art.gingham(w,h,'#ffe2d8','#ffdfd9',31)
    d=ImageDraw.Draw(card)
    d.rounded_rectangle((14,14,w-15,h-15), 36, fill='#fffcf3',outline='#ffffff',width=3)
    return card


def preview_wave(src, out):
    # Take the exact native images, including the small render where available.
    # Standalone frame-only previews can run without a Windows package.
    package=out/'Snowberry-Windows.zip'
    native=None
    if package.exists():
        with ZipFile(package) as bundle:
            native=decode(bundle.read('Snowberry-Windows/Berry/animated/arrow.ani'))
        for n in (32,48,64):
            if len(native[n][0])!=60 or native[n][2]*FPS!=1000:
                raise ValueError('Wave preview and Windows package timings differ')
    base=base_card(910,508)
    d=ImageDraw.Draw(base)
    d.ellipse((47,49,455,457),fill='#e1f4ea')
    art.put(base,'title.svg',348,(677,85))
    for x,y,r,tone in [(71,118,17,'#ffbb53'),(430,100,11,'#f09b7c'),(401,354,17,'#ffffff'),
                       (441,325,8,'#ffffff'),(83,381,8,'#7ec9a9')]:
        art.sparkle(base,x,y,r,tone)
    d.rounded_rectangle((500,139,853,342),31,fill='#fff0ea')
    d.rounded_rectangle((500,366,853,462),23,fill='#503e42')
    for x,y,n in [(571,415,64),(685,415,48),(789,416,32)]:
        art.write(base,(x+33 if n<64 else x+44,y),str(n),14,'#ffece5')
    def frame(t):
        pic=base.copy()
        idx=(t+11)%60
        with Image.open(src/'arrow'/f'{idx:03}.png') as im:
            portrait(im,250,449,448,pic,'arrow',idx)
            art.center(pic,shrink(compose('arrow',idx/60,im),206),(674,235))
            if native is not None:
                sizes={n:Image.fromarray(native[n][0][idx]) for n in (32,48,64)}
            else:
                sizes=variants('arrow',idx/60,im,(32,48,64))
            for x,n in [(553,64),(672,48),(786,32)]:
                art.center(pic,sizes[n],(x,414))
        return pic
    gif(out/'Snowberry-Wave.gif',60,frame)


def actions(cache, out):
    canvas=art.gingham(924,512,'#ffddd8','#fff2da',36)
    art.put(canvas,'title.svg',450,(462,64))
    d=ImageDraw.Draw(canvas)
    for x,y,r,tone in [(74,74,16,'#fff9e7'),(194,39,11,'#ee9859'),(748,68,16,'#ee9859'),
                       (834,49,11,'#fff9e7')]:
        art.sparkle(canvas,x,y,r,tone)
    rows=[('berry','arrow',60,11,'挥手问好'),('daisy','link',40,17,'送你爱心'),
          ('berry','grabbing',40,6,'抱紧草莓')]
    for j,(_,_,_,_,label) in enumerate(rows):
        x=166+j*296
        d.rounded_rectangle((x-138,131,x+138,489),29,fill='#f4c4b1')
        d.rounded_rectangle((x-138,125,x+138,483),29,fill='#fffdf8')
        art.pill(canvas,(x,441),label,22,fg='#9a4344' if j!=1 else '#27765b',
                 bg='#ffe9e8' if j!=1 else '#dbf1e7', height=43)
    def frame(t):
        pic=canvas.copy()
        for j,(outfit,name,count,offset,_) in enumerate(rows):
            idx=(t+offset)%count
            with Image.open(cache/outfit/'finished'/name/f'{idx:03}.png') as im:
                art.center(pic,shrink(compose(name,idx/count,im),262),(166+296*j,267))
        return pic
    gif(out/'Snowberry-Actions.gif',120,frame)


def turntable(cache,out):
    """Synchronized inspection of three real renders of the same geometry."""
    base=art.gingham(1064,502,'#ffe2de','#fff3de',39)
    art.brand(base,34,40,136)
    art.write(base,(532,40),'雪美  ·  草莓装',32,art.COCOA)
    for x in [377,687]:
        art.sparkle(base,x,40,12,'#f7ab50')
    art.pill(base,(936,40),'360°  模型转台',19,fg=art.BERRY,bg='#fffdf7',height=37)
    draw=ImageDraw.Draw(base)
    modes=[('clay','白模','#fff0d8','#966347'),('wire','网格','#d8edf7','#41678a'),
           ('spin','成品','#d7f0e3','#1e735c')]
    for j,(_,label,fill,ink) in enumerate(modes):
        x=190+342*j
        draw.rounded_rectangle((x-165,84,x+165,482),32,fill='#edc3b5')
        draw.rounded_rectangle((x-165,79,x+165,477),32,fill='#fffcf6')
        draw.rounded_rectangle((x-154,91,x+154,411),24,fill=fill)
        art.write(base,(x,442),label,24,ink)
    def frame(i):
        pic=base.copy()
        for j,(mode,*_) in enumerate(modes):
            with Image.open(cache/'berry'/'finished'/mode/f'{i:03}.png') as im:
                portrait(im,190+342*j,394,318,pic,'spin',i)
        return pic
    gif(out/'Snowberry-Turntable.gif',48,frame,80)


def spin(cache,out):
    base=art.gingham(920,564,'#ffe0df','#fff2dc',44)
    art.put(base,'title.svg',419,(460,57))
    for x,y,r in [(184,57,15),(720,34,12),(777,69,19)]:
        art.sparkle(base,x,y,r,'#f4a23a')
    d=ImageDraw.Draw(base)
    for j,(name,fill,ink) in enumerate([('草莓装','#ffece5','#c4364d'),('雏菊毛衣','#e1f5e8','#21785d')]):
        x=242+436*j
        d.rounded_rectangle((x-208,112,x+208,548),36,fill='#f1ccb4')
        d.rounded_rectangle((x-208,107,x+208,542),36,fill='#fffdf8')
        d.ellipse((x-163,139,x+163,465),fill=fill)
        art.pill(base,(x,507),name,20,fg=ink,bg=fill,height=39)
    def frame(i):
        pic=base.copy()
        for j,key in enumerate(('berry','daisy')):
            with Image.open(cache/key/'finished/spin'/f'{i:03}.png') as im:
                portrait(im,242+436*j,466,368,pic,'spin',i)
        return pic
    gif(out/'Snowberry-Spin.gif',48,frame,80)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('cache',type=Path)
    cli.add_argument('dist',type=Path)
    cli.add_argument('--wave-only',action='store_true')
    args=cli.parse_args()
    preview_wave(args.cache/'berry'/'finished',args.dist)
    if not args.wave_only:
        actions(args.cache,args.dist)
        spin(args.cache,args.dist)
        turntable(args.cache,args.dist)
