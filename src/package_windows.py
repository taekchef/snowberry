"""Create current-user scheme registration scripts and a deterministic ZIP."""
import argparse
import hashlib
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from theme import ROOT, STATES, WINDOWS_ORDER

TEMPLATES = ROOT/'windows'


def as_windows(path, text, bom=False):
    data = (text.replace('\r\n','\n').replace('\n','\r\n')).encode('utf-8-sig' if bom else 'utf-8')
    path.write_bytes(data)


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def templates(key,label,notice):
    """Generate fixed scripts only from checked build-time identifiers."""
    # Only simple names are allowed to pass from the CLI into cmd.exe templates.
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,23}',key):
        raise ValueError('Choose a simple ASCII theme key')
    if not re.fullmatch(r'[a-zA-Z0-9一-龥 ]{1,28}',label):
        raise ValueError('Choose a simple label')
    role_list = [state['role'] for state in STATES if state['role']]
    if sorted(role_list) != sorted(WINDOWS_ORDER):
        raise ValueError('Windows role list must have exactly one match for every position')
    by_role = {state['role']:state for state in STATES if state['role']}
    roles = [by_role[role] for role in WINDOWS_ORDER]
    extras = [state for state in STATES if not state['role']]
    for state in STATES:
        if not re.fullmatch('[a-z][a-z-]*', state['id']):
            raise ValueError('Unsafe cursor id')
    ids = [s['id'] for s in roles]
    def read(filename):
        text = (TEMPLATES/filename).read_text(encoding='utf-8')
        return text.replace('@KEY@', key).replace('@LABEL@', label).replace('@NOTICE@', notice.strip())

    def paths(folder, ext):
        return ','.join(f'%dest%\\{folder}\\{key}.{ext}' for key in ids)

    files={}
    for file in ('Install.cmd','Uninstall.cmd'):
        script = read(file+".in").replace('@FILES@',' '.join(ids))
        script = script.replace('@ANIMATED@',paths('animated','ani')).replace('@STATIC@',paths('static','cur'))
        files[file]=script
    files['Test-Windows.ps1']=read('Test-Windows.ps1')
    systems = '\n'.join(f"  {s['id']:17}{s['role']:15}{s['name']}" for s in roles)
    extra = '\n'.join(f"  {s['id']:17}{s['name']}" for s in extras)
    files['先读我.txt']=read('Readme.txt').replace('@ROLES@',systems).replace('@EXTRAS@',extra)
    return files


def finish(output, key='Berry', label='莓果', notice='', *, icons_only=False):
    texts=templates(key,label,notice)
    if icons_only:
        texts['先读我.txt'] = texts['先读我.txt'].replace('全动态版','沙漏和后台运行有动画')
    for state in STATES:
        for folder, ext in [('animated','ani'), ('static','cur')]:
            if not (output/folder/(state['id']+'.'+ext)).is_file():
                raise FileNotFoundError(state['id']+'.'+ext)
    for file,text in texts.items():
        as_windows(output/file,text,bom=not file.endswith('.cmd'))
    entries = sorted(p for p in output.rglob('*') if p.is_file() and p.name != 'SHA256SUMS.txt')
    as_windows(output/'SHA256SUMS.txt',''.join(
        f"{checksum(p)}  {p.relative_to(output).as_posix()}\n" for p in entries))


def archive(source, target, prefix=''):
    """Keep timestamps and permissions deterministic on every build."""
    if target.resolve().is_relative_to(source.resolve()):
        raise ValueError('Write the ZIP outside the input folder')
    target.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(target,'w',compression=ZIP_DEFLATED, compresslevel=8) as out:
        for p in sorted(source.rglob('*')):
            rel = p.relative_to(source)
            if not p.is_file() or p.is_symlink() or '__pycache__' in rel.parts:
                continue
            if any(part.startswith('.') for part in rel.parts) and rel.as_posix()!='.gitignore':
                continue
            item = ZipInfo(prefix+rel.as_posix(), (2026,1,1,0,0,0))
            item.create_system = 3
            item.external_attr = (0o100644 << 16)
            out.writestr(item,p.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=8)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('target', type=Path)
    parser.add_argument('--key', default='Berry')
    parser.add_argument('--label', default='莓果')
    parser.add_argument('--notice', type=Path)
    args = parser.parse_args()
    finish(args.folder, args.key, args.label, args.notice.read_text(encoding='utf-8') if args.notice else '')
    archive(args.folder,args.target, 'Snowberry-Windows/')
    print(args.target, checksum(args.target))


if __name__ == '__main__':
    main()
