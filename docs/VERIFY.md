# 构建与验证

[返回项目首页](../README.md)

[复现 3.7 的 WebGL 动画和桌面包](MOTION-PREVIEW.md) · [Mac 实时版](../companion/macos/BUILD.md)

## 环境

使用 Blender 4.3.2 的后台模式、Python 3.12、Pillow、NumPy 和 resvg-py。普通图像导出安装 `requirements.txt`，Cycles 降噪还需 `requirements-render.txt`。浏览器测试用 `requirements-browser.txt`、Chromium 和 WebKit。网页的几何检查使用 Node.js 18 或更新版本。视频演示用 FFmpeg（含 libx264）与 Noto Sans CJK，可通过环境变量 `SNOWBERRY_FONTS` 指向包含 `NotoSansCJK-Bold.ttc` 和 `NotoSansCJK-Regular.ttc` 的目录。

以下检查使用 Python 断言，请保持默认模式。长时间渲染可用 `--resume` 跳过已生成的帧。不要对改过模型的旧帧缓存使用此选项。

## 先检查动作，再渲染

```sh
python -m unittest discover -s tests -p 'test_*.py'
python make.py model glb
blender -b --disable-autoexec --factory-startup --python-exit-code 1 -t 1 -P tests/check_mouth.py -- --art art dist/Snowberry.blend dist/Snowberry-Daisy.blend
blender -b --disable-autoexec --factory-startup --python-exit-code 1 -t 1 -P tests/check_ears.py -- dist/Snowberry.glb dist/Snowberry-Daisy.glb
blender -b --disable-autoexec --factory-startup --python-exit-code 1 -P tests/check_brows.py -- dist/Snowberry.glb dist/Snowberry-Daisy.glb
blender -b --disable-autoexec --factory-startup --python-exit-code 1 -P tests/check_neck.py -- --smooth dist/Snowberry.glb dist/Snowberry-Daisy.glb
blender -b --disable-autoexec --factory-startup --python-exit-code 1 -P tests/import_glb.py -- dist/Snowberry.glb dist/Snowberry-Daisy.glb
node tests/check_pose_bounds.js build/model --smooth
```

`model` 会用独立的 Blender 进程重新打开工程，对照控制器检查时间轴上每一帧的位移、头部和身体旋转、缩放和道具显隐。GLB 读回检查关键帧、蒙皮、转向和动作总时长。几何测试覆盖每套 64 个片段，按可见顶点相对相机中心的最大半径计算旋转视角下的取景范围。

[test_face_profile.py](../tests/test_face_profile.py) 检查前额、眼下、脸颊和下巴的曲线，以及耳后到领口的过渡是否平顺。[check_mouth.py](../tests/check_mouth.py) 检查六种口形，分别测量嘴线与脸部、舌头与口腔之间的间距。可见部分要留出间隙，嘴角边缘还需要向内折回皮肤，避免侧面露出缝隙。上面的命令会同时检查两份工程和由源码生成的常规版、小尺寸版。

[check_ears.py](../tests/check_ears.py) 从 GLB 读回网格和耳朵的动作。它在原帧及帧间检查每只耳根的三个连接点，再用渲染相机的方向检查草莓帽是否挡住耳窝中央。另在静止的头部坐标里，从正面、左右 70° 和左右 90° 投射平行射线，检查粉色内耳可见面积是否随转头缩小。这里测的是几何遮挡，实际画面还会受到俯仰、毛色与灯光的影响。

`glb` 还会调用 [check_neck.py](../tests/check_neck.py)。每套衣服有 2,536 个姿势，先在下巴中央及周围 12 个点测量头与身体、衣领的交叠，再从正面、斜侧、侧面、背面和俯仰共 13 个视角检查头宽中央 40% 的五条纵线，包含桌面跟随视角。加上 `--smooth` 后每帧区间取四个时刻，五套合计 659,360 次姿势投影，另检查静止姿势。它能发现交叠丢失、下颌过平和转头时下巴偏移过大的情况。灯光形成的暗线和脸型是否自然仍要看成片。

[check_brows.py](../tests/check_brows.py) 逐帧测量两条薄荷眉到额头表面的间距。普通和小尺寸模型都检查可见顶点和边缘渐隐三角形的重心。五套服装共用头部网格。指定 GLB 时，脚本还会直接读回导出的网格和旋转轨迹，在每对相邻帧之间多取三个时刻，包括循环末尾接回第一帧的过程。间距出现负值，说明有一部分眉毛陷进了额头。

加上 `--smooth` 后，肩颈和取景测试还会检查相邻关键帧之间的 1/4、1/2 和 3/4 位置。五套造型共 50,720 个采样，每个采样检查八个肩颈视角。网页测试直接读 GLB 的时间点，核对旋转经过的角度、平移、缩放和道具切换时刻，再检查所有可见顶点的范围。测试结束后，下载用的 GLB 必须保持字节不变。

只看关键动作时，可以先做这组小图。

```sh
blender -b --disable-autoexec --factory-startup --python-exit-code 1 -P art/build.py -- --costume daisy --states walk run brake joy shy curious inspect unavailable sing --fraction 0.15 0.38 0.68 --out build/sample --size 384 --samples 12
```

## 生成与核对各平台文件

```sh
python make.py reactions render optical --resume
python tests/check_clearance.py --cache build
python make.py windows linux macos pointers
python tests/validate.py build/berry/windows --archive dist/Snowberry-Berry.zip
python tests/validate.py build/daisy/windows --archive dist/Snowberry-Daisy.zip
python tests/check_macos.py --build build --archive dist/Snowberry-macOS.zip
python tests/check_linux.py --build build --archive dist/Snowberry-Linux.tar.gz
```

- `check_clearance.py` 按实际导出位置拆开角色与工具图层，核对四档尺寸的留白和相对比例。用 `--json geometry.json` 保留各尺寸的统计结果。角色高度和工具长边都取可见轮廓的包围盒，透明度达到 128/255 的像素计入轮廓。
- `min_margin` 量角色白边到画布边缘的距离。`min_body_gap` 和 `min_outline_gap` 分别量工具到角色本体、工具到白边的空像素数，按相邻八个方向计算。数值为 0 表示像素紧邻，两层只要共用一个可见像素，检查就会报错。另行核对点击点是否落在工具上。
- 每套指针循环提供 1,360 帧，每个 Windows 文件内置四种分辨率。解析 RIFF、嵌套 CUR、32 位 DIB 和 AND 掩码，检查时间、透明边界、热点和方案顺序。
- Linux 默认用 libXcursor 把导出结果逐像素读回。安装了 libwayland-client、libwayland-server、libwayland-cursor 和 Xvfb 的 Linux 主机还可在最后一行追加 `--wayland --xvfb /usr/bin/Xvfb`。这会在隔离环境中核对共享内存图像和屏幕上的指针。
- macOS 在跨平台测试中解开每个属性列表和 PNG 垂直帧条，检查两档比例的像素、热点、时长和系统标识。实际可用性需要在对应版本的 macOS 上用 Mousecape 导入测试。
- Windows 可在真实系统上运行每个方案内的 `Test-Windows.ps1` 做只读绘制测试。兼容层的测试不代表所有 Windows 版本和硬件组合的行为。

## 桌面跟随与配套指针

从仓库根目录运行 [跟随轨迹测试](../tests/follow/check.py)，无需先渲染模型。它用同一组坐标、按键状态和时钟驱动 Windows、macOS、Linux 和网页各自的动作与定位代码。测试进程不读取真实鼠标，也不创建桌面窗口。

```sh
python tests/follow/check.py
python tests/follow/check.py --engines linux web
python tests/follow/check.py --json > follow.json
```

第一条命令同时测试四端，需要 Python、Pillow、C11 编译器 `cc`、Swift 编译器 `swiftc` 和 Node.js。只装了部分工具时可以用第二条命令选平台。第三条命令将输入和逐帧结果写入 JSON。每条记录依次是动作、从 0 起算的帧号、是否镜像、角色画布左上角的横纵坐标。macOS 从屏幕左下角换算为左上角原点，单位为点。

测试以 60 Hz 回放 39 条轨迹。每端共 8,388 个样本，覆盖八个方向、连续点击、缓慢斜移、停步后轻颤、长拖、换向和落地。贴近下边缘和右下角的两条路径会报告相邻采样间最大的横向位移。另用四种尺寸重测边角，检查角色不会越界、盖住点击点或突然跳过半个身位。这里测的是动作逻辑，原生窗口和安装流程仍需另测。

`python tests/check_renders.py build/berry/reactions --mode reactions` 会逐帧检查「悬空踢腿」的换向。把透明度加权的角色重心投影到 64 像素画布，分别衡量直接翻转、错开半个摆动周期翻转，以及翻转时恰好往前播放一帧的水平位移。后两项分别要求小于 2 和 3 像素。把 `berry` 换成 `daisy` 可以检查另一套衣服。此数值仅反映姿势切换，不含鼠标移动和窗口跟随距离。

完成 `glb`、`webgl`、`windows` 和 `pointers` 后即可构建桌面整合包。`reactions` 和 `render` 可在另一目录生成 Cycles 版。Windows 需要 MinGW-w64，macOS 的源码包由最终用户在本机完成最后一步编译。各目录的 README 列出依赖和使用方式。

```sh
python companion/windows/build.py --pointers build/pointer --smoke
python tests/companion_win.py --zip dist/Snowberry-Companion-Windows.zip --pointers build/pointer
python companion/linux/build.py --native build --pointers dist/Snowberry-Pointers-Linux.tar.gz
python companion/linux/test_motion.py
python companion/linux/check_package.py dist/Snowberry-Companion-Linux.tar.gz --build build --native build --pointers dist/Snowberry-Pointers-Linux.tar.gz
python make.py live_macos
```

可用 `python make.py pointers companions` 一次生成三种配套工具和跟随程序。Windows 编译器和资源编译器可分别用环境变量 `MINGW_CC` 和 `MINGW_WINDRES` 指定。要运行单独的 Windows 本机测试程序，请使用上面的 `--smoke`。

复查跟随时，可以先斜着快速移动，再放慢到每 50 毫秒横、竖各走 1 像素。继续朝同一方向走，雪美应保持步态。停下后只在相邻像素间抖动，她应收步，过一会儿进入休息动作。若一直按住主键悬拖，仍应保持悬空，松手才落地。

Windows 的 `companion-smoke.exe` 会在悬拖时让显示器缓存失效，检查重新查询工作区后仍能接着拖。实机还需在两块缩放不同的屏幕间往返，确认跨屏时不会提前松手。Linux 的位置测试覆盖靠近底边才开始悬拖的路径。macOS 可以在有 Swift 编译器的其他系统测试动作逻辑，窗口行为仍需在 Mac 上验证。

## 官网与离线试用

完成 `glb`、`reactions`、`render`、`windows` 后执行以下命令。

```sh
python make.py homepage
```

`build/homepage/` 是静态网页目录。图鉴按需加载 WebP 图集，换装、跟随和转台在浏览器本地运行。相同的静态内容也会打包到 `dist/Snowberry-Preview.zip`。完整解压后直接打开 `index.html`，离线版本不依赖服务器或 ES 模块加载。下载和参考链接需要联网。重新部署到自己的域名时，请同步更新 `site/index.html` 的分享图片地址及 `site/app.js` 的下载地址。

构建会比对动作图集与原始渲染帧的透明通道，并校验五套造型、32 款指针、四档尺寸的 27,200 帧像素和落点。单独验证可使用以下命令。

```sh
python tests/check_homepage.py build/homepage --cache build --build build
node tests/check_pose_bounds.js build/model build/homepage
python tests/site_motion.py --chrome /usr/bin/chromium
python tests/browser_studio_start.py build/homepage
python tests/browser_homepage.py build/homepage --capture build/layout
python -m zipfile -e dist/Snowberry-Preview.zip build/portable
python tests/browser_homepage.py build/portable/Snowberry-Preview
npm install --prefix build/ui --ignore-scripts --no-save linkedom@0.18.12
NODE_PATH="$PWD/build/ui/node_modules" node tests/site_ui.mjs build/homepage
NODE_PATH="$PWD/build/ui/node_modules" node tests/site_ui.mjs build/homepage --shared
NODE_PATH="$PWD/build/ui/node_modules" node tests/site_ui.mjs build/homepage --shared --invalid
NODE_PATH="$PWD/build/ui/node_modules" node tests/site_ui.mjs build/homepage --shared --reduced
```

- 给静态资源检查加上 `--dist dist` 可核对三个平台的六个下载包与源码包的校验值。`site_motion.py` 使用合成图测试变速、转向、点按、镜像同帧、暂停和慢加载。
- 工坊按需加载 `scene.js`。打包脚本把 GLB 二进制区每 12 字节分成一行，按列保存相邻字节的差值，再用 gzip 压缩。网页还原原始字节后再显示和下载。旧版直接压缩的 GLB 也可以打开。`test_scene_packet.py` 覆盖两种格式、尾部不足一行和损坏的文件头。
- 给 `check_pose_bounds.js` 加上网页目录，会用浏览器的解码代码还原五个模型，与原始 GLB 逐字节比较，再用逐帧三维变换核对官网中的脚底投影。地面阴影只在网页显示，导出的指针保留透明背景。
- `browser_homepage.py` 在本机临时服务器的 `/snowberry/` 子路径上测试 17 种屏宽、人物和脚底阴影对齐、键盘和触摸操作、实际落点、图鉴与工坊之间的选帧和尺寸传递。它还会将斜侧视角、自定义比例和导出选择传回图鉴，重新打开工坊后逐像素比对预览。浏览器允许本地文件时，可在解压目录的测试命令后追加 `--offline`，以断网模式直接打开 `file://`。
- 在支持 WebGL 2 的浏览器中，上述测试会暂停雏菊毛衣模型的请求，检查正面动画能否先行导出带四档尺寸的 CUR。恢复请求后核对模型选帧和指针像素。
- 可选的 Node.js 测试需要 22.7 或更新版本，在离线 DOM 中点击 320 种动作和服装组合、试用每个尺寸和落点。把 `build/homepage` 换成解压后的 `build/portable/Snowberry-Preview` 可复测离线脚本。

只有改动首页代码时，可用 `python site/build.py --pages-only` 快速更新已有的 `build/homepage/`。更新了姿态、衣服或工坊时要完整重建。官网分享图在 `docs/share.jpg`，由项目渲染的雪美形象配合 AI 生成。更新后重新运行网页构建即可。`python src/cover.py` 另存五套衣服的合影到 `dist/Snowberry-Lineup.jpg`。公开发布见 [GitHub Pages](PAGES.md)。

## 离线试玩与图解

只需五套 GLB 和浏览器即可生成三维小剧场。第一次运行会在本机通过 WebGL 绘制 80 张小图。浏览器不可用 WebGL 时，成品会显示这些选帧。更换模型、动作或着色器时缩略图缓存会自动更新。下列命令假设已经生成图集和系统指针。常规静态站与本地压缩包同时构建。仅本地版隐藏公开下载。

```sh
python site/play.py
python tests/browser_play.py dist/Snowberry-Play.html build/check-play
python tests/browser_play.py dist/Snowberry-Play.html build/check-flat --no-gl
python site/build.py --offline dist/Snowberry-Preview.zip --sampler dist/Snowberry-Play.html --edition local --resume
python tests/browser_play.py build/homepage/play.html build/check-theatre --site
python tests/browser_play.py build/homepage/play.html build/check-album --site --no-gl
python -m zipfile -e dist/Snowberry-Preview.zip build/private
python tests/browser_guides.py build/private/Snowberry-Preview --capture build/print --local
python site/gesture_card.py dist/Snowberry-Play.html build/print
python site/handbook.py build/print --out dist/Snowberry-Guide.pdf --local --gestures
python site/guide.py build/private/Snowberry-Preview --out docs --local
```

`build/print/Gestures.html` 可独立离线查看。图解生成器用三种速度重放四条示范路径，确认它们都能通过真实的手势判断。更新 `docs/guide-*.png` 后要重新打包桌面程序，同步包内的上手图。

## 离线工作室与动画试片

```sh
python make.py studio verify
python src/release.py viewer
python src/motion_reel.py
python src/reaction_strip.py --expressions dist/Snowberry-Expressions.png
node tests/pointer_path.mjs
node tests/pointer_turns.mjs
node tests/pointer_buttons.mjs
node tests/pointer_edges.mjs
python src/flight_reel.py
node tests/gesture_path.mjs
python src/flight_reel.py --gestures --out dist/Snowberry-Gestures.mp4
node tests/fit_path.mjs
python src/fit_guide.py
python src/release.py webp
python make.py film portrait showcase
python src/stills.py
python tests/check_stills.py
```

工作室用本地资源展示五套造型和 32 款指针，附打包、预览、三维查看和自选搭配。八向试片使用网站的动作控制器重放 921 个时刻的模拟输入，再用相应的三维渲染帧绘制原尺寸和放大视图。

`stills.py` 直接读取 `dist/Snowberry.blend` 和 `dist/Snowberry-Daisy.blend` 中的动画标记，按 48 个采样渲染五张 1,600 × 1,600 的透明 PNG。需要 `requirements-render.txt` 中的降噪依赖。脚本检查边缘和降噪前后的透明度，保留原始轮廓。

`check_stills.py` 把大图缩回动画帧的原尺寸，与同一动作的每一帧比较。透明度至少为 50% 的区域用于确定轮廓。指定帧必须是轮廓最匹配的一帧，交并比至少为 99.8%，预乘透明度后的 RGB 通道平均绝对误差不超过 6（满值 255）。这项测试检查两条渲染路径能否对上同一帧。

| 图片 | 网页对应帧 | 标记内下标 |
| --- | --- | --- |
| Snowberry-Reading | [草莓装翻图鉴，第 11 帧](https://taekchef.github.io/snowberry/?outfit=berry&clip=text&frame=11#actions) | 10 |
| Snowberry-Daisy-Reading | [雏菊毛衣翻图鉴，第 25 帧](https://taekchef.github.io/snowberry/?outfit=daisy&clip=text&frame=25#actions) | 24 |
| Snowberry-Tug | [草莓装悬空，第 7 帧](https://taekchef.github.io/snowberry/?outfit=berry&clip=tug&frame=7#actions) | 6 |
| Snowberry-Daisy-Tug | [雏菊毛衣悬空，第 19 帧](https://taekchef.github.io/snowberry/?outfit=daisy&clip=tug&frame=19#actions) | 18 |
| Snowberry-Daisy-Hug | [抱草莓，第 21 帧](https://taekchef.github.io/snowberry/?outfit=daisy&clip=grabbing&frame=21#actions) | 20 |

README 用 `python src/looks.py --cache build --out docs/looks.png` 生成五套服装合影。使用 `--mobile --out docs/looks-mobile.png` 再导出竖版。旧版的两张动作表由 `reaction_strip.py` 生成。把 `dist/Snowberry-Reactions.png` 和 `dist/Snowberry-Expressions.png` 分别复制到 `docs/reactions.png`、`docs/expressions.png`，就能同步跟随动作和系统指针的表情。

转向测试检查短停后的第一步、竖直移动时的横向微抖、鼠标停稳后的收步，以及悬空踢腿时的左右反向。以帽顶为轴摆动时，如果中途转身，会取镜像动作里相隔半个周期的姿势，让双脚沿原来的弧线继续摆。组合键测试覆盖左右键先后松开、触笔侧键和多种输入设备交接。边缘测试在五档尺寸、三档间距、三种视口下分别用鼠标和触屏输入，按 30、60、90、120 和 144 Hz 回放。沿斜线接近两个角再折返、在换边途中松手时，检查每一步的位移、屏幕边界和点击点间距。

可用 `python src/release.py source sums` 打包当前 Git 提交和生成校验值。
