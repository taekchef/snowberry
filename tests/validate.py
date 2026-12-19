"""Independent binary decoder and release integrity checks. No writer imports."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import unpack_from
from zipfile import ZipFile

import numpy as np
from PIL import Image


def check_cur(raw, state, sizes):
    fmt = '<HHH'
    assert unpack_from(fmt,raw) == (0,2,len(sizes)), 'Missing CUR directory'
    offset = 6+16*len(sizes)
    for i, n in enumerate(sizes):
        entry = unpack_from('<BBBBHHII',raw,6+16*i)
        width, height, palette, reserved, x,y,length,start = entry
        assert (width or 256,height or 256,palette,reserved,start) == (n,n,0,0,offset)
        assert 0 <= x < n and 0 <= y < n
        assert [x,y] == state['hotspots'][str(n)], (state['id'],x,y,n)
        dib = unpack_from('<IiiHHIIiiII', raw, start)
        assert dib == (40,n,n*2,1,32,0,n*n*4,0,0,0,0), dib
        pos = start+40
        rows = np.frombuffer(raw, np.uint8, 4*n*n, pos).reshape(n,n,4)
        alpha = rows[:,:,3]
        stride = (n+31)//32*4
        assert length == 40+4*n*n+n*stride
        and_bytes = np.frombuffer(raw,np.uint8,n*stride,pos+4*n*n).reshape(n,stride)
        mask = np.unpackbits(and_bytes,axis=1,bitorder='big')
        assert np.array_equal(mask[:,:n],alpha==0)
        assert not mask[:,n:].any()
        assert .105 < (alpha>128).mean() < .64
        # Every hotspot hits visible artwork. One antialiasing fringe pixel
        # in the outermost row is fine. An opaque cut edge is not.
        assert alpha[n-1-y,x] >= 65, (state['id'],n,'hotspot',x,y,alpha[n-1-y,x])
        assert max(alpha[0].max(), alpha[-1].max(), alpha[:,0].max(),
                   alpha[:,-1].max()) < 255, (state['id'], n, 'cut at border')
        offset += length
    assert offset == len(raw)


def chunks(data):
    start = 0
    while start+8 <= len(data):
        key, size = unpack_from('<4sI',data,start)
        start += 8
        assert start+size <= len(data), 'Truncated chunk'
        yield key, data[start:start+size]
        start += size+(size&1)
    assert start == len(data)


def check_animation(path, state, sizes, still, fps, *, stationary=False):
    file = path.read_bytes()
    assert file[:4] == b'RIFF' and file[8:12] == b'ACON'
    assert unpack_from('<I', file,4)[0] == len(file)-8
    blocks = dict(chunks(memoryview(file)[12:]))
    n = state['frames']
    assert 60%fps == 0
    assert unpack_from('<9I',blocks[b'anih']) == (36,n,n,0,0,0,0,60//fps,1)
    assert unpack_from(f'<{n}I',blocks[b'rate']) == (60//fps,)*n
    assert blocks[b'LIST'][:4] == b'fram'
    frames = list(chunks(blocks[b'LIST'][4:]))
    assert len(frames) == n
    assert still.read_bytes() == frames[0][1]
    checksums = set()
    for i, (key, data) in enumerate(frames):
        assert key == b'icon'
        check_cur(data,state,sizes)
        checksums.add(sha256(data).digest())
    if stationary:
        assert len(checksums)==1 and n==2, (path.name,'stationary tool')
    else:
        assert len(checksums) >= n*.90, (path.name,'duplicate animation')
    return n


def check_scripts(folder, states):
    order = 'Arrow Help AppStarting Wait Crosshair IBeam NWPen No SizeNS SizeWE SizeNWSE SizeNESW SizeAll UpArrow Hand Pin Person'.split()
    expected = [next(s['id'] for s in states if s['role']==role) for role in order]
    assert len([s for s in states if s['role']]) == 17
    for name in ['Install.cmd','Uninstall.cmd']:
        raw = (folder/name).read_bytes()
        assert raw.startswith(b'@echo off\r\n')
        assert b'\n' not in raw.replace(b'\r\n',b'')
        cmd = raw.decode('utf-8')
        assert '@FILES@' not in cmd and 'HKLM' not in cmd.upper()
        assert r'HKCU\Control Panel\Cursors' in cmd
        assert ' '.join(expected) in cmd
        if name.startswith('Install'):
            schemes = re.findall(r' /d "([^"]+)" /f',cmd)
            assert len(schemes) == 2
            for scheme, sub, ext in zip(schemes,['animated','static'],['ani','cur']):
                assert scheme.split(',') == [f'%dest%\\{sub}\\{k}.{ext}' for k in expected]
    checked = {}
    for line in (folder/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
        digest, filename = line.split('  ',1)
        assert sha256((folder/filename).read_bytes()).hexdigest() == digest
        checked[filename] = digest
    assert len(checked) == len(states)*2+5


def check_site(folder, catalog, outfit=''):
    media=folder/'media'/outfit
    js = (media/'data.js').read_text(encoding='utf-8')
    data = json.loads(js.split(' = ',1)[1].rstrip(';\n'))
    assert data['fps']==catalog['fps'] and data['sizes']==catalog['sizes']
    assert [{k:v for k,v in s.items() if k!='still'} for s in data['states']]==catalog['states']
    for script in ['index.html','app.js','style.css','title.svg','mark.svg','logo.svg','basket.svg','clouds.svg']:
        assert (folder/script).stat().st_size
    checks = [(media/'wave.webp',data['hero'],data['states'][0]['frames']),
              (media/'spin.webp',data['hero'],data['turn']),
              (media/'clay.webp',data['hero'],data['turn']),
              (media/'wire.webp',data['hero'],data['turn'])]
    for state in data['states']:
        checks.append((media/'clips'/(state['id']+'.webp'),data['card'],state['frames']))
        with Image.open(media/'stills'/(state['id']+'.png')) as im:
            assert im.size == (data['card'],data['card'])
            im.verify()
    for path, n, count in checks:
        with Image.open(path) as im:
            columns = data['columns']
            assert im.size == (n*columns,n*((count+columns-1)//columns))
            a = im.getchannel('A')
            for j in range(count):
                x,y = j%columns*n,j//columns*n
                assert a.crop((x,y,x+n,y+n)).getbbox(), (path, j)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('windows',type=Path)
    p.add_argument('--site',type=Path)
    p.add_argument('--outfit',default='')
    p.add_argument('--archive',type=Path)
    p.add_argument('--partial',action='store_true')
    args = p.parse_args()
    folder = args.windows
    info = json.loads((folder/'catalog.json').read_text(encoding='utf-8'))
    states = info['states']
    mixed=info.get('layout')=='windows-17'
    pointer=info.get('variant')=='pointer'
    if pointer:
        assert 'anchors' not in info, 'paired layout anchors leaked into the standalone tools'
    assert len(states)==len({s['id'] for s in states})==(17 if mixed else 32)
    if mixed:
        assert all(s['role'] for s in states)
    total, finished = 0, 0
    for s in states:
        k = s['id']
        path = folder/'animated'/(k+'.ani')
        if not path.exists() and args.partial:
            continue
        stationary=pointer and k not in {'wait','progress'}
        total += check_animation(path,s,info['sizes'],folder/'static'/(k+'.cur'),info['fps'],
                                 stationary=stationary)
        finished += 1
    print(f'OK: {finished} ANI + {finished} CUR, {total} animation frames, {total*len(info["sizes"])} DIBs')
    if not args.partial:
        if not mixed: assert total == (100 if pointer else 1360)
        check_scripts(folder,states)
        print('OK: scheme order, local paths and SHA-256 list')
    if args.archive:
        with ZipFile(args.archive) as package:
            assert package.testzip() is None
            expected = {p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file()}
            assert expected == {name.split('/',1)[1] for name in package.namelist()}
            for file in package.namelist():
                assert package.read(file)==(folder/file.split('/',1)[1]).read_bytes()
        print('OK: Windows ZIP content matches build folder')
    if args.site:
        check_site(args.site,info,args.outfit)
        print('OK: browser index, full action and turntable sheets')


if __name__=='__main__':
    main()
