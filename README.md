# Snowberry · 雪美的草莓指针

轻轻挪动鼠标，雪美迈着小碎步。甩快一点，她会把两只爪子收在身后跑起来。突然停下，她睁圆眼睛，晃一下才站稳。

[跟随动作短片](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.0.0/Snowberry-Motion.mp4) · [X11 虚拟桌面实录](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.0.0/Snowberry-X11.mp4) · [动作索引](docs/ACTIONS.md) · [造型与动作参考](docs/REFERENCES.md)

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/reactions.png">
  <img alt="雪美的十种跟随动作，慢走、快跑、急停、送心、害羞、跳舞、追蝴蝶、闻花香、唱歌和打盹" src="https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.0.0/Snowberry-Reactions.webp">
</picture>

## 选一种玩法

- **系统指针**随操作切换。鼠标移到文字上，雪美翻开自然图鉴。移到链接上，她把爱心捧给你。无需启动跟随程序。
- **桌面跟随**根据鼠标移动和点击播放动作。搭配系统默认指针或随包提供的草莓工具图标，就能让一只雪美跟着你。角色有惯性，系统点击位置始终跟手。

草莓装和雏菊毛衣共用一套三维动作。每套有 32 段指针循环和 10 段跟随反应。操作系统和具体应用能自动切换的指针种类各有不同。[看面部表情和道具细节](docs/expressions.png)

| 平台 | 指针包 | 安装 |
| --- | --- | --- |
| Windows 10 / 11 | `Snowberry-Windows.zip` | 打开 Berry 或 Daisy，双击 `Install.cmd`，按 Y，再在「鼠标属性 → 指针」选择方案并应用。[安装和恢复](docs/INSTALL.txt) |
| macOS | `Snowberry-macOS.zip` | 需要 Mousecape。按系统版本选择一个 `.cape` 文件导入。动画按原时长均匀采样，最多 24 帧。[兼容范围和恢复](docs/MACOS.md) |
| Linux | `Snowberry-Linux.tar.gz` | 解压后进入 `Snowberry-Linux`，运行 `python3 install.py`，在桌面设置里选择主题。Xcursor 有动态和静态版。[桌面环境说明](docs/LINUX.md) |

Windows 包包含 17 个系统位置和 15 个可选工具。Linux 有 32 个基础图案及应用别名。Mousecape 采用 24 组角色动作，保留系统的沙滩球。**原生指针文件仅按角色和时钟播放**。按速度启动的跑步、急停和连点需要独立跟随程序或网页版。

## 桌面跟随

慢慢移动，接着加速、急停。单击看她送心，双击捧脸，连点三下跳舞。试着按住拖动，松手后她会鞠个躬。放着不动，她会好奇地追看蝴蝶、观察雏菊、哼歌，最后打盹。

| 平台 | 跟随版使用方法 |
| --- | --- |
| [Windows x64](companion/windows/README.md) | 完整解压 `Snowberry-Companion-Windows.zip`，运行 `Snowberry-Companion.exe`。从托盘菜单换装、调整大小或退出。程序未签名 |
| [macOS 12+ 实验版](companion/macos/README.md) | 完整解压 `Snowberry-Companion-macOS.zip`，用 Xcode 或 Command Line Tools 在本机编译。双击 `Snowberry.command`，以后打开 `Snowberry.app`。尚未在真实 Mac 桌面验证 |
| [Linux X11](companion/linux/README.md) | 解压 `Snowberry-Companion-Linux.tar.gz`，运行 `sh ./Snowberry.sh`。需要系统 Python、PyGObject 和 GTK 3。Wayland 请选系统指针包 |

跟随程序只在运行时读取本地指针和鼠标按键状态来选择动作，不上传或记录路径，不修改系统指针，不设置开机启动。角色窗口允许鼠标点击穿透。

## 自己动手

源代码在 `main`，预编译文件按版本放在 [downloads 分支](https://github.com/taekchef/snowberry/tree/downloads/v3.0.0)。只取源码可以用下面的命令。

```sh
git clone --single-branch --branch main https://github.com/taekchef/snowberry.git
cd snowberry
```

### 用自己的角色

[Cursor Kit](docs/ENGINE.md) 可单独使用。用原创的小草莓示例生成一个 Windows 动态指针，只需 Python 3.10 或更新版本，无需 Blender。

```sh
python -m pip install -r requirements.txt
python examples/berry.py build/frames --states arrow
python src/export.py build/frames build/windows --states arrow
python tests/validate.py build/windows --partial
```

导出完整的工具包和单文件离线工坊用 `python make.py kit`。只需要没有角色的 32 种草莓工具图案，用 `python make.py pointers` 即可得到三个平台的包。

### 从三维模型构建

想直接看动作曲线，可以下载 [草莓装 Blender 工程](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.0.0/Snowberry.blend) 或 [雏菊毛衣 Blender 工程](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.0.0/Snowberry-Daisy.blend)。两套造型也可导入支持 glTF 动画的工具，选择 [草莓装 GLB](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.0.0/Snowberry.glb) 或 [雏菊毛衣 GLB](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.0.0/Snowberry-Daisy.glb)。

建议使用 Blender 4.3.2 和 Python 3.12。依赖安装在虚拟环境中，确保 `blender` 可在命令行使用，或传入 `--blender` 的完整路径。建模、服装、表情、图鉴、花和蝴蝶均由代码生成。

```sh
python -m pip install -r requirements-render.txt
python make.py model glb
python make.py reactions render optical --resume
python make.py windows linux macos
```

- `model` 和 `glb` 生成两套可编辑工程并逐帧检查。打开 Blender 时间轴按标记选片段，20 fps，每套 1,752 帧。
- `reactions` 为跟随程序和官网生成动作序列。`render` 负责指针和转台。`optical` 为 32 / 48 像素单独绘制更清晰的眉眼、嘴角和浅蓝爪尖。
- Blender 的 Cycles 在 CPU 上渲染全部帧需要较长时间。只试一套可加 `--outfit berry`。未安装 Open Image Denoise 时，可以只安装 `requirements.txt` 并传入 `--no-denoise`。改动模型后请用新的 `--build` 目录，避免 `--resume` 复用旧画面。
- 原生格式共享同一批像素和点击位置。先构建 `windows`，再运行 `linux` 和 `macos`。生成文件默认在 `dist/`，各平台导出可在同一台机器上完成。

再运行 `python make.py homepage` 可构建互动网页和可离线打开的预览包。运行 `python make.py pointers companions` 可构建三平台跟随版，需要 MinGW-w64。各系统可以独立打包，步骤见 [构建与验证](docs/VERIFY.md)。

完整工程在 [art](art/)，指针编码与打包在 [src](src/)，官网在 [site](site/)，离线工作室在 [web](web/)。

## 许可与来源

本项目使用 AI 辅助建模、动画编排和开发。没有提取游戏资源，也没有收录其他创作者的指针文件、截图或模型。

工具代码与原创草莓工具图标按 [MIT](LICENSE) 开放。雪美（ゆきみ / Flurry）及《动物森友会》相关权利归任天堂等原权利人。本项目为非官方同人创作，代码许可不授予角色、商标、衍生模型或动画的使用权。详见 [作品说明](art/NOTICE.txt)。

**English.** Snowberry is an independent fan-made cursor project featuring Flurry, with Blender-generated poses, Windows ANI/CUR, Linux Xcursor and macOS Mousecape exporters. The MIT-licensed tooling works with your own artwork. Character rights are excluded.
