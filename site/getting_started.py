"""Standalone first-run guides. All illustrations work without a network."""
from pathlib import Path
from html import escape
import shutil

HERE = Path(__file__).resolve().parent
SITE = 'https://taekchef.github.io/snowberry/'
GITHUB = 'https://github.com/taekchef/snowberry'
CLT = 'https://developer.apple.com/documentation/xcode/installing-the-command-line-tools'
CAPE = 'https://github.com/alexzielenski/Mousecape/releases'
SYSTEMS = ('Windows','macOS','Linux')
LAUNCH = dict(Windows='Snowberry.exe',macOS='Snowberry.command',Linux='Snowberry.sh')
ROOT = dict(Windows='Snowberry-Companion',macOS='Snowberry-Companion-macOS',
            Linux='Snowberry-Companion-Linux')


def package(system):
    return 'Snowberry-Companion-'+system+('.tar.gz' if system=='Linux' else '.zip')


def image(name, size=32):
    return f'<img alt="" width="{size}" height="{size}" src="media/{name}">'


PET = image('berry/cover.webp', 86)
FACE = '<i class="avatar">'+PET+'</i>'
TIP = image('tools/arrow.svg',33)
MAC_ARROW = ('<svg viewBox="0 0 22 28" width="22" height="28" class="mac-arrow">'
             '<path d="M2 2v20l5.7-5 4 9 4.4-2-4.3-9H20z" fill="#222" stroke="white" '
             'stroke-width="1.7" stroke-linejoin="round"/></svg>')


def illustration(bg, display):
    return (f'<div aria-hidden="true" class="diagram {bg}">'+display+'</div>')


def window(title, rows, system):
    return f"""<div class="window {system}"><div class="bar"><i></i><i></i><i></i>
      <span>{title}</span></div>{rows}</div>"""


def archive(system):
    button = {'Windows':'全部提取…', 'macOS':'双击解压', 'Linux':'解压到此处'}[system]
    return illustration('unpack', window('下载',
        f'<div class="chosen"><i class="folder zip"></i>{package(system)}</div>'
        '<div class="file"><i class="folder"></i>'+ROOT[system]+'</div>',system)+
        f'<span class="click">{button}</span>'+TIP)


def launch(system):
    icon = FACE if system=='Windows' else '<i class="prompt">›_</i>'
    rows = f'<div class="chosen">{icon}<strong>{LAUNCH[system]}</strong></div>'
    rows += '<div class="file guide-file"><i class="file-icon"></i>Snowberry-Guide.png</div>'
    caption = '在终端中打开' if system=='Linux' else '双击'
    return illustration('launch',window(ROOT[system],rows,system)+
                        f'<span class="click">{caption}</span>'+TIP)


def terminal(system):
    if system=='macOS':
        rows='按 Y 再回车，生成并打开<br>Snowberry.app。直接回车取消。<br><b>Y</b> <kbd>↵</kbd>'
    else:
        rows='<span>~/下载/Snowberry-Companion-Linux</span><br><b>›</b> sh ./Snowberry.sh <kbd>↵</kbd>'
    return illustration('terminal',window('终端','<div class="console">'+rows+'</div>',system))


def tray(system):
    if system=='Windows':
        where = '<span>⌃</span>'+FACE+'<span>10:24</span>'
        parts = ('换装', '动作相册', '退出雪美')
    elif system=='macOS':
        where = FACE+'<span>10:24</span>'
        parts = ('草莓指针','换装', '退出雪美')
    else:
        where = ''.join(image(icon+'.svg',20) for icon in
                        ['berry-hat','daisy-coat','sailor','honey','lilac'])
        parts = ('装扮','点播','退出')
    choices = '<div class="tray-options"><b>'+parts[0]+' <i>›</i></b>'+parts[1]+'<br>'+parts[2]+'</div>'
    before, click = ('', MAC_ARROW) if system=='macOS' else (TIP,TIP)
    return illustration('desktop '+system,f'<div class="done">{before}{PET}</div>'
                        +choices+f'<div class="tray">{where}</div>'+click)


def apply_theme(system):
    if system=='macOS':
        return illustration('apply',window('Mousecape',
            '<div class="file">'+TIP+'Snowberry Strawberry</div>'
            '<div class="chosen">Capes <b>→</b> Apply Cape</div>',system)+TIP)
    return illustration('apply',window('给雪美挑件衣服',
        '<div class="file">'+image('berry-hat.svg',22)+'草莓装</div>'
        '<div class="chosen">安装雪美指针</div>',system)+TIP)


def windows():
    return [
      (archive('Windows'),'找到下载的压缩包',
       '用 <kbd>Win</kbd> + <kbd>E</kbd> 打开文件资源管理器，点左边的「下载」。'
       '右键点 <code>'+package('Windows')+'</code>，选「全部提取」，再点「提取」。'
       '找不到文件？在浏览器按 <kbd>Ctrl</kbd> + <kbd>J</kbd> 查看下载记录。'),
      (launch('Windows'),'打开文件夹，双击雪美头像',
       '在刚解压的文件夹里打开 <code>Snowberry-Companion</code>，双击 <b>Snowberry.exe</b>。'
       '如果没显示 .exe，就认准头像和名字 Snowberry。无需安装。'),
      (tray('Windows'),'动动鼠标，看看她跟上了吗',
       '看到草莓和跟着跑的雪美，就可以玩了。点屏幕右下角时钟旁的雪美头像，再点「换装」。'
       '找不到头像，就点小箭头 ⌃ 或再双击一次 <b>Snowberry.exe</b>。'),
    ],[
      ('下次怎么开？','双击解压后的 Snowberry.exe。升级时先退出旧版，解压到新文件夹。'),
      ('怎么关掉？','点右下角的雪美头像 → 退出雪美，原指针会回来。'),
      ('看到了安全提示？','程序尚未签名。请核对下载来源和安全提示。不确定时先取消，别关闭系统防护。'),
      ('只能看到草莓？','先退出全屏。在头像菜单里选择「继续跟随」。若只有「暂停跟随」，说明跟随已经打开。'),
    ]


def macos():
    return [
      (archive('macOS'),'在「下载」里找到雪美',
       '打开访达，点左边的「下载」。双击 <code>'+package('macOS')+'</code>。'
       '已自动解压就打开文件夹。升级时先退出旧版，解压到新文件夹。'),
      (launch('macOS'),'第一次打开这个文件',
       '在解压后的文件夹里双击 <b>Snowberry.command</b>。它会打开「终端」，'
       '用苹果的工具在你的 Mac 上生成雪美 App。'),
      (terminal('macOS'),'按 Y，再按回车',
       '确认来源可信后，按 <kbd>Y</kbd> 再按 <kbd>回车</kbd>。'
       '如果弹出苹果的<a href="'+CLT+'">命令行工具</a>安装窗口，点「安装」。'
       '装好后再双击 <b>Snowberry.command</b>，按 Y 回车，等雪美出现。'),
      (tray('macOS'),'雪美跟上了，箭头还没变？',
       '默认开启实时 3D 跟随。要换箭头，先装 <a href="'+CAPE+'">Mousecape</a>。'
       '点屏幕顶部的雪美头像 → 草莓指针 → <b>导入到 Mousecape</b>。'),
      (apply_theme('macOS'),'选中草莓，再点应用',
       '在 Mousecape 里选中 <b>Snowberry Strawberry</b>，点 <b>Capes → Apply Cape</b>。'
       '把鼠标移到访达窗口的空白处，看看箭头有没有变成草莓。'),
    ],[
      ('应用后还没变？','点雪美 → 草莓指针 → 在访达中显示。把文件拖进 Mousecape 再应用。macOS 26 部分指针可能不兼容。'),
      ('怎么恢复和重开？','在 Mousecape 按 ⌘R 恢复默认箭头。点菜单栏雪美可换装或退出。下次双击 Snowberry.app。'),
      ('没有弹出安装窗口？','按 ⌘ 和空格键，搜索「终端」。在终端输入 <code>xcode-select --install</code>，回车。'),
      ('系统阻止了打开？','这是未签名的 Mac 实验版，尚未在 Mac 真机上验证。请核对来源，保留系统防护。'),
    ]


def linux():
    return [
      (archive('Linux'),'在「下载」里解压',
       '打开文件管理器，点「下载」。右键点 <code>'+package('Linux')+'</code>，'
       '选「解压到此处」。'),
      (launch('Linux'),'找到启动文件',
       '打开 <b>Snowberry-Companion-Linux</b> 文件夹。看到 <b>Snowberry.sh</b> 后，'
       '右键点文件夹里的空白处，选「在终端中打开」。'),
      (terminal('Linux'),'粘贴命令，按回车',
       '<span class="on-screen">点下方按钮复制。在刚打开的终端里右键选「粘贴」，按回车。</span>'
       '<span class="on-paper">在刚打开的终端里输入下面这行，按回车。注意 sh 后有一个空格。</span>'
       '<div class="command"><code>sh ./Snowberry.sh</code><button type="button" id="copy">复制命令</button>'
       '<span role="status" id="copied"></span></div>'),
      (tray('Linux'),'看到了雪美和设置面板？',
       '点「装扮」给她换衣服。把面板和终端都最小化，别关掉。'
       '如果看到的是「给雪美挑件衣服」，请看下一步。'),
      (apply_theme('Linux'),'只看到「给雪美挑件衣服」？',
       '挑好衣服，点「安装雪美指针」。到 KDE「系统设置 → 光标」或 GNOME「优化 → 外观 → 光标」选带 3.7.0 的 Snowberry 主题。'
       '在 Wayland 下雪美会随指针一起移动，独立跟跑和手势需要 X11。'),
    ],[
      ('下次怎么开？','要让她跟跑，就在同一文件夹里重新运行命令。已经选好的系统主题会保留。'),
      ('怎么恢复？','跟随模式点「退出」。手动装过主题的话，到刚才的光标设置中选回原主题。'),
      ('提示找不到文件？','检查终端打开的位置。确保文件列表里能看到 Snowberry.sh，命令中 sh 后有一个空格。'),
      ('提示缺少 GTK？','先从系统软件源安装 Python 3、GTK 3 和 PyGObject。不同系统的包名见下方使用说明。'),
    ]


# One set of strokes drives the three installation guides and the print sheet.
# Keep start points in the 56 × 42 coordinate space for the drawing hints.
STROKES = [
    ('shiver','来回晃两次','发抖','M5 15H51L5 19H51L5 23',5,15),
    ('love','画爱心','飞吻','M28 37C17 29 4 22 5 13Q7 0 22 7L28 14Q38 0 47 8C60 21 36 31 28 37',28,37),
    ('sparkle','画一圈','星星眼','M28 4C51 4 51 38 28 38S5 4 28 4',28,4),
    ('yawn','画个 Z','打哈欠','M11 6H44L11 35H44',11,6),
]


def gestures(system):
    title = '跟随时不按键，画完停一下'
    if system=='Linux':
        title = '在 X11 下松开鼠标按键，画完停一下'
    links = ''.join(f'<a href="index.html?clip={key}#actions"><svg viewBox="0 0 56 42" '
                    f'aria-hidden="true"><path d="{path}" pathLength="100"/></svg>'
                    f'<span>{action}<b>{label}</b></span></a>' for key,action,label,path,*_ in STROKES)
    return '<section class="gestures on-screen"><h2>'+title+'</h2><div>'+links+'</div></section>'


def guide(system, local=False, bundled=False):
    steps, help_items = {'Windows':windows, 'macOS':macos, 'Linux':linux}[system]()
    if local:
        where = '在 Snowberry-Preview 文件夹旁' if bundled else '在电脑上保存桌面包的位置'
        last = {'Windows':'右键点它，选「全部提取」，再点「提取」。',
                'macOS':'双击解压。已自动解压就打开文件夹。升级时先退出旧版，解压到新文件夹。',
                'Linux':'右键点它，选「解压到此处」。'}[system]
        diagram=steps[0][0].replace('>下载<','>桌面包<')
        steps[0] = (diagram, '找到并解压桌面包',
                    where+'找到 <code>'+package(system)+'</code>。'+last)
    back = 'index.html?os='+system+'#get'
    tabs = ''.join(f'<a href="guide-{s}.html"'+(' aria-current="page"' if s==system else '')+'>'+s+'</a>' for s in SYSTEMS)
    parts = []
    for diagram, heading, contents in steps:
        text, marker, command = contents.partition('<div class="command">')
        parts.append(f'<li>{diagram}<div class="words"><h2>{heading}</h2>'
                     f'<p>{text}</p>{marker}{command}</div></li>')
    body = ''.join(parts)
    foot = ''.join(f'<div><dt>{question}</dt><dd>{answer}</dd></div>' for question,answer in help_items)
    manual = GITHUB+'/blob/main/companion/'+system.lower()+'/README.md'
    if local:
        manual=f'{system}.txt'
    back_label='回到预览' if local else '回到下载'
    paper = ('<span class="on-paper">Snowberry 3.7 · 本地预览</span>' if local else
             f'<a href="{SITE}?os={system}#get" class="on-paper">taekchef.github.io/snowberry</a>')
    extra = '<script src="guide.js" defer></script>' if system=='Linux' else ''
    title = escape(system+' 使用图解')
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="theme-color" content="#fff9ef">
  <title>{title} · Snowberry</title>
  <link rel="icon" href="media/mark.svg">
  <link rel="stylesheet" href="guide.css">
  {extra}
</head>
<body>
  <header><a class="brand" href="index.html">
    <img alt="" src="media/mark.svg" width="33" height="35">
    <img alt="Snowberry" src="media/logo.svg" width="148" height="33">
  </a><a href="{back}">← {back_label}</a></header>
  <main>
    <div class="headline"><h1>{title}</h1><nav aria-label="选择系统">{tabs}</nav></div>
    <ol>{body}</ol>
    {gestures(system)}
    <dl>{foot}</dl>
    <footer><a href="{back}" class="on-screen">← {back_label}</a>
      {paper}
      <a href="{manual}">更多使用说明 ↗</a></footer>
  </main>
</body>
</html>
"""


def write(out, local=False, bundled=False):
    for system in SYSTEMS:
        (out/f'guide-{system}.html').write_text(guide(system,local,bundled),encoding='utf-8',newline='\n')
        if local:
            doc=HERE.parent/'companion'/system.lower()/'README.md'
            (out/f'{system}.txt').write_text(doc.read_text(encoding='utf-8'),encoding='utf-8-sig',newline='\r\n')
    for name in ['guide.css','guide.js']:
        shutil.copyfile(HERE/name,out/name)
