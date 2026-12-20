"""Motion and expression references from the same renders used for the cursors."""
from argparse import ArgumentParser
from functools import lru_cache
from pathlib import Path
import json

from PIL import Image, ImageDraw, ImageOps

from theme import ROOT, FPS
from compose import shrink
from showcase import brand, center, gingham, shadow, write, MINT, BERRY, COCOA

DURATION=144
TAKES={s['id']:s['frames'] for s in json.loads((ROOT/'art/reactions.json').read_text('utf-8'))}
SHOTS=(
    ('walk',   'daisy',  2,'慢慢走',  '#ffedd2'),
    ('run',    'berry',  5,'加速跑',  '#e2f4eb'),
    ('tug',    'daisy',  6,'拖动踢腿','#ece6fd'),
    ('land',   'berry',  4,'松手落地','#ffe7e1'),
    ('rise',   'berry',  4,'仰头踮脚','#e5f1fb'),
    ('dive',   'daisy',  9,'低头探路','#ffefd9'),
    ('climb',  'berry',  5,'斜上扑腾','#e3f3df'),
    ('glide',  'daisy', 10,'斜下滑翔','#fce4ee'),
    ('brake',  'daisy', 31,'急停刹车','#f6e8fa'),
    ('joy',    'berry',  9,'单击送心','#ffebeb'),
    ('shy',    'daisy', 14,'双击害羞','#e4f2f9'),
    ('dance',  'berry', 18,'三击跳舞','#ffe9e1'),
    ('curious','berry', 11,'追蝴蝶',  '#e7f3dc'),
    ('inspect','daisy', 20,'闻花香',  '#ffedc5'),
    ('sing',   'berry', 36,'哼小曲',  '#ffebf2'),
    ('nap',    'daisy',  8,'打盹',    '#eceafc'),
)

# Zero-based positions in the 20 fps system cursor loops. Each comes from the
# same transparent frames as the preview, with no extra lights or camera edits.
EXPRESSIONS=(
    ('daisy','arrow',11,       '眨眨眼，打个招呼'),
    ('berry','text',22,        '翻开自然图鉴'),
    ('daisy','help',22,        '歪头想一想'),
    ('berry','no-drop',17,     '吓了一跳'),
    ('daisy','unavailable',36, '有点委屈'),
    ('berry','col',4,          '用力往外推'),
    ('daisy','wait',22,        '困得直点头'),
    ('berry','link',17,        '红着脸送心'),
    ('daisy','grabbing',16,    '抱紧小草莓'),
)


def expressions(cache, dest):
    page=gingham(1200,1312,'#ffc3cd','#ffdfc6',36)
    draw=ImageDraw.Draw(page)
    draw.rounded_rectangle((14,14,1185,1297),48,outline='white',width=4,fill='#fffcf4')
    brand(page,68,76,198)
    write(page,(1132,75),'雪美的表情与道具',34,COCOA,'rm')
    for x in range(372,816,18):
        draw.ellipse((x,73,x+5,78),fill='#f5cab6')
    for n,(outfit,clip,i,title) in enumerate(EXPRESSIONS):
        x,y=232+(n%3)*368,287+(n//3)*384
        with Image.open(cache/outfit/'finished'/clip/f'{i:03}.png') as src:
            img=shrink(src,320)
        shadow(page,(x,y),img.width,clip,i)
        center(page,img,(x,y))
        write(page,(x,y+180),title,27,BERRY if outfit=='berry' else MINT)
    dest.parent.mkdir(exist_ok=True,parents=True)
    page.save(dest,optimize=True)


def sample(clip,t):
    # Close all sixteen loops on a common beat. One-shot gestures get a quiet
    # tail, and skidding has a two-stride lead-in to show the shift in weight.
    if clip=='brake':
        i=t%48
        return ('run',i%14) if i<28 else ('brake',min(13,i-28))
    count=TAKES[clip]
    if clip in ('walk','run'):
        cycles=round(DURATION/count)
        return clip,round(t*cycles*count/DURATION)%count
    repeat={'shy':48,'joy':36,'inspect':72,'sing':72,'land':36}.get(clip,count)
    return clip,min(t%repeat,count-1)


def card():
    page=gingham(976,1032,'#ffc3cd','#ffdfc6',28)
    d=ImageDraw.Draw(page)
    d.rounded_rectangle((11,11,964,1020),38,outline='white',width=3,fill='#fffcf4')
    brand(page,55,61,165)
    write(page,(921,59),'雪美的跟随动作',29,COCOA,'rm')
    for pos in range(299,682,15):
        d.ellipse((pos,59,pos+4,63),fill='#f5cab6')
    for i,(_,outfit,_,label,tone) in enumerate(SHOTS):
        x,y=157+i%4*221,185+i//4*225
        d.ellipse((x-79,y-49,x+79,y+75),fill=tone)
        write(page,(x,y+101),label,22,BERRY if outfit=='berry' else MINT)
    return page


def render(cache, dest):
    background=card()
    mirrored=('walk','run','brake','climb','glide')

    @lru_cache(None)
    def sprite(outfit,key,index):
        with Image.open(cache/outfit/'reactions'/key/f'{index:03}.png') as frame:
            img=shrink(frame,166)
        if key in mirrored:
            img=ImageOps.mirror(img)
        return img

    def draw(t):
        page=background.copy()
        for i,(key,outfit,offset,label,tone) in enumerate(SHOTS):
            segment,index=sample(key,t+offset)
            img=sprite(outfit,segment,index)
            xy=(157+i%4*221,173+i//4*225)
            shadow(page,xy,img.width,segment,index,segment in mirrored)
            center(page,img,xy)
        return page

    dest.parent.mkdir(exist_ok=True,parents=True)
    assert set(TAKES)=={shot[0] for shot in SHOTS}
    first=draw(0)
    first.save(dest.with_suffix('.png'),optimize=True)
    first.save(dest,format='WEBP',save_all=True,duration=1000//FPS,loop=0,method=4,
               quality=89,append_images=[draw(t) for t in range(1,DURATION)])
    with Image.open(dest) as test:
        assert test.n_frames==DURATION and test.info['loop']==0
        for t in range(DURATION):
            test.seek(t)
            test.load()
            assert test.info['duration']==1000//FPS
    print(dest.name,DURATION,'frames at',FPS,'fps,',dest.stat().st_size,'bytes')


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--cache',type=Path,default=ROOT/'build')
    parser.add_argument('--out',type=Path,default=ROOT/'dist/Snowberry-Reactions.webp')
    parser.add_argument('--expressions',type=Path,help='also save a still sheet of system cursor expressions')
    args=parser.parse_args()
    render(args.cache,args.out)
    if args.expressions:
        expressions(args.cache,args.expressions)
