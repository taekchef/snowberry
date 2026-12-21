"""Build the standalone engine from an explicit allowlist. No themed art."""
import argparse
import json
from pathlib import Path
from shutil import copyfile

from package_windows import archive
from theme import ROOT, tool_catalog
from maker import build as build_maker


def build(out):
    if out.exists() and any(out.iterdir()):
        raise ValueError('Use an empty output directory for a clean kit export')
    manifest = [
        '.gitignore', 'requirements.txt', 'examples/berry.py', 'examples/gallery.html', 'examples/preview.png',
        'art/states.json', 'art/outfits.json', 'web/native.js', 'web/mark.svg', 'web/cursor-encode.js','web/cape-encode.js','web/xcursor-encode.js',
        'web/compositor.js', 'web/workshop.js', 'examples/maker.html', 'examples/maker.js',
        'src/maker.py', 'tests/browser_maker.py','tests/check_workshop_files.py',
        'tests/test_js_encoder.py','tests/test_web_cape.py','tests/test_web_xcursor.py','requirements-browser.txt',
        'src/compose.py', 'src/export.py', 'src/formats.py', 'src/icons.py',
        'src/package_windows.py', 'src/theme.py', 'src/gallery.py', 'src/packets.py',
        'src/ani.py','src/linux.py','src/macos.py','src/pointer.py','linux/install.py',
        'docs/LINUX.md','docs/MACOS.md',
        'tests/check_packets.py','tests/gallery_browser.py','tests/browser_utils.py',
        'tests/gdk.py', 'tests/test_engine.py', 'tests/validate.py', 'tests/check_ps.ps1',
        'tests/check_windows.py', 'tests/draw_cursor.c', 'web/zip.js', 'tests/test_zip.py',
        'tests/install_sandbox.py',
        'windows/Install.cmd.in', 'windows/Uninstall.cmd.in', 'windows/Readme.txt',
        'windows/Test-Windows.ps1'
    ]
    entries = {path:path for path in manifest}
    entries.update({'docs/LICENSE-ENGINE.txt':'LICENSE', 'docs/ENGINE.md':'README.md'})
    for rel, name in entries.items():
        dest = out/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        if name=='art/outfits.json':
            dest.write_text('{"sample":"小草莓"}\n',encoding='utf-8')
        elif name=='art/states.json':
            states=tool_catalog()['states']
            for s in states:
                s.pop('hotspots')
            dest.write_text(json.dumps(states,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        elif name=='docs/LINUX.md':
            from linux import custom_readme
            dest.write_bytes(custom_readme('MyTheme','Snowberry-MyTheme-Linux',False))
        elif name=='src/linux.py':
            dest.write_text((ROOT/rel).read_text(encoding='utf-8').replace('雪美','Snowberry'),
                            encoding='utf-8',newline='\n')
        elif name=='README.md':
            docs=(ROOT/rel).read_text(encoding='utf-8').replace('../examples/preview.png','examples/preview.png')
            dest.write_text(docs,encoding='utf-8',newline='\n')
        else:
            copyfile(ROOT/rel,dest)
    build_maker(out/'Snowberry-Maker.html')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    p.add_argument('archive',type=Path)
    args = p.parse_args()
    build(args.output)
    archive(args.output, args.archive, 'Snowberry-CursorKit/')
