# 雪美和草莓指针 · Linux 3.7.0

**看图上手**　解压后打开 `Snowberry-Guide.png`。

1. 完整解压 `Snowberry-Companion-Linux.tar.gz`。
2. 打开有 `Snowberry.sh` 的文件夹，右键空白处，选「在终端中打开」。
3. 输入 `sh ./Snowberry.sh`，按回车。运行期间请保留这个终端。

**X11**　移动鼠标，雪美就会跟上来。支持临时换指针的桌面会同时显示草莓。面板里点「装扮」换衣服，最小化后照常跟随。点「退出」收起雪美，恢复临时换过的指针。

**Wayland**　选一套衣服，点「安装雪美指针」。再到 KDE「系统设置 → 光标」或 GNOME「优化 → 外观 → 光标」选择名称里有 3.7.0 的 Snowberry 主题。雪美和草莓会一起出现在光标上。Wayland 只提供系统指针，八向跟随和手势需要 X11 会话。

**从旧版升级**　先退出旧版，解压到新文件夹，再从新文件夹启动。带雪美的新旧主题可以共存，想换回旧版时在系统设置里重新选它。已经装好的纯草莓主题可以继续用。

## 和她打个招呼

| 试一试 | 雪美会做什么 |
| --- | --- |
| 左右、上下、斜着移动 | 散步、踮脚、滑翔，加速会跑，急停会刹车 |
| 单击、双击、三击 | 送心、捧脸、跳舞 |
| 按住拖远，再松开 | 悬在指针下踢腿，落地时弹一下 |
| 松开按键，左右或上下快速来回晃两次，再停住 | 冷得直哆嗦 |
| 松开按键，画个圆、爱心或大写 Z，再停住 | 亮起星星眼、送飞吻或打哈欠 |
| 停在文字、链接或边框上 | 读图鉴、比心或伸爪子 |
| 休息一会儿 | 看花、打扫、吃点心、打盹 |

「点播」里有 64 个动作，每套衣服都可以试。打开「表情」看小图，选「冷得直哆嗦」就能看到发抖。屏幕太小时，点播会在面板左上角的头像里播放。

- 默认大小 64，间距和起跑都是「标准」。大小可选 40、48、64、80 或 96 逻辑像素。想让雪美跑得更勤，选「灵敏」。靠近屏幕边缘时她会自己换边。
- 点「暂停跟随」只留草莓。取消「草莓指针」只留跟随。取消「点击、拖动和手势」可以关闭手势。
- 「记住设置」默认关闭。勾选后在本机保存装扮、大小、间距、起跑和开关，退出时更新。取消勾选会清除设置。配置文件在 `$XDG_CONFIG_HOME/snowberry/preferences.json`，通常是 `~/.config/snowberry/preferences.json`。

## 常见问题

**没有看到雪美？** 查看 `echo "$XDG_SESSION_TYPE"`。X11 下默认全屏隐藏，可取消「全屏时」。如果原主题已经带雪美，面板会暂停跟随。先将系统光标换回默认，再点「继续跟随」，必要时重新启动程序。

**草莓没有出现？** 试着移出窗口再移回来。X11 通过 XFixes 2 和 libXcursor 临时替换有名称的指针。应用自绘、匿名指针及部分动画光标可能仍显示原样，也可能无法触发对应动作。桌面不支持临时切换时，可点「安装草莓指针」，再从系统设置选择 Snowberry Strawberry。

**怎么还原？** X11 正常退出会还原仍带临时标记的指针。异常中止后，如个别窗口仍有草莓，重新打开该应用或重选系统光标主题。手动安装的主题需要在系统光标设置里换回原主题。确认已切换后，可移除自己安装的 `~/.local/share/icons/Snowberry-…` 文件夹和 `~/.icons/` 中的同名链接。自定义了 `XDG_DATA_HOME` 时，主题在该目录下的 `icons/`。程序本身随解压文件夹删除。

**提示缺少组件？** 使用系统 CPython 3.8 或更新版本、GTK 3.22 以上的 GTK 3 和 PyGObject。Debian / Ubuntu 的对应软件包为 `python3-gi` 和 `gir1.2-gtk-3.0`。X11 跟随还需支持输入穿透。无需管理员权限即可运行雪美。

点击会穿过雪美。跟随时只在本机判断指针位置、鼠标按键状态和可用的指针名称。识别手势只在内存里暂存当前动作的相对位移，停下即清空。程序不保存轨迹，不读取键盘或窗口内容，不截屏，不联网，不设置自启动。

## 命令行

在解压目录运行 `sh ./Snowberry.sh --version` 查看版本，运行 `sh ./Snowberry.sh --help` 查看选项。示例 `sh ./Snowberry.sh --outfit sailor --size 80 --gap 16 --sensitivity calm --minimized`。可加 `--no-pointer` 保留原指针。

只有系统 Python 也能安装指针主题。运行 `sh ./Snowberry.sh --install-pointer --outfit berry`，然后在系统光标设置里选择主题。装扮代号依次为 `berry` 草莓装、`daisy` 雏菊毛衣、`sailor` 海风水手服、`honey` 蜂蜜小裙和 `lilac` 丁香花裙。省略 `--outfit berry` 只装草莓工具图标。安装器遇到同名文件会保留原件。

随包的每套雪美主题都有 32 个指针状态，提供 32、48、64、96 像素四档。常用状态优先保留循环动画，具体清单见 `frames.json` 里的 `nativeLoops`，其余为静态帧。不同桌面和应用支持的状态、动画及缩放效果可能不同。可用 `sha256sum -c SHA256SUMS` 检查包内文件完整性。

## 开发与验证

在源码仓库根目录安装 `requirements-render.txt` 所列依赖，按主 README 生成五套装扮的 `finished`、`reactions`、Windows 原生指针和 `dist/Snowberry-Pointers-Linux.tar.gz`。X11 使用 192 像素带透明度的 PNG 图集。表情每秒 20 帧，行进步频随速度变化。

```sh
python3 companion/linux/test_motion.py
python3 companion/linux/build.py --build build --native build --dist dist
python3 companion/linux/check_package.py dist/Snowberry-Companion-Linux.tar.gz --build build --native build
tar -xzf dist/Snowberry-Companion-Linux.tar.gz -C dist
/usr/bin/python3 companion/linux/check_live.py dist/Snowberry-Companion-Linux
/usr/bin/python3 companion/linux/check_live.py dist/Snowberry-Companion-Linux --scale 2
/usr/bin/python3 companion/linux/check_live.py dist/Snowberry-Companion-Linux --cursor-size 96
python3 companion/linux/check_wayland.py dist/Snowberry-Companion-Linux
xvfb-run -a /usr/bin/python3 companion/linux/check_x11.py dist/Snowberry-Companion-Linux
GDK_SCALE=2 xvfb-run -a /usr/bin/python3 companion/linux/check_x11.py dist/Snowberry-Companion-Linux
```

帧缓存与原生指针分开存放时，`--build` 传帧缓存根目录，`--native` 传原生指针构建根目录。`check_live.py` 自动启动私有 Xvfb，使用临时用户目录，验证热点、还原、安装和设置。X11 检查需要普通用户、GTK 3、Xvfb 和 Adwaita 光标主题，`xvfb-run` 还需 xauth。`check_wayland.py` 用私有套接字验证五套主题，需要 libwayland-client、libwayland-server 和 libwayland-cursor。

项目代码使用 MIT 许可。雪美及《动物森友会》相关角色权利归原权利人，角色图像和动画不在 MIT 许可范围。详见 `LICENSE` 和 `NOTICE.txt`。
