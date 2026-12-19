"""Compare Win32 drawing to the decoded payload over two opaque backgrounds.

Compile tests/gdi_frames.c as a Windows binary. This test exercises every
explicit resolution and every frame. --proof writes an optional lossless APNG
using unscaled pixels read directly from the private device context.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile

import numpy as np
from validate import chunks

PAPER=('fffbf4','322d40')
SIZES=(32,48,64,96)
# Font and artwork dependencies are needed only for the optional contact sheet.
ROWS=(('berry','arrow','正常选择',11),('daisy','link','链接选择',17),
      ('berry','grabbing','握紧',6),('daisy','wait','等待',18))


def decode(raw,n):
    reserved,kind,count=struct.unpack_from('<HHH',raw)
    assert not reserved and kind==2
    for k in range(count):
        width,height,_,_,x,y,size,start=struct.unpack_from('<4BHHII',raw,6+16*k)
        if width==n and height==n:
            assert struct.unpack_from('<IiiHH',raw,start)==(40,n,2*n,1,32)
            assert size>=40+4*n*n and start+size<=len(raw)
            bitmap=np.frombuffer(raw,dtype='u1',count=n*n*4,offset=start+40).reshape(n,n,4)
            return bitmap[::-1],(x,y)
    raise ValueError('Missing cursor resolution')


def frames(path):
    raw=memoryview(path.read_bytes())
    if path.suffix=='.cur':
        return [raw]
    assert raw[:4]==b'RIFF' and raw[8:12]==b'ACON'
    data=dict(chunks(raw[12:]))[b'LIST']
    assert data[:4]==b'fram'
    items=list(chunks(data[4:]))
    assert all(tag==b'icon' for tag,_ in items)
    return [item for _,item in items]


def measure(stream,folder,proof,outfit,states):
    colors=np.asarray([list(bytes.fromhex(c))[::-1] for c in PAPER],dtype='i4')[:,None,None,:]
    groups=defaultdict(lambda:[0,0,0,0])
    kept={(role,n) for suit,role,*_ in ROWS if suit==outfit for n in SIZES}
    for state in states:
        key=state['id']
        for directory,ext in [('animated','ani'),('static','cur')]:
            sources=frames(folder/directory/(key+'.'+ext))
            for n in SIZES:
                magic,count,side,x,y=struct.unpack('<5I',stream.read(20))
                assert (magic,count,side)==(0x31494447,len(sources),n)
                assert [x,y]==state['hotspots'][str(n)],(key,n,x,y)
                result=stream.read(n*n*8*count)
                rgb=np.frombuffer(result,np.uint8).reshape(count,2,n,n,4)[...,:3]
                if proof is not None and ext=='ani' and (key,n) in kept:
                    proof[outfit,key,n]=rgb[...,::-1].copy()
                decoded=[decode(src,n) for src in sources]
                assert all(point==(x,y) for _,point in decoded)
                bgra=np.asarray([pixels for pixels,_ in decoded],dtype='i4')[:,None]
                alpha=bgra[...,3:]
                ref=(bgra[...,:3]*alpha+colors*(255-alpha)+127)//255
                delta=np.abs(ref-rgb)
                maxdiff=int(delta.max())
                # Source-over integer rounding can differ by one in both
                # the premultiplication and destination terms.
                assert maxdiff<=2,(ext,key,n,maxdiff,np.unravel_index(delta.argmax(),delta.shape))
                info=groups[ext]
                info[0]+=2*count
                info[1]=max(info[1],maxdiff)
                info[2]+=int(delta.sum())
                info[3]+=delta.size
    assert not stream.read(1)
    for kind,(draws,peak,total,samples) in groups.items():
        print(f'{outfit} {kind}: {draws:,} drawings, {samples//3:,} pixels, '
              f'peak difference {peak}/255, mean {total/samples:.5f}/255',flush=True)


def check(folder,command,proof=None,selection=None):
    catalog=json.loads((folder/'catalog.json').read_text('utf-8'))
    assert list(SIZES)==catalog['sizes']
    states=[s for s in catalog['states'] if not selection or s['id'] in selection]
    assert states and (not selection or {s['id'] for s in states}==set(selection))
    lines=[]
    for state in states:
        key=state['id']
        assert re.fullmatch('[a-z][a-z-]*',key)
        for directory,ext,count in [('animated','ani',state['frames']),('static','cur',1)]:
            for side in SIZES:
                lines.append(f"{directory}/{key}.{ext} {count} {side} {PAPER[0]} {PAPER[1]}\n")
    with tempfile.TemporaryFile() as out:
        subprocess.run(command,input=''.join(lines).encode('ascii'),cwd=folder,stdout=out,check=True)
        out.seek(0)
        measure(out,folder,proof,folder.parent.name,states)


def contact_sheet(proof,path,compatibility):
    from PIL import Image,ImageDraw
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
    import showcase as art
    pic=art.gingham(1000,640,'#ffdfda','#ffedd7',34)
    draw=ImageDraw.Draw(pic)
    art.brand(pic,31,44,143)
    art.write(pic,(500,43),'四档原尺寸动态指针',31)
    art.pill(pic,(884,43),'20 帧 / 秒',18,fg=art.BERRY,bg=art.WHITE)
    draw.rounded_rectangle((18,86,981,574),26,fill='#fffefb')
    centers=(197,612)
    for j,paper in enumerate(PAPER):
        start=centers[j]-50
        draw.rounded_rectangle((start,96,start+408,564),22,fill='#'+paper,outline='#f6e4d9' if not j else None)
        ink=(art.SOFT,'#ffeadd')[j]
        for i,n in enumerate(SIZES):
            art.write(pic,(centers[j]+102*i,122),f'{n} px',16,ink)
        for line in range(4):
            y=146+104*line
            draw.line((start+13,y,start+395,y),fill=('#f4e5d9','#534a60')[j])
    slots=[]
    for row,(suit,role,title,offset) in enumerate(ROWS):
        y=198+104*row
        art.write(pic,(83,y-12),title,17)
        art.pill(pic,(83,y+17),art.OUTFITS[suit],13,fg=art.MINT if suit=='daisy' else art.BERRY,
                 bg='#e3f6ec' if suit=='daisy' else '#ffe9ec',pad=11,height=24)
        for i,n in enumerate(SIZES):
            actual=proof[suit,role,n]
            assert 120%len(actual)==0
            for j,cx in enumerate(centers):
                slots.append((actual[:,j],offset,cx+102*i-n//2,y-n//2))
    platform='Wine 兼容层' if compatibility else 'Windows'
    art.write(pic,(32,605),f'{platform}  ·  Win32 DrawIconEx  ·  直接读取 ANI',16,art.COCOA,'lm')
    art.write(pic,(968,605),'请以 100% 查看原像素',16,art.COCOA,'rm')
    # The first frame contains all labels. Delta frames redraw only changed
    # opaque pixels (including the background revealed by moving artwork).
    # Keep the sequence reusable: Pillow may scan it to choose the PNG mode.
    def snapshot(i):
        frame=pic.convert('RGBA') if i==0 else Image.new('RGBA',pic.size)
        for seq,offset,x,y in slots:
            rgb=seq[(i+offset)%len(seq)]
            tile=Image.fromarray(rgb)
            if i:
                previous=seq[(i+offset-1)%len(seq)]
                mask=np.any(rgb!=previous,axis=2)
                box=Image.fromarray(mask)
                frame.paste(tile,(x,y),box)
            else:
                frame.paste(tile,(x,y))
        return frame
    path.parent.mkdir(parents=True,exist_ok=True)
    snapshot(0).save(path,format='PNG',save_all=True,append_images=[snapshot(i) for i in range(1,120)],
                     duration=50,loop=0,disposal=0,blend=[0]+[1]*119,compress_level=5)
    with Image.open(path) as im:
        assert im.n_frames==120 and im.info['loop']==0
        for k in range(120):
            im.seek(k)
            assert im.info['duration']==50
            readback=np.asarray(im.convert('RGB'))
            for seq,offset,x,y in slots:
                square=seq[(k+offset)%len(seq)]
                assert np.array_equal(square,readback[y:y+len(square),x:x+len(square)])
    print('OK: lossless proof, 120 frames, 3,840 exact Win32 bitmap copies.',flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('exe',type=Path)
    cli.add_argument('folders',type=Path,nargs='+')
    cli.add_argument('--wine',help='Path to Wine on Linux')
    cli.add_argument('--states',nargs='+')
    cli.add_argument('--proof',type=Path,help='Optional APNG for the standard berry/windows and daisy/windows layouts')
    args=cli.parse_args()
    if sys.platform!='win32' and not args.wine:
        cli.error('Use --wine for compatibility testing on Unix')
    command=([args.wine] if args.wine else [])+[str(args.exe.resolve())]
    proof={} if args.proof else None
    for folder in args.folders:
        check(folder,command,proof,args.states)
    if args.proof:
        contact_sheet(proof,args.proof,bool(args.wine))
