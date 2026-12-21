# Snowberry · Linux 指针

每套衣服都有动态和静态版。十种主题各含 32 个状态，提供 32、48、64 和 96 px 四档。建议从 48 px 开始，字体放大或高分屏可试 64 px。动态版每帧 50 毫秒。

| 衣服 | 动态 | 静态 |
| --- | --- | --- |
| 草莓装 | `Snowberry-Berry` | `Snowberry-Berry-Still` |
| 雏菊毛衣 | `Snowberry-Daisy` | `Snowberry-Daisy-Still` |
| 海风水手服 | `Snowberry-Sailor` | `Snowberry-Sailor-Still` |
| 蜂蜜小裙 | `Snowberry-Honey` | `Snowberry-Honey-Still` |
| 丁香花裙 | `Snowberry-Lilac` | `Snowberry-Lilac-Still` |

## 安装

在 Linux 上打开下载目录，运行以下命令。请使用普通用户，**无需 sudo**。

```sh
tar -xzf Snowberry-Linux.tar.gz
cd Snowberry-Linux
python3 install.py
```

只装一款可将最后一行换成 `python3 install.py Snowberry-Berry`。脚本只使用 Python 3 标准库，安装到当前用户的 `$XDG_DATA_HOME/icons`，默认是 `~/.local/share/icons`。它在 `~/.icons` 下建立兼容链接，遇到同名路径会停止。脚本不会切换当前主题或启动后台进程。

**手动安装**也可以。把所选主题文件夹整个复制到 `~/.local/share/icons/`，确保其下直接包含 `index.theme` 和 `cursors/`。较老的 X11 环境可能需要在 `~/.icons/` 下也放一个指向该文件夹的链接。请保留 `cursors/` 内的相对符号链接。若解压工具丢失链接，请重新用上面的 `tar` 命令解压。

## 启用和恢复

- KDE Plasma 在系统设置中搜索「光标」，选择对应主题和尺寸，点击应用。中文环境下主题名可能显示为「雪美 · 草莓装 动态」等。
- GNOME 在「优化」或「Tweaks」的「外观」中更改光标。也可用 `gsettings get org.gnome.desktop.interface cursor-theme` 和 `gsettings get org.gnome.desktop.interface cursor-size` 记下旧值，再分别运行以下两条命令。

```sh
gsettings set org.gnome.desktop.interface cursor-theme 'Snowberry-Berry'
gsettings set org.gnome.desktop.interface cursor-size 48
```

**卸载**时先选回原主题和尺寸。然后在文件管理器按 Ctrl+H 显示隐藏文件，移除 `~/.icons` 下对应的 Snowberry 链接和用户图标目录中的同名文件夹。只移除自己安装的主题。

## 有些窗口里没有动画？

Xcursor 主题根据应用请求的指针类型切换动作。它不会读取移动速度或按键。应用可能合并不同状态、只画首帧，或者完全使用自带指针。主题内包含常见的 X11、GTK、Qt 以及 Wayland 光标名称。Wayland 下最终显示还取决于合成器、工具包和沙箱的主题访问权限。可以先重启对应应用，必要时注销后重新登录。自定义了 `XCURSOR_PATH` 时，确认搜索路径包含安装位置。

部分工具包会一次性加载整套动画。若打开窗口较慢，先试 32 或 48 px，也可换用同款 `-Still` 主题。选择与实际文件最接近的尺寸可减少缩放模糊。

## 想让她跟着指针跑

在 X11 桌面切回原来的系统指针，进入 `Snowberry-Companion-Linux` 文件夹，运行 `sh ./Snowberry.sh`。程序会同时启动雪美和配套的草莓指针。Wayland 下请使用支持的系统主题，暂时没有全局跟随和手势。

## 格式和许可

查看 [Xcursor 文件格式和搜索规则](https://manpages.debian.org/trixie/libxcursor-dev/Xcursor.3.en.html) 及 [Wayland 光标名称](https://wayland.app/protocols/cursor-shape-v1)。解压后可在包内用 `sha256sum -c SHA256SUMS` 检查普通文件是否完整。

这是非官方同人作品。程序代码采用 MIT 许可。角色和相关图像、模型及动画不在代码许可范围内，详见下载包内的 `NOTICE.txt` 和 `LICENSE`。
