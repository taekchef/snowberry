# Snowberry · 雪美的草莓指针

轻轻挪动鼠标，雪美迈着小碎步。甩快一点，她会把两只爪子收在身后跑起来。突然停下，她睁圆眼睛，晃一下才站稳。

[在线试用](https://taekchef.github.io/snowberry/) · [English quick start](docs/EN.md) · [三平台下载](https://taekchef.github.io/snowberry/#get) · [3D 工坊](https://taekchef.github.io/snowberry/studio.html?outfit=berry&clip=tug) · [全部文件和校验值](https://github.com/taekchef/snowberry/releases/tag/v3.1.0)

[八向跟随和悬拖](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Flight.mp4) · [跟随动作短片](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Motion.mp4) · [Windows 版 Wine 录屏](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Wine-Flight.mp4) · [X11 虚拟桌面实录](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-X11.mp4) · [动作索引](docs/ACTIONS.md) · [造型与动作参考](docs/REFERENCES.md)

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/reactions.png">
  <img alt="雪美的十六种跟随动作，包含上移、下移、斜向滑翔、拖动时悬空踢腿和落地回弹" src="https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Reactions.webp">
</picture>

## 选一种玩法

- **系统指针**随操作切换。鼠标移到文字上，雪美翻开自然图鉴。移到链接上，她把爱心捧给你。无需启动跟随程序。
- **桌面跟随**根据鼠标移动和点击播放动作。搭配系统默认指针或随包提供的草莓工具图标，就能让一只雪美跟着你。角色有惯性，系统点击位置始终跟手。

草莓装和雏菊毛衣共用一套三维动作。每套有 32 段指针循环和 16 段跟随反应。操作系统和具体应用能自动切换的指针种类各有不同。[看面部表情和道具细节](docs/expressions.png)

[下载 96 段透明 WebP](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-WebP.zip)。每套都有独立的「跟随动作」目录，可以单独看雪美悬空时的小动作。

| 平台 | 指针包 | 安装 |
| --- | --- | --- |
| Windows 10 / 11 | [Snowberry-Windows.zip](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Windows.zip) | 打开 Berry 或 Daisy，双击 `Install.cmd`，按 Y，再在「鼠标属性 → 指针」选择方案并应用。[安装和恢复](docs/INSTALL.txt) |
| macOS | [Snowberry-macOS.zip](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-macOS.zip) | 需要 Mousecape。按系统版本选择一个 `.cape` 文件导入。动画按原时长均匀采样，最多 24 帧。[兼容范围和恢复](docs/MACOS.md) |
| Linux | [Snowberry-Linux.tar.gz](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Linux.tar.gz) | 解压后进入 `Snowberry-Linux`，运行 `python3 install.py`，在桌面设置里选择主题。Xcursor 有动态和静态版。[桌面环境说明](docs/LINUX.md) |

Windows 包包含 17 个系统位置和 15 个可选工具。Linux 有 32 个基础图案及应用别名。Mousecape 采用 24 组角色动作，保留系统的沙滩球。**系统根据操作选择指针，再循环播放对应动画。** 按移动速度触发的跑步、急停和连点反应需要桌面跟随版或网页版。

## 桌面跟随

向上抬，她仰着脸踮脚。向下移，她低头看路。斜向划过，她会扑腾着往上蹿，或张开小爪子滑下去。轻拖时抱紧草莓，再拖远一点，她就悬在鼠标下方踢腿，松手后弹一下站稳。单击送心，双击捧脸，连点三下跳舞。停一会儿还能看到追蝴蝶、闻花、哼歌和打盹。

默认角色画布 **64**，间距 **8**，按系统逻辑像素计算，macOS 使用点。可以单独调大小（40、48、64、80、96）、间距（4、8、16）和起跑灵敏度。喜欢小巧的可以先试 48 和 4。点击位置跟着系统指针走。

[看三种大小同步拖动](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Fit.webp) · [按原始像素比较大小](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Fit.png)

点开就能试 [草莓装 64](https://taekchef.github.io/snowberry/?follow=1) 或 [雏菊毛衣 48](https://taekchef.github.io/snowberry/?follow=1&outfit=daisy&size=48&gap=4&threshold=0.8)。在「跟随设置」里复制试用链接，还能把衣服、大小、间距和起跑灵敏度一起分享。

| 平台 | 跟随版使用方法 |
| --- | --- |
| [Windows x64](companion/windows/README.md) | 完整解压 [Snowberry-Companion-Windows.zip](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Companion-Windows.zip)，运行 `Snowberry-Companion.exe`。从托盘菜单换装、调整大小或退出。程序未签名 |
| [macOS 12+ 实验版](companion/macos/README.md) | 完整解压 [Snowberry-Companion-macOS.zip](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Companion-macOS.zip)，用 Xcode 或 Command Line Tools 在本机编译。双击 `Snowberry.command`，以后打开 `Snowberry.app`。尚未在真实 Mac 桌面验证 |
| [Linux X11](companion/linux/README.md) | 解压 [Snowberry-Companion-Linux.tar.gz](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Companion-Linux.tar.gz)，运行 `sh ./Snowberry.sh`。需要系统 Python、PyGObject 和 GTK 3。Wayland 请选系统指针包 |

跟随程序只在运行时读取本地指针和鼠标按键状态来选择动作，不上传或记录路径，不修改系统指针，不设置开机启动。角色窗口允许鼠标点击穿透。

## 调整指针和雪美的比例

在[动作图鉴](https://taekchef.github.io/snowberry/#actions)里拖动进度条，暂停在喜欢的姿势上。手机上可以左右滑动大图，来回比较两个动作。选「系统指针」还能在深浅两种底色上试用四档尺寸，点一下就能看见实际落点。试试[雏菊毛衣的第 8 帧](https://taekchef.github.io/snowberry/?outfit=daisy&clip=link&px=48&frame=8&rate=0.5#actions)。

点「用这个动作做指针」进入工坊，选好的衣服、动作、暂停帧、预览速度和像素尺寸会一起带过去。拖动模型可以换角度，角色和图标各有三档大小。工坊给整段动画留出一致的空间，角色伸手时，工具和点击点会留在原处。

点官网工坊里相机旁的链接图标，可以分享当前帧、视角和比例。试试[雏菊毛衣的斜侧面](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=arrow&frame=1&yaw=-40&pitch=10&paper=night)、[侧身闻花](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=inspect&frame=21&yaw=-58&pitch=2&rate=0.5)或[在沙漏旁晃脚丫](https://taekchef.github.io/snowberry/studio.html?outfit=berry&clip=tug&frame=7&yaw=-15&pitch=10&tool=wait&figure=86&glyph=90&fps=15#maker)。[网址参数](docs/PAGES.md)也可以手动调整。

[看闻花时的白模](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=inspect&frame=23&yaw=-71&pitch=5&paper=night&clay=1&rate=0.5)，点「白模」就能在同一帧、同一角度换回彩色。白模可以拍照、分享，做成指针时保留原色。

两个进度条都能选帧。暂停在喜欢的动作上，转身、换装或切换分类时，同一个动作会保留选好的姿势。[用四分之一速看悬空踢腿](https://taekchef.github.io/snowberry/studio.html?outfit=berry&clip=tug&rate=0.25&yaw=-24&pitch=9)，模型预览会在关键帧间平滑转动关节。导出预览按文件的帧率播放。导出时可选每秒 10、15、20 或 30 帧，或者只保存选中的姿势。每次只导出当前用途，想直接安装全套请用上方系统指针包。

也可以[下载离线 3D 工坊](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-3D.zip)，解压后双击 `Snowberry-3D.html`。两套模型、全部动作和图标都在本地。用支持 WebGL 2 的新版浏览器打开，暂停后可以逐帧查看、转动镜头、保存透明全身图。

| 导出到 | 文件和尺寸 |
| --- | --- |
| Windows | 动态 ANI 或静态 CUR，文件均含 32、48、64、96 像素 |
| macOS | Mousecape 单项方案，32 或 48 pt，含 1× 和 2× 图像。24 种用途可选，超过 24 帧会按相同时长重新采样 |
| Linux | Xcursor 主题压缩包，含四档尺寸及应用别名。未定制的用途回退到 Adwaita |

## 自己动手

源代码在 `main`，预编译文件按版本放在 [downloads 分支](https://github.com/taekchef/snowberry/tree/downloads/v3.1.0)。只取源码可以用下面的命令。

```sh
git clone --single-branch --branch main https://github.com/taekchef/snowberry.git
cd snowberry
```

### 用自己的角色

[下载 Cursor Kit](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-CursorKit.zip) 后，双击 `Snowberry-Maker.html` 即可把自己的透明图片做成指针。[开发说明](docs/ENGINE.md) 里还有批量生成的例子。用原创的小草莓示例生成一个 Windows 动态指针，只需 Python 3.10 或更新版本，无需 Blender。

```sh
python -m pip install -r requirements.txt
python examples/berry.py build/frames --states arrow
python src/export.py build/frames build/windows --states arrow
python tests/validate.py build/windows --partial
```

导出完整的工具包和单文件离线工坊用 `python make.py kit`。只需要没有角色的 32 种草莓工具图案，用 `python make.py pointers` 即可得到三个平台的包。

### 从三维模型构建

想直接看动作曲线，可以下载 [草莓装 Blender 工程](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry.blend) 或 [雏菊毛衣 Blender 工程](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Daisy.blend)。两套造型也可导入支持 glTF 动画的工具，选择 [草莓装 GLB](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry.glb) 或 [雏菊毛衣 GLB](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Daisy.glb)。

建议使用 Blender 4.3.2 和 Python 3.12。依赖安装在虚拟环境中，确保 `blender` 可在命令行使用，或传入 `--blender` 的完整路径。建模、服装、表情、图鉴、花和蝴蝶均由代码生成。

```sh
python -m pip install -r requirements-render.txt
python make.py model glb
python make.py reactions render optical --resume
python make.py windows linux macos
```

- `model` 和 `glb` 生成两套可编辑工程并逐帧检查。打开 Blender 时间轴按标记选片段，20 fps，每套 1,856 帧。
- 用 `python src/stills.py` 从两个 Blender 文件中抽取五个姿势，渲染为 1,600 像素的透明 PNG。可以放大看[翻图鉴时的眼神](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Reading.png)、[抱草莓的笑脸](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Daisy-Hug.png)和[悬空时的脚尖](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Daisy-Tug.png)。
- `reactions` 为跟随程序和官网生成动作序列。`render` 负责指针和转台。`optical` 为 32 / 48 像素单独绘制更清晰的眉眼、嘴角和浅蓝爪尖。
- Blender 的 Cycles 在 CPU 上渲染全部帧需要较长时间。只试一套可加 `--outfit berry`。未安装 Open Image Denoise 时，可以只安装 `requirements.txt` 并传入 `--no-denoise`。改动模型后请用新的 `--build` 目录，避免 `--resume` 复用旧画面。
- 原生格式共享同一批像素和点击位置。先构建 `windows`，再运行 `linux` 和 `macos`。生成文件默认在 `dist/`，各平台导出可在同一台机器上完成。

再运行 `python make.py homepage` 可构建互动网页和可离线打开的预览包。运行 `python make.py pointers companions` 可构建三平台跟随版，需要 MinGW-w64。各系统可以独立打包，步骤见 [构建与验证](docs/VERIFY.md)。

完整工程在 [art](art/)，指针编码与打包在 [src](src/)，官网在 [site](site/)，离线工作室在 [web](web/)。官网从 [gh-pages 分支](https://github.com/taekchef/snowberry/tree/gh-pages) 发布，详见[部署与复核](docs/PAGES.md)。

## 许可与来源

本项目使用 AI 辅助建模、动画编排和开发。没有提取游戏资源，也没有收录其他创作者的指针文件、截图或模型。

[MIT 许可](LICENSE) 只适用于源代码。同人美术资产仅限非商业用途。雪美（ゆきみ / Flurry）及《动物森友会》相关权利归任天堂等原权利人。本项目为非官方同人创作，代码许可不授予角色、商标、衍生模型或动画的使用权。详见 [作品说明](art/NOTICE.txt)。

## Disclaimer & License

Snowberry is an unofficial fan project. It is not affiliated with, endorsed by, or sponsored by Nintendo. Nintendo owns the copyright in Flurry and the original Animal Crossing characters.

The [MIT License](LICENSE) applies only to this project's source code. Fan artwork, including character models, textures, renders, and animations, is excluded from the MIT License and is for **non-commercial use only**. This project grants no rights to third-party intellectual property. See the [Third-Party Intellectual Property Notice](art/NOTICE.txt).
