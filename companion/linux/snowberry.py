"""A local X11 pointer and click-through companion. Use the system Python and GTK 3."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import json
import os
from pathlib import Path
import signal
import struct
import sys
from time import monotonic
import warnings

import gallery
from motion import (CURSORS, FPS, GAPS, GESTURES, REACTIONS, SENSITIVITY, SIZES,
                    STRIDES, TOOLS, Motion, Pose, Position)
from pointer_pack import POINTERS, VERSION, character_theme, install, install_cli, next_step, theme_path
import preferences
from shape import Shapes

try:
    import gi
    gi.require_version('Gtk', '3.0')
    gi.require_version('Gdk', '3.0')
    from gi.repository import Gtk, Gdk, GdkPixbuf, GLib
except (ImportError, ValueError) as exc:
    raise SystemExit('请使用带 GTK 3 和 PyGObject 的系统 Python 3。详见 README.md。') from exc

try:
    gi.require_version('GdkX11', '3.0')
    from gi.repository import GdkX11
except (ImportError, ValueError):
    GdkX11 = None  # The Wayland install dialog does not need the X11 backend.

from cursor_names import CursorNames
from live_pointer import LivePointer

BASE = Path(__file__).resolve().parent
TITLE = 'Snowberry · 雪美'
ICON_SIZE = 32
STYLE = b"""
#pet, #pet image { background: transparent; box-shadow: none; border: none; }
#pet.cutout, #pet.cutout image { background-color: #fffef9; }
#snow { background: #fffaf3; color: #52373a; }
#snow label { color: #52373a; }
#snow .brand { font-weight: bold; font-size: 17pt; }
#snow .status { color: #a42c50; font-weight: bold; }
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
#snow.compact .brand { font-size: 14pt; }
#snow.compact button { padding: 2px 6px; min-height: 21px; }
#snow.compact button.play { padding: 4px 12px; }
#faces { background: #fffaf3; padding: 4px; }
#faces menuitem { padding: 3px 8px; border-radius: 7px; }
#faces menuitem label { color: #52373a; }
#faces menuitem:hover { background: #ffe3e7; }
#faces menuitem:hover label { color: #a32043; }
"""


def wayland(env):
    session = env.get('XDG_SESSION_TYPE', '').lower()
    return session == 'wayland' or (bool(env.get('WAYLAND_DISPLAY')) and session != 'x11')


def display_issue(display, env):
    """Xwayland cannot watch the whole Wayland desktop or freely position a popup."""
    if wayland(env):
        return 'Wayland 仅支持系统指针。'
    if not GdkX11 or not isinstance(display, GdkX11.X11Display):
        return '需要一个可用的 X11 图形桌面。'
    if Gtk.get_minor_version() < 22 or not display.supports_input_shapes():
        return '当前桌面缺少 GTK 3.22 或 X11 输入穿透支持。为避免遮挡鼠标，已停止。'
    return None


def read_gallery(directory):
    image = GdkPixbuf.Pixbuf.new_from_file(str(directory/'menu.png'))
    if (image.get_width(), image.get_height()) != gallery.SIZE:
        raise ValueError('表情图集格式不匹配。')
    return image


def thumbnail(sheet, name, side):
    x, y, size, _ = gallery.TILES[name]
    frame = sheet.new_subpixbuf(x, y, size, size)
    if size == side:
        return frame
    return frame.scale_simple(side, side, GdkPixbuf.InterpType.BILINEAR)


class Sprites:
    """Only decode the outfits and sizes in use. Keep a bounded frame cache."""

    def __init__(self, directory):
        self.root = directory/'assets'
        self.archive = directory/POINTERS
        info = json.loads((directory/'frames.json').read_text(encoding='utf-8'))
        self.columns, self.edge = info['columns'], info['edge']
        self.outfits = info['outfits']
        self.clips = info['clips']
        self.frames = {k: self.clips[k]['frames'] for k in (*CURSORS, *TOOLS, *REACTIONS)}
        self.names = info['names']
        if info['fps'] != FPS or self.columns != 8 or self.edge != 192:
            raise ValueError('图集格式不匹配')
        if ('berry' not in self.outfits or not isinstance(self.outfits, dict)
                or not all(key.isascii() and key.isalpha() for key in self.outfits)):
            raise ValueError('装扮清单不完整')
        self.menus = {outfit: read_gallery(self.root/outfit) for outfit in self.outfits}
        for outfit in self.outfits:
            for name, n in self.frames.items():
                path = self.root/outfit/(name+'.png')
                # Inspect just the PNG signature and IHDR. Some pixbuf
                # loaders otherwise decode each full strip during startup.
                with path.open('rb') as file:
                    header = file.read(24)
                if (len(header) != 24 or header[:16] != b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR'
                        or n not in range(1, 257) or struct.unpack_from('>II', header, 16)
                        != (self.edge*self.columns, self.edge*self.rows(n))):
                    raise ValueError(f'请重新解压图集 {outfit}/{name}.png')
        self.decoder = ThreadPoolExecutor(max_workers=1, thread_name_prefix='snowberry-png')
        self.wanted = None

    def rows(self, n):
        return (n+self.columns-1)//self.columns

    @lru_cache(maxsize=20)
    def sheet(self, outfit, name, side):
        path = self.root/outfit/(name+'.png')
        return GdkPixbuf.Pixbuf.new_from_file_at_scale(
            str(path), self.columns*side, self.rows(self.frames[name])*side, False)

    def sprite(self, outfit, name, index, side):
        row, col = divmod(index, self.columns)
        # At very high display scales, enlarge the current tile only.
        # Never cache strips larger than the 192 px source frames.
        n = min(side, self.edge)
        tile = self.sheet(outfit, name, n).new_subpixbuf(col*n, row*n, n, n)
        return tile if n == side else tile.scale_simple(side, side, GdkPixbuf.InterpType.BILINEAR)

    @lru_cache(maxsize=96)
    def frame(self, outfit, name, index, mirror, size, scale):
        sprite = self.sprite(outfit, name, index, size*scale)
        return sprite.flip(True) if mirror else sprite.copy()

    def warm(self, outfit, side):
        side = min(side, self.edge)
        if self.wanted != (outfit, side):
            self.wanted = outfit, side
            self.decoder.submit(self._decode, outfit, side)

    def _decode(self, outfit, side):
        # Only read PNG data on the worker. All GTK calls stay on the main loop.
        for name in (*STRIDES, 'brake', 'land', 'tug', 'joy', 'shy', 'grab', 'grabbing', *GESTURES):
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


def chooser(values, labels, selected, handler, icon=None):
    box = Gtk.Box(spacing=0, homogeneous=True)
    box.get_style_context().add_class('linked')
    first = None
    for value, title in zip(values, labels):
        choice = Gtk.RadioButton.new_with_label_from_widget(first, title)
        choice.set_mode(False)
        if icon:
            choice.set_image(icon(value))
            choice.set_image_position(Gtk.PositionType.TOP)
            choice.set_always_show_image(True)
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
        self.live_pointer = None
        self.timer = 0
        self.cursor = self.motion = None
        self.panel = None
        self.set_name('snow')
        self.set_resizable(False)
        # Leave the footer reachable on a short work area and HiDPI screens.
        display = self.get_display()
        screen = (display.get_primary_monitor() or display.get_monitor(0)).get_workarea()
        compact = screen.height < 580 or screen.width < 540
        small = screen.height < 430
        if compact:
            self.get_style_context().add_class('compact')
        self.portrait_size = 40 if small else 56 if compact else 72
        self.set_border_width(6 if small else 10 if compact else 17)
        provider = Gtk.CssProvider()
        provider.load_from_data(STYLE)
        Gtk.StyleContext.add_provider_for_screen(
            self.get_screen(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3 if small else 6 if compact else 9)
        self.add(box)
        head = Gtk.Box(spacing=12)
        self.icon = Gtk.Image()
        self.face_icons = {}
        self.change_outfit(self.outfit)
        head.pack_start(self.icon, False, False, 0)
        title = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, valign=Gtk.Align.CENTER)
        title.add(label('Snowberry', 'brand'))
        self.status = label('准备中', 'status')
        title.add(self.status)
        head.add(title)
        self.pointer = Gtk.CheckButton(label='草莓指针')
        self.pointer.set_tooltip_text('退出时恢复原指针。')
        self.pointer.connect('toggled', self.update_pointer)
        head.pack_end(self.pointer, False, False, 0)
        self.install_button = Gtk.Button(label='安装草莓指针')
        self.install_button.set_valign(Gtk.Align.CENTER)
        self.install_button.set_no_show_all(True)
        self.install_button.connect('clicked', lambda *_: offer_install(
            '当前桌面需手动选择指针。', self.sprites.archive.parent, self))
        head.pack_end(self.install_button, False, False, 0)
        box.add(head)

        def row(title, element, expand=False):
            line = Gtk.Box(spacing=16)
            text = label(title)
            line.pack_start(text, not expand, True, 0)
            line.pack_start(element, expand, True, 0)
            element.get_accessible().set_name(title)
            box.add(line)

        def portrait(outfit):
            icon = Gtk.Image()
            side = 32 if small else 40 if compact else 48
            icon.set_pixel_size(side)
            image = thumbnail(self.sprites.menus[outfit], 'arrow', side*self.get_scale_factor())
            icon.set_from_gicon(image, Gtk.IconSize.DIALOG)
            return icon

        clothes = sprites.outfits
        row('装扮', chooser(clothes, clothes.values(), self.outfit, self.change_outfit, portrait), True)
        row('大小', chooser(SIZES, [str(k) for k in SIZES], self.size, self.change_size), True)
        row('间距', chooser(GAPS, ('近', '标准', '远'), self.gap, self.change_gap), True)
        speed = chooser(SENSITIVITY, ('舒缓', '标准', '灵敏'), self.sensitivity, self.change_speed)
        speed.set_tooltip_text('灵敏模式下轻轻加速就能跑起来，舒缓模式下更常走路。')
        row('起跑', speed, True)
        self.preview = None
        self.menu = self.action_menu()
        self.prepare_faces()
        self.menu.connect('toggled', self.cancel_gestures)
        row('点播', self.menu, True)

        def checks(title, left, right):
            pair = Gtk.Box(spacing=8, homogeneous=True)
            pair.add(left)
            pair.add(right)
            row(title, pair, True)

        self.clicks = Gtk.CheckButton(label='点击、拖动和手势', active=not options.no_click)
        self.clicks.set_tooltip_text('松开按键。画圈看星星眼，画心收飞吻，写 Z 打哈欠，晃两回发抖。')
        self.clicks.connect('toggled', self.reset_clicks)
        self.context = Gtk.CheckButton(label='指针变化', active=not options.no_context)
        self.context.set_tooltip_text('只响应 X11 提供的指针名称。匿名指针会继续普通跟随。')
        self.context.connect('toggled', self.update_context)
        self.quiet = Gtk.CheckButton(label='静止 3 秒', active=options.hide_idle)
        self.hide_full = Gtk.CheckButton(label='全屏时', active=options.hide_full)
        checks('回应', self.clicks, self.context)
        checks('隐藏', self.quiet, self.hide_full)
        footer = Gtk.Box(spacing=12)
        self.remember = Gtk.CheckButton(label='记住设置', active=options.remember)
        self.remember.set_tooltip_text('仅保存在这台电脑，取消勾选会清除设置。')
        footer.pack_start(self.remember, False, False, 0)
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
        self.settings = Gtk.Settings.get_default()
        self.setting_signals = [self.settings.connect('notify::gtk-cursor-theme-'+suffix,
                                                      self.theme_changed) for suffix in ('name', 'size')]
        self.saved_pointer = not options.no_pointer
        if self.has_character_theme():
            self.suspend_duplicate()
        else:
            self.toggle()
            self.pointer.set_active(self.saved_pointer)
        self.remember.connect('toggled', self.remember_changed)

    def remember_changed(self, button):
        values = None
        if button.get_active():
            use_pointer = self.pointer.get_active() if self.play.get_sensitive() else self.saved_pointer
            values = dict(outfit=self.outfit, size=self.size, gap=self.gap,
                          sensitivity=self.sensitivity, no_click=not self.clicks.get_active(),
                          no_context=not self.context.get_active(), no_pointer=not use_pointer,
                          hide_idle=self.quiet.get_active(), hide_full=self.hide_full.get_active())
        try:
            preferences.update(values, self.sprites.outfits)
        except (ValueError, OSError) as exc:
            print(f'无法保存设置。{exc}', file=sys.stderr)
            button.set_label('设置未保存')
            button.set_tooltip_text(str(exc))
            return
        button.set_label('记住设置')

    def has_character_theme(self):
        # A standalone Xcursor theme already paints a character. Animated
        # frames can be anonymous, so replacing by name cannot prevent two.
        name = self.settings.get_property('gtk-cursor-theme-name') or os.getenv('XCURSOR_THEME')
        return character_theme(name, self.sprites.outfits)

    def suspend_duplicate(self):
        self.stop()
        self.status.set_text('指针已有雪美，请先换回默认')
        self.play.set_label('继续跟随')
        for button in (self.play, self.pointer, self.install_button):
            button.set_sensitive(False)

    def theme_changed(self, *_):
        # Defer to the user when they choose another desktop theme or size.
        if self.play.get_sensitive():
            self.saved_pointer = self.pointer.get_active()
        self.pointer.set_active(False)
        if self.has_character_theme():
            self.suspend_duplicate()
        elif not self.play.get_sensitive():
            for button in (self.play, self.pointer, self.install_button):
                button.set_sensitive(True)
            self.status.set_text('已暂停')

    def update_pointer(self, button):
        if self.live_pointer:
            self.live_pointer.close()
            self.live_pointer = None
        if button.get_active():
            try:
                self.live_pointer = LivePointer(self.get_display(), self.sprites.names,
                                                self.sprites.archive, self.settings, self.get_scale_factor())
            except (OSError, AttributeError, ValueError, TypeError, GLib.Error) as exc:
                print(f'草莓指针未启用。{exc}', file=sys.stderr)
                button.set_active(False)
                button.set_no_show_all(True)
                button.hide()
                self.install_button.set_no_show_all(False)
                self.install_button.show_all()

    def action_menu(self):
        menu = Gtk.Menu()
        for group in ('跟随', '表情', '常用', '调整', '拖放', '工具'):
            parent = Gtk.MenuItem.new_with_label(group)
            choices = Gtk.Menu()
            if group == '表情':
                choices.set_name('faces')
                choices.set_reserve_toggle_size(False)
            for name, clip in self.sprites.clips.items():
                if clip['group'] != group:
                    continue
                if group == '表情':
                    # Eight short rows keep every expression visible even
                    # at 2× on a small monitor.
                    row, col = divmod(len(self.face_icons), 2)
                    item = Gtk.MenuItem()
                    pair = Gtk.Box(spacing=5)
                    face = self.face_icons[name] = Gtk.Image()
                    face.set_size_request(ICON_SIZE, ICON_SIZE)
                    face.set_pixel_size(ICON_SIZE)
                    pair.add(face)
                    pair.add(label(clip['action']))
                    item.add(pair)
                    item.get_accessible().set_name(clip['action'])
                    choices.attach(item, col, col+1, row, row+1)
                else:
                    item = Gtk.MenuItem.new_with_label(clip['action'])
                    choices.append(item)
                item.connect('activate', self.play_once, name)
            parent.set_submenu(choices)
            menu.append(parent)
        menu.show_all()
        button = Gtk.MenuButton()
        button.set_label('选个动作  ▾')
        button.set_popup(menu)
        return button

    def prepare_faces(self):
        side = ICON_SIZE*self.get_scale_factor()
        for name, icon in self.face_icons.items():
            image = thumbnail(self.sprites.menus[self.outfit], name, side)
            icon.set_from_gicon(image, Gtk.IconSize.DIALOG)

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

    def cancel_gestures(self, *_):
        if self.motion:
            self.motion.clear_gestures()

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
        self.header = thumbnail(self.sprites.menus[outfit], 'arrow', self.portrait_size*scale)
        self.header_pose = None
        self.icon.set_pixel_size(self.portrait_size)
        self.icon.set_from_gicon(self.header, Gtk.IconSize.DIALOG)
        self.set_icon(self.header)
        self.prepare_faces()

    def show_in_header(self, pose=None):
        # In a very small work area there may be no free space around
        # the controls. Keep previews visible in the existing portrait.
        key = (pose.name, pose.index) if pose else None
        if key != self.header_pose:
            image = self.header
            if pose:
                image = self.sprites.frame(self.outfit, pose.name, pose.index, pose.mirror,
                                           self.portrait_size, self.get_scale_factor())
            self.icon.set_from_gicon(image, Gtk.IconSize.DIALOG)
            self.header_pose = key

    def stop(self):
        self.preview = None
        self.cancel_gestures()
        self.show_in_header()
        self.menu.set_sensitive(False)
        if self.timer:
            GLib.source_remove(self.timer)
            self.timer = 0
        self.update_context()
        self.overlay.hide()
        self.sprites.wanted = None
        self.motion = self.position = None

    def close_overlay(self, *_):
        for item in self.setting_signals:
            self.settings.disconnect(item)
        # Restore the desktop before attempting any optional preference I/O.
        if self.live_pointer:
            self.live_pointer.close()
            self.live_pointer = None
        self.stop()
        self.overlay.destroy()
        self.sprites.close()
        if self.remember.get_active():
            self.remember_changed(self.remember)

    def toggle(self, *_):
        if not self.play.get_sensitive():
            return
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
        if not pointer or self.menu.get_active():
            self.motion.reset()
            self.overlay.hide()
            self.show_in_header()
            return 100
        screen = self.get_screen()
        controls = self.is_active()
        gestures = self.clicks.get_active() and not self.preview
        if self.clicks.get_active():
            child, x, y, mask = screen.get_root_window().get_device_position(pointer)
            controls = controls or (child and child.get_toplevel() == self.get_window())
            held = bool(mask & Gdk.ModifierType.BUTTON1_MASK)
            secondary = bool(mask & Gdk.ModifierType.BUTTON3_MASK)
            extra = (Gdk.ModifierType.BUTTON2_MASK | Gdk.ModifierType.BUTTON4_MASK |
                     Gdk.ModifierType.BUTTON5_MASK)
            gestures = gestures and not mask & extra
        else:
            _, x, y = pointer.get_position()
            held = secondary = False
        monitor = display.get_monitor_at_point(x, y)
        if monitor is None:
            self.motion.reset()
            self.overlay.hide()
            return 100
        area = monitor.get_geometry()
        if now >= self.check_at:
            self.check_at = now+.25
            self.obscured = self.hide_full.get_active() and full_screen(screen, area)
        if self.obscured:
            self.motion.reset()
            self.overlay.hide()
            self.set_status('全屏时隐藏')
            return 100
        role = self.cursor.role if self.cursor else None
        pose = self.motion.sample(now, x, y, held, secondary, role, gestures=gestures)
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
        panel = self.panel if controls and self.get_mapped() else None
        scale = self.overlay.get_scale_factor()
        cursor_size = (self.live_pointer.size+scale-1)//scale if self.live_pointer else 0
        xy = self.position.place(now, x, y, self.size,
                                 (area.x, area.y, area.width, area.height), panel, pose.name, cursor_size)
        self.set_status(('点播 · ' if self.preview else '雪美 · ')+self.sprites.clips[pose.name]['action'])
        self.show_in_header(pose if xy is None and self.preview else None)
        if xy is None:
            self.overlay.hide()
            return 35
        sprite = self.sprites.frame(self.outfit, pose.name, pose.index, pose.mirror,
                                    self.size, scale)
        self.overlay.place(sprite, self.size, xy)
        self.sprites.warm(self.outfit, self.size*scale)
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


def offer_install(reason, directory, parent=None, selected=None):
    """One in-place picker for Wayland. Only install on explicit request."""
    dialog = Gtk.Dialog(title=TITLE, transient_for=parent, modal=True)
    dialog.set_name('snow')
    dialog.set_resizable(False)
    dialog.set_border_width(14)
    provider = Gtk.CssProvider()
    provider.load_from_data(STYLE)
    dialog.get_style_context().add_provider_for_screen(
        dialog.get_screen(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
    box = dialog.get_content_area()
    box.set_spacing(14)
    heading = label('给雪美挑件衣服' if selected else '草莓指针', 'brand')
    box.add(heading)
    picker = None
    labels = {}

    def choose(outfit):
        nonlocal selected
        selected = outfit

    def preview(outfit):
        edge = 64*dialog.get_scale_factor()
        sheet = read_gallery(directory/'assets'/outfit)
        icon = Gtk.Image()
        icon.set_pixel_size(64)
        icon.set_from_gicon(thumbnail(sheet, 'arrow', edge), Gtk.IconSize.DIALOG)
        return icon

    if selected:
        try:
            labels = json.loads((directory/'frames.json').read_text(encoding='utf-8'))['outfits']
            if selected not in labels or not all(o.isascii() and o.isalpha() for o in labels):
                raise ValueError('装扮名称无效。')
            picker = chooser(labels, labels.values(), selected, choose, preview)
            box.add(picker)
        except (ValueError, OSError, TypeError, GLib.Error, KeyError) as exc:
            dialog.destroy()
            error(f'请完整解压下载包。\n{exc}', parent)
            return 1
    status = label(reason+' 仅安装到当前用户。')
    status.set_line_wrap(True)
    status.set_max_width_chars(44)
    box.add(status)
    cancel = dialog.add_button('取消', Gtk.ResponseType.CANCEL)
    apply = dialog.add_button('安装雪美指针' if selected else '安装草莓指针', Gtk.ResponseType.OK)
    apply.get_style_context().add_class('play')
    dialog.show_all()
    result = 0
    if dialog.run() == Gtk.ResponseType.OK:
        # Keep the dialog responsive while reading and installing the package.
        apply.hide()
        cancel.set_sensitive(False)
        dialog.set_deletable(False)
        if picker:
            picker.set_sensitive(False)
        status.set_text('正在安装…')
        with ThreadPoolExecutor(max_workers=1) as executor:
            task = executor.submit(install, theme_path(directory, selected), selected)

            def finish():
                nonlocal result
                if not task.done():
                    return True
                try:
                    task.result()
                    heading.set_text('安装好了')
                    status.set_text(next_step(selected, labels.get(selected)))
                except FileExistsError:
                    heading.set_text('保留了同名主题')
                    status.set_text(next_step(selected, labels.get(selected)))
                except Exception as exc:
                    # A worker error must always re-enable the close button.
                    result = 1
                    heading.set_text('安装未完成')
                    status.set_text(str(exc))
                cancel.set_label('完成')
                cancel.set_sensitive(True)
                dialog.set_deletable(True)
                return False

            timer = GLib.timeout_add(35, finish)
            dialog.run()
            if not cancel.get_sensitive():
                GLib.source_remove(timer)
    dialog.destroy()
    return result


def options(argv=None, saved=None):
    parser = argparse.ArgumentParser(description='Snowberry · 草莓指针和雪美')
    parser.add_argument('--version', action='version', version='Snowberry '+VERSION)
    parser.add_argument('--outfit', help='初始装扮，例如 sailor')
    parser.add_argument('--size', type=int, choices=SIZES, default=64, help='逻辑像素')
    parser.add_argument('--gap', type=int, choices=GAPS, default=8, help='与鼠标热点的间距')
    parser.add_argument('--sensitivity', choices=SENSITIVITY, default='normal', help='起跑灵敏度')
    parser.add_argument('--no-context', action='store_true', help='关闭对 X11 指针名称的响应')
    parser.add_argument('--no-pointer', action='store_true', help='保留原指针')
    parser.add_argument('--install-pointer', action='store_true', help='只安装用户指针主题')
    parser.add_argument('--no-click', action='store_true', help='关闭点击、拖动和手势反应')
    parser.add_argument('--hide-idle', action='store_true', help='静止三秒后隐藏')
    parser.add_argument('--minimized', action='store_true', help='最小化启动')
    parser.set_defaults(hide_full=True, remember=bool(saved))
    if saved:
        parser.set_defaults(**saved)
    args = parser.parse_args(argv)
    if not args.install_pointer and not args.outfit:
        args.outfit = 'berry'
    return args


def main():
    args = options()
    if args.install_pointer:
        return install_cli(BASE, args.outfit)
    problem = display_issue(Gdk.Display.get_default(), os.environ)
    if problem:
        if Gdk.Display.get_default() and not args.no_pointer:
            return offer_install(problem, BASE, selected=args.outfit)
        error(problem)
        return 1
    try:
        sprites = Sprites(BASE)
    except (OSError, KeyError, ValueError, GLib.Error, TypeError) as exc:
        error(f'请完整解压下载包后再启动。\n{exc}')
        return 1
    try:
        saved = preferences.read(sprites.outfits)
        if saved:
            args = options(saved=saved)
    except (ValueError, OSError) as exc:
        print(f'使用默认设置。{exc}', file=sys.stderr)
    if args.outfit not in sprites.outfits:
        sprites.close()
        error('请选择一种装扮。'+' / '.join(sprites.outfits))
        return 2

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

    # Signals use g_application_quit. Unlike clicking the close
    # button, that path does not itself emit the window's destroy signal.
    def shutdown(application):
        for window in application.get_windows():
            window.destroy()

    app.connect('shutdown', shutdown)
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, sig, app.quit)
    result = app.run([sys.argv[0]])
    return 1 if failed else result


if __name__ == '__main__':
    raise SystemExit(main())
