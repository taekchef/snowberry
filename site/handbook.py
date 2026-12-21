"""Bind the Chromium prints from tests/browser_guides.py into a bookmarked PDF."""
from argparse import ArgumentParser
from pathlib import Path
from unicodedata import normalize
from pypdf import PdfReader, PdfWriter
from getting_started import SYSTEMS, LAUNCH, SITE


def publish(directory, output, local=False, gestures=False):
    book=PdfWriter()
    book.add_metadata({'/Title':'雪美的草莓指针 · 使用图解','/Author':'Snowberry'})
    bookmarks=list(SYSTEMS)
    for system in SYSTEMS:
        doc=PdfReader(directory/f'{system}.pdf')
        assert len(doc.pages)==1, f'{system} should fit on a single page'
        page=doc.pages[0]
        assert LAUNCH[system] in page.extract_text(), system
        links=[item.get_object()['/A']['/URI'] for item in page.get('/Annots',[])
               if '/A' in item.get_object() and '/URI' in item.get_object()['/A']]
        if local:
            assert '本地预览' in page.extract_text()
            assert not any(url.startswith(SITE) for url in links),links
        else:
            assert SITE+'?os='+system+'#get' in links
        assert all(url.startswith('https://') for url in links),links
        book.append(doc,outline_item=system)
    if gestures:
        doc=PdfReader(directory/'Gestures.pdf')
        assert len(doc.pages)==1
        text=normalize('NFKC',doc.pages[0].extract_text())
        assert all(t in text for t in ['打个招呼','X11','鼠标手势'])
        bookmarks.append('鼠标手势')
        book.append(doc,outline_item=bookmarks[-1])
    if hasattr(book,'compress_identical_objects'):
        book.compress_identical_objects()
    output.parent.mkdir(parents=True,exist_ok=True)
    book.write(output)
    result=PdfReader(output)
    assert len(result.pages)==len(bookmarks)
    assert [mark.title for mark in result.outline]==bookmarks
    print(output,output.stat().st_size,'bytes')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('prints',type=Path)
    cli.add_argument('--out',type=Path,default=Path('dist/Snowberry-Guide.pdf'))
    cli.add_argument('--local',action='store_true')
    cli.add_argument('--gestures',action='store_true',help='Append the optional illustrated gesture sheet')
    args=cli.parse_args()
    publish(args.prints,args.out,args.local,args.gestures)
