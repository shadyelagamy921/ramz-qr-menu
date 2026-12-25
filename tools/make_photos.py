#!/usr/bin/env python3
"""Build the menu item photos: one 2:3 portrait webp per item, sized for the card strip.

Source files are the originals downloaded from Pexels / Wikimedia Commons
(see CREDITS.md for the per-item source and licence).  Output goes to
assets/img/<item id>.webp.

Each item may set a focal point (fx, fy) in 0..1 to choose what the crop keeps.
Default is the centre of the frame.
"""
import math
import os
import sys
from PIL import Image, ImageEnhance, ImageOps

RAW = "/tmp/raw"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "img")
W, H = 300, 450
QUALITY = 78

# id -> (source file, focal x, focal y)
ITEMS = {
    "esp":        ("esp.jpg", 0.50, 0.55),
    "amer":       ("e_23428065.jpg", 0.50, 0.48, 1.12),
    "cap":        ("cap.jpg", 0.55, 0.45),
    "latte":      ("d_9740103.jpg", 0.50, 0.50),
    "mocha":      ("mocha.jpg", 0.55, 0.50),
    "turk":       ("e_36064684.jpg", 0.50, 0.45, 1.25),
    "karak":      ("e_29650995.jpg", 0.45, 0.60, 1.3),
    "mint":       ("e_1417945.jpg", 0.50, 0.50),
    "iced":       ("iced.jpg", 0.50, 0.50),
    "cold":       ("cold.jpg", 0.55, 0.55),
    "lemon":      ("lemon.jpg", 0.50, 0.50),
    "mango":      ("e_5817624.jpg", 0.55, 0.48, 1.2),
    "peach":      ("e_4731076.jpg", 0.50, 0.50),
    "water":      ("e_9996342.jpg", 0.50, 0.50),
    "brownie":    ("brownie.jpg", 0.50, 0.50),
    "cheesecake": ("d_33853813.jpg", 0.50, 0.50),
    "basbousa":   ("c29012090.jpg", 0.50, 0.50),
    "umali":      ("umali3.jpg", 0.62, 0.74),
    "club":       ("club.jpg", 0.50, 0.50),
    "chsand":     ("chsand2.jpg", 0.50, 0.50),
    "cheesetoast":("cheese2.jpg", 0.50, 0.50),
    "shakshuka":  ("shakshuka.jpg", 0.50, 0.50),
    "pasta":      ("pasta.jpg", 0.55, 0.50),
    "fries":      ("fries.jpg", 0.50, 0.50),
}


TARGET = 122.0   # mean luma every panel is normalised to (review band: 110-140)


def mean_luma(im):
    h = im.convert("L").histogram()
    return sum(i * n for i, n in enumerate(h)) / max(1, sum(h))


def to_mean(im, target=TARGET):
    """Per-panel exposure: drive this photo's mean luma onto the same target, so the grid
    holds one exposure instead of a 2.6x spread from the darkest dish to the brightest."""
    for _ in range(6):
        m = mean_luma(im)
        if abs(m - target) <= 2 or m < 1 or m > 254:
            break
        g = math.log(target / 255.0) / math.log(m / 255.0)
        g = min(max(g, 0.45), 2.4)
        im = im.point([min(255, int(255 * ((i / 255.0) ** g))) for i in range(256)] * 3)
    return im


def grade(im):
    """Gentle warm grade so every shot sits inside the cafe palette (cream / brown / orange)
    instead of dragging its own saturated colour in.  White tables lose a little blue so they
    read as warm cream rather than a glowing white block in dark mode."""
    im = ImageEnhance.Color(im).enhance(0.9)
    r, g, b = im.split()
    r = r.point(lambda v: min(255, int(v * 1.045 + 3)))
    g = g.point(lambda v: min(255, int(v * 1.005)))
    b = b.point(lambda v: int(v * 0.93))
    return Image.merge("RGB", (r, g, b))


def crop_to(src, fx, fy, zoom=1.0):
    """Crop to the 2:3 card shape around the focal point.  zoom > 1 tightens the crop,
    which is how a small subject in a wide shot is made to fill the panel."""
    im = Image.open(src)
    im = ImageOps.exif_transpose(im).convert("RGB")
    sw, sh = im.size
    scale = max(W / sw, H / sh)          # cover the full card first, so zoom is a
    nw, nh = round(sw * scale), round(sh * scale)   # true magnification of the subject
    im = im.resize((nw, nh), Image.LANCZOS)
    tw, th = round(W / zoom), round(H / zoom)
    left = round((nw - tw) * fx)
    top = round((nh - th) * fy)
    left = min(max(0, left), nw - tw)
    top = min(max(0, top), nh - th)
    return im.crop((left, top, left + tw, top + th)).resize((W, H), Image.LANCZOS)


def main():
    os.makedirs(OUT, exist_ok=True)
    only = set(sys.argv[1:])
    total = 0
    for item, spec in ITEMS.items():
        src, fx, fy = spec[0], spec[1], spec[2]
        zoom = spec[3] if len(spec) > 3 else 1.0
        if only and item not in only:
            continue
        path = os.path.join(RAW, src)
        if not os.path.exists(path):
            print("missing source", item, path)
            continue
        img = to_mean(grade(crop_to(path, fx, fy, zoom)))
        dest = os.path.join(OUT, item + ".webp")
        img.save(dest, "WEBP", quality=QUALITY, method=6)
        size = os.path.getsize(dest)
        total += size
        print(f"{item:12s} {img.size[0]}x{img.size[1]}  {size/1024:6.1f} KB  <- {src}")
    print(f"total {total/1024:.1f} KB")


if __name__ == "__main__":
    main()
