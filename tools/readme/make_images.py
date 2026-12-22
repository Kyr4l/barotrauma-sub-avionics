#!/usr/bin/env python3
"""The README's pictures, cut from the mod's own sprite sheets: docs/images/<device>.png and docs/images/banner.png.

Run from the repository's root: python3 tools/readme/make_images.py
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = "docs/images"
# (file name, label, sheet, x, y, w, h): the rectangles the item XML uses (Content/Items/*.xml)
DEVICES = [
    ("mcdu", "MCDU", "avionics_olive", 304, 0, 300, 400),
    ("fcu", "FCU", "avionics_olive", 608, 0, 400, 200),
    ("tcas", "TCAS", "avionics_olive", 608, 204, 300, 200),
    ("remote", "Pilot Remote", "avionics_olive", 304, 404, 140, 282),
    ("ecam", "ECAM", "avionics_olive", 0, 0, 300, 500),
    ("speaker", "ECAM Speaker", "avionics_olive", 608, 408, 300, 100),
    ("apu", "APU", "apu", 0, 0, 448, 300),
]


def font(size, bold=True):
    for path in ("/usr/share/fonts/truetype/Roboto-Bold.ttf" if bold else "/usr/share/fonts/truetype/Roboto-Regular.ttf",
                 "/usr/share/fonts/truetype/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/DejaVuSans.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def crop(sheet, x, y, w, h):
    im = Image.open(f"Content/Items/{sheet}.png").convert("RGBA").crop((x, y, x + w, y + h))
    return im.crop(im.getbbox() or (0, 0, w, h))


def backdrop(w, h):
    """Deep water: a dark teal gradient, sonar rings and a faint grid."""
    bg = Image.new("RGBA", (w, h))
    px = bg.load()
    for j in range(h):
        t = j / h
        c = (int(6 + 8 * (1 - t)), int(22 + 26 * (1 - t)), int(30 + 34 * (1 - t)), 255)
        for i in range(w):
            px[i, j] = c
    d = ImageDraw.Draw(bg)
    for gx in range(0, w, 40):
        d.line([(gx, 0), (gx, h)], fill=(40, 90, 100, 40))
    for gy in range(0, h, 40):
        d.line([(0, gy), (w, gy)], fill=(40, 90, 100, 40))
    cx, cy = int(w * 0.82), int(h * 0.30)
    for r in range(60, int(math.hypot(w, h)), 70):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(60, 200, 170, 30), width=2)
    return bg


def banner(sprites):
    W, H = 1600, 560
    bg = backdrop(W, H)
    d = ImageDraw.Draw(bg)
    d.text((60, 44), "SUB AVIONICS", font=font(64), fill=(235, 245, 245))
    d.text((64, 120), "Airliner avionics for your Barotrauma sub", font=font(28, bold=False), fill=(120, 220, 200))
    row = ["mcdu", "fcu", "tcas", "ecam", "remote", "apu"]
    target_h = {"mcdu": 260, "fcu": 150, "tcas": 150, "ecam": 290, "remote": 170, "apu": 210}
    imgs = []
    for k in row:
        im = sprites[k]
        s = target_h[k] / im.height
        imgs.append((k, im.resize((max(1, int(im.width * s)), target_h[k]), Image.LANCZOS)))
    gap = 34
    total = sum(i.width for _, i in imgs) + gap * (len(imgs) - 1)
    x = (W - total) // 2
    base = H - 40
    for k, im in imgs:
        y = base - im.height
        glow = Image.new("RGBA", bg.size, (0, 0, 0, 0))
        glow.paste((60, 220, 190, 90), (x, y), im.split()[3])
        bg = Image.alpha_composite(bg, glow.filter(ImageFilter.GaussianBlur(14)))
        bg.alpha_composite(im, (x, y))
        x += im.width + gap
    return bg.convert("RGB")


def card(im, label):
    """One device on the deep-water backdrop, its name under it."""
    pad = 36
    w, h = im.width + 2 * pad, im.height + 2 * pad + 40
    bg = backdrop(w, h)
    glow = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    glow.paste((60, 220, 190, 80), (pad, pad), im.split()[3])
    bg = Image.alpha_composite(bg, glow.filter(ImageFilter.GaussianBlur(12)))
    bg.alpha_composite(im, (pad, pad))
    d = ImageDraw.Draw(bg)
    f = font(24)
    tw = d.textlength(label, font=f)
    d.text(((w - tw) / 2, h - 52), label, font=f, fill=(200, 240, 230))
    return bg.convert("RGB")


def main():
    os.makedirs(OUT, exist_ok=True)
    sprites = {}
    for name, label, sheet, x, y, w, h in DEVICES:
        sprites[name] = crop(sheet, x, y, w, h)
        card(sprites[name], label).save(f"{OUT}/{name}.png", optimize=True)
    banner(sprites).save(f"{OUT}/banner.png", optimize=True)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
