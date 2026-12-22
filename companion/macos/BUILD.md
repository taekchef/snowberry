# 构建 Mac 3.7 跟随包

在仓库根目录运行以下命令。准备五套 GLB，放在 `build/model/{berry,daisy,sailor,honey,lilac}/Snowberry.glb`。可以使用同版本源码包中的模型，也可以按仓库的构建说明生成。安装指针主题和运行跟随程序请看 [README](README.md)。

## 从模型构建

使用 Python 虚拟环境，安装渲染和浏览器依赖。已有 `dist/Snowberry-Pointers-macOS.zip` 时可以跳过 `make.py pointers`。

```sh
python3 -m pip install -r requirements-render.txt -r requirements-browser.txt
python3 -m playwright install webkit
python3 make.py pointers
python3 companion/macos/render_frames.py --models build/model --out build/mac-frames
python3 companion/macos/render_icon.py --models build/model --out build/mac-frames
python3 companion/macos/live_build.py --release \
    --pointers dist/Snowberry-Pointers-macOS.zip \
    --models build/model --frames build/mac-frames \
    --out dist/Snowberry-Companion-macOS.zip
python3 companion/macos/check.py --dist dist --build build \
    --frames build/mac-frames --pointers dist/Snowberry-Pointers-macOS.zip
```

保留 `build/mac-frames/checks`。打包器会核对模型、渲染脚本、动作目录、图片和应用图标，缺失或不匹配时停止。中断后重跑渲染命令可以复用已核验的动作。重建的图像可能随 GPU 和 WebKit 版本产生像素差异。

## 复用已核验的 3.7 图像

维护者若已持有原始 3.7.0（30700.1）压缩包，可跳过渲染。此路径要求压缩包完整 SHA-256 与源码记录相同，五个 GLB 生成的场景和三份 Swift 源码也要与包内文件逐字节一致。更新过模型或渲染器时请走上面的源码构建流程。

```sh
python3 companion/macos/live_build.py --release \
    --base dist/Snowberry-Motion-macOS.zip --models build/model \
    --out dist/Snowberry-Companion-macOS.zip
python3 companion/macos/check.py --dist dist --build build
```

两种方式都输出 `Snowberry-Companion-macOS.zip`，根目录为 `Snowberry-Companion-macOS`。版本为 3.7.0（30700.2），含 5 套离线 3D 场景、12,680 帧兼容动画、应用图标和 8 套草莓指针。安装时在 Mac 上编译，未经签名或公证。非 macOS 环境可检查资源、Swift 语法和动作逻辑，AppKit、WebKit 和 Mousecape 仍需在 Mac 上验证。

## 兼容旧流程

`build.py` 保留早期基于 Blender 逐帧 PNG 的打包流程，输出路径与正式包相同，建议为旧流程指定独立的 `--dist`。制作开发预览时可使用 `live_build.py --base … --models build/model --frames build/mac-frames --out dist/Snowberry-Motion-macOS.zip`，支持完整的 3.2 跟随包和 3.6、3.7 动画预览包。开发预览省略 `--frames` 会沿用基础包的逐帧动画和图标。
