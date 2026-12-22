# Snowberry · 雪美的草莓指针

[3.7 的新变化](docs/MOTION-PREVIEW.md) · [看五套衣服的动作演示](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Motion-Preview.mp4) · [转一圈看脸型](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Orbit.mp4)

轻轻挪动鼠标，雪美迈着小碎步。斜着往上提，她踮起脚来够你。松开鼠标，画一颗爱心，等她回你一个飞吻。

**[官网试用](https://taekchef.github.io/snowberry/)**　·　[带她回家](https://taekchef.github.io/snowberry/#get)　·　[3D 工坊](https://taekchef.github.io/snowberry/studio.html?outfit=honey&clip=love)　·　[3.7 下载与更新](https://github.com/taekchef/snowberry/releases/tag/v3.7.0)　·　[English](docs/EN.md)

<picture>
  <source media="(max-width: 600px)" srcset="docs/looks-mobile.png">
  <img alt="同样大小的雪美换上草莓装、雏菊毛衣、海风水手服、蜂蜜小裙与丁香花裙，下方是指针搭配示例" src="docs/looks.png">
</picture>

## 先看一眼

- **[点播新表情](https://taekchef.github.io/snowberry/play.html)**　从发抖到偷吃草莓，一共 16 段。点「转一转」看侧脸，拖进度条看细节。手机也可以直接玩。
- **[试试跟随](https://taekchef.github.io/snowberry/?follow=1&outfit=sailor)**　斜着挪、按住拖、松开手。在[动作图鉴](https://taekchef.github.io/snowberry/#actions)里换衣、慢放或逐帧看。
- **[照着画手势](https://taekchef.github.io/snowberry/moves.html)**　画爱心、圆圈、大写 Z，或者晃两下。

[下载离线小剧场](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Play.html) · [离线 3D 查看器](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-3D.zip) · [四页安装图解](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Guide.pdf) · [64 个动作](docs/ACTIONS.md) · [造型参考](docs/REFERENCES.md)

## 带她回家

按电脑系统下载一个包，里面已有草莓指针和桌面跟随。请先核对[来源与校验值](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/SHA256SUMS.txt)，完整解压后再运行。

| 系统 | 打开方式 | 恢复原指针 |
| --- | --- | --- |
| [Windows 10 / 11 x64](companion/windows/README.md) · [看图](docs/guide-Windows.png) | 解压 [`Snowberry-Companion-Windows.zip`](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Companion-Windows.zip)，在 `Snowberry-Companion` 中双击 `Snowberry.exe`。未签名，无需管理员权限。 | 任务栏右下角点雪美 → 退出雪美 |
| [macOS 12+ 实验版](companion/macos/README.md) · [看图](docs/guide-macOS.png) | 解压 [`Snowberry-Companion-macOS.zip`](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Companion-macOS.zip)，首次双击 `Snowberry.command`，确认后按 Y 回车。按提示安装 Apple 命令行工具后重新运行。启动只开启跟随。另装 [Mousecape](https://github.com/alexzielenski/Mousecape/releases)，点菜单栏雪美 → 草莓指针 → 导入到 Mousecape，选中 Snowberry Strawberry，点 **Capes → Apply Cape**。 | 在 Mousecape 按 ⌘R 恢复默认指针，再从菜单栏退出雪美 |
| [Linux](companion/linux/README.md) · [看图](docs/guide-Linux.png) | 解压 [`Snowberry-Companion-Linux.tar.gz`](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Companion-Linux.tar.gz)，在有 `Snowberry.sh` 的文件夹打开终端，运行 `sh ./Snowberry.sh`。需要 Python 3、GTK 3 和 PyGObject。 | X11 点「退出」。Wayland 在系统设置中切回原主题 |

**升级到 3.7**　退出旧版，完整解压到新文件夹。Mac 用户重新运行新文件夹里的 `Snowberry.command`。已应用的纯草莓主题可以继续用。Mac 默认开启「实时 3D」，关掉就能切到逐帧动画。Wayland 请在系统光标设置里选带 3.7.0 的雪美主题。

macOS 版需要在本机编译，尚待实机验证。Linux 在 **X11** 下提供跟随和手势，**Wayland** 下可安装包含雪美的系统指针主题。个别程序自绘指针，可能看不到主题。若此前装了带雪美的旧指针，先切回原方案，以免出现两只。

## 和她打招呼

| 动一动 | 看她做什么 |
| --- | --- |
| 左右、上下、斜着走，加速后停住 | 小跑、抬头、俯身、扑腾、滑翔、急停 |
| 按住拖远，再松开 | 抱住草莓，悬空踢腿，落地回弹 |
| 不按键，快速左右或上下晃两个来回 | 缩起身子，冷得直发抖 |
| 画爱心、圆圈或大写 Z，停一下 | 飞吻、星星眼、打哈欠 |
| 把鼠标停在一旁 | 有时扫地、浇水、偷吃草莓，有时困得睡着 |

桌面手势触发后等 4 秒再试。手势只在本机处理，当前笔画的相对位移暂存在内存。可以关闭点击、拖动和手势。桌面跟随的角色默认 64，间距 8，可选 40、48、64、80、96 五档大小和 4、8、16 三档间距。指针点击位置随工具尖端，雪美不会挡住点击。

每套有 32 个指针动作、16 个跟随动作和 16 个表情。系统指针主题按应用请求切换样式。跟随程序根据移动和点击响应。想指定某一帧，打开 3D 工坊，调整视角、角色和工具比例，导出 Windows ANI / CUR、Mousecape 方案或 Linux Xcursor 主题。

## 用自己的角色

[下载通用工具包](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-CursorKit.zip)，内附草莓示例。打开 `Snowberry-Maker.html`，导入自己有权使用的透明图像即可制作指针。[工具文档](docs/ENGINE.md) 介绍离线工坊和命令行用法。

```sh
python -m pip install -r requirements.txt
python make.py kit
python examples/berry.py build/frames --states arrow
python src/export.py build/frames build/windows --states arrow
python tests/validate.py build/windows --partial
```

## 从源码构建

建议使用 Blender 4.3.2、Python 3.12 和独立虚拟环境。每套工程有 64 个时间轴标记，共 2,536 帧，原始节奏为每秒 20 帧。仅看三维表演时可以跳过耗时的 Cycles 渲染。

```sh
python -m pip install -r requirements-render.txt -r requirements-browser.txt
python -m playwright install chromium webkit
python make.py glb
python site/play.py
```

要复现 3.7，使用干净的构建目录，或从[附五套模型的源码包](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Source-Models.zip)开始，按[发布构建步骤](docs/MOTION-PREVIEW.md)生成可编辑工程、动画、指针和网页。桌面程序的构建与验证还需要对应的编译器和系统依赖，详见 [构建与验证](docs/VERIFY.md)。生成文件默认写入 `dist/`。

```sh
python make.py model garden webgl --resume
python make.py windows pointers
python site/build.py --sampler dist/Snowberry-Play.html --offline dist/Snowberry-Preview.zip
python make.py companions
```

[网页与离线版本](docs/PAGES.md) · [角色工程](art/build.py) · [交互测试](tests/follow/check.py) · [Windows 指针方案](docs/INSTALL.txt) · [Mousecape](docs/MACOS.md) · [Xcursor](docs/LINUX.md)

## 权利与来源

本项目使用 AI 辅助建模、动画编排和开发。没有提取游戏资源，也没有收录其他创作者的指针文件、截图或模型。

### 版权声明

Snowberry 是出于个人兴趣制作的**非官方、非商业同人项目**。本项目与任天堂株式会社（Nintendo Co., Ltd.）无隶属关系，未获任天堂授权、赞助或背书。

雪美（ゆきみ / Flurry）及《动物森友会》原作角色的著作权归任天堂所有。相关商标及其他知识产权归各自权利人所有。

[MIT 许可](LICENSE) 仅适用于本项目的源代码。指针图像、角色模型、纹理、渲染图和动画等同人美术素材不在 MIT 许可范围内，**仅限非商业用途**。本项目不授予使用任天堂或其他第三方知识产权的许可。详见[作品说明](art/NOTICE.txt)。

## Disclaimer & License

Snowberry is an unofficial, non-commercial fan project. It is independent of Nintendo and has not been authorized, sponsored, or endorsed by Nintendo.

Nintendo owns the copyright in Flurry and the original Animal Crossing characters. Trademarks and other intellectual property belong to their respective owners.

The [MIT License](LICENSE) applies only to this project's source code. Fan artwork, including cursor images, character models, textures, renders, and animations, is excluded from the MIT License and is for **non-commercial use only**. This project grants no license to use intellectual property owned by Nintendo or other third parties. See the [Third-Party Intellectual Property Notice](art/NOTICE.txt).
