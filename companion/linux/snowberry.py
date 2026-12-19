"""A local, click-through X11 companion. Run with the system Python and GTK 3."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import json
import os
from pathlib import Path
import signal
import sys
from time import monotonic
import warnings

from motion import (CURSORS, FPS, GAPS, OUTFITS, REACTIONS, SENSITIVITY, SIZES,
                    STRIDES, TOOLS, Motion, Pose, Position)
from shape import Shapes

try:
    import gi
    gi.require_version('Gtk', '3.0')
    gi.require_version('Gdk', '3.0')
    gi.require_version('GdkX11', '3.0')
    from gi.repository import Gtk, Gdk, GdkPixbuf, GdkX11, GLib
except (ImportError, ValueError) as exc:
    raise SystemExit('请使用带 GTK 3 和 PyGObject 的系统 Python 3。详见 README.md。') from exc

from cursor_names import CursorNames

BASE = Path(__file__).resolve().parent
TITLE = 'Snowberry · 雪美跟随'
STYLE = b"""
#pet, #pet image { background: transparent; box-shadow: none; border: none; }
#pet.cutout, #pet.cutout image { background-color: #fffef9; }
#snow { background: #fffaf3; color: #52373a; }
#snow label { color: #52373a; }
#snow .brand { font-weight: bold; font-size: 17pt; }
#snow .status { color: #a42c50; font-weight: bold; }
#snow .hint { color: #795b56; font-size: 10pt; }
#snow button { background: #fffdfb; border: 1px solid #e5d2ca; color: #52373a;
               box-shadow: none; text-shadow: none; padding: 6px 10px; }
#snow button:hover { background: #ffebe6; }
#snow button:checked { background: #ffe3e7; border-color: #f29ca8; color: #a32043; }
#snow button.play { background: #c73154; color: white; border-color: #af2648;
                    font-weight: bold; border-radius: 19px; padding: 8px 17px; }
#snow button.play label { color: white; }
#snow button.play:hover { background: #b12647; }
#snow button.quit { border-radius: 19px; }
#snow checkbutton check:checked { background: #36906c; border-color: #318061; color: white; }
"""


def display_issue(display, env):
    """Xwayland cannot watch the whole Wayland desktop or freely position a popup."""
    session = env.get('XDG_SESSION_TYPE', '').lower()
    if session == 'wayland' or (env.get('WAYLAND_DISPLAY') and session != 'x11'):
        return '桌面跟随仅支持 X11。当前为 Wayland，仍可使用独立的 Snowberry Xcursor 指针主题。'
    if not isinstance(display, GdkX11.X11Display):
        return '需要一个可用的 X11 图形桌面。'
    if Gtk.get_minor_version() < 22 or not display.supports_input_shapes():
        return '当前桌面缺少 GTK 3.22 或 X11 输入穿透支持。为避免遮挡鼠标，已停止。'
    return None


class Sprites:
    """Only decode the outfits and sizes in use. Keep a bounded frame cache."""

    def __init__(self, directory):
        self.root = directory/'assets'
        info = json.loads((directory/'frames.json').read_text(encoding='utf-8'))
        self.columns, self.edge = info['columns'], info['edge']
        self.clips = info['clips']
        self.frames = {k: self.clips[k]['frames'] for k in (*CURSORS, *TOOLS, *REACTIONS)}
        self.names = info['names']
        if info['fps'] != FPS or self.columns != 8 or self.edge != 192:
            raise ValueError('图集格式不匹配')
        for outfit in OUTFITS:
            for name, n in self.frames.items():
                path = self.root/outfit/(name+'.png')
                fmt, width, height = GdkPixbuf.Pixbuf.get_file_info(str(path))
                if (not fmt or fmt.get_name() != 'png' or n not in range(1, 257)
                        or (width, height) != (self.edge*self.columns, self.edge*self.rows(n))):
                    raise ValueError(f'请重新解压图集 {outfit}/{name}.png')
        self.decoder = ThreadPoolExecutor(max_workers=1, thread_name_prefix='snowberry-png')
        self.wanted = None

    def rows(self, n):
        return (n+self.columns-1)//self.columns

    @lru_cache(maxsize=16)
    def sheet(self, outfit, name, side):
        path = self.root/outfit/(name+'.png')
        return GdkPixbuf.Pixbuf.new_from_file_at_scale(
            str(path), self.columns*side, self.rows(self.frames[name])*side, False)

    def sprite(self, outfit, name, index, side):
        row, col = divmod(index, self.columns)
        return self.sheet(outfit, name, side).new_subpixbuf(col*side, row*side, side, side)

    @lru_cache(maxsize=96)
    def frame(self, outfit, name, index, mirror, size, scale):
        sprite = self.sprite(outfit, name, index, size*scale)
        return sprite.flip(True) if mirror else sprite.copy()

    def warm(self, outfit, side):
        if self.wanted != (outfit, side):
            self.wanted = outfit, side
            self.decoder.submit(self._decode, outfit, side)

    def _decode(self, outfit, side):
        # Only read PNG data on the worker. All GTK calls stay on the main loop.
        for name in (*STRIDES, 'brake', 'land', 'tug', 'joy', 'shy', 'grab', 'grabbing'):
            if self.wanted != (outfit, side):
                return
            try:
                self.sheet(outfit, name, side)
            except GLib.Error:
                # The foreground loader reports the failure if this clip is requested.
                return

    def close(self):
        self.wanted = None
        self.decoder.shutdown(wait=False)


class Overlay(Gtk.Window):
    """An override-redirect X11 window with an empty input region before first map."""

    def __init__(self):
        super().__init__(type=Gtk.WindowType.POPUP)
        self.sprite = None
        self.set_name('pet')
        self.last_xy = None
        self.last_size = None
        self.set_decorated(False)
        self.set_accept_focus(False)
        self.set_focus_on_map(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_type_hint(Gdk.WindowTypeHint.TOOLTIP)
        screen = self.get_screen()
        self.rgba = screen.get_rgba_visual()
        if self.rgba is not None:
            self.set_visual(self.rgba)
        self.image = Gtk.Image()
        self.add(self.image)
        self.image.show()
        self.realize()
        # The child shares this X window. Realize it before setting the empty
        # input region so GTK cannot reset the shape during the first map.
        self.image.realize()
        self.get_window().set_pass_through(True)
        self.shapes = Shapes(self)
        self.has_alpha = None

    def place(self, sprite, size, xy):
        # On uncomposited X11, clip the window itself to the sprite's silhouette.
        alpha = self.rgba is not None and self.get_screen().is_composited()
        if size != self.last_size:
            self.set_size_request(size, size)
            self.resize(size, size)
            self.last_size = size
        if self.sprite is not sprite or self.has_alpha != alpha:
            if self.has_alpha != alpha:
                # A HiDPI Shape mask is quantized to logical pixels. Match its
                # small coverage gaps to the outline instead of showing black.
                style = self.get_style_context()
                if alpha:
                    style.remove_class('cutout')
                else:
                    style.add_class('cutout')
            self.sprite, self.has_alpha = sprite, alpha
            self.shapes.draw(self.image, sprite, alpha)
        if xy != self.last_xy or not self.get_visible():
            self.move(*xy)
            self.last_xy = xy
        if not self.get_visible():
            self.show()


def full_screen(screen, monitor):
    # GTK 3's X11-only active-window API is deprecated on newer backends.
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', DeprecationWarning)
        active = screen.get_active_window()
    if not active or active.is_destroyed():
        return False
    if active.get_type_hint() in (Gdk.WindowTypeHint.DESKTOP, Gdk.WindowTypeHint.DOCK):
        return False
    valid, x, y = active.get_origin()
    if not valid:
        return False
    return (x <= monitor.x and y <= monitor.y and
            x+active.get_width() >= monitor.x+monitor.width and
            y+active.get_height() >= monitor.y+monitor.height)


def label(text, style=''):
    item = Gtk.Label(label=text, xalign=0)
    if style:
        item.get_style_context().add_class(style)
    return item


def chooser(values, labels, selected, handler):
    box = Gtk.Box(spacing=0, homogeneous=True)
    box.get_style_context().add_class('linked')
    first = None
    for value, title in zip(values, labels):
        choice = Gtk.RadioButton.new_with_label_from_widget(first, title)
        choice.set_mode(False)
        if value == selected:
            choice.set_active(True)
        choice.connect('toggled', lambda item, v=value: item.get_active() and handler(v))
        box.pack_start(choice, True, True, 0)
        if first is None:
            first = choice
    return box


class Controller(Gtk.ApplicationWindow):
    """The control window owns the popup. Closing it exits the application."""

    def __init__(self, app, sprites, options):
        super().__init__(application=app, title=TITLE)
        self.sprites = sprites
        self.outfit = options.outfit
        self.size = options.size
        self.gap = options.gap
        self.sensitivity = options.sensitivity
        self.overlay = Overlay()
        self.timer = 0
        self.cursor = self.motion = None
        self.panel = None
        self.set_name('snow')
        self.set_resizable(False)
        self.set_border_width(17)
        provider = Gtk.CssProvider()
        provider.load_from_data(STYLE)
        Gtk.StyleContext.add_provider_for_screen(
            self.get_screen(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=9)
        self.add(box)
        head = Gtk.Box(spacing=12)
        self.icon = Gtk.Image()
        self.change_outfit(self.outfit)
        head.pack_start(self.icon, False, False, 0)
        title = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, valign=Gtk.Align.CENTER)
        title.add(label('Snowberry', 'brand'))
        self.status = label('准备中', 'status')
        title.add(self.status)
        head.add(title)
        box.add(head)

        def row(title, element, expand=False):
            line = Gtk.Box(spacing=16)
            text = label(title)
            line.pack_start(text, not expand, True, 0)
            line.pack_start(element, expand, True, 0)
            element.get_accessible().set_name(title)
            box.add(line)

        row('装扮', chooser(OUTFITS, ('草莓装', '雏菊毛衣'), self.outfit, self.change_outfit), True)
        row('大小', chooser(SIZES, [str(k) for k in SIZES], self.size, self.change_size), True)
        row('间距', chooser(GAPS, ('近', '标准', '远'), self.gap, self.change_gap), True)
        speed = chooser(SENSITIVITY, ('舒缓', '标准', '灵敏'), self.sensitivity, self.change_speed)
        speed.set_tooltip_text('灵敏模式下轻轻加速就能跑起来，舒缓模式下更常走路。')
        row('起跑', speed, True)
        self.preview = None
        self.menu = self.action_menu()
        row('点播', self.menu, True)

        def checks(title, left, right):
            pair = Gtk.Box(spacing=8, homogeneous=True)
            pair.add(left)
            pair.add(right)
            row(title, pair, True)

        self.clicks = Gtk.CheckButton(label='点击和拖动', active=not options.no_click)
        self.clicks.connect('toggled', self.reset_clicks)
        self.context = Gtk.CheckButton(label='工具指针', active=not options.no_context)
        self.context.set_tooltip_text('只响应 X11 提供的指针名称。匿名指针会继续普通跟随。')
        self.context.connect('toggled', self.update_context)
        self.quiet = Gtk.CheckButton(label='静止 3 秒', active=options.hide_idle)
        self.hide_full = Gtk.CheckButton(label='全屏时', active=True)
        checks('回应', self.clicks, self.context)
        checks('隐藏', self.quiet, self.hide_full)
        box.add(label('单击送心，双击害羞，三击跳舞。', 'hint'))
        footer = Gtk.Box(spacing=12)
        self.play = Gtk.Button(label='暂停跟随')
        self.play.get_style_context().add_class('play')
        self.play.connect('clicked', self.toggle)
        close = Gtk.Button(label='退出')
        close.get_style_context().add_class('quit')
        close.connect('clicked', lambda *_: self.destroy())
        footer.pack_start(self.play, True, True, 0)
        footer.pack_start(close, False, False, 0)
        box.add(footer)
        self.connect('destroy', self.close_overlay)
        self.connect('configure-event', self.record_panel)
        self.toggle()

    def action_menu(self):
        menu = Gtk.Menu()
        for group in ('跟随', '常用', '调整', '拖放', '工具'):
            parent = Gtk.MenuItem.new_with_label(group)
            choices = Gtk.Menu()
            for name, clip in self.sprites.clips.items():
                if clip['group'] == group:
                    item = Gtk.MenuItem.new_with_label(clip['action'])
                    item.connect('activate', self.play_once, name)
                    choices.append(item)
            parent.set_submenu(choices)
            menu.append(parent)
        menu.show_all()
        button = Gtk.MenuButton()
        button.set_label('选个动作  ▾')
        button.set_popup(menu)
        return button

    def play_once(self, _item, name):
        if self.timer:
            self.motion.reset()
            self.preview = name, None

    def record_panel(self, *_):
        valid, x, y = self.get_window().get_origin()
        self.panel = (x, y, *self.get_size()) if valid else None
        return False

    def reset_clicks(self, *_):
        if self.motion:
            self.motion.reset()

    def update_context(self, *_):
        if self.cursor:
            self.cursor.close()
            self.cursor = None
        if self.timer and self.context.get_active():
            self.cursor = CursorNames(self.get_display(), self.sprites.names)

    def change_size(self, size):
        self.size = size
        self.position = Position(self.gap)

    def change_gap(self, gap):
        self.gap = gap
        self.position = Position(gap)

    def change_speed(self, sensitivity):
        self.sensitivity = sensitivity
        if self.motion:
            self.motion.sensitivity = sensitivity

    def change_outfit(self, outfit):
        self.outfit = outfit
        scale = self.get_scale_factor()
        header = self.sprites.frame(outfit, 'arrow', 0, False, 72, scale)
        self.icon.set_pixel_size(72)
        self.icon.set_from_gicon(header, Gtk.IconSize.DIALOG)
        self.set_icon(header)

    def stop(self):
        self.preview = None
        self.menu.set_sensitive(False)
        if self.timer:
            GLib.source_remove(self.timer)
            self.timer = 0
        self.update_context()
        self.overlay.hide()
        self.sprites.wanted = None
        self.motion = self.position = None

    def close_overlay(self, *_):
        self.stop()
        self.overlay.destroy()
        self.sprites.close()

    def toggle(self, *_):
        if self.timer:
            self.stop()
            self.play.set_label('继续跟随')
            self.status.set_text('已暂停')
        else:
            self.play.set_label('暂停跟随')
            self.menu.set_sensitive(True)
            self.motion = Motion(self.sprites.frames, self.sensitivity)
            self.position = Position(self.gap)
            self.obscured = False
            self.check_at = 0.
            self.schedule(16)
            self.update_context()

    def schedule(self, interval):
        self.interval = interval
        self.timer = GLib.timeout_add(interval, self.tick)

    def tick(self):
        try:
            interval = self.follow(monotonic())
            if interval != self.interval:
                self.schedule(interval)
                return False
            return True
        except Exception as exc:
            self.timer = 0
            self.overlay.hide()
            error(f'无法继续跟随。请检查下载包是否完整。\n{exc}', self)
            self.destroy()
            return False

    def set_status(self, message):
        if self.status.get_text() != message:
            self.status.set_text(message)

    def follow(self, now):
        display = self.get_display()
        seat = display.get_default_seat()
        pointer = seat.get_pointer() if seat else None
        if not pointer:
            self.overlay.hide()
            return 100
        screen = self.get_screen()
        if self.clicks.get_active():
            _, x, y, mask = screen.get_root_window().get_device_position(pointer)
            held = bool(mask & Gdk.ModifierType.BUTTON1_MASK)
            secondary = bool(mask & Gdk.ModifierType.BUTTON3_MASK)
        else:
            _, x, y = pointer.get_position()
            held = secondary = False
        monitor = display.get_monitor_at_point(x, y)
        if monitor is None:
            self.overlay.hide()
            return 100
        area = monitor.get_geometry()
        if now >= self.check_at:
            self.check_at = now+.25
            self.obscured = self.hide_full.get_active() and full_screen(screen, area)
        if self.obscured:
            self.overlay.hide()
            self.set_status('全屏时隐藏')
            return 100
        role = self.cursor.role if self.cursor else None
        pose = self.motion.sample(now, x, y, held, secondary, role)
        if self.preview:
            name, start = self.preview
            if start is None:
                self.preview = name, now
                start = now
            index = int((now-start)*FPS)
            if index < self.sprites.frames[name]:
                pose = Pose(name, index, False, 0.)
            else:
                self.preview = None
        if self.quiet.get_active() and pose.idle >= 3:
            self.overlay.hide()
            self.set_status('静止时隐藏')
            return 35
        panel = self.panel if self.is_active() else None
        xy = self.position.place(now, x, y, self.size,
                                 (area.x, area.y, area.width, area.height), panel, pose.name)
        if xy is None:
            self.overlay.hide()
            return 35
        scale = self.overlay.get_scale_factor()
        sprite = self.sprites.frame(self.outfit, pose.name, pose.index, pose.mirror,
                                    self.size, scale)
        self.overlay.place(sprite, self.size, xy)
        self.sprites.warm(self.outfit, self.size*scale)
        self.set_status(('点播 · ' if self.preview else '雪美 · ')+self.sprites.clips[pose.name]['action'])
        return 25 if pose.idle > 1 else 16


def error(message, parent=None):
    print(message, file=sys.stderr)
    if Gdk.Display.get_default() and not sys.stderr.isatty():
        dialog = Gtk.MessageDialog(transient_for=parent, modal=True,
                                   message_type=Gtk.MessageType.ERROR,
                                   buttons=Gtk.ButtonsType.CLOSE, text=TITLE)
        dialog.format_secondary_text(message)
        dialog.run()
        dialog.destroy()


def options(argv=None):
    parser = argparse.ArgumentParser(description='Snowberry 桌面跟随 · X11')
    parser.add_argument('--outfit', choices=OUTFITS, default='berry', help='初始装扮')
    parser.add_argument('--size', type=int, choices=SIZES, default=64, help='逻辑像素')
    parser.add_argument('--gap', type=int, choices=GAPS, default=8, help='与鼠标热点的间距')
    parser.add_argument('--sensitivity', choices=SENSITIVITY, default='normal', help='起跑灵敏度')
    parser.add_argument('--no-context', action='store_true', help='关闭对 X11 指针名称的响应')
    parser.add_argument('--no-click', action='store_true', help='关闭点击和拖动反应')
    parser.add_argument('--hide-idle', action='store_true', help='静止三秒后隐藏')
    parser.add_argument('--minimized', action='store_true', help='最小化启动')
    return parser.parse_args(argv)


def main():
    args = options()
    problem = display_issue(Gdk.Display.get_default(), os.environ)
    if problem:
        error(problem)
        return 1
    try:
        sprites = Sprites(BASE)
    except (OSError, KeyError, ValueError, GLib.Error, TypeError) as exc:
        error(f'请完整解压下载包后再启动。\n{exc}')
        return 1

    failed = False

    def activate(app):
        nonlocal failed
        if app.get_windows():
            app.get_windows()[0].present()
        else:
            try:
                control = Controller(app, sprites, args)
            except Exception as exc:
                failed = True
                sprites.close()
                error(f'无法在当前桌面启动。\n{exc}')
                app.quit()
                return
            if args.minimized:
                control.iconify()
            control.show_all()

    app = Gtk.Application(application_id='io.github.taekchef.Snowberry')
    app.connect('activate', activate)
    for sig in (signal.SIGINT, signal.SIGTERM):
        GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, sig, app.quit)
    result = app.run([sys.argv[0]])
    return 1 if failed else result


if __name__ == '__main__':
    raise SystemExit(main())
