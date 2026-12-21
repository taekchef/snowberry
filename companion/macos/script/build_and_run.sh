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
    printf '这个文件夹中已有 Snowberry.app。双击它就能打开雪美。\n'
    printf '想重新生成，请先退出雪美，再移走旧版。\n'
    exit 0
fi
if [[ ! -f Resources/frames.json || ! -f SHA256SUMS ]]; then
    printf '请先完整解压到可写文件夹，再双击 Snowberry.command。\n' >&2
    exit 1
fi

confirm() {
    local choice
    printf '按 Y 再回车，%s。直接回车取消。 ' "$1"
    if read -r choice && [[ "$choice" == Y || "$choice" == y ]]; then
        return 0
    fi
    printf '已取消。\n'
    exit 0
}

printf '\n雪美 · Mac 实验版\n\n'
printf '如果系统提示安全风险，请点「取消」。\n'
# On a fresh Mac, invoking a compiler shim can itself raise an install
# prompt. Check for a developer directory first and wait for explicit Y.
if ! /usr/bin/xcode-select --print-path >/dev/null 2>&1 || ! /usr/bin/xcrun --sdk macosx --find swiftc >/dev/null 2>&1; then
    printf '这台 Mac 还需要苹果的命令行工具。\n'
    confirm '打开苹果安装窗口'
    if /usr/bin/xcode-select --install; then
        printf '点「安装」，装好后再双击 Snowberry.command。\n'
        exit 0
    fi
    printf '没有找到可用的工具。请在「系统设置」中检查软件更新，或安装 Xcode 后重试。\n' >&2
    exit 1
fi
printf '雪美跟着鼠标动，不保存轨迹。请先确认下载来源可信。\n'
confirm '生成并打开 Snowberry.app'
if ! /usr/bin/shasum -a 256 -c SHA256SUMS >/dev/null; then
    printf '文件缺失或有变化。请重新解压下载的原始文件。\n' >&2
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
if /usr/bin/xcrun --sdk macosx swiftc -swift-version 5 -parse-as-library -O \
    -framework AppKit -framework ImageIO Motion.swift Snowberry.swift \
    -o "$bundle/Contents/MacOS/Snowberry"; then
    /bin/mv -n "$bundle" "$app"
else
    status=$?
    printf '没能生成 Snowberry.app。请检查上面的报错，更新苹果命令行工具后重试。\n' >&2
    exit "$status"
fi
if ! /usr/bin/open -g "$app"; then
    printf '已生成 Snowberry.app。请在当前文件夹双击它打开。\n' >&2
    exit 1
fi
printf '\n点菜单栏的雪美换装、暂停或退出。下次双击 Snowberry.app。\n'
printf '已启动跟随。要换箭头，先装 Mousecape，再点菜单栏的雪美 → 草莓指针 → 导入到 Mousecape。\n'
printf '在 Mousecape 里选中 Snowberry Strawberry，点 Capes → Apply Cape。按 ⌘R 恢复。\n'
