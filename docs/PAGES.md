# 官网与 GitHub Pages

[试用官网](https://taekchef.github.io/snowberry/) · [构建与验证](VERIFY.md) · [启动方法](START.txt) · [返回项目](../README.md)

## 官网和离线版

[小剧场](https://taekchef.github.io/snowberry/play.html)可以转身、换装和点播 16 个表情。模型随换装加载。手势画法见[图解](https://taekchef.github.io/snowberry/moves.html)。

要在本地生成完整站点，先按[构建步骤](VERIFY.md)准备图集、原生指针、GLB 和场景图，再运行以下命令。

```sh
python site/play.py
python site/build.py --sampler dist/Snowberry-Play.html --offline dist/Snowberry-Preview.zip
```

完整解压后双击 `Snowberry-Preview/index.html`。默认保留在线下载链接。添加 `--edition local` 后，网页显示本机使用图解，隐藏公开下载和复制链接。桌面包与预览 ZIP 分开保存。若把三个同版本的桌面包放在解压后的 `Snowberry-Preview` 文件夹旁边，可改用 `--edition bundled` 生成相对下载链接。两种模式都只影响 ZIP，`build/homepage` 仍是用于校验的常规静态站。脚本不执行发布。

## 分享下载页

在首页长按或右键点击系统名称，可以复制相应的下载页地址。[Windows](https://taekchef.github.io/snowberry/?os=Windows#get)、[macOS](https://taekchef.github.io/snowberry/?os=macOS#get) 和 [Linux](https://taekchef.github.io/snowberry/?os=Linux#get) 三个链接在手机上也会显示所选系统的下载和安装说明。省略 `os` 时，官网会按浏览器提供的平台选择。

## 直接打开一个动作

[点这里看雏菊毛衣送心](https://taekchef.github.io/snowberry/?outfit=daisy&clip=link&px=48&frame=8&rate=0.5#actions)。换装、暂停、逐帧查看或更改实际像素尺寸后，可以复制地址栏中的网址。图鉴和 3D 工坊用相同的参数传递选择。

| 参数 | 示例 | 含义 |
| --- | --- | --- |
| `outfit` | `berry`、`daisy`、`sailor`、`honey`、`lilac` | 草莓装、雏菊毛衣、海风水手服、蜂蜜小裙、丁香花裙 |
| `clip` | `link`、`tug`、`shiver` | [系统指针](../art/states.json)或[跟随反应](../art/reactions.json)中的动作 ID |
| `frame` | `8` | 停在第 8 帧，从 1 开始计数。省略则按播放偏好开始 |
| `px` | `48` | 系统指针的预览尺寸，支持 32、48、64 和 96 |
| `rate` | `0.5` | 预览速度，原生文件的帧率由工坊导出设置决定 |

在手机上左右滑动放大的画面可以切换动作。在电脑上按 Tab 聚焦动作列表，用方向键选择，Home 和 End 可以跳到开头和结尾。暂停时在两类动作间切换，图鉴会保留你选过的姿势，重新播放会清除这些临时记录。

## 分享工坊里的视角

打开[雪美的斜侧面](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=arrow&frame=1&yaw=-40&pitch=10&paper=night)，点一下模型，按数字键 0 回正，或用方向键逐步转动。点相机旁的链接图标，就能复制这一帧的官网链接。你可以继续播放，朋友打开后会停在刚才的帧号和视角。浏览器禁止复制时，画面下方会选中链接，按复制键或长按即可。

也可以直接打开[悬空踢腿的第 7 帧](https://taekchef.github.io/snowberry/studio.html?outfit=berry&clip=tug&frame=7&yaw=-15&pitch=10&tool=wait&figure=86&glyph=90&fps=15#maker)，调整雪美和沙漏的大小。选择系统会改变导出格式。回到图鉴仍保留跟随大小和间距，点「试试跟随」才会启用跟随。

| 工坊参数 | 示例 | 含义 |
| --- | --- | --- |
| `yaw`、`pitch` | `-40`、`10` | 水平转角与俯仰角，单位为度，影响指针导出 |
| `zoom`、`paper` | `1.16`、`night` | 模型查看倍率与底色，导出的指针保持透明 |
| `clay` | `1` | [白模侧脸](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=inspect&frame=23&yaw=-71&pitch=5&paper=night&clay=1&rate=0.5)用于立体预览和透明 PNG。指针保留原色。仅在 WebGL 2 可用时生效 |
| `tool` | `wait` | 系统用途的 ID，可以把跟随动作配给任一工具 |
| `figure`、`glyph` | `86`、`90` | 雪美大小和图标大小，单位为百分比 |
| `fps` | `15` | 导出帧率，可选 10、15、20、30 |
| `os` | `macOS` | 导出平台，取值与下载页一致。macOS 可再选 `mac=26` 或 `pt=48` |

[四分之一速看雪美悬空踢腿](https://taekchef.github.io/snowberry/studio.html?outfit=berry&clip=tug&rate=0.25&yaw=-24&pitch=9)。立体预览会在模型的关键帧间平滑转动关节，眨眼和道具显隐保留原来的切换时刻。暂停、选帧和拍照使用进度条上的编号，方便回到同一姿势。预览倍速和指针的导出帧率可以分别设置。

做正面指针时，在线工坊可以先用图鉴的动画绘制。[试试用雏菊毛衣翻图鉴的第 12 帧做指针](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=text&frame=12&px=48#maker)。此时就可以选帧和保存，三维模型载入后会保留你的选择。

自选角度要等模型载入。浏览器不支持 WebGL 2 时，官网工坊可以改用预渲染的正面动画，此时分享的是正面姿势。离线官网包也能生成公开链接，不会复制本机文件路径。

## 分享跟随体验

主页用 `#actions` 定位图鉴，`#fit` 定位跟随设置，`#get` 定位下载。`studio.html` 加上 `#maker` 直达「做成指针」。在跟随设置里可以[分享跟随体验](https://taekchef.github.io/snowberry/?follow=1&outfit=daisy&size=48&gap=4&threshold=0.8)。其中 `size` 是跟随角色的画布大小，`gap` 是间距，`threshold` 调节起跑速度阈值。系统开启减少动态效果时可手动启用。

跟随设置的小样按桌面比例摆放一枚 32 像素的草莓和角色。两者的位置从指针的实际点击点起算，`gap` 代表额外留出的间距。选「悬空踢腿」或「弹落地」可以查看长拖时帽顶对准点击点的样子。真正移动时还有惯性和边缘避让。手指操作时会为指尖多留一些空间。

页面的播放器来自 [site/motion.js](../site/motion.js)。固定预览可用 `setRate(rate)` 调整播放速度，`seek(index)` 定位并暂停，`enable(true)` 继续播放。回调 `onFrame(index, count, id, flip)` 提供绘制帧、总帧数、动作 ID 和当前是否水平镜像。代码里的帧下标从 0 开始，网址和界面从 1 开始。逐帧与变速操作不会影响桌面跟随。

## GitHub Pages 配置

以下是已取得相应发布权限和素材许可时的站点配置参考。代码许可见 [LICENSE](../LICENSE)，角色相关范围见 [NOTICE](../art/NOTICE.txt)。

1. 按[构建说明](VERIFY.md)生成网页，在本机测试 `build/homepage/`。它包含自己渲染的图集、三维模型、预览录屏、图标和网页代码，全部以相对路径加载。直接把 `site/` 当作发布目录会缺少素材。
2. 检查 `site/index.html` 的 canonical、分享卡片、源码和下载链接，以及 `site/app.js` 中的仓库、版本和下载地址。自己的分支需同步更新这些地址和相关测试。下载包在 `downloads/v<版本号>/` 对应的 Git 分支和目录，更新页面前先核对文件和 SHA-256。
3. 把 `build/homepage/` **里面**的文件发布到独立的 `gh-pages` 分支根目录，附一个空的 `.nojekyll`。只发布生成的静态文件。构建缓存、源码、第三方参考图均不进入该分支。
4. 在仓库「Settings → Pages」选择「Deploy from a branch」，设置 `gh-pages` 和 `/ (root)`。构建完成后，匿名打开 `https://<账号>.github.io/<仓库名>/`，再测试带参数的动作链接、换装和各平台的下载。遇到缓存时可先比对线上 `index.html` 与本地文件的 SHA-256。

构建脚本从首页读取 `canonical` 地址，生成工坊的分享链接和封面地址。请保留网址末尾的斜杠。首页、小剧场和手势页使用 `media/share-flight.jpg`，原图在 `docs/share.jpg`。旧链接 `media/share.jpg` 也会更新。工坊使用通用封面 `media/studio.jpg`，打开链接后才显示指定的姿势。

构建时会根据脚本和样式的内容生成 `?v=` 版本参数。动作表、模型、图集和录屏共同使用一组版本号，换装和导出时也按同一版本读取。修改文件后重新构建并同步完整目录，就能让以前访问过的浏览器更新缓存。

完整解压 `Snowberry-Preview.zip` 即可在支持本地文件的浏览器里打开 `index.html`。离线版把模块合并成本地脚本，工坊无需从外部 CDN 获取库。点击下载包、源码或外部文档链接仍需要联网。
