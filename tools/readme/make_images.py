#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Kyr4l
"""The README's pictures, made from the mod's own sprite sheets and drawn as the game draws them: docs/images/.

The devices are lit as in game (src/Links/Client.cs, EcamClient.cs: the same places, sizes and colours, the screens' text in
the game's own fonts), the APU whole (ApuClient.cs: the fan, its blur, the flap's frames, the guard, the needles, lamps and
glows over the body). Most are GIFs: a few moments of each device at work.

Run from the repository's root: python3 tools/readme/make_images.py
The fonts come from the installed game (BAROTRAUMA_DIR, or the usual Steam folders); without it, DejaVu stands in.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = "docs/images"
ITEMS = "Content/Items"
GAME_DIRS = [os.environ.get("BAROTRAUMA_DIR", ""), os.path.expanduser("~/.local/share/Steam/steamapps/common/Barotrauma"),
             os.path.expanduser("~/.steam/steam/steamapps/common/Barotrauma"), "/mnt/ssd-datastore0/Games/Steam/steamapps/common/Barotrauma"]
SS = 4   # overlays are drawn this much larger, then scaled down (smooth edges)
K = 2    # sheet pixels per design unit (the devices' sheets)

# where each device is on the sheets (tools/sprites/family/render_sheets.py) and its design width (Client.cs VbW)
DEVICES = {"mcdu": (304, 0, 300, 400), "fcu": (608, 0, 400, 200), "tcas": (608, 204, 300, 200),
           "remote": (304, 404, 140, 282), "ecam": (0, 0, 300, 500), "speaker": (608, 408, 300, 100)}

# the colours of Client.cs (Paint) and EcamClient.cs (EcamPaint)
AMBER, GREEN, WHITE, RED, SCREEN, TA_AMBER = (240, 168, 48), (95, 209, 122), (232, 228, 214), (232, 69, 44), (63, 224, 122), (245, 166, 35)
E = {"w": (232, 232, 232), "g": (61, 245, 107), "a": (255, 179, 64), "r": (255, 90, 80), "c": (47, 216, 255), "k": (140, 140, 140)}
APPR_BLUE = (127, 216, 255)


def game_font(name):
    for d in GAME_DIRS:
        p = os.path.join(d, "Content/Fonts", name)
        if d and os.path.exists(p):
            return p
    return None


MONO = game_font("SourceCodePro-Semibold.otf") or "/usr/share/fonts/truetype/DejaVuSansMono-Bold.ttf"
SMALL = game_font("Exo2-SemiBold.otf") or "/usr/share/fonts/truetype/DejaVuSans-Bold.ttf"
_fonts = {}


def font_for(path, line_px):
    """The font at the size whose line (ascent + descent) is line_px, as the game scales a text to a height."""
    key = (path, round(line_px, 1))
    if key not in _fonts:
        a, d = ImageFont.truetype(path, 100).getmetrics()
        _fonts[key] = ImageFont.truetype(path, max(1, round(100 * line_px / (a + d))))
    return _fonts[key]


def ui_font(size, bold=True):
    for path in ("/usr/share/fonts/truetype/Roboto-Bold.ttf" if bold else "/usr/share/fonts/truetype/Roboto-Regular.ttf",
                 "/usr/share/fonts/truetype/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/DejaVuSans.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def sheet(name):
    return Image.open(f"{ITEMS}/{name}.png").convert("RGBA")


class Face:
    """A device's sprite with what the mod draws on it: coordinates in design units, as in Client.cs."""

    def __init__(self, sprite, k=K, top=0):
        self.base, self.k, self.top = sprite, k, top
        self.layer = Image.new("RGBA", (sprite.width * SS, sprite.height * SS), (0, 0, 0, 0))
        self.glow = Image.new("RGBA", self.layer.size, (0, 0, 0, 0))
        self.d, self.g = ImageDraw.Draw(self.layer), ImageDraw.Draw(self.glow)

    def p(self, x, y):
        return x * self.k * SS, (y + self.top) * self.k * SS

    def text(self, s, x, y, h, colour, align=-1, small=False, max_w=0):
        if not s:
            return
        f = font_for(SMALL if small else MONO, h * self.k * SS)
        w = self.d.textlength(s, font=f) / (self.k * SS)
        if max_w and w > max_w:   # smaller, round the same middle (Paint.Text)
            y += h * (1 - max_w / w) / 2
            h *= max_w / w
            f = font_for(SMALL if small else MONO, h * self.k * SS)
        px, py = self.p(x, y)
        self.d.text((px, py), s, font=f, fill=colour + (255,), anchor={-1: "la", 0: "ma", 1: "ra"}[align])

    def box(self, x, y, w, h, colour, alpha=1.0):
        x0, y0 = self.p(x, y)
        x1, y1 = self.p(x + w, y + h)
        self.d.rectangle([x0, y0, x1, y1], fill=colour + (round(255 * alpha),))

    def lamp(self, x, y, r, colour):
        # Paint.Lamp: a faint halo out to about 2.8 r, the lamp itself r
        cx, cy = self.p(x, y)
        rr = r * self.k * SS
        self.g.ellipse([cx - 2.8 * rr, cy - 2.8 * rr, cx + 2.8 * rr, cy + 2.8 * rr], fill=colour + (60,))
        self.d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=colour + (255,))

    def lit_key(self, x, y, w, h, colour, word, th):
        # Paint.LitKey: the lens covered, then in the colour at half, the word brighter
        self.box(x, y, w, h, (18, 19, 17))
        self.box(x, y, w, h, colour, 0.5)
        bright = tuple(round(c + (255 - c) * 0.55) for c in colour)
        self.text(word, x + w / 2, y + (h - th) / 2, th, bright, 0, small=True, max_w=w - 2)

    def image(self):
        out = self.base.copy()
        glow = self.glow.filter(ImageFilter.GaussianBlur(3 * SS)).resize(self.base.size, Image.LANCZOS)
        out.alpha_composite(glow)
        out.alpha_composite(self.layer.resize(self.base.size, Image.LANCZOS))
        return out


# ------------------------------------------------------------------ the devices, as Client.cs and EcamClient.cs draw them

def device(paint, name):
    x, y, w, h = DEVICES[name]
    return sheet(f"avionics_{paint}").crop((x, y, x + w, y + h))


def mcdu(paint="olive", lines=None, lamp=None, fail=False, test=False):
    f = Face(device(paint, "mcdu"))
    if test:
        lines, lamp = ["8" * 16] * 6, WHITE
    for i, s in enumerate(lines or []):
        f.text(s, 34, 31.6 + 10.6 * i, 9, SCREEN, -1, max_w=84)
    if lamp:
        f.lamp(79, 110.5, 2.6, lamp)            # FM: white linked, green with the autopilot
    if fail or test:
        f.lamp(60, 110.5, 2.6, AMBER)           # FAIL: low power
    if test:
        f.lamp(98, 110.5, 2.6, WHITE)           # MSG
    return f.image()


def fcu(paint="olive", vals=None, keys=(), on=True, test=False):
    f = Face(device(paint, "fcu"))
    if test:
        vals, keys = ("888", "888", "88888", "+8888"), ("AP1", "EXPED", "APPR")
    if on or test:
        for x, v in zip((30, 64, 98, 132), vals or ()):
            f.text(v, x, 37, 12, AMBER, 0, max_w=32)
        for word, y, c in (("AP1", 20, GREEN), ("EXPED", 42, GREEN), ("APPR", 64, APPR_BLUE)):
            if word in keys:
                f.lit_key(159, y, 30, 15, c, word, 8)
        f.lamp(177, 89, 3.2, WHITE if test else GREEN)   # PWR
    return f.image()


def tcas(paint="olive", mode="TA/RA", ta=False, ra=False, test=False):
    f = Face(device(paint, "tcas"))
    f.text("8888" if test else mode, 112, 27, 9, AMBER, 0, max_w=48)
    if ta or test:
        f.lit_key(86, 45, 22, 15, TA_AMBER, "TA", 8)
    if ra or test:
        f.lit_key(114, 45, 22, 15, RED, "RA", 8)
    return f.image()


def ecam(paint="olive", upper=(), lower=(), warn=False, caut=False, page=None):
    """upper / lower: lines (left, colour, right, colour) as Ecam.Line; page: the lit page key (0 ENG .. 4 HULL)."""
    f = Face(device(paint, "ecam"))
    for x, on, c, word in ((60, warn, E["r"], "WARN"), (101, caut, E["a"], "CAUT")):
        if on:   # LitButton: the pushbutton filled, black words
            f.box(x, 18, 34, 17, c)
            f.text("MASTER", x + 17, 20.4, 6, (0, 0, 0), 0, small=True, max_w=31)
            f.text(word, x + 17, 26.8, 6, (0, 0, 0), 0, small=True, max_w=31)
    for top, lines in ((46.5, upper), (148.5, lower)):
        for i, (left, lc, right, rc) in enumerate(lines):
            y = top + i * 8.4
            f.text(left, 21, y, 6.4, E[lc], -1)
            f.text(right, 129, y, 6.4, E[rc], 1)
    if page is not None:
        f.box(16 + 25.4 * page, 235.4, 16, 1.4, GREEN)
    return f.image()


def speaker(paint="olive", on=True):
    f = Face(device(paint, "speaker"))
    if on:
        f.lamp(131.5, 14, 2.3, GREEN)   # AUDIO
    return f.image()


def remote(paint="olive", status="OFF", dist=None, lamp=None):
    f = Face(device(paint, "remote"), top=11)   # the sprite starts 11 units above the casing: the stub antenna
    f.text(status, 35, 16.5, 9, AMBER, 0, max_w=36)
    if dist is not None:
        f.text(f"{dist} M", 35, 29, 7, tuple(round(c * 0.8) for c in WHITE), 0, max_w=36)
    if lamp:
        f.lamp(56, 66, 2.3, lamp)
    return f.image()


# ------------------------------------------------------------------ the APU, as ApuClient.cs draws it (its sheet at 1 px a unit)

class Apu:
    W, H, CX, CY = 448, 300, 112, 158
    N_DIAL, EGT_DIAL = (395, 167), (421, 167)
    BLUE, AMBER, FLAME, HOT = (62, 160, 255), (245, 166, 35), (255, 168, 72), (255, 120, 40)

    def __init__(self):
        s = sheet("apu")
        self.body = s.crop((0, 0, 448, 300))
        self.rotor, self.blur = s.crop((0, 300, 120, 420)), s.crop((120, 300, 240, 420))
        self.guard, self.glow = s.crop((240, 300, 380, 440)), s.crop((380, 300, 444, 364))
        self.flap = [s.crop((i * 120, 460, i * 120 + 120, 580)) for i in range(8)]

    @staticmethod
    def faded(im, a):
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: round(v * a)))
        return im

    def centred(self, out, im, x, y):
        out.alpha_composite(im, (round(x - im.width / 2), round(y - im.height / 2)))

    def glow_at(self, out, x, y, w, h, colour, a):
        # the glow sprite stretched to w x h, tinted (Color * a: the colour, a as its alpha)
        g = self.glow.resize((max(1, round(w)), max(1, round(h))), Image.LANCZOS)
        r, gg, b, al = g.split()
        tint = Image.merge("RGBA", (r.point(lambda v: v * colour[0] // 255), gg.point(lambda v: v * colour[1] // 255),
                                    b.point(lambda v: v * colour[2] // 255), al.point(lambda v: round(v * min(a, 1)))))
        self.centred(out, tint, x, y)

    def frame(self, n=0.0, egt=0.0, flap=0, angle=0.0, starting=False, avail=False, lit=False, flicker=0.85, fuel=70):
        out = self.body.copy()
        b = min(max((n / 100 - 0.2) / 0.5, 0), 0.85)
        self.centred(out, self.faded(self.rotor.rotate(-angle, resample=Image.BICUBIC), 1 - 0.5 * b), self.CX, self.CY)
        if b > 0.01:
            self.centred(out, self.faded(self.blur, b), self.CX, self.CY)
        self.centred(out, self.flap[flap], self.CX, self.CY)
        self.centred(out, self.guard, self.CX, self.CY)
        # the needles and the sight glass, drawn larger then scaled down
        top = Image.new("RGBA", (self.W * SS, self.H * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(top)
        for (x, y), deg in ((self.N_DIAL, -45 + 270 * n / 100), (self.EGT_DIAL, -45 + 270 * min(max(egt / 1000, 0), 1))):
            r = math.radians(deg)
            d.line([(x * SS, y * SS), ((x - math.cos(r) * 6.5) * SS, (y - math.sin(r) * 6.5) * SS)], fill=(240, 235, 216, 255), width=round(2.2 * SS))
        fh = 44 * fuel / 100
        d.rectangle([421 * SS, (249 - fh) * SS, 426 * SS, 249 * SS], fill=(143, 176, 193, 230))   # ethanol, 0.9 of its colour
        out.alpha_composite(top.resize((self.W, self.H), Image.LANCZOS))
        for on, x, c in ((starting, 392, self.BLUE), (avail, 406, GREEN)):
            if on:
                self.glow_at(out, x, 184, 14, 14, c, 0.6)
                self.glow_at(out, x, 184, 6.5, 6.5, c, 1)
        if lit:
            self.glow_at(out, 284, 152, 14, 14, self.FLAME, flicker)
            self.glow_at(out, 320, 156, 128, 112, self.HOT, 0.1 + 0.15 * n / 100)
        hot = min(0.55, 0.15 + 0.4 * n / 100) if lit else max(0, 0.4 * n / 100 - 0.05)
        if hot > 0.01:
            self.glow_at(out, 410, 70, 40, 80, self.HOT, hot)
        return out


def apu_start(apu):
    """MASTER SW (the flap opens), START (light-off at 7 % N), AVAIL, then off: the spool-down and the flap closing."""
    rnd = random.Random(7)
    frames, angle, flicker = [], 0.0, 0.85

    def add(ms, **kw):
        nonlocal angle, flicker
        n = kw.get("n", 0)
        angle += 3 + 0.45 * n
        flicker += (0.75 + 0.2 * rnd.random() - flicker) * 0.3
        frames.append((apu.frame(angle=angle, flicker=flicker, **kw), ms))

    add(900)
    for i in range(14):
        add(80, flap=round(i / 13 * 7), starting=True)
    for i in range(46):
        t = (i + 1) / 46
        n = 100 * (1 - (1 - t) ** 1.7)
        egt = 0 if n < 7 else 640 * min(1, (n - 7) / 40) - 160 * max(0, (n - 47) / 53)
        add(80, n=n, egt=egt, flap=7, starting=True, lit=n >= 7)
    for i in range(26):
        add(80, n=100, egt=480, flap=7, avail=True, lit=True)
    for i in range(22):
        n = 100 * (1 - (i + 1) / 22) ** 1.5
        add(80, n=n, egt=480 * (n / 100) ** 0.6, flap=7 if n >= 5 else 7 - min(7, i - 18))
    for i in range(7):
        add(80, flap=6 - i)
    frames[-1] = (frames[-1][0], 900)
    return frames


# ------------------------------------------------------------------ backdrops, cards, GIFs

def backdrop(w, h, grid=40, rings=True):
    """Deep water: a dark teal gradient, sonar rings and a faint grid."""
    bg = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(bg)
    for j in range(h):
        t = j / h
        d.line([(0, j), (w, j)], fill=(int(6 + 8 * (1 - t)), int(22 + 26 * (1 - t)), int(30 + 34 * (1 - t)), 255))
    for gx in range(0, w, grid):
        d.line([(gx, 0), (gx, h)], fill=(40, 90, 100, 40))
    for gy in range(0, h, grid):
        d.line([(0, gy), (w, gy)], fill=(40, 90, 100, 40))
    if rings:
        cx, cy = int(w * 0.82), int(h * 0.30)
        for r in range(60, int(math.hypot(w, h)), 70):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(60, 200, 170, 30), width=2)
    return bg


def glowing(bg, im, x, y, blur=12, alpha=80):
    glow = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    glow.paste((60, 220, 190, alpha), (x, y), im.split()[3])
    bg = Image.alpha_composite(bg, glow.filter(ImageFilter.GaussianBlur(blur)))
    bg.alpha_composite(im, (x, y))
    return bg


def card(im, label, scale=1.0):
    """One device on the deep-water backdrop, its name under it."""
    if scale != 1.0:
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    pad = 36
    w, h = im.width + 2 * pad, im.height + 2 * pad + 40
    bg = glowing(backdrop(w, h), im, pad, pad)
    d = ImageDraw.Draw(bg)
    f = ui_font(24)
    d.text(((w - d.textlength(label, font=f)) / 2, h - 52), label, font=f, fill=(200, 240, 230))
    return bg.convert("RGB")


def save_gif(path, frames):
    """frames: (RGB image, ms). One palette for all of them (no flicker between frames), no dithering (small files)."""
    imgs = [f for f, _ in frames]
    probe = Image.new("RGB", (imgs[0].width, imgs[0].height * min(4, len(imgs))))
    for i, f in enumerate(imgs[:: max(1, len(imgs) // 4)][:4]):
        probe.paste(f, (0, i * imgs[0].height))
    pal = probe.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in imgs]
    q[0].save(path, save_all=True, append_images=q[1:], duration=[ms for _, ms in frames], loop=0, optimize=True, disposal=1)


# ------------------------------------------------------------------ the moments each GIF shows

def mcdu_frames():
    plan = lambda d, eta: ["F-PLN  NAV  AP1", "TO MSN1   C074", f"{d}KM ETA {eta}", "SPD 21 ALT-2400", "TCAS TA/RA", ""]
    seq = [(mcdu(), 700), (mcdu(test=True), 1300),
           (mcdu(lines=["NOT LINKED", "HDG 090 SPD MAN", "ALT -2400", "SPD 0 ALT-2400", "TCAS TA/RA", ""]), 1500)]
    for d, eta in (("2.4", "0412"), ("2.3", "0355"), ("2.2", "0338"), ("2.1", "0321"), ("2.0", "0304")):
        seq.append((mcdu(lines=plan(d, eta), lamp=GREEN), 700))
    return [(card(f, "MCDU"), ms) for f, ms in seq]


def fcu_frames():
    seq = [(fcu(on=False), 700), (fcu(test=True), 1200), (fcu(vals=("---", "090", "-2400", "----")), 1100)]
    for h in ("095", "100", "105", "110"):
        seq.append((fcu(vals=("---", h, "-2400", "----")), 300))
    seq.append((fcu(vals=("---", "---", "-2400", "----"), keys=("AP1",)), 1500))
    for i in range(6):   # a port in reach: APPR flashes
        seq.append((fcu(vals=("4", "---", "-2400", "----"), keys=("AP1", "APPR") if i % 2 == 0 else ("AP1",)), 500))
    seq.append((fcu(vals=("0", "---", "-2400", "----"), keys=("APPR",)), 1800))   # docked
    return [(card(f, "FCU", 0.8), ms) for f, ms in seq]


def tcas_frames():
    seq = [(tcas(test=True), 1000), (tcas(), 1400), (tcas(ta=True), 1400), (tcas(ta=True, ra=True), 1600), (tcas(ta=True), 900), (tcas(), 900)]
    return [(card(f, "TCAS"), ms) for f, ms in seq]


def remote_frames():
    seq = [(remote(), 1200)]
    for dm in (6, 18, 33, 52, 71, 88, 97):
        seq.append((remote(status="ON", dist=dm, lamp=GREEN), 450))
    seq += [(remote(status="LOST", lamp=AMBER), 1600), (remote(), 600)]
    return [(card(f, "Pilot Remote"), ms) for f, ms in seq]


def ecam_upper(alerts):
    rows = [("DEPTH 2410", "g", "21 KMH", "g"), ("RCT 3200KW", "g", "ENG 64%", "g")]
    return rows + (alerts or [("AP ON", "g", "", "g"), ("REACTOR MANAGED", "g", "", "g"), ("SONAR ACTIVE", "g", "", "g")])


def ecam_frames():
    def hull(engine_water, engine_c, flag=""):
        return [("HULL", "w", "", "w"), ("ROOM", "w", "O2  H2O", "w"), ("COMMAND", "w", " 98%   0%", "g"),
                ("ENGINE" + flag, "r" if flag else "w", f" 96% {engine_water:>3}%", engine_c), ("REACTOR", "w", " 97%   0%", "g"),
                ("CREW", "w", " 99%   0%", "g"), ("CARGO", "w", " 98%   0%", "g")]
    eng = [("ENGINE", "w", "", "w"), ("THRUST", "w", "FWD 64%", "g"), ("CONDITION", "w", "91%", "g"), ("POWER DRAW", "w", "1830 KW", "g"),
           ("VOLTAGE", "w", "100%", "g"), ("SPEED", "w", "21 KM/H", "g")]
    rct = [("REACTOR", "w", "", "w"), ("MODE", "w", "AUTO", "g"), ("TEMP", "w", "52%", "g"), ("FISSION", "w", "38%", "g"),
           ("TURBINE", "w", "61%", "g"), ("OUT / LOAD", "w", "3200/3150 KW", "g"), ("ROD 1", "w", "74%", "g")]
    flood = [("HULL FLOODING ENGINE", "a", "", "a"), (" -PUMPS..............MAX", "c", "", "c")]
    breach = [("HULL BREACH ENGINE", "r", "", "r"), (" -DOOR ENGINE.......CLOSE", "c", "", "c"), (" -PUMPS..............MAX", "c", "", "c"),
              (" -REPAIR CREW.......SEND", "c", "", "c"), (" -DIVING SUITS........ON", "c", "", "c")]
    seq = [(ecam(upper=ecam_upper(None), lower=hull(0, "g"), page=4), 1500),
           (ecam(upper=ecam_upper(None), lower=eng, page=0), 1300),
           (ecam(upper=ecam_upper(None), lower=rct, page=1), 1300),
           (ecam(upper=ecam_upper(flood), lower=hull(42, "a"), caut=True, page=4), 1600),
           (ecam(upper=ecam_upper(flood), lower=hull(42, "a"), page=4), 900)]
    for i in range(6):   # MASTER WARN flashes until pressed
        seq.append((ecam(upper=ecam_upper(breach), lower=hull(58, "r", " BRCH"), warn=i % 2 == 0, page=4), 500))
    seq.append((ecam(upper=ecam_upper(breach), lower=hull(58, "r", " BRCH"), page=4), 1400))
    return [(card(f, "ECAM", 0.9), ms) for f, ms in seq]


LIVE = dict(
    mcdu=lambda p: mcdu(p, ["F-PLN  NAV  AP1", "TO MSN1   C074", "2.4KM ETA 0412", "SPD 21 ALT-2400", "TCAS TA/RA", ""], GREEN),
    fcu=lambda p: fcu(p, ("---", "---", "-2400", "----"), ("AP1",)),
    tcas=lambda p: tcas(p),
    ecam=lambda p: ecam(p, ecam_upper(None), [("HULL", "w", "", "w"), ("ROOM", "w", "O2  H2O", "w"), ("COMMAND", "w", " 98%   0%", "g"),
                                              ("ENGINE", "w", " 96%   0%", "g"), ("REACTOR", "w", " 97%   0%", "g")], page=4),
    speaker=lambda p: speaker(p),
    remote=lambda p: remote(p, "ON", 12, GREEN),
)


def paints_frames():
    """The units tiled on the editor's grid (16 px squares; one square is 100 px on the sheets), in each paint."""
    M = 50 * K   # one grid square on the sheet
    block = {"ecam": (0, 0), "speaker": (0, 5), "mcdu": (3, 0), "tcas": (3, 4), "fcu": (6, 0)}
    frames = []
    for paint, label in (("olive", "Olive"), ("navy", "Navy grey"), ("black", "Black")):
        W, H = 13 * M, 7 * M
        bg = backdrop(W, H, grid=M, rings=False)
        x0, y0 = M, M // 2
        for name, (gx, gy) in block.items():
            im = LIVE[name](paint)
            bg.alpha_composite(im, (x0 + gx * M, y0 + gy * M))
        rem = LIVE["remote"](paint)   # carried, not on the grid
        bg.alpha_composite(rem, (x0 + 10 * M + 30, y0 + 2 * M + 40))
        bg = bg.resize((W // 2, H // 2), Image.LANCZOS)
        d = ImageDraw.Draw(bg)
        f = ui_font(22)
        d.text(((x0 + 10 * M + 30 + rem.width // 2) // 2 - d.textlength(label, font=f) / 2, y0 // 2 + 30), label, font=f, fill=(200, 240, 230))
        frames.append((bg.convert("RGB"), 1700))
    return frames


def banner_frames(apu):
    W, H = 1600, 560
    bg = backdrop(W, H)
    d = ImageDraw.Draw(bg)
    d.text((60, 44), "SUB AVIONICS", font=ui_font(64), fill=(235, 245, 245))
    d.text((64, 120), "Airliner avionics for your Barotrauma sub", font=ui_font(28, bold=False), fill=(120, 220, 200))
    target_h = {"mcdu": 260, "fcu": 130, "tcas": 150, "ecam": 290, "remote": 170, "apu": 210}
    still = {k: LIVE[k]("olive") for k in ("mcdu", "fcu", "tcas", "remote")}
    order = ["mcdu", "fcu", "tcas", "ecam", "remote", "apu"]
    size = lambda k, im: (max(1, int(im.width * target_h[k] / im.height)), target_h[k])
    widths = {k: size(k, still[k])[0] for k in still}
    widths["ecam"] = size("ecam", LIVE["ecam"]("olive"))[0]
    widths["apu"] = size("apu", apu.body)[0]
    gap = 34
    x = (W - sum(widths.values()) - gap * (len(order) - 1)) // 2
    place = {}
    for k in order:
        place[k] = (x, H - 40 - target_h[k])
        x += widths[k] + gap
    for k in still:
        bg = glowing(bg, still[k].resize(size(k, still[k]), Image.LANCZOS), *place[k], blur=14, alpha=90)
    rnd = random.Random(3)
    frames, flicker = [], 0.85
    up = ecam_upper([("HULL FLOODING ENGINE", "a", "", "a"), (" -PUMPS..............MAX", "c", "", "c")])
    for i in range(16):
        flicker += (0.75 + 0.2 * rnd.random() - flicker) * 0.3
        f = bg.copy()
        e = ecam("olive", up, [("HULL", "w", "", "w"), ("ROOM", "w", "O2  H2O", "w"), ("ENGINE", "w", " 96%  42%", "a")], caut=i < 8, page=4)
        f = glowing(f, e.resize(size("ecam", e), Image.LANCZOS), *place["ecam"], blur=14, alpha=90)
        a = apu.frame(n=100, egt=480, flap=7, angle=i * 22.5 + 7, avail=True, lit=True, flicker=flicker)
        f = glowing(f, a.resize(size("apu", a), Image.LANCZOS), *place["apu"], blur=14, alpha=90)
        frames.append((f.convert("RGB"), 110))
    return frames


def main():
    os.makedirs(OUT, exist_ok=True)
    for old in ("banner.gif", "mcdu.png", "fcu.png", "tcas.png", "remote.png", "ecam.png", "apu.png"):
        if os.path.exists(f"{OUT}/{old}"):
            os.remove(f"{OUT}/{old}")
    apu = Apu()
    save_gif(f"{OUT}/apu.gif", [(card(f, "APU"), ms) for f, ms in apu_start(apu)])
    save_gif(f"{OUT}/mcdu.gif", mcdu_frames())
    save_gif(f"{OUT}/fcu.gif", fcu_frames())
    save_gif(f"{OUT}/tcas.gif", tcas_frames())
    save_gif(f"{OUT}/remote.gif", remote_frames())
    save_gif(f"{OUT}/ecam.gif", ecam_frames())
    save_gif(f"{OUT}/paints.gif", paints_frames())
    banner_frames(apu)[0][0].save(f"{OUT}/banner.png", optimize=True)   # a still: shown everywhere, at the top of the page
    card(speaker(), "ECAM Speaker").save(f"{OUT}/speaker.png", optimize=True)
    print("wrote", OUT, "with", os.path.basename(MONO), "and", os.path.basename(SMALL))


if __name__ == "__main__":
    main()
