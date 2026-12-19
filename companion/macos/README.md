# 雪美 · macOS 桌面跟随实验版

雪美会在鼠标旁边走路、跑步、刹车。透明窗口允许点击穿过，下方应用仍会收到操作。可直接搭配系统指针，无需安装 Mousecape。

## 第一次打开

1. 使用 macOS 12 或更新版本，准备 Apple 的 [Xcode Command Line Tools](https://developer.apple.com/documentation/xcode/installing-the-command-line-tools)。已有包含 Swift 的 Xcode 也可。首次构建需要编译器。
2. 完整解压到可写文件夹。确认来源可信，双击 `Snowberry.command`，阅读终端提示后输入 Y 并回车。脚本会校验文件、在当前文件夹构建 `Snowberry.app` 并启动。直接回车可取消。
3. 以后双击 `Snowberry.app` 即可。雪美的图标在菜单栏。可换草莓装或雏菊毛衣，选 48、64、96 pt，点“做个动作”让她唱歌或跳舞。想让她暂时消失可点“暂停并隐藏”。

这是供本机编译的 Swift 源码和动画资源。发布前在 Linux 检查了动作逻辑、源码语法和资源包，AppKit 窗口与应用启动仍需 Mac 实测。下载的脚本可能受系统策略限制。请保留安全保护，也可以只用指针主题。

## 试试这些动作

- 轻轻移动、快速滑动再停下，看看脚步、转向和急停。
- 单击送心，双击害羞，连续点三次会跳舞。按住或拖动会抱草莓，松开会鞠躬。右键时她会拿出菜单。
- 停一会儿，她会歪头观察、看雏菊、哼歌，最后打盹。点击节奏按轮询采样，特别短的轻点可能略过。
- 菜单里的“静态跟随”会让雪美保持同一姿势。系统开启“减弱动态效果”时默认启用。关闭“回应点击和拖动”后，只跟随位置。

## 想换成小草莓指针

如果包里有 `Snowberry-Pointers-macOS.zip`，可另行解压，按里面的说明用 Mousecape 导入一份 `Strawberry-32pt.cape`。它只画工具符号，适合搭配跟随版。若已使用带雪美的完整指针，建议先在 Mousecape 中恢复默认值，以免同时出现两个角色。跟随程序不会自动安装、切换或恢复指针。

## 隐私与退出

应用只在运行时用 AppKit 读取[鼠标位置](https://developer.apple.com/documentation/appkit/nsevent/mouselocation)和[当前按键状态](https://developer.apple.com/documentation/appkit/nsevent/pressedmousebuttons)。动作计算使用内存中的瞬时数据。暂停或打开菜单会停止取样。无键盘监听、网络传输、指针日志或登录自启，无需管理员权限。应用不会申请辅助功能或屏幕录制权限。

点击菜单栏中的雪美 → 退出雪美。若图标被菜单栏遮住，可在“活动监视器”里选择 Snowberry 并退出。卸载时将 `Snowberry.app` 和解压目录移到废纸篓即可。若另装了 Mousecape 主题，请在 Mousecape 里恢复默认值。程序源码使用 MIT 许可，角色及衍生素材的说明见 NOTICE.txt。
