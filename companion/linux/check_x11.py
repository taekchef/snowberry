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

from motion import OUTFITS, SIZES, CURSORS, REACTIONS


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
    args = parser.parse_args()
    root = args.package.resolve()
    for script in ('snowberry.py', 'motion.py', 'shape.py'):
        assert (root/script).read_bytes() == Path(__file__).with_name(script).read_bytes(), script
    sys.path.insert(0, str(root))
    from snowberry import Controller, Gdk, Gtk, GLib, Sprites, display_issue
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
    assert set(assets.frames) == set(CURSORS + REACTIONS)
    opts = argparse.Namespace(outfit='berry', size=64, no_click=False, hide_idle=False)
    app = Controller(None, assets, opts)
    x11 = Shapes()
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
        app.clicks.set_active(False)
        settle()
        app.play.clicked()
        assert not app.timer and not app.overlay.get_visible()
        assert app.motion is None
        scale = app.overlay.get_scale_factor()
        for outfit in OUTFITS:
            app.change_outfit(outfit)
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
        app.play.clicked()
        settle()
        assert app.timer and app.overlay.get_visible() and window.get_pass_through()
        assert x11.rectangles(window, 2) == 0, 'input region after resume'
        print(f'OK • {len(assets.frames)} clips × {len(OUTFITS)} outfits × {len(SIZES)} sizes, '
              f'X11 {scale}×, composite {app.overlay.has_alpha}, empty input shape, '
              f'pause and resume ({monotonic()-start:.2f}s)')
    finally:
        app.destroy()
        x11.close(x11.connection)
    assert not app.timer and window.is_destroyed()


if __name__ == '__main__':
    main()
