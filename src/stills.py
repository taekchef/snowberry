"""Render the five 1600 px example poses directly from the released .blend files.

Use the same marker names and zero-based sample numbers as the animation
exporter. The source scenes are never modified. No external images are read.
"""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import subprocess

from PIL import Image

from finish import Denoiser
from theme import ROOT


# Filename stem, costume, animated clip, frame index (web frame number minus one).
STILLS = (
    ('Snowberry-Reading',       'berry', 'text',     10),
    ('Snowberry-Daisy-Reading', 'daisy', 'text',     24),
    ('Snowberry-Tug',           'berry', 'tug',       6),
    ('Snowberry-Daisy-Tug',     'daisy', 'tug',      18),
    ('Snowberry-Daisy-Hug',     'daisy', 'grabbing', 20),
)


def portraits(dist, blender, samples, threads):
    models = {look:dist/('Snowberry'+suffix+'.blend')
              for look,suffix in [('berry',''),('daisy','-Daisy')]}
    for path in models.values():
        if not path.is_file():
            raise FileNotFoundError(f'Missing {path}. Run python make.py model first.')
    with TemporaryDirectory(dir=dist) as path:
        folder = Path(path)
        for name,look,clip,frame in STILLS:
            subprocess.run([
                blender,'-b','--disable-autoexec',models[look],'-t',str(threads),
                '--python-exit-code','1','-P',ROOT/'art/render_saved.py','--',
                '--out',folder/look,'--size','1600','--samples',str(samples),
                '--states',clip,'--frames',str(frame)
            ], check=True)
        clean = Denoiser()
        try:
            for name,look,clip,frame in STILLS:
                with Image.open(folder/look/clip/f'{frame:03}.png') as src:
                    result = clean(src)
                    alpha = result.getchannel('A')
                    if (result.size!=(1600,1600) or alpha.getextrema()!=(0,255)
                        or alpha.tobytes()!=src.getchannel('A').tobytes()):
                        raise ValueError(f'Unexpected size or transparency in {name}')
                    x0,y0,x1,y1 = alpha.getbbox()
                    if min(x0,y0,1600-x1,1600-y1)<1:
                        raise ValueError(f'Clipped silhouette in {name}')
                    result.save(folder/(name+'.png'),compress_level=8)
        finally:
            clean.close()
        for name,look,clip,frame in STILLS:
            file = name+'.png'
            (folder/file).replace(dist/file)
            print(file,look,clip,'frame',frame+1,flush=True)


if __name__=='__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--dist',type=Path,default=ROOT/'dist')
    cli.add_argument('--blender',default=os.getenv('BLENDER','blender'))
    cli.add_argument('--threads',type=int,default=0)
    cli.add_argument('--samples',type=int,default=48)
    args = cli.parse_args()
    if args.threads<0 or args.samples<1:
        cli.error('Use a nonnegative thread count and a positive sample count.')
    portraits(args.dist.resolve(),args.blender,args.samples,args.threads)
