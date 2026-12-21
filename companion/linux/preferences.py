"""Optional Snowberry preferences. Never store input, activity or event history."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

if __package__:
    from .motion import GAPS, SENSITIVITY, SIZES
else:
    from motion import GAPS, SENSITIVITY, SIZES

FLAGS = ('hide_full', 'hide_idle', 'no_click', 'no_context', 'no_pointer')


def path():
    config = Path(os.environ.get('XDG_CONFIG_HOME', ''))
    if not config.is_absolute():
        config = Path.home()/'.config'
    return config/'snowberry'/'preferences.json'


def checked(values, outfits):
    choices = {'outfit': outfits, 'size': SIZES, 'gap': GAPS, 'sensitivity': SENSITIVITY}
    if (not isinstance(values, dict) or set(values) != set(choices).union(FLAGS)
            or any(type(values[k]) is not bool for k in FLAGS)
            or any(type(values[k]) is not int for k in ('size', 'gap'))
            or any(not isinstance(values[k], str) for k in ('outfit', 'sensitivity'))
            or any(values[key] not in allowed for key, allowed in choices.items())):
        raise ValueError('设置与当前版本不匹配。')
    return values


def read(outfits):
    target = path()
    if target.is_symlink() or (target.exists() and (not target.is_file() or target.stat().st_size > 4096)):
        raise ValueError('设置文件不可用。')
    if not target.exists():
        return None
    return checked(json.loads(target.read_text(encoding='utf-8')), outfits)


def update(values, outfits):
    """Only replace or forget a valid preferences file, after explicit opt-in."""
    old = read(outfits)
    if values == old:
        return
    target = path()
    if values is None:
        target.unlink()
        return
    encoded = json.dumps(checked(values, outfits), indent=2, sort_keys=True)+'\n'
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with NamedTemporaryFile('w', encoding='utf-8', dir=target.parent, delete=False) as tmp:
        try:
            tmp.write(encoded)
            tmp.flush()
            os.replace(tmp.name, target)
        except OSError:
            Path(tmp.name).unlink(missing_ok=True)
            raise
