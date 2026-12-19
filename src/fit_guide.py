"""Three scale comparisons using one pointer trace and both actual costumes."""
from argparse import ArgumentParser
from functools import lru_cache
from io import BytesIO
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageOps
import resvg_py

from compose import shrink, mask_ink
from pointer import vector, hotspot
from showcase import brand, gingham, write, sparkle, pill, BERRY, MILK, MINT, SOFT
from theme import ROOT

WIDTH,HEIGHT=1240,920
COLUMNS=(226,620,1014)
TITLES=('小巧','日常 · 默认','放大')
PAPERS=('#407978','#3b786e','#407978')
STILL=9


def layout(traces):
    scene=gingham(WIDTH,HEIGHT,'#ffd7df','#ffe5c5',39).convert('RGBA')
    d=ImageDraw.Draw(scene)
    d.rounded_rectangle((15,15,WIDTH-16,HEIGHT-16),48,fill=MILK,outline='white',width=4)
    brand(scene,53,76,181)
    write(scene,(620,68),'雪美和小草莓',48)
    write(scene,(620,126),'同一枚 32 像素的草莓，试试三种搭配',24,SOFT,bold=False)
    pill(scene,(1076,77),'跟随版  /  尺寸对照',21,bg='#ffdfda',fg=BERRY,height=46)
    for k,(x,run) in enumerate(zip(COLUMNS,traces)):
        chosen=k==1
        box=(x-188,180,x+188,803)
        d.rounded_rectangle(box,35,fill='white',outline='#f47483' if chosen else '#f3dcd1',width=4 if chosen else 2)
        label=f"雪美 {run['edge']}    ·    间距 {run['gap']}"
        pill(scene,(x,185),TITLES[k],25,bg=BERRY if chosen else MINT,pad=29,height=49)
        write(scene,(x,239),label,24)
        d.rounded_rectangle((x-177,270,x+177,600),26,fill=PAPERS[k])
        d.rounded_rectangle((x-177,610,x+177,791),26,fill='#ffebe6')
        for i,j,r in [(136,288,11),(141,91,6),(-115,299,8)]:
            sparkle(scene,x+i,270+j,r,'#65a594')
        write(scene,(x-146,306),'2×',19,'#d4efdb',anchor='lm')
        write(scene,(x-146,649),'1×',19,'#a46762',anchor='lm')
    write(scene,(WIDTH//2,840),'上排是两倍放大的草莓装，下排是原尺寸的雏菊毛衣。',24)
    write(scene,(WIDTH//2,877),'数字表示逻辑像素。按图片原始大小查看，系统缩放和指针主题会影响实际观感。',18,SOFT,bold=False)
    return scene


@lru_cache(2)
def pointer(scale):
    b=resvg_py.svg_to_bytes(svg_string=vector('arrow',compact=True),
                            width=32*scale,height=32*scale,skip_system_fonts=True)
    with Image.open(BytesIO(b)) as src:
        return src.convert('RGBA')


@lru_cache(16)
def pose(root,look,key,frame,flip):
    path=root/look/('reactions' if key in {'tug','land','joy'} else 'finished')/key
    with Image.open(path/f'{frame:03}.png') as p:
        im=p.convert('RGBA')
        return ImageOps.mirror(im) if flip else im


def sticker(img,scale,edge):
    body=shrink(img,scale*edge,tiny=edge<=48)
    margin=4*scale
    alpha=ImageOps.expand(body.getchannel('A'),margin)
    border=alpha.filter(ImageFilter.MaxFilter(1+2*scale))
    sticker=mask_ink(alpha.width,'#fffdf7',border)
    sticker.alpha_composite(body,(margin,margin))
    return sticker,margin


def sample(screen,root,look,scale,cx,cy,run,n):
    edge=run['edge']
    # Keep the camera fixed for the entire take. Anchor all views to the
    # normal resting pair and preserve the physical offsets on every step.
    step=run['steps'][n]
    anchor=run['steps'][0]
    hx,hy=hotspot('arrow',32)
    # Leave space for the body to swing left when the large layout is lifted.
    ox=cx-round(scale*((anchor['x']+anchor['left']+edge-hx)/2-max(0,edge-64)*.53))
    oy=cy-round(scale*(anchor['y']+anchor['top']+edge-hy)/2)
    x=ox+round(step['left']*scale)
    y=oy+round(step['top']*scale)
    px=ox+round((step['x']-hx)*scale)
    py=oy+round((step['y']-hy)*scale)
    sprite,margin=sticker(pose(root,look,step['id'],step['frame'],step['flip']),scale,edge)
    for image,left,top in [(sprite,x-margin,y-margin),(pointer(scale),px,py)]:
        x0,y0,x1,y1=image.getchannel('A').point(lambda p: 255 if p>=32 else 0).getbbox()
        assert cx-177<left+x0 and left+x1<cx+177, (edge,n,left+x0-cx,left+x1-cx)
        ymin,ymax=(270,600) if scale==2 else (610,791)
        assert ymin<top+y0 and top+y1<ymax, (edge,n,top+y0,top+y1)
        screen.alpha_composite(image,(left,top))


def run(cache,out,still):
    sets=json.loads(subprocess.check_output(['node',str(ROOT/'tests/fit_path.mjs'),'--json']))
    page=layout(sets)
    def shot(n):
        screen=page.copy()
        for x,trace in zip(COLUMNS,sets):
            sample(screen,cache,'berry',2,x,444,trace,n)
            sample(screen,cache,'daisy',1,x,705,trace,n)
        return screen.convert('RGB')
    out.mkdir(exist_ok=True,parents=True)
    shot(STILL).save(out/'Snowberry-Fit.png',optimize=True)
    if still:
        return
    pose_list=sets[0]['steps']
    stop=len(pose_list)
    while pose_list[stop-1]['id']=='arrow':
        stop-=1
    movie=out/'Snowberry-Fit.webp'
    shot(0).save(movie,save_all=True,append_images=(shot(i) for i in range(1,stop)),
                 duration=50,loop=0,quality=90,method=4)
    with Image.open(movie) as animation:
        assert animation.size==(WIDTH,HEIGHT) and animation.info['loop']==0
        duration=0
        for i in range(animation.n_frames):
            animation.seek(i)
            animation.load()
            duration+=animation.info['duration']
        assert duration==stop*50,(duration,stop)
        print(movie,animation.n_frames,'frames',duration,'ms',movie.stat().st_size,'bytes')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path,default=ROOT/'build')
    p.add_argument('--dist',type=Path,default=ROOT/'dist')
    p.add_argument('--still',action='store_true')
    args=p.parse_args()
    run(args.cache,args.dist,args.still)
