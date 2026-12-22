#!/bin/sh
# Use the desktop's system GI bindings, even if a Python virtualenv is active.
set -eu
cd -- "$(dirname -- "$0")"
if [ -x /usr/bin/python3 ]; then
  python=/usr/bin/python3
else
  python=python3
fi
for option in "$@"; do
  if [ "$option" = '--install-pointer' ] || [ "$option" = '--version' ]; then
    exec "$python" -BsE pointer_pack.py "$@"
  fi
done
if ! "$python" -BsE -c 'import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk' >/dev/null 2>&1; then
  message='请安装系统 Python 3、GTK 3 和 PyGObject。只安装雪美指针可运行 sh ./Snowberry.sh --install-pointer --outfit berry。'
  printf '%s\n' "$message" >&2
  if command -v zenity >/dev/null; then
    zenity --error --title=Snowberry --text="$message" || :
  elif command -v kdialog >/dev/null; then
    kdialog --title Snowberry --error "$message" || :
  fi
  exit 1
fi
exec "$python" -BsE snowberry.py "$@"
