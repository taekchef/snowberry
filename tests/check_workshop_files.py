"""Compare browser-generated macOS and Linux files with the matching Windows pixels."""
from io import BytesIO
from pathlib import Path
import plistlib
import sys
import tarfile

from PIL import Image
from playwright.sync_api import expect

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from ani import load
from linux import xcursor, ALIASES
from macos import cursor, identifiers


def compare_cape(file, images, role, pt, tahoe):
    record=plistlib.loads(file.read_bytes())
    assert record['HiDPI'] and record['Version']==2.0
    names={k for k,v in identifiers(tahoe).items() if v==role}
    assert names and names==set(record['Cursors'])
    reference=cursor(images,pt)
    for value in record['Cursors'].values():
        for field in ['FrameCount','HotSpotX','HotSpotY','PointsWide','PointsHigh']:
            assert value[field]==reference[field],field
        assert abs(value['FrameDuration']-reference['FrameDuration'])<1e-8
        for src,expected in zip(value['Representations'],reference['Representations'],strict=True):
            with Image.open(BytesIO(src)) as browser, Image.open(BytesIO(expected)) as python:
                assert browser.size==python.size and browser.mode==python.mode=='RGBA'
                assert browser.tobytes()==python.tobytes(), (file,pt)


def compare_linux(file, images, role):
    # These end-to-end samples use integral 50 or 100 ms frame intervals.
    with tarfile.open(file,'r:gz') as archive:
        base='Snowberry-Workshop/cursors/'
        data=archive.extractfile(base+role).read()
        assert data==xcursor(images),file
        for alias in ALIASES.get(role,'').split():
            link=archive.getmember(base+alias)
            assert link.issym() and link.linkname==role


def cross_check(page, role, ani, cur):
    """Use the already open workshop without changing its angle or timing."""
    system=page.locator('#target-os')
    points=page.locator('#pt-size')
    assert page.locator('#pick').input_value()==role
    for name,pt in [('mac',32),('mac26',48),('linux',None)]:
        system.select_option(name)
        if pt:
            expect(points).to_be_visible()
            points.select_option(str(pt))
        else:
            expect(points).to_be_hidden()
        assert page.locator('#target-warn').is_hidden()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        for what,ref in [('still',cur),('motion',ani)]:
            suffix='.cape' if pt else '.tar.gz'
            with page.expect_download(timeout=18000) as dl:
                page.locator('#'+what+'-file').click()
            actual=dl.value
            assert actual.suggested_filename.endswith(suffix)
            out=ref.with_name(ref.name+'-'+name+suffix)
            actual.save_as(out)
            actual.delete()
            if pt:
                compare_cape(out,load(ref),role,pt,name=='mac26')
            else:
                compare_linux(out,load(ref),role)
    system.select_option('mac')
    page.locator('#pick').select_option('pen')
    expect(page.locator('#target-warn')).to_be_visible()
    for button in ('motion-file','still-file'):
        expect(page.locator('#'+button)).to_be_disabled()
    page.locator('#pick').select_option(role)
    system.select_option('win')
    expect(page.locator('#target-warn')).to_be_hidden()
    expect(page.locator('#motion-file')).to_be_enabled()
    print(f'OK: {role} / {ani.name} and {cur.name} match Xcursor and both Mousecape layouts.')
