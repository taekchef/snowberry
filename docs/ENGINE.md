# Snowberry Cursor Kit

把透明图片序列和矢量工具符号组合成 Windows、Linux 或 macOS 指针。网页可以直接导出单项，命令行可以生成整套主题。工具包包含 32 种工具图形、一个原创小草莓示例、二进制写入器、当前用户安装模板、验证器和可离线打开的网页图鉴生成器。

## 先试一枚指针

解压工具包，双击 `Snowberry-Maker.html`。浏览器会直接播放示例，页面支持离线使用，本地图片只在浏览器内处理。

1. 拖入一张透明 PNG 或 WebP 可做静态指针。做动画时，选择 2 至 240 张静态图，图片会按文件名里的数字排序。建议使用同样大小的画布。
2. 选择一种工具图形，分别调整角色和工具的大小。工具围绕落点缩放，检查四档原尺寸预览中是否留出空隙。可切换背景检查边缘，导出的指针会保留透明通道。
3. 选 10、15、20 或 30 帧/秒。默认从首帧开始。拖动进度条会暂停，当前帧同时用作静态图和动画起点。每秒帧数决定动画播放速度。
4. 选择导出平台。当前用途、主体大小、图标大小、起始帧和速度都会应用到新文件。

| 系统 | 使用方法 |
| --- | --- |
| Windows | 选动态 ANI 或静态 CUR，每个文件含 32、48、64、96 像素。保存在固定目录。按 Win + R 输入 `main.cpl`，打开“指针”，选中用途，点“浏览”并应用。 |
| macOS | 选经典或 26，选 32 或 48 pt。Mousecape 支持这里的 24 种用途。用 ⌘O 导入 `.cape`，选择 Apply Cape。按 ⌘R 恢复。文件含 1× 和 2×，超过 24 帧会均匀抽取并保留总时长。系统兼容性见 包内的 `docs/MACOS.md`。 |
| Linux | 需要支持 CompressionStream 的新版浏览器。用 `tar -xzf 文件名.tar.gz` 解压，将 `Snowberry-Workshop/` 文件夹放入 `~/.icons/` 或 `~/.local/share/icons/`，保留相对符号链接。在桌面设置选择 Snowberry Workshop。主题含四档像素，未定制的用途回退到 Adwaita。可把不同用途合并到同一目录，重复解压同一用途前先备份。 |

网页先计算整段动作的轮廓和图标边缘，再定下统一的位置与大小，避免逐帧变焦。预览底色不会写入文件。原生指针按时间循环播放，跟随与悬拖反应由独立的桌面程序负责。

下面的 Python 工具适合批量转换、定制每种动作和生成可安装的整套方案。安装依赖后，运行 `python src/maker.py build/Snowberry-Maker.html` 也能从源码重新生成单页工具。

<details>
<summary>查看原创草莓示例生成的交互图鉴截图</summary>

![小草莓的指针图鉴](../examples/preview.png)

</details>

## 从命令行生成两款

需要 Python 3.10 或更新版本。建议使用虚拟环境。以下命令在本项目根目录运行，Windows 和 macOS / Linux 都可使用。系统用 python3 启动 Python 时，替换命令中的 python。

```sh
python -m pip install -r requirements.txt
python examples/berry.py build/frames --states arrow link
python src/export.py build/frames build/windows --states arrow link --vectors build/svg
python tests/validate.py build/windows --partial
```

打开 `build/windows/animated` 查看 ANI，静态 CUR 保存在 `build/windows/static`。示例角色只做呼吸、轻摇和眨眼。32 种工具可以各自提供独立的角色动画。

## 生成一整套

```sh
python examples/berry.py build/frames
python src/export.py build/frames build/windows --vectors build/svg
python src/package_windows.py build/windows build/Snowberry-Berry.zip
python tests/validate.py build/windows --archive build/Snowberry-Berry.zip
python -m unittest discover -s tests -p "test_*.py"
```

解压 ZIP，在 Windows 中双击 `Install.cmd` 并确认。该脚本只为当前用户添加方案。通过“鼠标属性 → 指针”选择 Animated 或 Still 并应用。切换回原方案后，可运行 `Uninstall.cmd` 清理。也可直接在指针页用“浏览”指定单个文件。

## 生成可交互的网页图鉴

完成整包构建后，运行以下命令。省略 `--archive` 时页面只提供单款下载。

```sh
python src/gallery.py build/windows build/gallery --title 小草莓的指针图鉴 --archive build/Snowberry-Berry.zip
python tests/check_packets.py build/windows build/gallery/media/native
```

双击 `build/gallery/index.html`，或将整个目录放在静态服务器上。需要支持 DecompressionStream 的现代浏览器。鼠标移入卡片试用，点击可锁定指针，Esc 取消。手机点选卡片查看动画。深色背景便于检查轮廓。单款下载会还原原始文件，包括四档尺寸和每档的落点。

网页只按需载入选中的动画。本地预览使用普通脚本传输压缩的帧差数据，不需要文件读取权限、浏览器插件或外部服务。请从自己的构建目录预览，避免执行来源不明的脚本。

## 换成你的角色

1. 读取 `art/states.json` 的 id 与 frames 字段。为每个状态准备透明方形 PNG，文件名从 000 开始，例如 `build/frames/arrow/000.png` 到 `059.png`。所有帧使用相同机位、画布和足底位置，建议 480 像素或更大。不要把最后一帧复制成第一帧。
2. 把角色主体放在原图中心，水平范围建议在画布 18% 到 82% 之间。生成器把它放在工具右侧。可在 `src/compose.py` 调大小、边线、留白。仅允许修改自己有权使用的素材。
3. 使用 `src/icons.py` 新绘的工具图形或替换其中的 SVG 路径。用同文件的 TOOL_POINTS 和 position 计算 ANCHOR 落点，以 100 × 100 逻辑画布为准。动效不可改变热点。对局部改动，可以使用 `--states` 重建个别状态。
4. 打包时可加入自己的 ASCII 方案名和中文标签。默认名称为 Berry。示例为 `python src/package_windows.py build/windows build/MyTheme.zip --key MyTheme --label 森林`。模板会写入 `%LOCALAPPDATA%\Snowberry\MyTheme-v2`，不要用别人的方案标识覆盖之前的版本。
5. 如果修改状态数量、帧数或系统位置，也要更新测试中的交付规格。重复构建可用 `--resume` 跳过已有文件。修改素材后请完整覆盖受影响的输出。

## 文件与验证

- `src/formats.py` 以纯 Python 写入小端序 CUR 和 RIFF ACON。静态图像使用 32 位 BGRA 与 DWORD 对齐的 AND 遮罩。每帧有四种尺寸，帧间隔是 3/60 秒。
- `src/theme.py` 保存位置次序、帧率和尺寸。仅 17 个系统位置自动安装，其余 15 种供自定义使用。
- `src/package_windows.py` 从模板生成 Windows 脚本和 SHA-256 清单，固定 ZIP 条目时间戳。
- `tests/validate.py` 独立解码每帧、检查热点和遮罩、检测静态/动画一致性以及 ZIP。不要用 Python 的 -O 模式运行断言测试。
- Linux 若装有 GdkPixbuf 及 ANI 加载器，可运行 `python tests/gdk.py build/windows`，以独立系统解码器播放所有循环。
- Windows 在允许本地脚本的 PowerShell 环境中，进入解压目录运行 `.\Test-Windows.ps1`。它用系统 API 读取文件并逐帧画进内存，不注册方案。
- 参考微软文档中的 [Windows 光标文件载入](https://learn.microsoft.com/windows/win32/api/winuser/nf-winuser-loadcursorfromfilew)、[标准光标](https://learn.microsoft.com/windows/win32/menurc/about-cursors)和 [DrawIconEx 的动画帧参数](https://learn.microsoft.com/windows/win32/api/winuser/nf-winuser-drawiconex)。

### 在 JavaScript 中编码

`web/cursor-encode.js` 提供同一套 CUR 和 ANI 写入接口，浏览器通过 `window.CursorEncoder` 调用，Node.js 可按下例导入。每帧传入各个尺寸的非预乘 RGBA 字节，按从左到右、从上到下排列。落点的原点在左上角。动画的第二个参数是每帧占用的 1/60 秒数。

```js
const {cur, ani} = require('./web/cursor-encode.js')
const {writeFileSync} = require('node:fs')
function frame(blue) {
  const data = new Uint8Array(32 * 32 * 4)
  for (let y = 4; y <= 18; y++) {
    for (let x = 4; x <= 4 + (y-4)/2; x++) data.set([248, 90, blue, 255], (y*32+x)*4)
  }
  return cur([{size: 32, x: 4, y: 4, data}])
}
writeFileSync('sample.cur', frame(75))
writeFileSync('sample.ani', ani([frame(75), frame(205)], 18))
```

有 Node.js 时，单元测试会逐字节比对两种编码器写出的结果，包含 32 位掩码边界和宽度为 256 的图像。

`web/compositor.js` 计算整段轮廓的并集来确定镜头范围。角色眨眼、低头或者伸手时，画面不会跟着每帧的包围框缩放。`web/zip.js` 可将本地文件按顺序加入 ZIP，支持中文文件名和标准 Deflate 压缩。现代浏览器可直接通过 `new LocalZip()` 创建实例，依次调用 `await zip.add(path,bytes)` 添加 Uint8Array，最后调用 `zip.finish()` 获取 Blob。没有原始 Deflate 接口的浏览器会改用无压缩存储。可选的 ZIP 互操作测试使用 Node.js 18 或更高版本。

### 可选 Win32 检查

使用 MinGW-w64 编译只读检查工具。它在内存中绘制默认尺寸和四档指定尺寸，逐帧检查，既不安装方案也不更改鼠标设置。命令中的编译器名按本机安装情况替换。

```sh
x86_64-w64-mingw32-gcc -O2 tests/draw_cursor.c -o build/draw_cursor.exe -lgdi32 -luser32
python tests/check_windows.py build/draw_cursor.exe build/windows
```

Linux 可为第二条命令追加 `--wine wine64`，并提供可用显示环境。兼容层结果仅供参考，最终体验需在目标 Windows 桌面验证。

有 Wine 和 Xvfb 的 Linux 开发机还可以用 `xvfb-run -a python tests/install_sandbox.py build/windows` 检查安装流程。测试在新建的临时 Wine 环境中运行，模拟按 Y 或 N，跳过暂停和打开控制面板。检查安装路径、注册表中的 17 项顺序、重新安装、取消、占用保护和卸载，再删除临时目录。可通过 `--wine` 和 `--server` 指定程序路径。

### 可选浏览器测试

安装 `requirements-browser.txt` 的依赖后，在有 Chromium 的环境下运行以下命令。可以用 `--chrome` 指定机器上的浏览器路径。

```sh
python tests/browser_maker.py Snowberry-Maker.html build/workshop --chrome /usr/bin/chromium
python tests/gallery_browser.py build/gallery build/windows build/screens --chrome /usr/bin/chromium
```

## 跨平台导出

完成 32 款工具后，可从同一个 `build/windows` 目录生成另外两个平台的主题。图案、时序和点击位置从 Windows 文件读回，生成过程在常见桌面系统上均可运行。Mousecape 单段动画最多支持 24 帧，导出器会保留原始循环时长并均匀取样。

```sh
python src/linux.py --windows build/windows --name MyTheme --out build/MyTheme.tar.gz
python src/macos.py --windows build/windows --name MyTheme --out build/MyTheme.zip
```

只想要草莓工具图标时，运行 `python src/pointer.py` 可生成 `build/pointer`，替换上面两行中的 `build/windows` 即可。安装说明见打包结果中的文档。

## 许可

MIT License 只适用于源代码，不涵盖美术资产。请确认你有权使用自己带入的角色、商标和其他素材。独立的 Cursor Kit 只附小草莓示例与草莓工具图标，不附桌面角色的模型、动画、图集或跟随程序。
