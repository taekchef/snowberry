"""Optional Linux-only integration test in a disposable Wine prefix.

Only local, regenerated templates execute. The test substitutes a known
answer to choice.exe, suppresses pause and replaces the control panel launch.
It never opens a user's Wine prefix or changes desktop cursor settings.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory, TemporaryFile
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from package_windows import templates


def match_scripts(folder):
    text=(folder/'Install.cmd').read_text(encoding='utf-8')
    key=re.search(r'set "dest=%LOCALAPPDATA%\\Snowberry\\([A-Za-z][A-Za-z0-9_-]{0,23})-v2"',text)
    label=re.search(r'^title Snowberry - (.+)指针$',text,re.M)
    if not key or not label:
        raise ValueError('Not an installation package from this project')
    key=key[1]
    scripts=templates(key,label[1],'')
    for name in ('Install.cmd','Uninstall.cmd'):
        if (folder/name).read_text(encoding='utf-8')!=scripts[name]:
            raise ValueError('The local template does not match '+name)
    return key,scripts


def run_probe(prefix,env,source,index,loader):
    key,scripts=match_scripts(source)
    drive=prefix/'drive_c'
    folder=drive/f'Download package {index}'
    folder.mkdir()
    saved=rf'C:\Trial data {index}\Local'
    dest=drive/f'Trial data {index}'/'Local'/'Snowberry'/(key+'-v2')
    root=r'HKCU\Control Panel\Cursors'
    schemes=root+r'\Schemes'

    def cmd(command,*params,rc=0):
        with TemporaryFile() as out:
            cp=subprocess.run([loader,rf'C:\windows\system32\{command}.exe',*params],env=env,cwd=folder,
                              stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,timeout=75)
            out.seek(0)
            log=out.read().decode('utf-8',errors='replace')
        if (rc is not None and cp.returncode!=rc) or cp.returncode not in (0,1,2):
            raise RuntimeError((command,params,cp.returncode,log[-1300:]))
        return log,cp.returncode

    def check(script,answer='Y',expect=0,path=saved):
        text=scripts[script+'.cmd']
        text=text.replace('chcp 65001 >nul\n',f'chcp 65001 >nul\nset "LOCALAPPDATA={path}"\n')
        patched=[]
        for line in text.splitlines():
            if line.startswith(r'"%SystemRoot%\System32\choice.exe" /c YN '):
                code=1 if answer=='Y' else 2
                line=rf'"%SystemRoot%\System32\cmd.exe" /d /c exit {code}'
            elif line=='pause' or line.startswith('start "" '):
                continue
            patched.append(line)
        (folder/(script+'.cmd')).write_bytes(('\r\n'.join(patched)+'\r\n').encode('utf-8'))
        cmd('cmd','/d','/c',script+'.cmd',rc=expect)

    def scheme(role,exists=True):
        log,code=cmd('reg','query',schemes,'/v',f'Snowberry - {key} ({role})',rc=None)
        assert (code==0)==exists,(role,log)
        if exists:
            return log.split('REG_SZ')[-1].strip().split(',')

    untouched=rf'C:\keep\{key}.cur'
    cmd('reg','add',root,'/v','Arrow','/t','REG_SZ','/d',untouched,'/f')
    check('Install',expect=1)  # Missing inputs.
    assert not dest.exists()
    cfg=json.loads((source/'catalog.json').read_text(encoding='utf-8'))
    order='Arrow Help AppStarting Wait Crosshair IBeam NWPen No SizeNS SizeWE SizeNWSE SizeNESW SizeAll UpArrow Hand Pin Person'.split()
    files=[next(s['id'] for s in cfg['states'] if s['role']==name) for name in order]
    assert len(set(files))==17 and all(re.fullmatch('[a-z][a-z-]*',f) for f in files)
    kinds=[('Animated','animated','ani'),('Still','static','cur')]
    for role,sub,ext in kinds:
        (folder/sub).mkdir()
        for stem in files:
            name=f'{stem}.{ext}'
            shutil.copyfile(source/sub/name,folder/sub/name)
    check('Install','N')
    scheme('Animated',False)
    assert not dest.exists()
    check('Install',expect=1,path=saved+',other')
    check('Install',expect=1,path=saved+'\\'+'t'*176)
    check('Install')
    assert dest.is_dir()
    assert (dest/'Snowberry-v2.txt').read_text().strip()=='Snowberry '+key
    for role,sub,ext in kinds:
        paths=scheme(role)
        assert len(paths)==17
        assert len(list((dest/sub).iterdir()))==17
        for path,stem in zip(paths,files):
            name=f'{stem}.{ext}'
            assert path==rf'{saved}\Snowberry\{key}-v2\{sub}\{name}',path
            assert sha256((dest/sub/name).read_bytes()).digest()==sha256((source/sub/name).read_bytes()).digest()
    assert untouched in cmd('reg','query',root,'/v','Arrow')[0]
    check('Install')  # Reinstall the same build.
    check('Uninstall','N')
    assert (dest/'animated/arrow.ani').exists()
    cmd('reg','add',root,'/v','Arrow','/t','REG_SZ','/d',scheme('Animated')[0],'/f')
    check('Uninstall',expect=2)  # Do not remove an active scheme.
    scheme('Animated')
    cmd('reg','add',root,'/v','Arrow','/t','REG_SZ','/d',untouched,'/f')
    (dest/'keep.txt').write_bytes(b'keep')
    check('Uninstall')
    scheme('Animated',False)
    scheme('Still',False)
    assert [p.name for p in dest.iterdir()]==['keep.txt']
    check('Install',expect=1)  # Do not overwrite a directory without our marker.
    assert (dest/'keep.txt').read_bytes()==b'keep'
    assert untouched in cmd('reg','query',root,'/v','Arrow')[0]
    print('OK:',key,'17 pairs, path checks, cancel, install, reinstall, guard and removal.',flush=True)


def main():
    if sys.platform!='linux' or not __debug__:
        raise SystemExit('Requires Linux with Wine and Python assertions enabled.')
    p=ArgumentParser(description=__doc__)
    p.add_argument('folders',type=Path,nargs='+')
    p.add_argument('--wine',default=os.getenv('WINELOADER') or shutil.which('wine64') or shutil.which('wine'))
    p.add_argument('--server',default=os.getenv('WINESERVER') or shutil.which('wineserver'))
    p.add_argument('--zlib',type=Path,help='For portable Wine builds missing zlib1.dll')
    args=p.parse_args()
    if not args.wine or not args.server:
        p.error('Provide a 64-bit Wine loader and its wineserver')
    if not os.getenv('DISPLAY'):
        p.error('Run under xvfb-run -a')
    with TemporaryDirectory(prefix='cursor-integration-') as scratch:
        prefix=Path(scratch).resolve()/'sandbox'
        prefix.mkdir(mode=0o700)
        home=prefix.parent/'home'
        home.mkdir()
        env=dict(os.environ,HOME=str(home),WINEPREFIX=str(prefix),WINEDEBUG='-all',WINEARCH='win64',
                 WINEDLLOVERRIDES='winemenubuilder.exe,mshtml,mscoree=;zlib1=n,b')
        if args.zlib:
            lib=prefix/'drive_c/windows/system32/zlib1.dll'
            lib.parent.mkdir(parents=True)
            shutil.copyfile(args.zlib,lib)
        try:
            subprocess.run([args.wine,r'C:\windows\system32\cmd.exe','/d','/c','echo Initialized'],
                           cwd=prefix,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL,timeout=100,check=True)
            if not (prefix/'drive_c/windows/system32/cmd.exe').is_file():
                raise RuntimeError('Wine did not create an isolated test environment')
            for i,path in enumerate(args.folders):
                run_probe(prefix,env,path.resolve(),i,args.wine)
        finally:
            subprocess.run([args.server,'-k'],env=env,cwd=prefix,timeout=12,check=False)
            subprocess.run([args.server,'-w'],env=env,cwd=prefix,timeout=18,check=False)


if __name__=='__main__':
    main()
