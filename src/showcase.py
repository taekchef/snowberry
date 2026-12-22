"""Render the 32-cursor catalog and a portrait demo from the real frame sheets.

Requires Noto Sans CJK SC and FFmpeg with libx264, in addition to the build
dependencies. The video is composited entirely from the project's own renders.
"""
import argparse
from functools import lru_cache
from io import BytesIO
from math import cos, sin, tau, pi
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import resvg_py

from theme import ROOT, STATES, FPS
from icons import ANCHOR
from contact import BLENDER, framing, supports
import score

MILK = '#fffaf0'
COCOA = '#59382f'
SOFT = '#926256'
PINK = '#ed3e58'
BERRY = '#c7304b'
MINT = '#338064'
MANGO = '#e7943a'
LINES = '#f5c8bf'
WHITE = '#fffefa'
MEDIA = ROOT/'build/studio/media'
CACHE = None
WARDROBE=('berry','daisy')
OUTFITS={'berry':'草莓装','daisy':'雏菊毛衣'}
WEB = ROOT/'web'
W, H = 1080,1440
LANCZOS = Image.Resampling.LANCZOS
NOTICE = '非官方同人作品   ·   角色相关权利归原权利人所有'


@lru_cache(None)
def font(size, bold=True):
    weight = 'Bold' if bold else 'Regular'
    loc = Path(os.environ.get('SNOWBERRY_FONTS','/usr/share/fonts/opentype/noto'))
    return ImageFont.truetype(str(loc/('NotoSansCJK-'+weight+'.ttc')),size,index=2)


def write(base, xy, text, size, color=COCOA, anchor='mm', bold=True):
    ImageDraw.Draw(base).text(xy, text, fill=color, font=font(size,bold),anchor=anchor)


@lru_cache(40)
def picture(name, width):
    path = (WEB/name) if (WEB/name).exists() else (MEDIA/name)
    if path.suffix == '.svg':
        svg = resvg_py.svg_to_bytes(svg_path=str(path), width=width, skip_system_fonts=True)
        return Image.open(BytesIO(svg)).convert('RGBA')
    src = Image.open(path).convert('RGBA')
    return src.resize((width,round(width*src.height/src.width)),LANCZOS)


def center(base, image, xy):
    x,y = xy
    pt = round(x-image.width/2),round(y-image.height/2)
    if base.mode == 'RGBA':
        base.alpha_composite(image,pt)
    else:
        base.paste(image,pt,image.getchannel('A'))


def put(base, name, width, xy, rotation=0):
    image=picture(name,width)
    if rotation:
        image = image.rotate(rotation, resample=Image.Resampling.BICUBIC,expand=True)
    center(base,image,xy)


def pill(img, xy, label, size=26, fg=WHITE, bg=PINK, pad=24, height=None, border=None):
    w = round(font(size).getlength(label)) + 2*pad
    h = height or round(size*1.79)
    x,y = xy
    ImageDraw.Draw(img).rounded_rectangle((x-w//2,y-h//2,x+w//2,y+h//2),h//2,fill=bg,
                                          outline=border,width=2)
    write(img,(x,y-1),label,size,fg)
    return w


def sparkle(img, x, y, r, tone):
    pts=[]
    for i in range(48):
        a = tau*i/48
        pts.append((x+cos(a)**3*r*.88,y+sin(a)**3*r))
    ImageDraw.Draw(img).polygon(pts, tone)


def gingham(w, h, a='#ffd7df', b='#ffeace', stripe=52):
    head = Image.new('RGB',(w,h))
    draw = ImageDraw.Draw(head)
    c1,c2 = [np.array(bytes_to_rgb(value)) for value in (a,b)]
    for i in range(h):
        row = tuple(np.rint(c1+(c2-c1)*i/h).astype(int))
        draw.line((0,i,w,i), fill=row)
    lay = ImageDraw.Draw(head,'RGBA')
    for x in range(0,w,2*stripe):
        lay.rectangle((x,0,x+stripe-1,h),fill=(255,255,255,49))
    for y in range(0,h,2*stripe):
        lay.rectangle((0,y,w,y+stripe-1),fill=(255,255,255,49))
    return head


def bytes_to_rgb(value):
    return list(bytes.fromhex(value.strip('#')))


def scallop(img, y, r, fill=MILK):
    draw=ImageDraw.Draw(img)
    draw.rectangle((0,y,img.width,img.height),fill)
    for x in range(0,img.width+2*r,2*r):
        draw.ellipse((x-r,y-r,x+r,y+r),fill)


def brand(img, x, y, size):
    put(img,'mark.svg',round(.265*size),(x+.132*size,y))
    put(img,'logo.svg',size,(x+.8*size,y+1))


@lru_cache(48)
def falloff(width, height):
    """Match the elliptical SVG gradient, including the fully clear rim."""
    # PIL's radial_gradient reaches zero after inversion at the *corners*,
    # leaving a straight visible cut at the four midpoints. Use unit radii.
    y,x=np.ogrid[-1:1:height*1j,-1:1:width*1j]
    r=np.minimum(1.,np.hypot(x,y))[...,None]
    stops=np.array([[84,42,46,255],[105,46,21,0]])
    return Image.fromarray(np.rint(stops[0]+r*(stops[1]-stops[0])).astype('uint8'))


def shadow(img, xy, side, clip, index, mirror=False, *, folder=None):
    """Place the same soft floor and two ankle contacts as the web stage."""
    x,y=xy
    camera = framing(folder) if folder is not None else BLENDER
    for n,(sx,sy,alpha) in enumerate(supports(clip,index,mirror,camera)):
        if not alpha:
            continue
        w,h=(.17,.036) if n else (.688,.122)
        spot=falloff(round(side*w),round(side*h)).copy()
        spot.putalpha(spot.getchannel('A').point(lambda v:v*.33*alpha))
        center(img,spot,(x+(sx-.5)*side,y+(sy-.5)*side))


def poster(path,outfit='berry'):
    width, height = 2400,1800
    base = Image.new('RGB',(width,height),MILK)
    daisy = outfit=='daisy'
    bg=gingham(width,433,'#bce9dd','#fff3ce',42) if daisy else gingham(width,433,stripe=42)
    base.paste(bg,(0,0))
    d=ImageDraw.Draw(base)
    brand(base,103,71,189)
    put(base,'title.svg',1010,(599,212))
    pill(base,(242,356),OUTFITS[outfit]+'  ·  32 款',31,pad=32,height=63,bg=MINT if daisy else PINK)
    write(base,(440,354),'Windows 动态指针   /   ANI  +  CUR   ·   20 fps',31,COCOA,'lm')
    d.ellipse((1620,26,2066,472),fill='#fff4d9')
    put(base,'stage.webp',747,(1847,222))
    shadow(base,(1847,194),388,'arrow',0)
    put(base,outfit+'/hello.webp',388,(1847,194))
    put(base,'cursor.svg',120,(1569,116),8)
    put(base,'berry.webp',106,(2229,286),-18)
    put(base,'flower.webp',74,(1380,332),20)
    for x,y,r,tone in [(1264,117,36,WHITE),(1441,210,21,'#faba3d'),(2164,77,26,'#faba3d'),(2266,158,30,WHITE),(1316,288,22,WHITE),(1144,65,20,'#faba3d')]:
        sparkle(base,x,y,r,tone)
    scallop(base,422,27)
    # Use the same rendered thumbnail as the gallery for each gesture.
    for i, state in enumerate(STATES):
        x = 80+i%8*282
        y = 461+i//8*305
        d.rounded_rectangle((x,y+5,x+264,y+285),34,fill='#f4e6d9')
        d.rounded_rectangle((x,y,x+264,y+280),34,fill=WHITE,outline='#f1d7cc',width=2)
        put(base,outfit+'/stills/'+state['id']+'.png',211,(x+132,y+112))
        label = state['name']
        label_size = 32
        length = font(label_size).getlength(label)
        xx = int(x+132-(length+25)/2)
        color = MINT if state['role'] else MANGO
        d.ellipse((xx,y+234,xx+13,y+247),fill=color)
        write(base,(xx+25,y+238),label,label_size,COCOA,'lm')
    for x,text,tone in [(94,'17 个系统位置',MINT),(403,'15 个应用扩展',MANGO)]:
        d.ellipse((x,1715,x+22,1737),fill=tone)
        write(base,(x+36,1724),text,30,COCOA,'lm')
    write(base,(2315,1724),NOTICE,26,SOFT,'rm',False)
    base.save(path,quality=97,subsampling=0)


@lru_cache(12)
def sheet(name):
    return Image.open(MEDIA/(name+'.webp')).convert('RGBA')


def frame(name,i,size):
    src=sheet(name)
    side=src.width//8
    x,y = i%8*side,i//8*side
    image=src.crop((x,y,x+side,y+side))
    if size!=side:
        image=image.resize((size,size),LANCZOS)
    return image


def state_image(state,i,size,outfit='berry'):
    return frame(outfit+'/clips/'+state['id'],i%state['frames'],size)


@lru_cache(8)
def rendered(path):
    with Image.open(path) as png:
        return png.convert('RGBA')


def model_image(name, index, side, outfit='berry'):
    if CACHE:
        return rendered(CACHE/outfit/'finished'/name/f'{index:03}.png').resize((side,side),LANCZOS)
    return frame(outfit+'/'+name,index,side)


def views(path):
    """Outfit reference sheet. Both models use the same lens and floor."""
    page=gingham(2200,1520,'#ffe0dd','#fff1d7',58)
    pen=ImageDraw.Draw(page)
    brand(page,95,104,205)
    put(page,'title.svg',722,(1100,103))
    sparkle(page,672,84,29,'#ffa83c')
    sparkle(page,1514,130,25,'#ffb641')
    pill(page,(1910,110),'雪美  ·  造型对照',37,fg=BERRY,bg=WHITE,pad=36)
    for i,(part,name) in enumerate(OUTFITS.items()):
        y=207+627*i
        tone=[BERRY,MINT][i]
        wash=['#ffe7e6','#e1f4e8'][i]
        pen.rounded_rectangle((60,y+8,2140,y+599),64,fill='#efc9b7')
        pen.rounded_rectangle((60,y,2140,y+591),64,fill='#fffdf7')
        pen.rounded_rectangle((93,y+35,317,y+556),42,fill=wash)
        put(page,['berry-hat.svg','daisy-coat.svg'][i],121,(205,y+234))
        write(page,(205,y+355),name,39,tone)
        for j,(angle,label) in enumerate([(0,'正面'),(6,'斜侧面'),(12,'侧面'),(24,'背面')]):
            x=566+437*j
            pen.rounded_rectangle((x-201,y+30,x+201,y+500),46,
                                  fill=['#d9f1e9','#ffe6df'][i])
            shadow(page,(x,y+254),476,'spin',angle)
            center(page,model_image('spin',angle,476,part),(x,y+254))
            write(page,(x,y+539),label,30,COCOA)
            if j:
                for yy in range(y+85,y+527,24):
                    pen.ellipse((x-222,yy,x-218,yy+4),fill='#eccfc4')
    write(page,(1100,1475),NOTICE,24,SOFT,bold=False)
    page.save(path,compress_level=8)


def posed(outfit,clip,index,side):
    if CACHE:
        path=CACHE/outfit/'film'/clip/f'{index:03}.png'
        if not path.is_file():
            path=CACHE/outfit/'finished'/clip/f'{index:03}.png'
        return rendered(path).resize((side,side),LANCZOS)
    return frame(outfit+'/wave',index%60,side)


@lru_cache(2)
def cover(end=False):
    bg=gingham(W,H,'#bce9dd','#fff3ce',56) if end else gingham(W,H,stripe=56)
    draw=ImageDraw.Draw(bg)
    put(bg,'clouds.svg',1762,(W/2,710))
    draw.ellipse((160,349,920,1109), fill='#fff6e0')
    brand(bg,369,89,262)
    put(bg,'title.svg',946,(540,221 if end else 233))
    if end:
        pill(bg,(540,348),'草莓装   ×   雏菊毛衣',35,fg=MINT,bg=WHITE,pad=38)
    else:
        pill(bg,(540,368),'32 款动态指针  ·  16 种跟随反应',36,fg=BERRY,bg=WHITE,pad=38)
    put(bg,'stage.webp',1272,(540,800))
    scallop(bg,1177,34)
    if end:
        write(bg,(540,1250),'桌面跟随  ·  动态指针  ·  开源工具',38)
        write(bg,(540,1340),NOTICE,25,SOFT,bold=False)
    else:
        write(bg,(540,1250),'草莓装和雏菊毛衣，今天穿哪一套？',40)
        write(bg,(540,1340),'Windows   ·   macOS   ·   Linux',30,SOFT)
    return bg


def hero_frame(t,end):
    bg=cover(end).copy()
    if end:
        # Two separately rendered takes share the cake. Keep their hands clear.
        shadow(bg,(366,830),545,'link',(t-1)%40)
        shadow(bg,(714,830),545,'link',(t-4)%40)
        center(bg,posed('berry','link',(t-1)%40,545),(366,830))
        center(bg,posed('daisy','link',(t-4)%40,545),(714,830))
        put(bg,'cursor.svg',124,(169,519+12*sin(tau*t/60)),8)
    else:
        shadow(bg,(540,749),715,'arrow',t%60)
        center(bg,posed('berry','arrow',t%60,715),(540,749))
        put(bg,'cursor.svg',154,(188,584+11*sin(tau*t/60)),8)
    for j,(x,y,r,c) in enumerate([(93,401,28,WHITE),(295,464,25,'#ffbc38'),(843,605,40,'#ffb331'),
                                   (917,517,24,WHITE),(978,777,27,WHITE),(236,772,29,WHITE)]):
        if end and y>560: continue
        sparkle(bg,x,y,r*(1+.31*sin(tau*t/40+j)),c)
    return bg


PAGES = [
    ('从选择到等待','挥挥手，翻翻书，困了就打个盹。'),
    ('调整与拖放','伸个懒腰，抱稳草莓，再拿出放大镜。'),
    ('指路与输入','转转风车，摇摇小旗，再画几笔。'),
    ('更多小动作','读竖排文字、选单元格，还有画笔和橡皮。'),
]


def top(img, title, subtitle, label):
    d = ImageDraw.Draw(img)
    brand(img,56,61,181)
    pill(img,(916,60),label,25,bg=WHITE,fg=BERRY,pad=26,height=53)
    write(img,(540,153),title,63)
    write(img,(540,230),subtitle,30,SOFT,bold=False)
    sparkle(img,132,165,33,WHITE)
    sparkle(img,935,183,22,'#ffb334')


@lru_cache(4)
def slide(page):
    bg = gingham(W,H,'#beece2','#fff3da',45) if page%2 else gingham(W,H,stripe=45)
    top(bg,*PAGES[page],f'{page*8+1:02}  —  {(page+1)*8:02}  /  32')
    put(bg,'daisy-coat.svg' if page%2 else 'berry-hat.svg',50,(443,60))
    write(bg,(484,58),OUTFITS[WARDROBE[page%2]],28,MINT if page%2 else BERRY,'lm')
    scallop(bg,306,26)
    d = ImageDraw.Draw(bg)
    for i in range(8):
        state = STATES[8*page+i]
        x,y=43+(i%2)*508,327+i//2*249
        d.rounded_rectangle((x,y+5,x+486,y+233),34,fill='#f5e6de')
        d.rounded_rectangle((x,y,x+486,y+228),34,fill=WHITE,outline='#f2dcce',width=2)
        xx=x+334
        write(bg,(xx,y+92),state['name'],40)
        write(bg,(xx,y+151),state['action'],27,SOFT,bold=False)
        d.ellipse((x+446,y+24,x+462,y+40),fill=MINT if state['role'] else MANGO)
    for x,color,label in [(262,MINT,'Windows 系统'),(590,MANGO,'应用扩展')]:
        d.ellipse((x,1351,x+20,1371),fill=color)
        write(bg,(x+37,1359),label,29,anchor='lm')
    return bg


def gallery_frame(t,page):
    bg=slide(page).copy()
    for i in range(8):
        state=STATES[page*8+i]
        x,y=43+(i%2)*508,327+i//2*249
        center(bg,state_image(state,t,197,WARDROBE[page%2]),(x+118,y+115))
    return bg


@lru_cache(1)
def inspect_base():
    bg = gingham(W,H,'#ffd5dc','#ffe8dc',43)
    top(bg,'从网格到成品','网格仅展示部分边线，完整模型可在 Blender 中编辑。','B L E N D E R')
    scallop(bg,306,26)
    return bg


def inspection(t):
    bg=inspect_base().copy()
    keys=['wire','clay','spin']
    d=ImageDraw.Draw(bg)
    index = min(2,t//20)
    angle = round(48*t/60)%48
    for i,label in enumerate(['网格','白模','成品']):
        pill(bg,(350+i*190,371),label,32,PINK if i!=index else WHITE,
             '#ffe5e4' if i!=index else PINK,pad=39)
    shadow(bg,(540,782),698,'spin',angle)
    center(bg,model_image(keys[index],angle,698),(540,782))
    for i,key in enumerate(keys):
        x=270*(i+1)
        d.rounded_rectangle((x-118,1156,x+118,1391),26,outline=PINK if index==i else '#edd7cc',width=4)
        center(bg,model_image(key,angle,218),(x,1271))
    return bg


@lru_cache(1)
def demo_base():
    bg=gingham(W,H,'#ffdde1','#fff1d6',49)
    top(bg,'接住这颗草莓','从张开爪子到抱紧，指针跟着操作切换。','交 互 演 示')
    scallop(bg,306,26)
    d=ImageDraw.Draw(bg)
    d.rounded_rectangle((60,368,1020,1098),60,fill='#fff1d7',outline='#f1d5b5',width=3)
    for y in range(397,1084,34):
        for x in range(94,1002,34):
            d.ellipse((x,y,x+4,y+4),fill='#f9dfc3')
    put(bg,'basket.svg',292,(813,823))
    for x in range(327,597,40):
        d.ellipse((x,809,x+11,820), fill='#dd9869')
    d.line((594,797,612,814,594,831),fill='#dd9869',width=8,joint='curve')
    for i,label in enumerate(['抓取','握紧','放下']):
        write(bg,(265+275*i,1322),label,36)
    return bg


def demo(t):
    bg=demo_base().copy()
    u=min(1,max(0,(t-10)/33))
    f=.5-.5*cos(pi*u)
    x=206+602*f
    y=810-221*sin(pi*u)-43*f
    action=0 if t<10 else 1 if t<44 else 2
    states=[STATES[12],STATES[13],STATES[0]]
    for i,s in enumerate(states):
        if i==action:
            ImageDraw.Draw(bg).rounded_rectangle((165+275*i,1130,365+275*i,1378),31,
                                                  fill='#ffe5e4')
            write(bg,(265+275*i,1322),['抓取','握紧','放下'][i],36,BERRY)
        center(bg,state_image(s,t,134),(265+275*i,1213))
    if t>=44:
        # Place the picked berry behind the rim.
        piece=picture('berry.webp',155)
        piece=piece.crop((0,0,piece.width,101))
        center(bg,piece,(810,749))
        x-=132*(t-44)/16
        y-=150*(t-44)/16
    else:
        put(bg,'berry.webp',204,(x,y),-5+15*sin(pi*u))
    state=states[action]
    size=178
    hx,hy=ANCHOR[state['id']]
    center(bg,state_image(state,t,size),(x+size*(.5-hx/100),y+size*(.5-hy/100)))
    # Two rings sit at the true press and release positions.
    for event, cx, cy in ((10,206,810),(44,808,767)):
        if event <= t < event+8:
            r = 12+9*(t-event)
            d=ImageDraw.Draw(bg,'RGBA')
            d.ellipse((cx-r,cy-r,cx+r,cy+r), outline=(211,42,74,230-30*(t-event)),width=5)
    if t>44:
        for j in range(3):
            sparkle(bg,730+j*69,616-40*sin(j*1.4),17+7*sin(t/3+j),'#eda02f')
    return bg


def still(scene,t):
    if scene in (0,7): return hero_frame(t,scene==7)
    if scene==1:return inspection(t)
    if scene==6:return demo(t)
    return gallery_frame(t,scene-2)


def album(out):
    """Four portrait plates, sized for a phone rather than a desktop."""
    out.mkdir(parents=True,exist_ok=True)
    def save(img,name):
        img.save(out/(name+'.jpg'),quality=97,subsampling=0)

    page=hero_frame(11,False)
    write(page,(540,1402),NOTICE,20,SOFT,bold=False)
    save(page,'01-Cover')
    for part in range(2):
        page=Image.new('RGB',(W,H),MILK)
        paper=gingham(W,263,'#beece2','#fff3da',40) if part else gingham(W,263,stripe=40)
        page.paste(paper,(0,0))
        brand(page,37,44,148)
        pill(page,(907,43),f'{part*16+1:02}  —  {(part+1)*16:02}   /   32',23,fg=BERRY,bg=WHITE)
        put(page,'title.svg',710,(540,112))
        put(page,'berry.webp',129,(94,155),18)
        put(page,'flower.webp',104,(965,154),-14)
        write(page,(540,209),['草莓装   ·   日常选择、调整与拖放','雏菊毛衣   ·   输入、绘图与更多工具'][part],29,COCOA)
        scallop(page,259,23)
        d=ImageDraw.Draw(page)
        for k,s in enumerate(STATES[part*16:part*16+16]):
            x,y=32+257*(k%4),282+260*(k//4)
            d.rounded_rectangle((x,y+4,x+243,y+247),28,fill='#f6e5d9')
            d.rounded_rectangle((x,y,x+243,y+243),28,fill=WHITE,outline='#f4d9cc',width=2)
            put(page,WARDROBE[part]+'/stills/'+s['id']+'.png',184,(x+121.5,y+96))
            mid=x+121
            dot=mid-round(font(30).getlength(s['name'])/2)-10
            d.ellipse((dot,y+202,dot+12,y+214),fill=MINT if s['role'] else MANGO)
            write(page,(mid+11,y+206),s['name'],30)
        for xx,ink,text in [(192,MINT,'17 个系统位置'),(592,MANGO,'15 个应用扩展')]:
            d.ellipse((xx,1345,xx+18,1363),fill=ink)
            write(page,(xx+32,1353),text,29,COCOA,'lm')
        write(page,(540,1405),NOTICE,20,SOFT,bold=False)
        save(page,['02-Collection','03-Tools'][part])
    grid=gingham(W,H,stripe=48)
    top(grid,'从网格到成品','同一套几何结构，从三个角度看细节。','B L E N D E R')
    scallop(grid,313,28)
    d=ImageDraw.Draw(grid)
    for i,(label,key) in enumerate([('网格','wire'),('白模','clay'),('成品','spin')]):
        x=207+333*i
        pill(grid,(x,373),label,32,WHITE,[SOFT,MINT,PINK][i],pad=53)
        for j,angle in enumerate((0,9,20)):
            y=574+j*305
            d.rounded_rectangle((x-155,y-142,x+155,y+144),32,
                                fill=['#ebf0f4','#faf0e5','#ffece6'][i])
            shadow(grid,(x,y-6),274,'spin',angle)
            center(grid,model_image(key,angle,274),(x,y-6))
    write(grid,(540,1362),'网格仅显示部分边线。完整模型与 64 段动作保留在 Blender 文件中。',24,SOFT,bold=False)
    write(grid,(540,1409),NOTICE,20,SOFT,bold=False)
    save(grid,'04-Model')
    # Include a close view of the alternate sweater and flowers.
    alt=gingham(W,H,'#bce9dd','#fff3ce',53)
    top(alt,'雏菊毛衣','红毛衣绣着小雏菊，袖口露出一点薄荷蓝。','F L U R R Y')
    scallop(alt,309,27)
    canvas=ImageDraw.Draw(alt)
    canvas.ellipse((171,339,909,1077),fill='#e1f4e8')
    shadow(alt,(540,737),780,'arrow',4)
    center(alt,posed('daisy','arrow',4,780),(540,737))
    for x,y,r,tone in [(176,513,31,'#ffd371'),(873,633,29,'#64bea2'),(229,960,21,'#f7ae47')]:
        sparkle(alt,x,y,r,tone)
    for i,k in enumerate(('arrow','text','link','grabbing','wait')):
        x=150+i*195
        put(alt,'daisy/stills/'+k+'.png',153,(x,1221))
        write(alt,(x,1323),next(s['action'] for s in STATES if s['id']==k),25,COCOA)
    write(alt,(540,1405),NOTICE,20,SOFT,bold=False)
    save(alt,'05-Daisy')


def proof(path):
    table = Image.new('RGB', (1440, 1440), MILK)
    for i,(scene,t) in enumerate([(0,6),(1,5),(1,24),(1,56),(2,11),(3,17),
                                  (4,23),(5,26),(6,4),(6,18),(6,52),(7,41)]):
        thumbnail = still(scene,t).resize((360,480), LANCZOS)
        table.paste(thumbnail,(360*(i%4),480*(i//4)))
    table.save(path, quality=96, subsampling=0)


def movie(path):
    # Cut on the downbeat. Every gallery shot fits a full loop, including the
    # two longest 60-frame actions. No playback speedup or frame blending.
    with TemporaryDirectory(dir=path.parent) as temp:
        music = Path(temp)/'score.wav'
        score.create(music)
        cmd = ['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo',
               '-pix_fmt','rgb24','-video_size',f'{W}x{H}','-framerate',str(FPS),
               '-i','pipe:0','-i',str(music),'-map','0:v','-map','1:a',
               '-vf','scale=out_color_matrix=bt709,format=yuv420p',
               '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
               '-c:v','libx264','-threads','3','-preset','medium','-crf','16',
               '-g',str(FPS*3),'-c:a','aac','-b:a','160k','-movflags','+faststart',
               '-metadata','title=雪美的草莓指针 · Snowberry','-metadata','comment='+NOTICE,
               str(path)]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
            for scene in range(8):
                print('Shot',scene+1,'/ 8',flush=True)
                for t in range(FPS*3):
                    enc.stdin.write(still(scene,t).tobytes())
            enc.stdin.close()
            if enc.wait():
                raise RuntimeError('FFmpeg failed to write '+str(path))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--media',type=Path,default=MEDIA)
    parser.add_argument('--cache',type=Path,help='directory with berry/ and daisy/ renders')
    parser.add_argument('--poster',action='store_true')
    parser.add_argument('--album',action='store_true')
    parser.add_argument('--movie',action='store_true')
    parser.add_argument('--proof',action='store_true')
    args=parser.parse_args()
    MEDIA=args.media
    CACHE=args.cache
    args.out.mkdir(parents=True,exist_ok=True)
    if not any((args.poster,args.movie,args.proof,args.album)):
        parser.error('Select --poster, --movie, --album or --proof')
    if args.poster:
        poster(args.out/'Snowberry-32.jpg')
        poster(args.out/'Snowberry-Daisy-32.jpg','daisy')
        if args.cache or (MEDIA/'berry/spin.webp').is_file():
            views(args.out/'Snowberry-Views.png')
    if args.album:
        album(args.out/'Snowberry-Album')
    if args.proof:
        proof(args.out/'Storyboard.jpg')
    if args.movie:
        movie(args.out/'Snowberry-Showcase.mp4')
