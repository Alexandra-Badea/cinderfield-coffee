"""
The printed front of each bag, as a transparent PNG laid over the bag's paper in Blender.

Same layout as the flat SVG bag (src/components/bag-art.tsx) and the 3D bag, so a coffee looks
like itself in the photo, the 3D viewer and the emails: wordmark, tin tie, the label with its
pattern, name, origin and roast dots. Two things only the photo has: a "250g" line and the
"Roasted: ____" rubber stamp under the label, with the date left blank for the roaster's stamp.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# In SVG units (the flat bag is 240 × 340). The photographed bag is a little taller than the drawn
# one, so there's paper below the label for the stamp: its front runs from y 36 to 360.
FACE = (12, 36, 216, 324)
SCALE = 8  # texture pixels per SVG unit: 1728 × 2592
SS = 2  # drawn twice as big, then shrunk, for smooth edges


def hex_rgb(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def is_dark(h):
    r, g, b, _ = hex_rgb(h)
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255 < 0.35


def two_lines(name):
    if len(name) <= 11 or " " not in name:
        return [name]
    mid = len(name) / 2
    best = min((i for i, c in enumerate(name) if c == " "), key=lambda i: abs(i - mid))
    return [name[:best], name[best + 1 :]]


class Canvas:
    """SVG coordinates in, texture pixels out"""

    def __init__(self, fonts):
        self.k = SCALE * SS
        self.w, self.h = FACE[2] * self.k, FACE[3] * self.k
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.fonts = fonts

    def p(self, x, y):
        return ((x - FACE[0]) * self.k, (y - FACE[1]) * self.k)

    def layer(self):
        return Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))

    def put(self, layer, alpha=1.0, mask=None):
        if alpha < 1:
            a = layer.getchannel("A").point(lambda v: int(v * alpha))
            layer.putalpha(a)
        if mask is not None:
            a = Image.composite(layer.getchannel("A"), Image.new("L", layer.size, 0), mask)
            layer.putalpha(a)
        self.img = Image.alpha_composite(self.img, layer)

    def font(self, which, size, weight=None, width=None, opsz=None):
        f = ImageFont.truetype(self.fonts[which], int(size * self.k))
        if which == "display":
            # axes: optical size, weight, width
            f.set_variation_by_axes([opsz or 96, weight or 500, width or 100])
        elif which == "sans":
            f.set_variation_by_axes([weight or 500])
        return f

    def text(self, layer, x, y, s, font, fill, spacing=0.0, anchor="ms"):
        """Text centred on x with its baseline on y, with letter spacing in SVG units"""
        d = ImageDraw.Draw(layer)
        if not spacing:
            d.text(self.p(x, y), s, font=font, fill=fill, anchor=anchor)
            return
        widths = [font.getlength(c) for c in s]
        total = sum(widths) + spacing * self.k * (len(s) - 1)
        cx, cy = self.p(x, y)
        left = cx - total / 2 if anchor[0] == "m" else cx
        for c, w in zip(s, widths):
            d.text((left, cy), c, font=font, fill=fill, anchor="l" + anchor[1])
            left += w + spacing * self.k

    def done(self):
        return self.img.resize((self.w // SS, self.h // SS), Image.LANCZOS)


def fade(layer, alpha):
    layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    return layer


def pattern(c, layer, art):
    """Draws into `layer` only, so the caller can clip the whole pattern to the label"""
    d = ImageDraw.Draw(layer)
    k = c.k
    accent, ink, label = hex_rgb(art["accent"]), hex_rgb(art["ink"]), hex_rgb(art["label"])

    def with_alpha(col, a):
        return col[:3] + (int(255 * a),)

    def circle(x, y, r, col):
        X, Y = c.p(x, y)
        d.ellipse([X - r * k, Y - r * k, X + r * k, Y + r * k], fill=col)

    def poly(points, col):
        d.polygon([c.p(x, y) for x, y in points], fill=col)

    def line(points, col, width):
        pts = [c.p(x, y) for x, y in points]
        d.line(pts, fill=col, width=int(width * k), joint="curve")
        for X, Y in (pts[0], pts[-1]):
            r = width * k / 2
            d.ellipse([X - r, Y - r, X + r, Y + r], fill=col)

    def quad(p0, p1, p2, n=24):
        return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]

    p = art["pattern"]
    if p == "waves":
        for i in range(4):
            y0 = 150 + i * 17
            pts = []
            for seg in range(5):
                x0 = 30 + seg * 36
                pts += quad((x0, y0), (x0 + 18, y0 - 12 if seg % 2 == 0 else y0 + 12), (x0 + 36, y0))[: -1 if seg < 4 else None]
            # each piece is its own layer so the fading lines don't add up where they cross
            sub = c.layer()
            ImageDraw.Draw(sub).line([c.p(x, y) for x, y in pts], fill=accent, width=int(5 * k), joint="curve")
            layer.alpha_composite(fade(sub, 1 - i * 0.18))
    elif p == "hills":
        back = quad((28, 176), (70, 140), (112, 168)) + quad((112, 168), (154, 196), (212, 150))[1:]
        front = quad((28, 190), (86, 158), (140, 186)) + quad((140, 186), (194, 214), (212, 176))[1:]
        sub = c.layer()
        ImageDraw.Draw(sub).polygon([c.p(x, y) for x, y in [(28, 214)] + back + [(212, 214)]], fill=accent)
        layer.alpha_composite(fade(sub, 0.35))
        sub = c.layer()
        ImageDraw.Draw(sub).polygon([c.p(x, y) for x, y in [(28, 214)] + front + [(212, 214)]], fill=accent)
        layer.alpha_composite(fade(sub, 0.7))
        circle(170, 152, 11, accent)
    elif p == "sun":
        sub = c.layer()
        sd = ImageDraw.Draw(sub)
        X, Y = c.p(120, 200)
        sd.ellipse([X - 46 * k, Y - 46 * k, X + 46 * k, Y + 46 * k], fill=accent)
        layer.alpha_composite(fade(sub, 0.9))
        for i in range(9):
            a = math.pi + i * math.pi / 8
            line([(120 + math.cos(a) * 56, 200 + math.sin(a) * 56), (120 + math.cos(a) * 72, 200 + math.sin(a) * 72)], accent, 5)
    elif p == "dots":
        for i in range(30):
            circle(40 + (i % 6) * 32 + (i // 6 % 2) * 16, 142 + (i // 6) * 15, 4.2, with_alpha(accent, 0.35 + (i % 3) * 0.25))
    elif p == "stripes":
        sub = c.layer()
        for i in range(10):
            ImageDraw.Draw(sub).line([c.p(i * 26 - 20, 220), c.p(i * 26 + 40, 130)], fill=accent, width=int(9 * k))
        layer.alpha_composite(fade(sub, 0.75))
    elif p == "moon":
        circle(150, 170, 26, accent)
        circle(162, 162, 23, label)
        for x, y in [(62, 150), (92, 182), (74, 202), (190, 200), (118, 146)]:
            star = [(x, y - 6), (x + 1.8, y - 1.8), (x + 6, y), (x + 1.8, y + 1.8), (x, y + 6), (x - 1.8, y + 1.8), (x - 6, y), (x - 1.8, y - 1.8)]
            poly(star, accent)
        sub = c.layer()
        ImageDraw.Draw(sub).line([c.p(x, y) for x, y in quad((28, 214), (120, 196), (212, 214))], fill=ink, width=int(2 * k))
        layer.alpha_composite(fade(sub, 0.15))


def rounded_mask(c, box, r, top_only=False):
    m = Image.new("L", (c.w, c.h), 0)
    x0, y0 = c.p(box[0], box[1])
    x1, y1 = c.p(box[2], box[3])
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([x0, y0, x1, y1], radius=r * c.k, fill=255)
    return m


def stamp(c, rng, ink, written=None):
    """A rubber stamp, a little crooked, with uneven ink and the date left for the roaster to fill in"""
    layer = c.layer()
    d = ImageDraw.Draw(layer)
    k = c.k
    # the stamp sits on the bag's paper, below the label
    cx, cy = 120, 334
    w, h = 112, 22
    x0, y0 = c.p(cx - w / 2, cy - h / 2)
    x1, y1 = c.p(cx + w / 2, cy + h / 2)
    d.rounded_rectangle([x0, y0, x1, y1], radius=3 * k, outline=ink, width=int(1.6 * k))
    f = c.font("sans", 9.5, weight=700)
    c.text(layer, cx - w / 2 + 7, cy + 3.4, "ROASTED:", f, ink, spacing=1.1, anchor="ls")
    # the blank line for the date
    lx0, ly = c.p(cx - w / 2 + 62, cy + 4.6)
    lx1, _ = c.p(cx + w / 2 - 7, cy + 4.6)
    d.line([(lx0, ly), (lx1, ly)], fill=ink, width=int(1.1 * k))

    # rubber stamps never print evenly: knock holes in the ink and soften the edge a touch
    noise = Image.effect_noise((c.w // 6, c.h // 6), 64).resize((c.w, c.h), Image.BICUBIC)
    speckle = Image.effect_noise((c.w // 2, c.h // 2), 90).resize((c.w, c.h), Image.BILINEAR)
    holes = Image.eval(noise, lambda v: 255 if v > 80 else int(v * 2.8))
    holes = Image.composite(holes, Image.new("L", holes.size, 0), Image.eval(speckle, lambda v: 255 if v > 52 else 0))
    alpha = layer.getchannel("A")
    alpha = Image.composite(alpha, Image.new("L", alpha.size, 0), holes).filter(ImageFilter.GaussianBlur(0.6 * SS))
    alpha = alpha.point(lambda v: int(min(255, v * 1.0)))
    layer.putalpha(alpha)
    angle = rng.uniform(-3.2, -1.2)
    layer = layer.rotate(angle, resample=Image.BICUBIC, center=c.p(cx, cy))
    c.put(layer)
    if written and "hand" in c.fonts:
        # filled in with a pen on roast day
        pen = c.layer()
        f = ImageFont.truetype(c.fonts["hand"], int(17 * c.k))
        f.set_variation_by_axes([560])
        ImageDraw.Draw(pen).text(c.p(cx + 12, cy + 3.2), written, font=f, fill=(32, 36, 52, 235), anchor="ls")
        c.put(pen.rotate(rng.uniform(1.5, 4), resample=Image.BICUBIC, center=c.p(cx + 20, cy)))


def front_print(product, fonts, written=None):
    """The bag's printed front as RGBA: transparent where the bag's own paper shows through"""
    art = product["art"]
    rng = random.Random(product["slug"])
    c = Canvas(fonts)
    ink = hex_rgb(art["ink"])

    # tin tie across the folded top: drawn so the 3D strip in Blender lines up with it
    # (the strip itself is geometry; this is only its shadow on the paper)
    sh = c.layer()
    d = ImageDraw.Draw(sh)
    x0, y0 = c.p(12, 76)
    x1, y1 = c.p(228, 79)
    d.rectangle([x0, y0, x1, y1], fill=(0, 0, 0, 255))
    c.put(sh.filter(ImageFilter.GaussianBlur(2.2 * c.k)), 0.18)

    # wordmark: printed in the label's colour on dark bags, so it shows
    dark = is_dark(art["bag"])
    wm = c.layer()
    c.text(wm, 120, 104, "CINDERFIELD", c.font("sans", 10, weight=600), hex_rgb(art["label"]) if dark else ink, spacing=3)
    c.put(wm, 0.75)

    # the label: a printed sticker, a shade lighter than the bag
    lab = c.layer()
    ImageDraw.Draw(lab).rounded_rectangle([*c.p(28, 120), *c.p(212, 310)], radius=12 * c.k, fill=hex_rgb(art["label"]))
    c.put(lab)

    pat = c.layer()
    pattern(c, pat, art)
    # the pattern is clipped to the top of the label, above the name (as in the SVG)
    clip = rounded_mask(c, (28, 120, 212, 216), 12)
    c.put(pat, mask=clip)

    lines = two_lines(product["name"])
    top = 238 if len(lines) == 2 else 252
    name = c.layer()
    for i, l in enumerate(lines):
        c.text(name, 120, top + i * 22, l, c.font("display", 21, weight=520, opsz=36), ink, spacing=-0.25)
    c.put(name)

    origin = ("DECAF · " if product.get("decaf") else "") + product["origin"].upper()
    o = c.layer()
    c.text(o, 120, top + len(lines) * 22 - 2, origin, c.font("sans", 9.5, weight=550), ink, spacing=1.5)
    c.put(o, 0.7)

    # roast level dots and the weight, on one line at the foot of the label
    dots = c.layer()
    d = ImageDraw.Draw(dots)
    for n in range(1, 6):
        X, Y = c.p(83 + (n - 1) * 18.5 - 14, 296)
        r = 4.5 * c.k
        if n <= product["roastLevel"]:
            d.ellipse([X - r, Y - r, X + r, Y + r], fill=ink)
        else:
            d.ellipse([X - r, Y - r, X + r, Y + r], outline=ink, width=int(1.5 * c.k))
    c.put(dots, 0.8)
    wt = c.layer()
    c.text(wt, 196, 299.4, "250g", c.font("sans", 9, weight=600), ink, anchor="rs")
    c.put(wt, 0.7)

    # red stamp ink, or white ink on a dark bag
    stamp(c, rng, (236, 228, 218, 255) if dark else (176, 52, 38, 255), written)
    return c.done()


if __name__ == "__main__":
    import json
    import sys

    products = json.load(open(sys.argv[1]))
    fonts = {"display": sys.argv[2], "sans": sys.argv[3], "hand": sys.argv[5] if len(sys.argv) > 5 else None}
    fonts = {k: v for k, v in fonts.items() if v}
    for p in products:
        front_print(p, fonts).save(f"{sys.argv[4]}/{p['slug']}.png")
        print("label", p["slug"])
    # the bag in the roast-day film has its roast day written in
    if "hand" in fonts:
        first = products[0]
        front_print(first, fonts, written="Friday").save(f"{sys.argv[4]}/{first['slug']}-friday.png")
