"""Fixed installation scripts for the page that selects 17 Windows actions.

The browser selects clip data only. No value supplied by the browser or URL
can be interpolated into either .cmd file.
"""
import argparse
from base64 import b64encode
import json
from pathlib import Path

from package_windows import templates
from theme import ROOT


def scripts():
    notice=(ROOT/'art/NOTICE.txt').read_text(encoding='utf8')
    texts=templates('FlurryMix','雪美 自选搭配',notice)
    info=texts['先读我.txt'].split('\n应用扩展\n',1)[0]
    info=info.replace('32 款','17 款',1)
    info=info.replace('扩展指针可在网页里试用、手动替换或交给支持自定义指针的应用。','各位置的图标和落点由系统用途决定。')
    info+="""
本次选择
  打开 catalog.json 查阅当前搭配。outfit 是服装，clip 是动作，role 是系统用途。
  在网页上点“导入搭配”，选择本目录中的 catalog.json，就能继续编辑。
  重新安装会更新 FlurryMix 的两套指针。草莓装和雏菊毛衣的独立方案可以同时保留。

"""+notice
    texts['先读我.txt']=info
    return {file:b64encode(body.replace('\n','\r\n').encode(
        'utf-8' if file.endswith('.cmd') else 'utf-8-sig')).decode('ascii')
            for file,body in texts.items()}


def build(out):
    data=json.dumps(scripts(),ensure_ascii=False,separators=(',',':'))
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(f'window.Snowberry.schemeFiles={data};\n',encoding='utf8',newline='\n')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    build(p.parse_args().output)
