"""Optional XFixes 2+ cursor-name events, serviced by the GTK main loop.

A dedicated X connection subscribes only to DisplayCursorNotify. The event
already carries the name atom. Never ask for cursor pixels or window content.
Until the next named cursor change the companion keeps its ordinary behavior.
"""
import ctypes as C

from gi.repository import GLib

from shape import signature


# Active replacement cursors keep their public role but carry a private
# resource name, so teardown never overwrites a user's fresh selection.
ACTIVE = b'Snowberry.Live.'


class _Notify(C.Structure):
    _fields_ = [('type', C.c_int), ('serial', C.c_ulong), ('synthetic', C.c_int),
                ('display', C.c_void_p), ('window', C.c_ulong), ('subtype', C.c_int),
                ('cursor_serial', C.c_ulong), ('timestamp', C.c_ulong), ('name', C.c_ulong)]


class _Event(C.Union):
    # XNextEvent writes a complete XEvent, with storage for 24 native longs.
    _fields_ = [('cursor', _Notify), ('pad', C.c_long*24)]


class CursorNames:
    def __init__(self, display, aliases):
        self.role = self.connection = self.watch = None
        self.on_name = None
        self.aliases = {name.encode('ascii'): role for name, role in aliases.items()}
        self.cache = {}
        try:
            self._open(display)
        except (OSError, AttributeError, ValueError, TypeError, GLib.Error):
            self.close()

    def _open(self, display):
        x = C.CDLL('libX11.so.6')
        fixes = C.CDLL('libXfixes.so.3')
        ptr, num, xid = C.c_void_p, C.c_int, C.c_ulong
        output = C.POINTER(num)
        extension = signature(fixes.XFixesQueryExtension, num, ptr, output, output)
        version = signature(fixes.XFixesQueryVersion, num, ptr, output, output)
        subscribe = signature(fixes.XFixesSelectCursorInput, None, ptr, xid, xid)
        root = signature(x.XDefaultRootWindow, xid, ptr)
        fd = signature(x.XConnectionNumber, num, ptr)
        sync = signature(x.XSync, num, ptr, num)
        self.disconnect = signature(x.XCloseDisplay, num, ptr)
        self.pending = signature(x.XPending, num, ptr)
        self.next_event = signature(x.XNextEvent, num, ptr, C.POINTER(_Event))
        self.atom_name = signature(x.XGetAtomName, ptr, ptr, xid)
        self.free = signature(x.XFree, num, ptr)
        self.connection = conn = signature(x.XOpenDisplay, ptr, C.c_char_p)(display.get_name().encode())
        if not conn:
            return
        base, error, major, minor = num(), num(), num(), num()
        if not (extension(conn, base, error) and version(conn, major, minor) and major.value >= 2):
            self.close()
            return
        self.notify = base.value + 1  # XFixesCursorNotify
        subscribe(conn, root(conn), 1)  # XFixesDisplayCursorNotifyMask
        sync(conn, 0)
        flags = GLib.IO_IN | GLib.IO_ERR | GLib.IO_HUP | GLib.IO_NVAL
        self.watch = GLib.io_add_watch(fd(conn), GLib.PRIORITY_DEFAULT, flags, self._read)
        self._read(None, GLib.IO_IN)

    def _lookup(self, atom):
        if not atom:
            return None
        if atom not in self.cache:
            address = self.atom_name(self.connection, atom)
            if not address:
                return None
            try:
                # Cache only bounded atom IDs and recognized role IDs, never
                # retain an unknown application-defined name.
                if len(self.cache) >= 128:
                    self.cache.clear()
                name = C.string_at(address)
                live = name.startswith(ACTIVE)
                role = self.aliases.get(name[len(ACTIVE):] if live else name)
                self.cache[atom] = (None if live or not role else name, role)
            finally:
                self.free(address)
        name, role = self.cache[atom]
        if self.on_name and name:
            self.on_name(name, role)
        return role if role != 'arrow' else None

    def _read(self, _fd, flags):
        if flags & (GLib.IO_ERR | GLib.IO_HUP | GLib.IO_NVAL):
            self.watch = self.role = None
            return False
        packet = _Event()
        while self.pending(self.connection):
            self.next_event(self.connection, C.byref(packet))
            event = packet.cursor
            if event.type == self.notify and event.subtype == 0 and not event.synthetic:
                self.role = self._lookup(event.name)
        return True

    def close(self):
        if self.watch:
            GLib.source_remove(self.watch)
        if self.connection:
            self.disconnect(self.connection)
        self.role = self.connection = self.watch = None
        self.on_name = None
        self.cache.clear()
