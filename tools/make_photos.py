#!/usr/bin/env python3
"""Build the menu item photos: one 2:3 portrait webp per item, sized for the card strip.

Source files are the originals downloaded from Pexels / Wikimedia Commons
(see CREDITS.md for the per-item source and licence).  Output goes to
assets/img/<item id>.webp.

Each item may set a focal point (fx, fy) in 0..1 to choose what the crop keeps.
Default is the centre of the frame.
"""
import os
import sys
from PIL import Image, ImageOps

RAW = "/tmp/raw"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "img")
W, H = 300, 450
QUALITY = 78

# id -> (source file, focal x, focal y)
ITEMS = {
    "esp":        ("esp.jpg", 0.50, 0.55),
    "amer":       ("amer.jpg", 0.50, 0.50),
    "cap":        ("cap.jpg", 0.55, 0.45),
    "latte":      ("latte.jpg", 0.50, 0.50),
    "mocha":      ("mocha.jpg", 0.55, 0.50),
    "turk":       ("turk.jpg", 0.60, 0.50),
    "karak":      ("karak.jpg", 0.45, 0.60),
    "mint":       ("mint.jpg", 0.50, 0.55),
    "iced":       ("iced.jpg", 0.50, 0.50),
    "cold":       ("cold.jpg", 0.55, 0.55),
    "lemon":      ("lemon.jpg", 0.50, 0.50),
    "mango":      ("mango.jpg", 0.50, 0.50),
    "peach":      ("peach.jpg", 0.50, 0.55),
    "water":      ("water.jpg", 0.45, 0.50),
    "brownie":    ("brownie.jpg", 0.50, 0.50),
    "cheesecake": ("cheesecake.jpg", 0.50, 0.55),
    "basbousa":   ("bas1.jpg", 0.50, 0.50),
    "umali":      ("umali3.jpg", 0.62, 0.74),
    "club":       ("club.jpg", 0.50, 0.50),
    "chsand":     ("chsand2.jpg", 0.50, 0.50),
    "cheesetoast":("cheese2.jpg", 0.50, 0.50),
    "shakshuka":  ("shakshuka.jpg", 0.50, 0.50),
    "pasta":      ("pasta.jpg", 0.55, 0.50),
    "fries":      ("fries.jpg", 0.50, 0.50),
}


def crop_to(src, fx, fy):
    im = Image.open(src)
    im = ImageOps.exif_transpose(im).convert("RGB")
    sw, sh = im.size
    scale = max(W / sw, H / sh)
    nw, nh = max(W, round(sw * scale)), max(H, round(sh * scale))
    im = im.resize((nw, nh), Image.LANCZOS)
    left = round((nw - W) * fx)
    top = round((nh - H) * fy)
    left = min(max(0, left), nw - W)
    top = min(max(0, top), nh - H)
    return im.crop((left, top, left + W, top + H))


def main():
    os.makedirs(OUT, exist_ok=True)
    only = set(sys.argv[1:])
    total = 0
    for item, (src, fx, fy) in ITEMS.items():
        if only and item not in only:
            continue
        path = os.path.join(RAW, src)
        if not os.path.exists(path):
            print("missing source", item, path)
            continue
        img = crop_to(path, fx, fy)
        dest = os.path.join(OUT, item + ".webp")
        img.save(dest, "WEBP", quality=QUALITY, method=6)
        size = os.path.getsize(dest)
        total += size
        print(f"{item:12s} {img.size[0]}x{img.size[1]}  {size/1024:6.1f} KB  <- {src}")
    print(f"total {total/1024:.1f} KB")


if __name__ == "__main__":
    main()
