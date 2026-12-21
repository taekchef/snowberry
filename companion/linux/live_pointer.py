"""Session-only X11 cursors. No root window, theme preference or input changes.

XFixes swaps named server resources, keeping the pointer hardware-driven.
Tag our replacements so we can revert only those still in use when exiting.
Keep anonymous cursors (e.g. a drawing application's brush) untouched.
"""
from contextlib import ExitStack
import ctypes as C
import os

from cursor_names import ACTIVE, CursorNames
from pointer_pack import theme_files
from shape import signature


class LivePointer:
    def __init__(self, display, aliases, archive, settings, scale):
        self.stack = ExitStack()
        self.slots = {}
        self.unavailable = set()
        self.events = CursorNames(display, aliases)
        if not self.events.watch:
            self.events.close()
            raise OSError('当前桌面不支持 XFixes 2。')
        self.connection = self.events.connection
        self.stack.callback(self.events.close)
        try:
            self.path = self.stack.enter_context(theme_files(archive, aliases))/'cursors'
            self._bind()
            name = settings.get_property('gtk-cursor-theme-name')
            if name:
                self.theme(self.connection, name.encode())
            # GDK's X11 default already describes the native cursor. Scaling
            # gtk-cursor-theme-size again can double a restored HiDPI pointer.
            self.original_size = display.get_default_cursor_size() or self.get_size(self.connection)
            requested = max(self.original_size, 32*scale)
            self.size = min((32, 48, 64, 96), key=lambda edge: abs(edge-requested))
            self.stack.callback(self._restore)
            display.sync()
            # Replace already-loaded handles before entering those windows.
            # Some toolkits cache a per-device pointer until the next entry.
            # Query existing atoms in one round-trip without creating any.
            names = tuple(self.events.aliases)
            atoms = (C.c_ulong*len(names))()
            labels = (C.c_char_p*len(names))(*names)
            self.intern(self.connection, labels, len(names), 1, atoms)
            arrows = (b'left_ptr', b'default', b'arrow')
            for name, atom in zip(names, atoms):
                if atom or name in arrows:
                    self._replace(name, self.events.aliases[name])
            if not any(key in self.slots for key in arrows):
                raise OSError('无法读取当前桌面的指针主题。')
            self.sync(self.connection, 0)
            self.events.on_name = self._replace
        except Exception:
            self.close()
            raise

    def _bind(self):
        x = C.CDLL('libX11.so.6')
        fixes = C.CDLL('libXfixes.so.3')
        cursors = C.CDLL('libXcursor.so.1')
        ptr, num, xid, text = C.c_void_p, C.c_int, C.c_ulong, C.c_char_p
        self.theme = signature(cursors.XcursorSetTheme, num, ptr, text)
        self.get_size = signature(cursors.XcursorGetDefaultSize, num, ptr)
        self.set_size = signature(cursors.XcursorSetDefaultSize, num, ptr, num)
        self.intern = signature(x.XInternAtoms, num, ptr, C.POINTER(text), num, num, C.POINTER(xid))
        self.original = signature(cursors.XcursorLibraryLoadCursor, xid, ptr, text)
        self.load = signature(cursors.XcursorFilenameLoadCursor, xid, ptr, text)
        self.rename = signature(fixes.XFixesSetCursorName, None, ptr, xid, text)
        self.replace = signature(fixes.XFixesChangeCursorByName, None, ptr, xid, text)
        self.sync = signature(x.XSync, num, ptr, num)
        self.flush = signature(x.XFlush, num, ptr)

    def _replace(self, name, role):
        if name in self.unavailable:
            return
        if name not in self.slots:
            # These calls set the size on our private X connection only, never
            # in Xresources, XSettings or another application's configuration.
            self.set_size(self.connection, self.original_size)
            old = self.original(self.connection, name)
            if not old:
                self.unavailable.add(name)
                return  # No dependable way to restore an unknown cursor.
            self.set_size(self.connection, self.size)
            new = self.load(self.connection, os.fsencode(self.path/role))
            if not new:
                self.unavailable.add(name)
                return
            # XFixesChangeCursorByName also replaces the caller's own handles.
            # Give the spare cursor a private name before doing the swap.
            self.rename(self.connection, old, b'Snowberry.Save.'+name)
            self.rename(self.connection, new, ACTIVE+name)
            self.slots[name] = old, new
        self.replace(self.connection, self.slots[name][1], name)
        self.flush(self.connection)

    def _restore(self):
        self.events.on_name = None
        for name, (old, _) in self.slots.items():
            self.rename(self.connection, old, name)
            self.replace(self.connection, old, ACTIVE+name)
        self.sync(self.connection, 0)
        self.slots.clear()

    def close(self):
        self.stack.close()
