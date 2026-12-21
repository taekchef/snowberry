# 雪美的草莓指针 · Windows

[快速上手](Readme.txt) · [动作索引](../../docs/ACTIONS.md) · [代码许可](../../LICENSE) · [角色说明](../../art/NOTICE.txt)

解压 `Snowberry-Companion-Windows.zip`，双击 **Snowberry.exe**。草莓指针和一只雪美一起出现。点任务栏右侧的雪美头像，或再双击程序打开菜单。

- **换装**里有五件衣服，点缩略图就穿上。每套都有 32 个指针动作、16 个跟随动作和 16 个表情，可在**动作相册**点播。相册里的表情小图也会跟着换装。
- 松开按键，画完停一下。画圈看星星眼，画爱心收飞吻，从左上角写个 Z 看她打哈欠。快速左右或上下晃两个来回，再停住，雪美会冷得直哆嗦。隔 4 秒就能再玩。
- 想只留雪美，取消勾选**草莓指针**。想只留草莓，点**暂停跟随**。点**退出雪美**关闭程序并恢复 Windows 中保存的指针方案。
- **雪美大小**有 40、48、64、80、96 五档，默认 64 个逻辑像素。**指针间距**可选 4、8、16，默认 8。**快跑灵敏度**默认标准。
- **记住设置**默认关闭。勾选后，程序把服装、大小、间距、灵敏度、休息方式、全屏隐藏和草莓指针开关保存在同目录的 `Snowberry.prefs` 中。取消勾选会移除该文件。只读文件夹仍可使用，只是无法保存更改。

适用于 Windows 10 1607 及以上或 Windows 11 x64，无需管理员权限。程序未签名。运行前请确认文件来源可信，核对本版压缩包的 SHA-256 校验值。部分应用和游戏使用自己的指针。若草莓指针无法启用，雪美会继续跟随。

如程序意外结束后指针仍未恢复，按 `Win + R`，输入 `main.cpl` 并回车，在“指针”中选回原方案，点“应用”。如装过自带雪美的旧版指针，先换回系统方案，再打开程序，就能避免看见两只雪美。

## 构建

从仓库根目录执行，需要 Python 3.10 以上、根目录的 requirements-render.txt 和 x64 MinGW-w64 工具链。先按[项目说明](../../README.md)生成 `art/outfits.json` 所列五套衣服的正常与跟随帧，每套分别位于 `build/<服装 ID>/finished` 和 `build/<服装 ID>/reactions`。

```sh
python3 src/pointer.py
python3 companion/windows/build.py --build build --dist dist --pointers build/pointer
```

输出为 `dist/Snowberry-Companion-Windows.zip`。角色图像和配套指针都内嵌在程序中，EXE 旁边附有[图解](../../docs/guide-Windows.png) `Snowberry-Guide.png`。构建器校验指针素材的 SHA-256，读取纯工具版本的 17 个 CUR 和等待、后台运行两个 ANI。压缩包里没有安装脚本。默认从 `build/pointer` 读取，可传 `--no-pointers` 构建纯角色版。

Linux 下默认使用 `x86_64-w64-mingw32-gcc` 和 `x86_64-w64-mingw32-windres`，Windows 下默认使用 `gcc` 和 `windres`。可传 `--cc`、`--windres` 或设置 `MINGW_CC`、`MINGW_WINDRES`。构建器不下载依赖，也不执行产物。

## 验证

```sh
python3 tests/companion_win.py
python3 companion/windows/build.py --smoke
python3 tests/companion_win.py --zip dist/Snowberry-Companion-Windows.zip --pointers build/pointer --build build
```

第一项只需 Python 和可执行本机代码的 C11 编译器，验证八向移动、拖动、落地、摇动、画图和休息动作。第二项附加编译 `build/companion-smoke.exe`，供隔离测试。第三项检查包内容、可执行文件架构、权限清单和内嵌图像，逐个比对四种尺寸的 CUR 热点与像素、两段 ANI 原始字节。`--build build` 会额外比较 12,680 帧的预乘透明度图像与原始渲染，检查可见区域误差和透明边缘。纯角色版测试时省略 `--pointers build/pointer`。

请在独立 Windows 测试用户会话或隔离的 Wine 虚拟桌面中验证，且先关闭其他雪美实例。

- 单独运行 `companion-smoke.exe`，验证图集解码、菜单、换装、点击穿透、缩放、镜像和单例。替换、回退及恢复使用进程内模拟的系统指针表。
- 将包内 `Snowberry.exe` 解压至测试工作目录，在该目录运行 `companion-smoke.exe --launch`。程序启动真实发行版，检查雪美窗口，随后通过托盘窗口正常退出，比较前后指针。若空白虚拟桌面没有指针句柄，测试器会在原位置打开普通测试窗口，不移动鼠标。**此测试会临时切换该 Windows 用户会话的指针。**
- 在 Windows 上先选用不同于草莓的系统方案，再运行 `companion-smoke.exe --launch-strict`，额外要求箭头在启动期间确实发生变化。部分 Wine 版本会报告替换成功，实际上指针未改变，普通 `--launch` 会明确报告此情况。Wine 测试无法确认真实 Windows 上的全局指针切换效果。

## 实现

- `pointer.h` 用 `SetSystemCursor` 临时应用真实系统指针。核心角色替换失败时撤回已应用的部分。取消勾选或正常退出会通过 `SPI_SETCURSORS` 重载用户保存的方案。如果发现其他程序已经接手部分指针，保留这些变更，并尝试用快照还原其余位置。不同系统对笔、帮助、位置和人员指针的支持可能不同。
- `motion.h` 按单调时钟和逻辑距离计算八向动作。速度平滑时间为 42 毫秒，方向间保留 5° 缓冲。快跑触发速度分别为每秒 875、700 和 560 个逻辑像素，退出阈值约为触发速度的 64%。按住主键约 120 毫秒伸爪，拖出 24 个逻辑像素或达到快跑速度后悬空踢腿。
- 识别摇动时，750 毫秒内沿同一主轴来回四段，每段至少 24 个逻辑像素。停留在 4 像素范围内 90 毫秒后触发一次 2.4 秒的发抖动作。每次停留 6 秒后轮换一组休息动作，约 20 秒后安静打盹。
- `gestures.h` 识别圆圈、爱心和大写 Z，正常停笔 130 毫秒后触发。画图时长约 0.18 到 2.5 秒，宽高各 52 至 620 个逻辑像素。画图和摇动共用 4 秒冷却，按键或移动 12 像素即可打断。
- `sprite.h` 通过 Windows Imaging Component 解码 PNG 图集，最多保留 12 段、288 帧像素，约 22.8 MiB。采用预乘透明度缩放。衣柜和表情菜单单独读取小图标，打开菜单无需解码完整动画。
- `main.c` 使用不抢焦点、允许点击穿透的分层窗口。仅在本机处理当前指针、主副键、屏幕边界和全屏状态。手势只在内存里暂存当前这一笔的相对位移，最多 256 点，停下、按键、隐藏或打开菜单即清空。暂停跟随后停止轮询。程序不保存轨迹、不读取键盘、不截屏、不联网、不设置开机启动，也不写入指针方案。
