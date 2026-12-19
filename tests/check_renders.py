"""Check the actual rendered silhouettes and motion, including the loop seam."""
from pathlib import Path
import sys
import json
import numpy as np
from PIL import Image

STATES=json.loads((Path(__file__).resolve().parents[1]/'art/states.json').read_text(encoding='utf-8'))
REACTIONS=json.loads((Path(__file__).resolve().parents[1]/'art/reactions.json').read_text(encoding='utf-8'))


def check(root, mode='finished'):
    total=0
    edges=[]
    cases=REACTIONS if mode=='reactions' else STATES
    if mode=='finished':
        cases=cases+[dict(id=k,frames=48) for k in ('spin','clay','wire')]
    for state in cases:
        name=state['id']
        count=state['frames']
        small=[]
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
                small.append(np.asarray(frame.convert('RGBa').resize((72,72),Image.Resampling.BOX),np.float32))
            total+=1
        assert len(sizes)==1,name
        seq=np.array(small)
        diff=np.mean(np.abs(seq-np.roll(seq,1,axis=0)),axis=(1,2,3))
        print(f'{name:16} margin {100*border:5.2f}%  mean change {diff.mean():5.2f} '
              f'seam {diff[0]:5.2f} peak {diff.max():5.2f}',flush=True)
        assert diff.mean()>.03,name
        # A few pixels around the raw subject leave room for the companion
        # window's thin contrast stroke. Test the human-visible frames too.
        if not border or (mode=='reactions' and border*frame.width<4): edges.append(name)
        if state.get('loop',True):
            assert diff[0]<max(1.2,3.0*diff[1:].max()),name
    assert not edges,edges
    print('OK:',total,'square transparent frames, no clipped silhouettes.')


if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser()
    cli.add_argument('folder', type=Path)
    cli.add_argument('--mode',choices=('finished','small','reactions'),default='finished')
    opts=cli.parse_args()
    check(opts.folder,opts.mode)
