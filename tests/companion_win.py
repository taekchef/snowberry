"""Portable tests for the Windows companion. Native tests are in companion_win_smoke.c."""
import importlib.util
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'companion/windows'
spec = importlib.util.spec_from_file_location('companion_build', SOURCE/'build.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def main():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        states = builder.catalog()
        assert sum(s['folder'] == 'finished' for s in states) == 32
        assert sum(s['folder'] == 'reactions' for s in states) == 10
        assert {s['id'] for s in states if not s.get('loop', True)} == {'joy', 'shy', 'brake'}
        builder.write_header(folder, states)
        target = folder/('motion.exe' if os.name == 'nt' else 'motion')
        subprocess.run([os.environ.get('CC', 'gcc' if os.name == 'nt' else 'cc'),
                        '-std=c11', '-Wall', '-Wextra', '-Wpedantic', '-Werror', '-O2',
                        '-I', str(folder), '-I', str(SOURCE),
                        str(ROOT/'tests/companion_win_logic.c'), '-lm', '-o', str(target)],
                       cwd=folder, check=True)
        subprocess.run([str(target)], cwd=folder, check=True)


if __name__ == '__main__':
    main()
