"""Check paired pointers, restoration and settings changes on a private Xvfb.

Run with the same system Python and GTK 3 as Snowberry itself. The test
always starts its own isolated display, never one from the environment.
"""
from argparse import ArgumentParser
from contextlib import contextmanager
import ctypes as C
from math import cos, sin, tau
import os
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch


@contextmanager
def isolated_display(executable, scale, cursor_size):
    with TemporaryDirectory() as temp, patch.dict(os.environ):
        auth = Path(temp)/'Xauthority'
        record = struct.pack('>H', 65535)
        for value in (b'', b'', b'MIT-MAGIC-COOKIE-1', os.urandom(16)):
            record += struct.pack('>H', len(value))+value
        auth.write_bytes(record)
        for name in ('DISPLAY', 'DBUS_SESSION_BUS_ADDRESS', 'DBUS_STARTER_ADDRESS',
                     'WAYLAND_DISPLAY', 'WAYLAND_SOCKET', 'SESSION_MANAGER', 'XCURSOR_PATH'):
            os.environ.pop(name, None)
        os.environ.update(HOME=temp, XDG_RUNTIME_DIR=temp, GDK_BACKEND='x11',
                          XDG_CONFIG_HOME=temp+'/config', XDG_DATA_HOME=temp+'/data',
                          XDG_CACHE_HOME=temp+'/cache', XDG_SESSION_TYPE='x11',
                          GSETTINGS_BACKEND='memory', NO_AT_BRIDGE='1', GDK_SCALE=str(scale),
                          XAUTHORITY=str(auth), XCURSOR_THEME='Adwaita', XCURSOR_SIZE=str(cursor_size))
        command = [executable, '-displayfd', '1', '-nolisten', 'tcp', '-noreset',
                   '-auth', str(auth), '-screen', '0', '1280x900x24', '-fbdir', temp]
        with subprocess.Popen(command, stdout=subprocess.PIPE) as server:
            try:
                number = server.stdout.readline().strip()
                if not number.isdigit():
                    raise RuntimeError('Could not start a private Xvfb')
                os.environ['DISPLAY'] = ':' + number.decode('ascii')
                yield Path(temp)/'Xvfb_screen0'
            finally:
                server.terminate()


class Image(C.Structure):
    _fields_ = [('xy', C.c_short*2), ('size', C.c_ushort*4), ('serial', C.c_ulong),
                ('pixels', C.POINTER(C.c_ulong)), ('atom', C.c_ulong), ('name', C.c_char_p)]


def probe(root, xwd, scale, cursor_size):
    sys.path.insert(0, str(root))
    from snowberry import Gtk, Gdk, GdkPixbuf, GLib, Sprites, Controller, options, offer_install
    from cursor_names import ACTIVE
    from pointer_pack import read_theme, install, next_step, THEME, theme_id, theme_label, theme_path
    from shape import signature
    import preferences

    x11, fixes = C.CDLL('libX11.so.6'), C.CDLL('libXfixes.so.3')
    connect = signature(x11.XOpenDisplay, C.c_void_p, C.c_char_p)
    disconnect = signature(x11.XCloseDisplay, C.c_int, C.c_void_p)
    read = signature(fixes.XFixesGetCursorImage, C.POINTER(Image), C.c_void_p)
    free = signature(x11.XFree, C.c_int, C.c_void_p)
    display = Gdk.Display.get_default()
    assets = Sprites(root)
    _, images, _ = read_theme(assets.archive, assets.names)

    def settle():
        loop = GLib.MainLoop()
        GLib.timeout_add(80, loop.quit)
        loop.run()
        display.sync()

    def visible():
        # Read the synthetic test cursor with a fresh, independent X client.
        # The app itself only requests names. It never reads cursor pixels.
        settle()
        connection = connect(None)
        assert connection
        try:
            ptr = read(connection)
            assert ptr
            try:
                cursor = ptr.contents
                w, h, x, y = cursor.size
                return cursor.name, (w, h, x, y), tuple(p & 0xffffffff for p in cursor.pixels[:w*h])
            finally:
                free(ptr)
        finally:
            disconnect(connection)

    def expect(name, role):
        picture = images[role]
        count, = struct.unpack_from('<I', picture, 12)
        entries = (struct.unpack_from('<3I', picture, 16+i*12) for i in range(count))
        size = max(32*scale, cursor_size)
        offset = next(start for kind, n, start in entries if (kind, n) == (0xfffd0002, size))
        bounds = struct.unpack_from('<4I', picture, offset+16)
        pixels = struct.unpack_from(f'<{size*size}I', picture, offset+36)
        tag, actual, data = visible()
        assert (tag, actual) == (ACTIVE+name.encode(), bounds), (name, tag, actual)
        assert data == pixels, name

    # One window under the test pointer. No input events are sent.
    fixture = Gtk.Window(type=Gtk.WindowType.POPUP)
    assert fixture.get_scale_factor() == scale
    _, px, py = display.get_default_seat().get_pointer().get_position()

    def swatch():
        # Verify the actual composed pixels after the owning X client exits,
        # including XInput2 and Xvfb configurations that retain a window
        # cursor without exposing it through GetCursorImage on disconnect.
        settle()
        with xwd.open('rb') as frame:
            header = struct.unpack('>25I', frame.read(100))
            assert header[4:6] == (1280, 900) and header[11] == 32
            start, stride = header[0]+12*header[19], header[12]
            pixels = bytearray()
            radius = max(32*scale, cursor_size)
            for y in range(py*scale-radius, py*scale+radius):
                frame.seek(start+y*stride+(px*scale-radius)*4)
                pixels += frame.read(2*radius*4)
            return pixels

    fixture.move(px-60, py-60)
    fixture.resize(120, 120)
    fixture.show()
    cursor = Gdk.Cursor.new_from_name(display, 'left_ptr')
    text = Gdk.Cursor.new_from_name(display, 'text')
    hand = Gdk.Cursor.new_from_name(display, 'hand2')
    blank = Gdk.Cursor.new_for_display(display, Gdk.CursorType.BLANK_CURSOR)
    window = fixture.get_window()
    custom = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, True, 8, 18, 18)
    custom.fill(0x4eb6a6ff)
    fresh = Gdk.Cursor.new_from_pixbuf(display, custom, 4, 8)
    window.set_cursor(fresh)
    fresh_icon = swatch()
    window.set_cursor(text)
    normal_text = swatch()
    window.set_cursor(blank)
    normal_blank = swatch()
    window.set_cursor(cursor)
    normal = swatch()
    assert normal_text != normal and normal_blank not in (normal_text, normal)
    # XInput2 can hold a device cursor until the window assigns it again.
    # Exercise the same transition as entering an existing GTK window.
    window.set_cursor(blank)
    app = Controller(None, assets, options([]))
    try:
        assert not app.remember.get_active() and preferences.read(assets.outfits) is None
        assert app.pointer.get_active() and app.live_pointer
        window.set_cursor(cursor)
        expect('left_ptr', 'arrow')
        window.set_cursor(text)
        expect('text', 'text')
        assert app.cursor.role == 'text'
        app.context.set_active(False)
        app.play.clicked()
        assert app.cursor is None and not app.overlay.get_visible()
        # The user can keep their strawberry pointer without the character.
        window.set_cursor(hand)
        expect('hand2', 'link')
        window.set_cursor(blank)
        assert swatch() == normal_blank
        app.pointer.set_active(False)
        assert not app.live_pointer
        window.set_cursor(text)
        assert swatch() == normal_text
        window.set_cursor(cursor)
        assert swatch() == normal
        window.set_cursor(blank)
        app.pointer.set_active(True)
        window.set_cursor(cursor)
        expect('left_ptr', 'arrow')
        app.change_outfit('sailor')
        app.change_size(80)
        app.change_gap(16)
        app.remember.set_active(True)
        prefs = preferences.read(assets.outfits)
        assert prefs['outfit'] == 'sailor' and prefs['gap'] == 16 and prefs['size'] == 80
        assert options(['--size', '48'], saved=prefs).size == 48
        app.remember.set_active(False)
        assert not preferences.path().exists()
        # Simulate an external settings change that supplied a new cursor
        # under the same standard name. Only our tagged handles may revert.
        live = app.live_pointer
        live.rename(live.connection, fresh.get_xcursor(), b'left_ptr')
        live.sync(live.connection, 0)
        window.set_cursor(fresh)
        display.sync()
        app.settings.set_property('gtk-cursor-theme-size', 32)
        assert swatch() == fresh_icon
        assert not app.pointer.get_active() and not app.live_pointer
        assert app.settings.get_property('gtk-cursor-theme-size') == 32
        app.settings.set_property('gtk-cursor-theme-size', 24)
        settle()
        app.play.clicked()
        window.set_cursor(blank)
        app.pointer.set_active(True)
        window.set_cursor(cursor)
        expect('left_ptr', 'arrow')
    finally:
        app.destroy()
    window.set_cursor(blank)
    window.set_cursor(cursor)
    assert not app.live_pointer and swatch() == normal
    fixture.destroy()
    assert not (Path.home()/'.icons').exists()
    # Older character themes, and the Wayland package when switching back
    # to X11, must not leave two pets visible at once.
    settings = Gtk.Settings.get_default()
    settings.set_property('gtk-cursor-theme-name', 'Snowberry-Sailor-Mini')
    other = Controller(None, Sprites(root), options([]))
    try:
        assert not other.timer and not other.live_pointer
        assert not other.play.get_sensitive() and not other.pointer.get_sensitive()
        other.remember.set_active(True)
        assert not preferences.read(assets.outfits)['no_pointer']
        other.remember.set_active(False)
        settings.set_property('gtk-cursor-theme-name', 'Adwaita')
        assert other.play.get_sensitive() and not other.timer
        other.play.clicked()
        assert other.timer and not other.live_pointer
        other.pointer.set_active(True)
        assert other.live_pointer
        settings.set_property('gtk-cursor-theme-name', 'Snowberry-Berry')
        assert not other.timer and not other.live_pointer
        assert not other.play.get_sensitive() and not other.pointer.get_sensitive()
        settings.set_property('gtk-cursor-theme-name', 'Snowberry-Daisy-Still')
        assert not other.play.get_sensitive()
        settings.set_property('gtk-cursor-theme-name', theme_id('lilac'))
        assert not other.play.get_sensitive() and not other.pointer.get_sensitive()
        settings.set_property('gtk-cursor-theme-name', 'Snowberry-Strawberry')
        assert other.play.get_sensitive()
        other.remember.set_active(True)
        other.change_outfit('lilac')
        other.change_size(40)
    finally:
        other.destroy()
    saved = preferences.read(assets.outfits)
    assert saved['outfit'] == 'lilac' and saved['size'] == 40
    preferences.update(None, assets.outfits)
    # Feed a synthetic drawing through the actual controller and GTK
    # renderer. No pointer movement or button events reach the X server.
    control = Controller(None, Sprites(root), options(['--no-pointer']))
    control.hide_full.set_active(False)
    sample = SimpleNamespace()
    sample.get_root_window = lambda: sample
    sample.get_device_position = lambda _: (None, x, y, Gdk.ModifierType(mask))
    stroke = [(320+round(82*cos(tau*i/64)), 230+round(72*sin(tau*i/64))) for i in range(65)]
    try:
        with patch.object(control, 'get_screen', return_value=sample):
            for mask in (Gdk.ModifierType.BUTTON2_MASK, 0):
                control.motion.reset()
                for i, (x, y) in enumerate(stroke+[stroke[-1]]*16):
                    now = i/60
                    control.follow(now)
                assert not control.motion.drawing.points
                assert (control.motion.name == 'sparkle') == (mask == 0)
            clip = control.motion.name
            frame = int((now-control.motion.entered)*20+1e-8)
            assert control.overlay.sprite is control.sprites.frame('berry', clip, frame, False, 64, scale)
            assert control.overlay.get_visible()
            with patch.object(control.menu, 'get_active', return_value=True):
                control.follow(now+.02)
                assert not control.overlay.get_visible()
        assert control.sprites.frame('berry', 'arrow', 0, False, 96, 4).get_width() == 384
        control.sprites.warm('berry', 384)
        assert control.sprites.wanted == ('berry', 192)
    finally:
        control.destroy()
    # Exercise the Wayland installer's actual picker in the private GTK
    # display. Test the native Xcursor files separately with libwayland.
    actions = []
    dialogs = []

    def choose():
        dialog = next(w for w in Gtk.Window.list_toplevels()
                      if isinstance(w, Gtk.Dialog) and w.get_visible())
        dialogs.append(dialog)
        content = dialog.get_content_area().get_children()
        picked = next(item for c in content if isinstance(c, Gtk.Box)
                      for item in c.get_children() if isinstance(item, Gtk.RadioButton)
                      and item.get_label() == assets.outfits['sailor'])
        picked.set_active(True)
        actions.append(dialog.get_widget_for_response(Gtk.ResponseType.OK).get_label())
        dialog.response(Gtk.ResponseType.OK)
        return False

    def finish():
        if not dialogs:
            return True
        dialog = dialogs[0]
        cancel = dialog.get_widget_for_response(Gtk.ResponseType.CANCEL)
        if not cancel.get_sensitive():
            return True
        actions.append(cancel.get_label())
        dialog.response(Gtk.ResponseType.CANCEL)
        return False

    def abort():
        for dialog in Gtk.Window.list_toplevels():
            if isinstance(dialog, Gtk.Dialog):
                dialog.response(Gtk.ResponseType.CANCEL)
        actions.append('timeout')
        return False

    # Simulate an existing installation in this isolated user's directories.
    # Upgrading must leave both the previous theme and its legacy link intact.
    icons = Path(os.environ['XDG_DATA_HOME'])/'icons'
    previous = icons/'Snowberry-Sailor-Mini'
    previous.mkdir(parents=True)
    (previous/'index.theme').write_bytes(b'old')
    link = Path.home()/'.icons'/previous.name
    link.parent.mkdir(exist_ok=True)
    link.symlink_to(previous, target_is_directory=True)
    GLib.idle_add(choose)
    GLib.timeout_add(60, finish)
    guard = GLib.timeout_add_seconds(30, abort)
    assert offer_install('Wayland 仅支持系统指针。', root, selected='berry') == 0
    assert actions == ['安装雪美指针', '完成'], actions
    GLib.source_remove(guard)
    chosen = icons/theme_id('sailor')
    assert chosen != previous and link.is_symlink() and link.samefile(previous)
    assert (previous/'index.theme').read_bytes() == b'old'
    with patch.dict(os.environ, XDG_CURRENT_DESKTOP='ubuntu:GNOME'):
        label = assets.outfits['sailor']
        hint = next_step('sailor', label)
        assert '优化 → 外观 → 光标' in hint and theme_label('sailor', label) in hint
    with patch.dict(os.environ, XDG_CURRENT_DESKTOP='KDE'):
        assert '系统设置 → 光标' in next_step()
    assert not (icons/theme_id('berry')).exists()
    assert (Path.home()/'.icons'/chosen.name).samefile(chosen)
    _, standalone, _ = read_theme(theme_path(root, 'sailor'), assets.names, 'sailor')
    for alias, role in assets.names.items():
        assert (chosen/'cursors'/alias).read_bytes() == standalone[role]
    # Users can also explicitly install just the tool icons without a pet.
    installed = install(assets.archive)
    assert installed == Path(os.environ['XDG_DATA_HOME'])/'icons'/THEME
    assert (Path.home()/'.icons'/THEME).samefile(installed)
    for alias, role in assets.names.items():
        assert (installed/'cursors'/alias).read_bytes() == images[role]
    try:
        install(assets.archive)
    except FileExistsError:
        pass
    else:
        raise AssertionError('Installed over an existing theme')
    print(f'OK • paired {scale}× X11 cursors ({cursor_size}px original), exact hotspots, pause, toggles, '
          'theme change, single pet, drawing, opt-in preferences, close, outfit picker and user install')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path, help='unpacked companion directory')
    parser.add_argument('--xvfb', default='Xvfb')
    parser.add_argument('--scale', type=int, choices=(1, 2), default=1)
    parser.add_argument('--cursor-size', type=int, choices=(24, 32, 48, 64, 96), default=24)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Tests require Python assertions')
    with isolated_display(args.xvfb, args.scale, args.cursor_size) as xwd:
        probe(args.package.resolve(), xwd, args.scale, args.cursor_size)
