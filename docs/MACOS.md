# Snowberry · macOS

先试 32 pt 动态版。需要单独安装 [Mousecape](https://github.com/alexzielenski/Mousecape/releases)，压缩包里只有主题和说明。系统能否使用各个指针，取决于 macOS、Mousecape 和当前应用。

## 选一份主题

1. macOS 15 及以前选 `macOS-15-and-earlier`。macOS 26 Tahoe 起可试 `macOS-26-and-later`，请先确认所用 Mousecape 支持新系统的指针名称。
2. 想看动作选 `Animated`，喜欢静态选 `Static`。双服装版中，`Berry` 是草莓装，`Daisy` 是雏菊毛衣。
3. `32pt` 是标准大小，`48pt` 是放大版。每份都含普通屏和 Retina 两档图像，只要导入一份。

例如，在 macOS 15 上试草莓装，可选 `macOS-15-and-earlier/Animated/Berry-32pt.cape`。

## 应用和恢复

1. 在 Mousecape 里按 ⌘O，或用 File → Import Cape，选择刚才的 .cape 文件。
2. 选中导入的主题，点 Capes → Apply Cape。试着把指针移到文字、链接和窗口边缘。
3. 想恢复系统指针，点 Capes → Restore Defaults 或按 ⌘R。要删除主题，请先恢复，再点 Capes → Remove Cape。

菜单名称沿用 Mousecape 1813。更换主题或版本前，建议先恢复默认值。若在新系统上只有部分指针改变，请先恢复，再核对主题目录和 Mousecape 版本。部分旧版无法备份新名称的指针。

试用时可以跳过 Install Helper Tool。如果恢复后仍有残留，并且曾为此安装过登录助手，可在 Mousecape → Uninstall Helper Tool 关闭它，保存当前工作，注销后重新登录。无需关闭系统安全保护。

## 动作和兼容性

24 组动作覆盖常用的箭头、文字、链接、拖放、缩放、表格与窗口调整等状态。活动中的程序可以使用自己的指针。角色会随指针用途变化，主题本身不会读取鼠标速度。

Mousecape 每种指针最多支持 24 帧。动态版按原动作的时长均匀取样，保留循环节奏。Retina 图像采用原生双倍像素。打盹对应 Busy，系统的彩色沙滩球 Wait、隐形指针和截图相机保持原样。

Mousecape 使用 macOS 私有接口。新版系统目录额外写入 ArrowS 和 IBeamS，兼容效果仍取决于 Mousecape 实现。上游旧版在 macOS 26 有部分替换和恢复问题。此包已做文件格式与像素校验，尚未在 Mac 上实机验证。

## 参考

- [Mousecape 的导入与动画格式](https://github.com/alexzielenski/Mousecape/blob/1813/README.md)
- [指针标识](https://github.com/alexzielenski/Mousecape/blob/1813/Mousecape/mousecloak/MCDefs.m) 和 [24 帧上限](https://github.com/alexzielenski/Mousecape/blob/1813/Mousecape/mousecloak/apply.m)
- [Tahoe 新标识](https://github.com/alexzielenski/Mousecape/issues/287) 与 [恢复问题记录](https://github.com/alexzielenski/Mousecape/issues/265)
- [新版标识的备份和恢复修复提案](https://github.com/alexzielenski/Mousecape/pull/308)

Mousecape 由第三方维护，请遵守其使用许可。双服装版的角色权利说明见 NOTICE.txt。
