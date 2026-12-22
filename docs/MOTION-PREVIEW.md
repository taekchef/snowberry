# Snowberry 3.7 · 雪美的新模样

[官网试用](https://taekchef.github.io/snowberry/?follow=1) · [三平台下载](https://github.com/taekchef/snowberry/releases/tag/v3.7.0) · [四页安装图解](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Guide.pdf) · [五套衣服的动作演示](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Motion-Preview.mp4)

## 看看这次的变化

两耳之间的弧线更缓，眼尾旁的脸颊更饱满。双眼之间向内收，口鼻从更低的位置向前鼓起。[转一圈](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Orbit.mp4)可以看到这些变化。

官网点「试试跟随」，斜向移动、急转弯、按住拖远再松开。支持实时 3D 的设备上，转身会经过正面，落地后有短暂的回弹。浏览器无法绘制或速度过慢时会自动切换到逐帧动画。Windows 和 Linux 桌面包使用新版逐帧动画。

[离线双屏对照](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-AB.html)和[脸部截面](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Sections.html)比较的是这个项目的 3.6 和 3.7 两个模型。下载后在桌面浏览器打开，若看到源代码，请先把文件保存为 HTML。

- 双屏对照里点「斜侧」「低头」「背面」，再点「看灰模」。拖动旋转，空格播放或暂停。点「跟着我」可以同时测试两个版本。
- 截面里先选「眼睛」，再向下拖动左图的虚线。右边红色虚线是 3.6，绿色实线是 3.7。两个版本共用坐标系。详见[造型参考](REFERENCES.md)。

## 升级

退出旧程序，把新包完整解压到另一个文件夹。保留旧文件夹，想换回去时先退出新版。

- **Windows**　双击 `Snowberry.exe`。到屏幕右下角点雪美头像就能换衣服。
- **Mac**　双击新文件夹里的 `Snowberry.command`，确认可信后按 Y 再回车。已换好的草莓指针可以继续用。第一次换箭头请按[图解](guide-macOS.png)导入并应用 Mousecape 主题。「实时 3D」默认开启，取消勾选可使用同款逐帧动画。Mac 版需要本机编译，尚待 Mac 真机验证。
- **Linux**　在解压后的文件夹里执行 `sh ./Snowberry.sh`。X11 支持独立跟随和手势。Wayland 请安装主题，在系统光标设置中选择名称带 3.7.0 的 Snowberry 主题。

## 从源码构建

使用 Python 3.12、Blender 4.3.2 和新版 Node.js。可以下载[源码及五套模型](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Source-Models.zip)，其中的 `build/model/<服装>/Snowberry.glb` 可直接用于下列步骤。仅下载[源码](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Source.zip)时，请在安装依赖后先运行 `python3 make.py glb`。

```sh
python3 -m pip install -r requirements-render.txt -r requirements-browser.txt
python3 -m playwright install chromium webkit
python3 -m unittest discover -s tests -p 'test_*.py'
python3 tests/check_eye_surface.py build/model/daisy/Snowberry.glb
node tests/live.mjs build/model/berry/Snowberry.glb
node tests/check_pose_bounds.js build/model --smooth
```

从干净的构建目录开始。每套服装有 64 个动作，共 2,536 帧。WebGL 版直接从 GLB 绘制，单独记录每帧的校验值。中断后可以继续。Cycles 的 `render reactions optical` 仍可单独使用，请把两套缓存放在不同目录。

```sh
python3 make.py model garden webgl --resume
python3 tests/check_clearance.py --cache build --webgl
python3 make.py windows pointers viewer
python3 site/play.py
python3 site/build.py --sampler dist/Snowberry-Play.html
python3 tests/check_homepage.py build/homepage --cache build --build build
```

`python3 make.py viewer` 会生成独立的 `Snowberry-3D.zip`。需要一同打包源码和模型时，在 Git 仓库根目录运行 `python3 src/release.py source-models`。该命令读取当前提交，核对 `dist/` 和 `build/model/` 中的五个 GLB。

按[平台依赖](VERIFY.md)准备编译器后执行 `python3 make.py companions`。单独构建 [Mac 版](../companion/macos/BUILD.md)可以在准备好 GLB 和指针后执行 `python3 make.py live_macos`。显卡、系统和 WebKit 版本可能影响渲染结果。

双屏对照需要另一份 3.6 工程。将 `OLD` 改为其中包含 `web` 和 `build` 的文件夹。

```sh
OLD=/path/to/3.6/Snowberry-Motion
python3 site/compare.py --previous "$OLD" --previous-version 3.6 --models build/model --out dist/Snowberry-AB.html
python3 site/sections.py --previous "$OLD/build/model/daisy/Snowberry.glb" --current build/model/daisy/Snowberry.glb --out dist/Snowberry-Sections.html
```

非官方同人项目。MIT 仅覆盖[源代码](../LICENSE)，角色和同人美术资产的使用范围见[作品说明](../art/NOTICE.txt)。
