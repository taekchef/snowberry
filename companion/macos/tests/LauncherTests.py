"""Exercise the exact installer flow with a throwaway app, never Xcode or Finder."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT/'script/build_and_run.sh').read_text(encoding='utf-8')

# Only the system identity, compiler and app opener are simulated. Use real
# bash, checksums and bundle staging to catch quoting and partial-build bugs.
STUBS = r'''
host() {
    if [[ "$MODE" == unsupported ]]; then echo Linux; else echo Darwin; fi
}
tools() {
    case "$1" in
        --print-path) [[ "$MODE" != missing && "$MODE" != noInstaller ]] ;;
        --install)
            printf 'requested' >>"$PWD/install-event"
            [[ "$MODE" != noInstaller ]] ;;
        *) return 45 ;;
    esac
}
compiler() {
    if [[ "$3" == --find ]]; then
        # A developer command on a fresh Mac can pop up an installer.
        if [[ "$MODE" == missing || "$MODE" == noInstaller ]]; then
            printf 'unexpected shim' >>"$PWD/install-event"
        fi
        [[ "$MODE" != missingSwift ]]
        return
    fi
    if [[ "$MODE" == broken ]]; then return 47; fi
    [[ "$3" == swiftc && "$4" == -swift-version && "$5" == 5 ]] || return 48
    local output=""
    for argument in "$@"; do output="$argument"; done
    [[ "$output" == "$PWD"/.Snowberry-build.????????/Snowberry.app/Contents/MacOS/Snowberry ]] || return 49
    printf 'mock binary' >"$output"
}
open_fixture() {
    [[ "$1" == -g && "$2" == "$PWD/Snowberry.app" ]] || return 50
    [[ -f "$2/Contents/MacOS/Snowberry" && -f "$2/Contents/Resources/frames.json" ]] || return 51
    printf 'opened fixture'
}
'''


def test_launcher(live=False):
    with tempfile.TemporaryDirectory(prefix='雪美 · Mac ') as tmp:
        root = Path(tmp)
        files = {
            'Info.plist': (ROOT/'Info.plist').read_bytes(),
            'Motion.swift': b'fake source',
            'Snowberry.swift': b'fake source',
            'Resources/frames.json': b'{}',
            'Resources/assets/lilac/joy.png': b'fake picture',
            'Resources/Pointers/macOS-26-and-later/Animated/Strawberry-32pt.cape': b'fake cape',
        }
        body = SCRIPT
        if live:
            sys.path.insert(0, str(ROOT))
            from live_build import launcher
            body = launcher().decode()
            assert '-D SNOWBERRY_LIVE' in body and '-framework WebKit' in body
            assert 'Motion.swift Stage.swift Snowberry.swift' in body
            files['Stage.swift'] = b'fake source'
            files['Resources/Stage/berry.html'] = b'fake stage'
        for original, stub in [('uname -s', 'host'), ('/usr/bin/xcode-select', 'tools'),
                               ('/usr/bin/xcrun', 'compiler'), ('/usr/bin/plutil', 'true'),
                               ('/usr/bin/open', 'open_fixture')]:
            assert original in body
            body = body.replace(original, stub)
        launcher = root/'Snowberry.command'
        launcher.write_text(STUBS+body, encoding='utf-8')
        app = root/'Snowberry.app'

        def run(status, expected='', mode='', choice='Y', install=False):
            marker = root/'install-event'
            before = marker.read_bytes() if marker.exists() else b''
            result = subprocess.run(['bash', str(launcher)], cwd=root,
                                    env={'PATH': '/usr/bin:/bin', 'MODE': mode},
                                    input='' if choice is None else choice+'\n',
                                    encoding='utf-8', capture_output=True)
            assert result.returncode == status, result
            assert expected in result.stdout+result.stderr, result
            assert not list(root.glob('.Snowberry-build.*'))
            after = marker.read_bytes() if marker.exists() else b''
            assert after == before+(b'requested' if install else b''), result
            return result.stdout

        run(1, '请在 Mac', mode='unsupported')
        run(1, '完整解压')
        for path, data in files.items():
            (root/path).parent.mkdir(parents=True, exist_ok=True)
            (root/path).write_bytes(data)
        hashes = ''.join(f'{sha256(data).hexdigest()}  {path}\n' for path, data in files.items())
        (root/'SHA256SUMS').write_text(hashes, encoding='utf-8')
        for mode in ('', 'missing', 'missingSwift'):
            for choice in ('', 'n', 'yes', None):
                run(0, '已取消', mode=mode, choice=choice)
                assert not app.exists()
        for mode in ('missing', 'missingSwift'):
            text = run(0, '打开苹果安装窗口', mode=mode, install=True)
            assert '装好后再双击 Snowberry.command' in text
            assert '生成并打开' not in text and not app.exists()
        run(1, '没有找到', mode='noInstaller', choice='y', install=True)
        cape = next(path for path in files if path.endswith('.cape'))
        (root/cape).write_bytes(b'damaged')
        run(1, '文件缺失')
        (root/cape).write_bytes(files[cape])
        run(47, '没能生成', mode='broken')
        assert not app.exists()
        text = run(0, 'opened fixture', choice='y')
        assert '安全风险，请点「取消」' in text
        assert '下次双击 Snowberry.app' in text and '导入到 Mousecape' in text
        assert '打开苹果安装窗口' not in text and text.count('按 Y 再回车') == 1
        run(0, '已有 Snowberry.app', mode='broken')
        for path in files:
            if not path.endswith('.swift'):
                assert (app/'Contents'/path).read_bytes() == files[path]
        assert (app/'Contents/MacOS/Snowberry').read_bytes() == b'mock binary'
    print('Launcher fixture OK · cancel, explicit tool install, corrupt cape, compile failure, bundle, relaunch')


if __name__ == '__main__':
    test_launcher('--live' in sys.argv)
