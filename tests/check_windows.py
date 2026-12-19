"""Feed all sizes and frames to the optional read-only user32 test program."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys


def probe(folder, executable, wine=None, partial=False):
    info=json.loads((folder/'catalog.json').read_text(encoding='utf-8'))
    requests={}
    for s in info['states']:
        assert re.fullmatch('[a-z][a-z-]*',s['id'])
        for directory,ext,n in [('animated','ani',s['frames']),('static','cur',1)]:
            filename=f"{directory}/{s['id']}.{ext}"
            if partial and not (folder/filename).is_file():
                continue
            for size in [0]+info['sizes']:
                requests[(filename,size)]=(n,s['hotspots'])
    assert requests
    lines=''.join(f'{name} {n} {side}\n' for (name,side),(n,_) in requests.items())
    cmd=([wine] if wine else [])+[str(executable.resolve())]
    response=subprocess.run(cmd,cwd=folder,input=lines,stdout=subprocess.PIPE,
                            text=True,encoding='ascii',check=True)
    total=0
    count=len(requests)
    for line in response.stdout.splitlines():
        name,frames,target,edge,hotx,hoty,changes=line.split()
        frames,target,edge,hotx,hoty,changes=map(int,(frames,target,edge,hotx,hoty,changes))
        expected,points=requests.pop((name,target))
        assert expected==frames,(name,line)
        assert not target or edge==target,(name,line)
        if str(edge) in points:
            x,y=points[str(edge)]
            assert abs(x-hotx)<=1 and abs(y-hoty)<=1,(line,points)
        stationary=(info.get('variant')=='pointer' and
                    Path(name).stem not in {'wait','progress'})
        if frames==1 or stationary:
            assert changes==0,('unexpected motion in still tool',line)
        else:
            assert changes>0,('animation did not advance',line)
        total+=frames
    assert not requests,list(requests)[:4]
    print('OK:',folder.name,count,'cursor loads,',total,'DrawIconEx calls. Defaults and explicit sizes checked.')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('exe',type=Path)
    cli.add_argument('folder',nargs='+',type=Path)
    cli.add_argument('--wine',help='Wine executable for a compatibility check on Unix')
    cli.add_argument('--partial',action='store_true')
    args=cli.parse_args()
    if sys.platform!='win32' and not args.wine:
        cli.error('Run the compiled probe on Windows or supply --wine')
    for path in args.folder:
        probe(path.resolve(),args.exe,args.wine,args.partial)
