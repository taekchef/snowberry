"""Check the actual rendered silhouettes and motion, including the loop seam."""
from pathlib import Path
import sys
import json
import numpy as np
from PIL import Image

STATES=json.loads((Path(__file__).resolve().parents[1]/'art/states.json').read_text(encoding='utf-8'))
REACTIONS=json.loads((Path(__file__).resolve().parents[1]/'art/reactions.json').read_text(encoding='utf-8'))


def check_swing(centers):
    """Maximum lateral displacement caused by mirroring a hanging pose."""
    x=np.array(centers)
    assert len(x)%2==0, 'Each hanging pose needs a matching opposite phase'
    direct=np.abs(x+x)
    matched=np.abs(x+np.roll(x,len(x)//2))
    # Input may arrive on the tick when the next source frame is due.
    advancing=np.abs(x+np.roll(x,len(x)//2-1))
    print(f'Turn at 64 px: largest centroid jump {direct.max():.2f} px direct, '
          f'{matched.max():.2f} px matched, {advancing.max():.2f} px with a step')
    assert matched.max()<2 and advancing.max()<3, 'Discontinuous suspended turn'


def check(root, mode='finished'):
    total=0
    edges=[]
    cases=REACTIONS if mode=='reactions' else STATES
    if mode=='finished':
        cases=cases+[dict(id=k,frames=48) for k in ('spin','clay','wire')]
    if mode=='webgl':
        cases=cases+[dict(id='spin',frames=48)]
    for state in cases:
        name=state['id']
        count=state['frames']
        small=[]
        centers=[]
        border=1
        sizes=set()
        for i in range(count):
            path=root/name/f'{i:03}.png'
            with Image.open(path) as frame:
                sizes.add(frame.size)
                assert frame.width==frame.height and frame.mode=='RGBA',path
                alpha=frame.getchannel('A')
                left,top,r,b=alpha.getbbox()
                margin=min(left,top,frame.width-r,frame.height-b)/frame.width
                border=min(border,margin)
                assert alpha.getextrema()==(0,255)
                if name=='tug':
                    # Project the alpha-weighted silhouette onto a 64 px
                    # canvas, relative to the vertical axis of reflection.
                    weights=np.asarray(alpha).sum(axis=0)
                    x=np.average(np.arange(frame.width)+.5,weights=weights)
                    centers.append(64*(x/frame.width-.5))
                small.append(np.asarray(frame.convert('RGBa').resize((72,72),Image.Resampling.BOX),np.float32))
            total+=1
        assert len(sizes)==1,name
        if centers: check_swing(centers)
        seq=np.array(small)
        diff=np.mean(np.abs(seq-np.roll(seq,1,axis=0)),axis=(1,2,3))
        print(f'{name:16} margin {100*border:5.2f}%  mean change {diff.mean():5.2f} '
              f'seam {diff[0]:5.2f} peak {diff.max():5.2f}',flush=True)
        assert diff.mean()>.03,name
        # A few pixels around the raw subject leave room for the companion
        # window's thin contrast stroke. Test the human-visible frames too.
        if not border or (mode in ('reactions','webgl') and border*frame.width<4): edges.append(name)
        if state.get('loop',True):
            assert diff[0]<max(1.2,3.0*diff[1:].max()),name
    assert not edges,edges
    print('OK:',total,'square transparent frames, no clipped silhouettes.')


if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser()
    cli.add_argument('folder', type=Path)
    cli.add_argument('--mode',choices=('finished','small','reactions','webgl'),default='finished')
    opts=cli.parse_args()
    check(opts.folder,opts.mode)
