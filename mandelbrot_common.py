# mandelbrot_common.py
from PIL import Image
import io
import math

def mandelbrot_value(cx, cy, max_iter):
    x = 0.0
    y = 0.0
    xx = 0.0
    yy = 0.0
    i = 0
    while i < max_iter and xx + yy <= 4.0:
        y = 2*x*y + cy
        x = xx - yy + cx
        xx = x*x
        yy = y*y
        i += 1
    return i

def color_from_iter(i, max_iter):
    # smooth coloring: returns (r,g,b)
    if i >= max_iter:
        return (0, 0, 0)
    # normalized
    t = i / max_iter
    # a psychedelic palette (cheap and fast)
    r = int(9*(1-t)*t*t*t*255)
    g = int(15*(1-t)*(1-t)*t*t*255)
    b = int(8.5*(1-t)*(1-t)*(1-t)*t*255)
    return (r, g, b)

def render_fatia(width, y0, y1, height, re_start, re_end, im_start, im_end, max_iter):
    """
    Render horizontal slice: rows [y0, y1) of image with size (width x height).
    Returns PNG bytes of the slice with size (width x (y1-y0)).
    """
    slice_h = y1 - y0
    img = Image.new("RGB", (width, slice_h))
    pixels = img.load()

    for py in range(slice_h):
        y = y0 + py
        im = im_start + (y / (height - 1)) * (im_end - im_start)
        for x in range(width):
            re = re_start + (x / (width - 1)) * (re_end - re_start)
            it = mandelbrot_value(re, im, max_iter)
            pixels[x, py] = color_from_iter(it, max_iter)

    bio = io.BytesIO()
    img.save(bio, format="PNG")
    return bio.getvalue()
