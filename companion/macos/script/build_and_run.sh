#!/bin/bash
# Distributed as Snowberry.command in the extracted macOS companion folder.
set -euo pipefail
cd -P "$(dirname "$0")"
app="$PWD/Snowberry.app"

if [[ "$(uname -s)" != Darwin ]]; then
    printf '请在 Mac 上运行这个构建脚本。\n' >&2
    exit 1
fi
if [[ -e "$app" || -L "$app" ]]; then
    printf '这个文件夹中已有 Snowberry.app。请双击它启动。若要重新构建，请先退出并移走旧版。\n'
    exit 0
fi
if [[ ! -f Resources/frames.json || ! -f SHA256SUMS ]]; then
    printf '请先把跟随包完整解压到可写文件夹，再双击 Snowberry.command。\n' >&2
    exit 1
fi

printf '\n雪美 · 桌面跟随实验版\n\n'
printf '本次会用 Apple 命令行工具在当前文件夹构建并打开 Snowberry.app。\n'
printf '雪美根据鼠标位置和按键状态做动作。可以在菜单栏关掉点击反应、暂停或退出。\n'
printf '不会替换系统指针，不会登录自启。没有联网或保存鼠标记录的功能。\n\n'
printf '输入 Y 并回车以继续，直接回车取消。 '
read -r choice || exit 0
case "$choice" in
    Y|y) ;;
    *) printf '已取消。\n'; exit 0 ;;
esac

if ! /usr/bin/xcode-select --print-path >/dev/null 2>&1 || ! /usr/bin/xcrun --sdk macosx --find swiftc >/dev/null 2>&1; then
    printf '没有找到 Swift 编译器。请先通过 Apple 安装适合当前系统的 Xcode Command Line Tools。\n' >&2
    exit 1
fi
if ! /usr/bin/shasum -a 256 -c SHA256SUMS >/dev/null; then
    printf '文件缺失或有变化。请重新解压原始跟随包。\n' >&2
    exit 1
fi
/usr/bin/plutil -lint Info.plist
printf '正在编译，请稍候…\n'
stage="$(/usr/bin/mktemp -d "$PWD/.Snowberry-build.XXXXXXXX")"
cleanup_stage() {
    # Only the temporary build directory created immediately above.
    if [[ "$stage" == "$PWD"/.Snowberry-build.???????? ]]; then
        /bin/rm -rf "$stage"
    fi
}
trap cleanup_stage EXIT
bundle="$stage/Snowberry.app"
/bin/mkdir -p "$bundle/Contents/MacOS"
/bin/cp Info.plist "$bundle/Contents/Info.plist"
/bin/cp -R Resources "$bundle/Contents/"
export MACOSX_DEPLOYMENT_TARGET=12.0
/usr/bin/xcrun --sdk macosx swiftc -swift-version 5 -parse-as-library -O \
    -framework AppKit -framework ImageIO Motion.swift Snowberry.swift \
    -o "$bundle/Contents/MacOS/Snowberry"
/bin/mv -n "$bundle" "$app"
printf '已构建 Snowberry.app，今后双击它即可。请从菜单栏中的雪美图标换装、暂停或退出。\n'
/usr/bin/open -g "$app"
