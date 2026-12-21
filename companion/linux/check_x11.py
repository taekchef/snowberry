"""Check an unpacked bundle against a real X server without sending input.

Run in an isolated X11 display. With Xvfb installed, use
xvfb-run -a /usr/bin/python3 companion/linux/check_x11.py /path/to/Snowberry-Companion-Linux
Also try GDK_SCALE=2 or a temporary display with a compositor enabled.
"""
import argparse
import ctypes as C
from pathlib import Path
import sys
from time import monotonic
from types import SimpleNamespace
from unittest.mock import patch

from motion import CURSORS, GAPS, REACTIONS, SENSITIVITY, SIZES, TOOLS


class Shapes:
    """Use a second client to verify the actual X server shape, independent of GTK."""

    def __init__(self):
        x11 = C.CDLL('libX11.so.6')
        ext = C.CDLL('libXext.so.6')
        x11.XOpenDisplay.argtypes = [C.c_char_p]
        x11.XOpenDisplay.restype = C.c_void_p
        self.free = x11.XFree
        self.free.argtypes = [C.c_void_p]
        self.close = x11.XCloseDisplay
        self.close.argtypes = [C.c_void_p]
        self.query = ext.XShapeGetRectangles
        self.query.argtypes = [C.c_void_p, C.c_ulong, C.c_int,
                               C.POINTER(C.c_int), C.POINTER(C.c_int)]
        self.query.restype = C.c_void_p
        self.connection = x11.XOpenDisplay(None)
        if not self.connection:
            raise RuntimeError('No X11 display')

    def rectangles(self, window, kind):
        count, order = C.c_int(-1), C.c_int()
        ptr = self.query(self.connection, window.get_xid(), kind, C.byref(count), C.byref(order))
        if ptr:
            self.free(ptr)
        return count.value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path, help='unpacked companion directory')
    theme = parser.add_mutually_exclusive_group()
    theme.add_argument('--named', action='store_true', help='test with Snowberry-Strawberry-Still on Xvfb')
    theme.add_argument('--anonymous-busy', action='store_true',
                       help='test Xvfb with unnamed animated wait and progress cursors')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Tests require Python assertions')
    root = args.package.resolve()
    for script in ('snowberry.py', 'motion.py', 'gestures.py', 'gallery.py', 'shape.py', 'cursor_names.py',
                   'live_pointer.py', 'pointer_pack.py', 'preferences.py'):
        assert (root/script).read_bytes() == Path(__file__).with_name(script).read_bytes(), script
    sys.path.insert(0, str(root))
    from snowberry import Controller, Gdk, Gtk, GLib, Sprites, display_issue, options
    from cursor_names import CursorNames
    display = Gdk.Display.get_default()
    assert not display_issue(display, {'XDG_SESSION_TYPE': 'x11'})
    assert display_issue(display, {'XDG_SESSION_TYPE': 'wayland'})
    assert display_issue(display, {'WAYLAND_DISPLAY': 'wayland-0'})
    assert display_issue(None, {})

    def settle():
        # Run actual GTK configure, resize and expose callbacks between samples.
        main_loop = GLib.MainLoop()
        GLib.timeout_add(75, main_loop.quit)
        main_loop.run()
        display.sync()

    start = monotonic()
    assets = Sprites(root)
    assert set(assets.frames) == set(CURSORS + REACTIONS + TOOLS)

    # Exercise the absence of the optional library and a server without
    # XFixes. The latter still opens and must close a real X11 connection.
    def absent(*_):
        return 0

    no_extension = SimpleNamespace(XFixesQueryExtension=absent, XFixesQueryVersion=absent,
                                   XFixesSelectCursorInput=absent)
    xlib = C.CDLL('libX11.so.6')
    for missing in (OSError('No XFixes library'), no_extension):
        with patch('cursor_names.C.CDLL', side_effect=[xlib, missing]):
            fallback = CursorNames(display, assets.names)
            assert fallback.watch is None and fallback.role is None and fallback.connection is None
            fallback.close()
    # This geometry test never replaces other clients' cursors. The live
    # pointer test launches a separate Xvfb instance for that purpose.
    assert not options([]).no_pointer
    opts = options(['--no-pointer'])
    assert (opts.size, opts.gap, opts.sensitivity) == (64, 8, 'normal')
    custom = options(['--size', '40', '--gap', '4', '--sensitivity', 'quick', '--no-context'])
    assert (custom.size, custom.gap, custom.sensitivity, custom.no_context) == (40, 4, 'quick', True)
    app = Controller(None, assets, opts)
    assert not app.live_pointer and not app.pointer.get_active()
    assert tuple(assets.outfits) == ('berry', 'daisy', 'sailor', 'honey', 'lilac')
    x11 = Shapes()

    def select(name, title):
        row = next(box for box in app.get_child().get_children()
                   if box.get_children() and isinstance(box.get_children()[0], Gtk.Label)
                   and box.get_children()[0].get_text() == name)
        item = next(button for button in row.get_children()[1].get_children()
                    if button.get_label() == title)
        item.set_active(True)

    try:
        app.hide_full.set_active(False)
        window = app.overlay.get_window()
        display.sync()
        assert x11.rectangles(window, 2) == 0, 'input region before first map'
        app.show_all()
        settle()
        assert app.timer and app.overlay.get_visible()
        assert window.get_pass_through() and not app.overlay.get_accept_focus()
        assert x11.rectangles(window, 2) == 0, 'input must pass through the overlay'
        panel = tuple(app.get_size())
        for gap, title in zip(GAPS, ('近', '标准', '远')):
            select('间距', title)
            assert app.position.gap == gap
        for speed, title in zip(SENSITIVITY, ('舒缓', '标准', '灵敏')):
            select('起跑', title)
            assert app.motion.sensitivity == speed
        for size in SIZES:
            select('大小', str(size))
            assert app.size == size and app.position.gap == 16
        if args.named or args.anonymous_busy:
            # Set the cursor only on a private window under Xvfb's stationary
            # pointer. This checks real XFixes events without sending input.
            assert app.cursor.watch
            fixture = Gtk.Window(type=Gtk.WindowType.POPUP)
            try:
                _, px, py = display.get_default_seat().get_pointer().get_position()
                fixture.move(px-70, py-60)
                fixture.resize(140, 120)
                fixture.show()
                settle()
                cases = {'text': 'text', 'hand2': 'link', 'wait': 'wait', 'progress': 'progress',
                         'fleur': 'move', 'ew-resize': 'ew', 'n-resize': 'ns', 'nwse-resize': 'nwse',
                         'ne-resize': 'nesw', 'not-allowed': 'unavailable', 'zoom-in': 'zoom-in',
                         'pointer': 'link', 'left_ptr': None, 'xterm': 'text', None: None}
                if args.anonymous_busy:
                    cases.update(wait=None, progress=None)
                for name, expected in cases.items():
                    cursor = (Gdk.Cursor.new_from_name(display, name) if name else
                              Gdk.Cursor.new_for_display(display, Gdk.CursorType.BLANK_CURSOR))
                    assert cursor is not None, name
                    fixture.get_window().set_cursor(cursor)
                    display.flush()
                    # Receiving XFixes and rendering the next frame happen
                    # on separate callbacks. Allow for a cold PNG decode on
                    # the main loop before checking the resulting pose.
                    deadline = monotonic()+3
                    while True:
                        settle()
                        if (app.cursor.role == expected and app.motion.name == (expected or 'arrow')
                                or monotonic() >= deadline):
                            break
                    assert app.cursor.role == expected, (name, app.cursor.role, expected)
                    assert app.motion.name == (expected or 'arrow'), (name, app.motion.name)
                print('OK • XFixes named, unknown and anonymous cursors'
                      + (', animated wait and progress fallback' if args.anonymous_busy else ''))
            finally:
                fixture.destroy()
        played = set()
        groups = app.menu.get_popup().get_children()
        assert [g.get_label() for g in groups] == ['跟随', '表情', '常用', '调整', '拖放', '工具']
        assert [len(g.get_submenu().get_children()) for g in groups] == [16, 16, 11, 8, 5, 8]
        assert len(app.face_icons) == 16
        assert all(icon.get_storage_type() == Gtk.ImageType.GICON for icon in app.face_icons.values())
        for group in app.menu.get_popup().get_children():
            for item in group.get_submenu().get_children():
                item.activate()
                name = app.preview[0]
                assert assets.clips[name]['group'] == group.get_label()
                title = item.get_accessible().get_name() if name in app.face_icons else item.get_label()
                assert assets.clips[name]['action'] == title
                app.follow(monotonic())
                assert app.status.get_text() == '点播 · '+title
                played.add(name)
        assert played == set(assets.frames)
        app.follow(app.preview[1]+assets.frames[app.preview[0]]/20+.01)
        assert app.preview is None
        app.clicks.set_active(False)
        app.quiet.set_active(True)
        t = monotonic()
        for i in range(16):
            app.follow(t+i*.22)
        assert not app.overlay.get_visible()
        app.quiet.set_active(False)
        app.motion.reset()
        settle()
        subscription = app.cursor
        app.play.clicked()
        assert not app.timer and not app.overlay.get_visible()
        assert app.motion is None and not app.menu.get_sensitive()
        assert not subscription.watch and not subscription.connection
        scale = app.overlay.get_scale_factor()
        for outfit, title in assets.outfits.items():
            select('装扮', title)
            assert app.outfit == outfit
            assert all(icon.get_storage_type() == Gtk.ImageType.GICON for icon in app.face_icons.values())
            for size in SIZES:
                app.change_size(size)
                for name, frames in assets.frames.items():
                    for idx in (0, frames-1):
                        image = assets.frame(outfit, name, idx, False, size, scale)
                        assert image.get_width() == image.get_height() == size*scale
                sprite = assets.frame(outfit, 'run', 2, True, size, scale)
                app.overlay.place(sprite, size, (17, 31))
                display.sync()
                assert x11.rectangles(window, 2) == 0, 'input region on map or resize'
                settle()
                assert window.get_width() == window.get_height() == size
                assert window.get_origin()[1:] == (17, 31)
                assert x11.rectangles(window, 2) == 0
                shape = x11.rectangles(window, 0)
                assert (shape == 1 if app.overlay.has_alpha else shape > 1)
        app.context.set_active(not custom.no_context)
        app.play.clicked()
        settle()
        assert app.timer and app.overlay.get_visible() and window.get_pass_through()
        assert not app.cursor and app.motion.sensitivity == 'quick' and app.position.gap == 16
        app.context.set_active(True)
        live = app.cursor
        assert live and (not args.named or live.watch)
        app.context.set_active(False)
        assert not app.cursor and not live.watch and not live.connection
        assert x11.rectangles(window, 2) == 0, 'input region after resume'
        print(f'OK • {len(assets.frames)} clips × {len(assets.outfits)} outfits × {len(SIZES)} sizes, '
              f'X11 {scale}×, panel {panel}, composite {app.overlay.has_alpha}, empty input shape, '
              f'pause and resume ({monotonic()-start:.2f}s)')
    finally:
        app.destroy()
        x11.close(x11.connection)
    assert not app.timer and window.is_destroyed()


if __name__ == '__main__':
    main()
