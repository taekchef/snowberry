"""GTK 3 shape operations without requiring the separate Python Cairo module.

GTK already links Cairo. The few calls below use GObject PyCapsules to pass
live objects to GTK. GDK records the input region before mapping and keeps it
across resizes. Direct X Shape calls before the first map would be overwritten.
"""
from ctypes import CDLL, c_int, c_void_p, c_char_p, py_object, pythonapi


def signature(function, result, *arguments):
    function.restype = result
    function.argtypes = arguments
    return function


_pointer = signature(pythonapi['PyCapsule_GetPointer'], c_void_p, py_object, c_char_p)


def address(obj):
    """The caller keeps a strong reference to each live PyGObject during use."""
    ptr = _pointer(obj.__gpointer__, None)
    if not ptr:
        raise RuntimeError('无法访问 GTK 对象')
    return ptr


class Shapes:
    def __init__(self, widget):
        self.window = widget.get_window()
        self.clipped = False
        gdk = CDLL('libgdk-3.so.0')
        gtk = CDLL('libgtk-3.so.0')
        cairo = CDLL('libcairo.so.2')
        ptr = c_void_p
        self.from_pixbuf = signature(gdk.gdk_cairo_surface_create_from_pixbuf, ptr, ptr, c_int, ptr)
        self.set_image = signature(gtk.gtk_image_set_from_surface, None, ptr, ptr)
        self.to_region = signature(gdk.gdk_cairo_region_create_from_surface, ptr, ptr)
        self.shape = signature(gdk.gdk_window_shape_combine_region, None, ptr, ptr, c_int, c_int)
        set_input = signature(gtk.gtk_widget_input_shape_combine_region, None, ptr, ptr)
        self.status = signature(cairo.cairo_region_status, c_int, ptr)
        self.release = signature(cairo.cairo_region_destroy, None, ptr)
        self.dispose = signature(cairo.cairo_surface_destroy, None, ptr)
        empty = signature(cairo.cairo_region_create, ptr)()
        if not empty:
            raise RuntimeError('无法启用鼠标穿透')
        try:
            if self.status(empty):
                raise RuntimeError('无法创建鼠标穿透区域')
            set_input(address(widget), empty)
        finally:
            self.release(empty)

    def draw(self, image, sprite, composited):
        # The same physical pixels feed the visible image and the fallback mask.
        surface = self.from_pixbuf(address(sprite), self.window.get_scale_factor(), None)
        if not surface:
            raise RuntimeError('无法读取图像轮廓')
        try:
            self.set_image(address(image), surface)
            if composited:
                if self.clipped:
                    self.shape(address(self.window), None, 0, 0)
                    self.clipped = False
                return
            region = self.to_region(surface)
            try:
                if not region or self.status(region):
                    raise RuntimeError('无法裁切图像轮廓')
                self.shape(address(self.window), region, 0, 0)
                self.clipped = True
            finally:
                if region:
                    self.release(region)
        finally:
            self.dispose(surface)
