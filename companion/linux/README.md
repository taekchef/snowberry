# Snowberry · 雪美跟随

给 Linux **X11 桌面**加一只会跟着鼠标走的雪美。她出现在鼠标旁边，点击会穿过她落到原来的窗口。原有指针及点击位置保持不变。跟随程序需要单独启动。

## 运行

1. 在 Linux 解压 `Snowberry-Companion-Linux.tar.gz`，保留里面的 `assets` 和其他文件。
2. 双击 `Snowberry.sh` 并选择「运行」。如果文件管理器打开了文本编辑器，请在解压出的目录打开终端，运行 `sh ./Snowberry.sh`。
3. 窗口里可以换草莓装或雏菊毛衣，选择 48、64 或 96 逻辑像素。最小化窗口后仍可跟随。点「暂停跟随」即可隐藏并停止读取鼠标。关掉控制窗口或点「退出」就结束程序。

程序以普通用户身份在本地运行，不设置自启动，不安装服务。直接删除解压出的跟随目录即可移除程序。如果另行安装了可选主题，请先在系统设置中换回原指针，再按主题说明移除。

## 试试这些动作

| 操作 | 反应 |
| --- | --- |
| 缓慢移动、加快速度、快速停下 | 碎步、跑步、刹车，随左右方向转身 |
| 单击、双击、三击主键 | 送心、捧脸、跳舞 |
| 按住、拖动、松手 | 伸出手、抱紧草莓、点头鞠躬 |
| 右键点击 | 翻看菜单 |
| 停一会 | 招手、好奇张望、看花、唱歌、跳舞，最后打盹 |

可以关闭「回应点击和拖动」，也可以打开「静止 3 秒后隐藏」。默认在活动窗口覆盖当前屏幕时隐藏，遇到无边框窗口误判时可关闭「全屏时隐藏」。

跟随时，程序定时从本地 X11 会话读取指针位置。启用点击反应时还会检查鼠标主键和副键是否按下。移动和连击的判断只在内存里进行，不读取键盘内容，不记录轨迹，不联网。它不拦截鼠标操作。极快的点击可能落在两次采样之间，系统繁忙时动画可能跳帧。

## 指针怎么选

建议用原来的系统指针，或者搭配只有小草莓和工具图案的 `Snowberry-Strawberry`。如果同时选择带雪美的完整 Xcursor 主题，会看到两只雪美。

如果包内有 `Snowberry-Pointers-Linux.tar.gz`，可在跟随目录按需单独安装草莓指针。

```sh
tar -xzf Snowberry-Pointers-Linux.tar.gz
cd Snowberry-Pointers-Linux
python3 install.py Snowberry-Strawberry
```

在 KDE「系统设置 → 光标」或 GNOME「优化 → 外观」选用这个主题。启动跟随程序不会自动更改系统主题。

## 桌面和依赖

- 可运行 `echo "$XDG_SESSION_TYPE"` 查看会话类型。需要 X11 和输入穿透支持。有桌面合成器时可显示半透明边缘，没有合成器时按轮廓裁切。
- **Wayland** 限制应用全局读取鼠标和定位窗口。此程序会提示并退出。可改用独立的 `Snowberry-Linux.tar.gz` Xcursor 主题。应用和桌面支持的状态可能不同。
- 需要系统 Python 3.8 或更新版本（CPython）、GTK 3.22 或更新的 GTK 3 和 PyGObject。在 Debian / Ubuntu 里对应的软件包是 `python3-gi` 和 `gir1.2-gtk-3.0`。缺少时可通过系统软件管理器安装。程序直接调用 GTK 自带的 Cairo 绘图接口，无需另装 Python Cairo 绑定。
- 可选启动参数示例为 `sh ./Snowberry.sh --outfit daisy --size 96 --minimized`。另有 `--no-click` 和 `--hide-idle`。每次启动都可重新选择。
- 在解压出的目录运行 `sha256sum -c SHA256SUMS` 可检查包内文件是否完整。

## 开发

在仓库根目录安装 `requirements.txt` 里的构建依赖并生成两套 `finished` 与 `reactions` 帧。运行 `python3 companion/linux/build.py --build build --dist dist`。可加 `--pointers dist/Snowberry-Pointers-Linux.tar.gz` 一并收录独立草莓主题。

运行 `python3 companion/linux/test_motion.py` 测试动作与边界。用 `python3 companion/linux/check_package.py dist/Snowberry-Companion-Linux.tar.gz --build build` 对照原始帧检查打包像素。可在独立 Xvfb 中执行 `companion/linux/check_x11.py`，核验窗口刚出现、缩放与重新显示时 X 服务器端的输入区域均为空。

项目代码使用 MIT 许可。雪美及《动物森友会》相关角色权利归原权利人，角色图像和动画不在 MIT 许可范围。详见 `LICENSE` 和 `NOTICE.txt`。
