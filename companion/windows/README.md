# Windows 雪美跟随

[使用说明](Readme.txt) · [动作来源](../../art/reactions.json) · [程序许可](../../LICENSE) · [角色说明](../../art/NOTICE.txt)

这个可选的 Win32 小程序在原有鼠标旁绘制一只雪美。系统继续负责移动指针、选择目标和派发点击。草莓装和雏菊毛衣各有 32 个指针动作与 10 个跟随动作，全部可在托盘的“动作相册”里点播。标准系统指针有对应动作，应用自绘指针回退到通用的跟随动作。

## 构建

目标平台为 Windows 10 1607 及以上或 Windows 11 x64。使用 Python 3.10 以上、仓库根目录的 requirements.txt 和 x64 MinGW-w64 工具链。构建可以在 Linux 交叉编译环境或 Windows 的 MinGW-w64 环境中进行。

从仓库根目录执行。先按[项目说明](../../README.md)完成两套衣服的正常与跟随帧渲染。构建器读取 build 目录中的以下文件夹。

```text
build/
  berry/
    finished/arrow/000.png       常规状态
    reactions/walk/000.png       跟随状态
  daisy/
    finished/arrow/000.png
    reactions/walk/000.png
  pointer/                       可选的纯工具指针
```

每个动作从 000.png 开始，帧数由 art/states.json 与 art/reactions.json 决定。生成工具指针并构建带配套工具的压缩包。

```sh
python3 src/pointer.py
python3 companion/windows/build.py --build build --dist dist --pointers build/pointer
```

输出文件为 dist/Snowberry-Companion-Windows.zip。解压后可直接启动 Snowberry-Companion.exe，所有角色图像都在 EXE 内。配套的 Snowberry-Strawberry 目录供用户手动选择安装。构建器校验其文件清单与 SHA-256，跟随程序本身不会运行安装器。默认检测 build/pointer，传入 --no-pointers 可以只分发程序与文档。

Linux 下默认使用 x86_64-w64-mingw32-gcc 和 x86_64-w64-mingw32-windres。Windows 下默认使用 gcc 和 windres。若编译器名称带版本后缀，传入 --cc 与 --windres，或设置 MINGW_CC、MINGW_WINDRES。构建器不下载依赖，也不执行产物。

## 本机测试

```sh
python3 tests/companion_win.py
python3 companion/windows/build.py --smoke
python3 tests/companion_win.py --zip dist/Snowberry-Companion-Windows.zip --pointers build/pointer
```

第一项只需 Python 与可执行本机代码的 C11 编译器。它模拟五种采样频率、五种显示缩放和两个移动方向，并检查急停、连点、拖动、睡眠、唤醒与负坐标屏幕边界。第二项额外编译 build/companion-smoke.exe，测试程序不会进入发行包。第三项核对压缩包内容、可执行文件架构、权限清单与配套指针。若构建时未附带工具包，测试时省略 --pointers build/pointer。

在独立 Windows 测试桌面或单独的 Wine 虚拟显示器中运行 companion-smoke.exe，可验证所有图集的透明度、缩放核、左右镜像、窗口穿透、托盘与暂停恢复。将解压后的 Snowberry-Companion.exe 放在测试工作目录后，运行 companion-smoke.exe --launch 可启动该程序并验证窗口与正常退出。测试前请关闭其他同名实例。测试程序不模拟鼠标点击，也不移动真实指针。

## 设计

- **motion.h** 用单调时钟和 96 DPI 逻辑距离计算速度。平滑时间为 42 毫秒，进入和退出步行、快跑使用不同阈值。加速和减速时按步态周期换算时间，让同一只脚接续落地。急停会延续原先的朝向。轻点、连点、拖动、停留都有独立动作。
- **sprite.h** 通过系统 Windows Imaging Component 按需解码内嵌 PNG 图集，最多保留五段最近使用的解码结果。所有缩放都在预乘透明度下进行。小尺寸按覆盖面积采样，放大时使用双线性插值。
- **main.c** 使用分层透明窗口。它不抢焦点，允许鼠标穿透。屏幕负坐标、DPI 变化、任务栏边界、主副键交换与系统双击间隔均参与计算。
- 程序只在本机处理当前指针、鼠标主副键、屏幕和前台窗口的可见性信息。暂停会停止轮询。程序不安装输入钩子，不读取键盘，不记录轨迹，不连接网络，不创建服务或自启动项，也不改写系统指针。
