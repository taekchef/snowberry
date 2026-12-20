"""High-resolution pairing of a stable vector tool and a 3D companion."""
from PIL import Image, ImageFilter, ImageEnhance, ImageChops
from icons import symbol

RESAMPLE = Image.Resampling.LANCZOS
MASTER = 384


def shrink(image, edge, tiny=False):
    """Filter in premultiplied alpha so a white outline never turns grey."""
    down = image.convert('RGBa').resize((edge, edge), RESAMPLE).convert('RGBA')
    if tiny:
        rgb = down.convert('RGB')
        sharp = rgb.filter(ImageFilter.UnsharpMask(radius=.69, percent=64, threshold=5))
        sharp.putalpha(down.getchannel('A'))
        return sharp
    return down


def mask_ink(edge, color, mask):
    layer = Image.new("RGBA", (edge, edge), color)
    layer.putalpha(mask)
    return layer


def spread(alpha, radius, threshold=.158):
    # The alpha channel is anti-aliased by Cycles. A soft cut keeps curves
    # round at small sizes without square corners from a max filter.
    blur = alpha.filter(ImageFilter.GaussianBlur(radius))
    cutoff = int(threshold*255)
    lut = [max(0, min(255, int((i-cutoff)*6+128))) for i in range(256)]
    return blur.point(lut)


def reinforce_ink(model):
    """Keep painted details legible when a face shrinks to 14 pixels.

    Dark lines and specks get a fraction of a final pixel of extra ink, without
    changing the silhouette or transferring black transparency to the outline.
    """
    alpha = model.getchannel('A')
    rgb = model.convert('RGB')
    red, green, blue = rgb.split()
    def below(channel, low, high):
        return channel.point([min(255, max(0, round(255*(high-i)/(high-low))))
                              for i in range(256)])
    dark = ImageChops.darker(below(green, 85, 127), below(red, 157, 196))
    mask = ImageChops.multiply(dark, alpha).filter(ImageFilter.MaxFilter(5))
    core = ImageChops.lighter(rgb, Image.merge('RGB', (ImageChops.invert(alpha),)*3))
    fine = core.filter(ImageFilter.MinFilter(5))
    heavier = Image.composite(fine, rgb, mask.point(lambda i: i*.87))
    result = ImageEnhance.Contrast(heavier).enhance(1.074)
    result.putalpha(alpha)
    return result


def companion(image, edge=MASTER, *, tiny=False, ratio=.908, cx=.699, cy=.492):
    """Character coordinates do not depend on the frame's bounding box."""
    side = round(edge*ratio)
    x = round(cx*edge - side/2)
    y = round(cy*edge - side/2)
    inside = Image.new('RGBA', (edge, edge))
    model = image.convert("RGBA").resize((side, side), RESAMPLE)
    if tiny:
        model = reinforce_ink(model)
    inside.paste(model, (x, y))
    alpha = inside.getchannel('A')
    border = spread(alpha, edge*(.022 if tiny else .0141))
    out = mask_ink(edge, '#fffef9', border)
    dark = spread(alpha, edge*(.0107 if tiny else .0055))
    out.alpha_composite(mask_ink(edge, '#8D5051' if tiny else '#BA7372', dark))
    out.alpha_composite(inside)
    return out


def placement(name):
    """One fit per action, shared across costumes, frame times and sizes."""
    return {
        'arrow': (.908, .6952), 'ew': (.834, .6667), 'location': (.843, .714),
        'progress': (.864, .7057), 'scroll': (.8542, .6829), 'row': (.866, .7018),
        'nesw': (.876, .689), 'nwse': (.876, .6838), 'ns': (.8516, .6914),
        'col': (.874, .708), 'move': (.897, .697), 'wait': (.89, .69),
        'help': (.853, .6914), 'no-drop': (.874, .692),
        'link': (.91, .6992), 'zoom-in': (.91, .7096), 'zoom-out': (.91, .7096),
        'alternate': (.9036, .7018), 'vertical-text': (.91, .7096),
        'picker': (.91, .694), 'erase': (.91, .6966),
    }.get(name, (.91, .692))


def compose(name, phase, image, edge=MASTER, tiny=False):
    scale, cx = placement(name)
    base = companion(image, edge, tiny=tiny, ratio=scale, cx=cx)
    base.alpha_composite(symbol(name, edge, phase, tiny))
    return base


def variants(name, phase, image, sizes):
    out = {}
    for tiny in (True, False):
        edges = [n for n in sizes if (n <= 48) == tiny]
        if not edges:
            continue
        base = compose(name, phase, image, tiny=tiny)
        for n in edges:
            out[n] = shrink(base, n, tiny=tiny)
    return out
