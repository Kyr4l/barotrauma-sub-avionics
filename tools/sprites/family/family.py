# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Kyr4l
# The avionics family: every device of the mod but the APU, drawn in the APU's look, on the game's grid.
# The editor puts an item's top-left corner on the 16 px grid and sizes it sprite x scale; at scale 0.16 with the sheet at
# 2x the drawing, 50 drawing units = 16 px = one module. Each unit's sprite is its casing exactly, a whole number of
# modules, so units placed side by side tile without overlapping. Cables, brackets and handles hang behind the casing.
# Each part's options are drawn together, shown or hidden by the holes {{d.<unit>_<part>_<option>}} (see render_sheets.py
# for the values the game's sheets use, mockup.py for the builder on the design canvas).
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'apu'))
import gen_apu2 as G

M = 50                     # one grid module (16 px in game) in drawing units
MG = 46                    # room round each unit's drawing for what hangs behind it
def f(x): return f'{x:.1f}'
def H(n): return '{{' + n + '}}'
def V(key, i, body): return f'<g style="display:{H("d." + key + "_" + str(i))}">{body}</g>'
def O(body, tag='o'): return f'<g data-o="{tag}">{body}</g>'        # a solid part (for the collision check)
MONO = "font-family=\"'Share Tech Mono',monospace\""
COND = "font-family=\"'Barlow Condensed',sans-serif\""
STEN = "font-family=\"'Black Ops One',Impact,sans-serif\""

FAMILY = [
    ('paint', 'Paint (preview: Olive, Navy grey and Black are each built as their own variant)', ['Olive', 'Navy grey', 'Rust red', 'Safety yellow', 'Off-white', 'Black'], 0),
    ('wear', 'Wear', ['Clean', 'Used', 'Rusty', 'Wrecked'], 0),
    ('edge', 'Corners', ['Rounded', 'Square (seamless in a block)'], 0),
    ('fas', 'Fasteners', ['Hex bolts + rivet rows', 'Hex bolts', 'Slotted screws'], 2),
    ('trim', 'Trim', ['Hazard band', 'Thin yellow line', 'None'], 0),
    ('label', 'Name labels', ['Cream data plate', 'Stencil on the paint', 'Steel plate'], 1),
    ('ink', 'Stencil colour', ['Off-white', 'Yellow', 'Black'], 0),
    ('bezel', 'Screen bezels', ['Steel', 'Black rubber', 'Painted'], 1),
    ('glass', 'Glass', ['Green-black', 'Blue-black', 'Neutral'], 0),
    ('knob', 'Knobs', ['Black, knurled', 'Steel', 'Bakelite with a skirt'], 0),
    ('keycap', 'Keys', ['Dark grey', 'Steel', 'Black with white legends'], 2),
    ('cable', 'Cables (behind)', ['Black rubber', 'Braided steel', 'Hidden'], 2),
]
# id, name, modules w x h (None: not on the grid), in-game size, parts
UNITS = [
    ('mcdu', 'MCDU', (3, 4), [
        ('keypad', 'Keypad', ['Full (6 × 5)', 'Compact (4 × 4)', 'Page keys only (6 × 2)'], 0),
        ('lsk', 'Line keys', ['Steel', 'Black', 'Lit edge'], 1),
        ('hood', 'Screen hood', ['None', 'Glare lip'], 0),
        ('mid', 'Under the screen', ['Plate + vents', 'FAIL · FM · MSG lamps', 'Plate only'], 1),
        ('brt', 'Brightness', ['Knob', 'BRT / DIM keys', 'None'], 1)]),
    ('fcu', 'FCU', (5, 2), [
        ('win', 'Windows', ['One long window', 'Four windows'], 0),
        ('hood', 'Glare lip', ['None', 'Over the windows'], 0),
        ('pb', 'Pushbuttons', ['AP1 · EXPED · APPR', 'AP1 only', 'None'], 0),
        ('legend', 'Knob names', ['Stencil above', 'Steel tags above'], 0),
        ('lamp', 'Power lamp', ['On', 'Off'], 0),
        ('size', 'Size in game', ['5 × 2 (0.8 × 0.32 m)', '4 × 2 (0.64 × 0.32 m)'], 1)]),
    ('tcas', 'TCAS', (3, 2), [
        ('scope', 'Scope', ['Round', 'Square'], 0),
        ('tara', 'TA / RA', ['Two lamps', 'Lit buttons'], 1),
        ('mode', 'Mode window', ['On', 'Off'], 0),
        ('rk', 'Range knob', ['On', 'Off'], 0)]),
    ('ecam', 'ECAM', (3, 5), [
        ('masters', 'MASTER WARN / CAUT', ['At the top', 'At the bottom'], 0),
        ('frames', 'Screen frames', ['Two frames', 'One frame'], 0),
        ('strip', 'Bottom strip (masters at the top)', ['Vents', 'Page keys ENG · RCT · ELEC · BALL · HULL', 'Plain'], 1),
        ('brt', 'Brightness knobs', ['Two, between the screens (two frames)', 'None'], 0)]),
    ('spk', 'ECAM speaker', (3, 1), [
        ('grille', 'Grille', ['Horizontal slots', 'Vertical slots', 'Perforated', 'Round speaker', 'Woven mesh', 'Louvres'], 2),
        ('vol', 'Volume', ['Knob', '+ / − keys', 'Slider', 'None'], 0),
        ('lamp', 'AUDIO lamp', ['Off', 'On'], 1),
        ('mute', 'MUTE key', ['None', 'Lit MUTE key'], 0),
        ('name', 'Name', ['None', 'SPKR', 'AUDIO'], 0),
        ('size', 'Size in game', ['3 × 1 (0.48 × 0.16 m)', '3 × 2 (0.48 × 0.32 m)'], 0)]),
    ('nd', 'ND', (4, 4), [   # the user's ND1-30010000020 as defaults; its size now in grid modules
        ('screen', 'Screen', ['4:3', 'Wide', 'Round scope'], 1),
        ('keys', 'Keys', ['Line keys at the sides', 'Row under the screen', 'None'], 1),
        ('rk', 'Range knob', ['On', 'Off'], 0),
        ('hood', 'Glare lip', ['None', 'On'], 0),
        ('plate', 'Name plate', ['ND', 'NAV DISPLAY', 'None'], 0),
        ('lamp', 'VDR LINK lamp', ['On', 'Off'], 0),
        ('mount', 'Mount (behind)', ['Flush', 'Wall brackets', 'Ceiling arm'], 0),
        ('cab', 'Cables', ['Shown', 'Hidden'], 1),
        ('size', 'Size in game', ['4 × 4 (0.64 m)', '5 × 5 (0.8 m)', '6 × 6 (0.96 m)'], 0),
        ('modes', 'Mode keys', ['MAP · TFC', 'None'], 0),
        ('brt', 'Brightness knob', ['On', 'Off'], 0)]),
    ('vdr', 'VDR', (4, 3), [
        ('shape', 'Case', ['Box with a handle', 'Rounded case', 'Wall cabinet'], 2),
        ('vpaint', 'Paint (orange or yellow: one variant; same as the family: three)', ['Orange', 'Safety yellow', 'Same as the family'], 0),
        ('tape', 'Reflective tape', ['On', 'Off'], 0),
        ('sten', 'Stencil', ['VOYAGE RECORDER, English + French', 'VOYAGE RECORDER, English only', 'VDR', 'None'], 0),
        ('lamps', 'Lamps', ['PWR · REC · FAULT', 'One status lamp', 'None'], 0),
        ('ulb', 'Locator beacon', ['On', 'Off'], 0),
        ('hatch', 'Service hatch', ['Screwed plate', 'Two latches', 'None'], 0),
        ('vmount', 'Mount (behind)', ['Shock mounts', 'Wall bracket', 'Rack tray', 'None'], 0)]),
    ('rem', 'Pilot remote', None, [
        ('ant', 'Antenna', ['Stub', 'Whip', 'None'], 0),
        ('grip', 'Grip', ['Rubber', 'Plain'], 0),
        ('sw', 'Switch', ['Rocker', 'Toggle with a guard'], 0),
        ('screen', 'Window', ['Small', 'Tall'], 1),
        ('strap', 'Wrist strap', ['Off', 'On'], 0)]),
]
PAINTS = {
    'Olive': ('#6f7866', '#58614f', '#3a4135', '#555d4c', '#2e342a'), 'Navy grey': ('#6d7882', '#56616b', '#363f47', '#4f5962', '#2b3238'),
    'Rust red': ('#8a5a48', '#6e4436', '#452a21', '#5e3b2f', '#33201a'), 'Safety yellow': ('#c9a640', '#a8872c', '#6c561c', '#8f7326', '#4f3f14'),
    'Off-white': ('#d4cfbf', '#b9b3a2', '#8a8576', '#a39e8e', '#6d695d'), 'Black': ('#4a4d4e', '#36393a', '#1f2122', '#333637', '#18191a'),
    'Orange': ('#f08a3a', '#d4691c', '#8f420e', '#b65a1c', '#6a3008'),
}
WEARS = {
    'Clean': {'band': '0.3', 'ri': '-9', 'st': '0.01', 'ci': '-9', 'g': '0.15', 'n': '0.06', 'gm': '0.06', 'rs': '0'},
    'Used': dict(G.WEAR_USED, ri='-2.75', st='1.2', gm='0.16', rs='0.02'),
    'Rusty': {'band': '0.7', 'ri': '-2.25', 'st': '3', 'ci': '-7.2', 'g': '0.32', 'n': '0.13', 'gm': '0.24', 'rs': '0.1'},
    'Wrecked': {'band': '1.0', 'ri': '-1.85', 'st': '5', 'ci': '-6.4', 'g': '0.42', 'n': '0.17', 'gm': '0.34', 'rs': '0.22'},
}
GLASS = {'Green-black': ('#040706', '#17211d'), 'Blue-black': ('#04060a', '#141c25'), 'Neutral': ('#060606', '#1c1c1b')}
INKS = {'Off-white': '#e2ddc8', 'Yellow': '#e0b53a', 'Black': '#1c1b17'}
KEYCAPS = {'Dark grey': ('#3a3b37', '#d8d4c2'), 'Steel': ('#9a9d98', '#1c1d1b'), 'Black with white legends': ('#141513', '#f4f2ea')}
INK = H('ink')

# ------------------------------------------------------------------ shared drawing
def defs(p, W, H_, ph):
    wf = G.wear_filter({k: H('w.' + k) for k in ('band', 'ri', 'st', 'ci', 'g')})
    wf = wf.replace('id="v2wear"', f'id="{p}wr"').replace('width="448" height="300"', f'width="{W}" height="{H_}"')
    wf = wf.replace('baseFrequency="0.07"', 'baseFrequency="0.12"').replace('baseFrequency="0.35"', 'baseFrequency="0.55"').replace('stdDeviation="1.3"', 'stdDeviation="0.9"')
    g = lambda i, stops: f'<linearGradient id="{p}{i}" x1="0" y1="0" x2="0" y2="1">' + ''.join(f'<stop offset="{o}" stop-color="{c}"></stop>' for o, c in stops) + '</linearGradient>'
    return ('<defs>'
        + g('pt', [(0, H(ph + '.a')), (0.45, H(ph + '.b')), (1, H(ph + '.c'))]) + g('pd', [(0, H(ph + '.d')), (1, H(ph + '.e'))])
        + g('st', [(0, '#4a4d4c'), (0.18, '#b9bcb8'), (0.32, '#8d918e'), (0.7, '#4f5352'), (1, '#252827')])
        + f'<linearGradient id="{p}sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3a3d3c"></stop><stop offset="0.3" stop-color="#b5b8b4"></stop><stop offset="0.55" stop-color="#7d817e"></stop><stop offset="1" stop-color="#2a2d2c"></stop></linearGradient>'
        + g('rb', [(0, '#2a2a28'), (0.3, '#43433f'), (1, '#121211')]) + g('gl', [(0, H('g.a')), (1, H('g.b'))])
        + f'<linearGradient id="{p}rf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.11"></stop><stop offset="0.45" stop-color="#fff" stop-opacity="0.025"></stop><stop offset="0.46" stop-color="#fff" stop-opacity="0"></stop></linearGradient>'
        + g('cp', [(0, '#cdc8b2'), (1, '#a9a48e')])
        + f'<linearGradient id="{p}tp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f4f4ee"></stop><stop offset="0.45" stop-color="#c9ccc8"></stop><stop offset="0.5" stop-color="#ffffff"></stop><stop offset="1" stop-color="#a7aaa6"></stop></linearGradient>'
        + ''.join(f'<radialGradient id="{p}{i}" cx="0.37" cy="0.31" r="0.78"><stop offset="0" stop-color="{a}"></stop><stop offset="0.5" stop-color="{b}"></stop><stop offset="1" stop-color="{c}"></stop></radialGradient>'
                  for i, a, b, c in (('bo', '#c9c8bd', '#7e7c72', '#3e3d37'), ('kb', '#77796f', '#363832', '#121311'), ('ks', '#f0f0ea', '#9ea19b', '#2b2d2a'), ('kk', '#5a3f2c', '#2a1d14', '#120c08')))
        + f'<radialGradient id="{p}ln" cx="0.4" cy="0.35" r="0.7"><stop offset="0" stop-color="#fff" stop-opacity="0.8"></stop><stop offset="0.3" stop-color="#fff" stop-opacity="0.1"></stop><stop offset="1" stop-color="#000" stop-opacity="0.5"></stop></radialGradient>'
        + f'<pattern id="{p}hz" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="10" fill="#c99a25"></rect><rect x="5" width="5" height="10" fill="#1f1e1a"></rect></pattern>'
        + f'<pattern id="{p}br" width="3" height="3" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><rect width="3" height="3" fill="#8a8c86"></rect><path d="M0 0 L3 3 M3 0 L0 3" stroke="#3a3c38" stroke-width="0.7"></path></pattern>'
        + f'<pattern id="{p}ms" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="4" fill="#0b0b0a"></rect><path d="M0 1 H4 M0 3 H4" stroke="#4a4c47" stroke-width="0.9"></path><path d="M1 0 V4 M3 0 V4" stroke="#2c2e2a" stroke-width="0.9"></path></pattern>'
        + f'<pattern id="{p}pf" width="5" height="5" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="#2b2c29"></rect><circle cx="2.5" cy="2.5" r="1.3" fill="#070707"></circle></pattern>'
        + f'<filter id="{p}gm" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="5" seed="7"></feTurbulence><feColorMatrix type="matrix" values="0 0 0 0 0.10  0 0 0 0 0.09  0 0 0 0 0.06  0 0 0 -2.6 1.45"></feColorMatrix></filter>'
        + f'<filter id="{p}ru" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.13" numOctaves="4" seed="23"></feTurbulence><feColorMatrix type="matrix" values="0 0 0 0 0.40  0 0 0 0 0.18  0 0 0 0 0.07  0 0 0 -16 5.6"></feColorMatrix></filter>'
        + f'<filter id="{p}gn" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="3"></feTurbulence><feColorMatrix type="matrix" values="0 0 0 0 0.15  0 0 0 0 0.15  0 0 0 0 0.13  0 0 0 -1.3 0.85"></feColorMatrix></filter>'
        + f'<filter id="{p}sf" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.3"></feGaussianBlur></filter>'
        + f'<filter id="{p}wh"><feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1 0"></feColorMatrix></filter>'
        + f'<mask id="{p}bm" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H_}"><use href="#{p}body" filter="url(#{p}wh)"></use></mask>'
        + f'<clipPath id="{p}clip"><rect x="0" y="0" width="{W}" height="{H_}"></rect></clipPath>'
        + wf + '</defs>')

def bolt(p, x, y, r=2.1):
    pts = ' '.join(f'{f(x + r*math.cos(math.pi/3*i + 0.3))},{f(y + r*math.sin(math.pi/3*i + 0.3))}' for i in range(6))
    return O(f'<circle cx="{f(x+0.4)}" cy="{f(y+0.7)}" r="{f(r+0.4)}" fill="#000" opacity="0.45"></circle>'
             f'<polygon points="{pts}" fill="url(#{p}bo)" stroke="#1e1d1a" stroke-width="0.5"></polygon><circle cx="{f(x)}" cy="{f(y)}" r="{f(r*0.45)}" fill="#6a685e"></circle>', 'f')
def rivet(p, x, y): return O(f'<circle cx="{f(x)}" cy="{f(y+0.4)}" r="1.65" fill="#000" opacity="0.4"></circle><circle cx="{f(x)}" cy="{f(y)}" r="1.45" fill="url(#{p}bo)"></circle>', 'f')
def screw(p, x, y, r=2.0): return O(f'<circle cx="{f(x)}" cy="{f(y+0.5)}" r="{f(r+0.3)}" fill="#000" opacity="0.35"></circle><circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="url(#{p}bo)" stroke="#3c3a34" stroke-width="0.6"></circle>'
                                    f'<line x1="{f(x-r*0.65)}" y1="{f(y-0.8)}" x2="{f(x+r*0.65)}" y2="{f(y+0.8)}" stroke="#3c3a34" stroke-width="0.7"></line>', 'f')
def sten(x, y, text, size=7, col=None, op=0.85, anchor='start', ls=0.5):
    return f'<text x="{f(x)}" y="{f(y)}" {STEN} font-size="{f(size)}" fill="{col or INK}" opacity="{op}" letter-spacing="{ls}" text-anchor="{anchor}">{text}</text>'

def casing(p, W, H_, ph='pt'):
    out = ''
    for i, r in ((0, 4.5), (1, 1)):
        out += V('fam_edge', i, f'<rect x="0.8" y="0.8" width="{W-1.6}" height="{H_-1.6}" rx="{r}" fill="url(#{p}{ph})" stroke="#141612" stroke-width="1.6"></rect>'
                 f'<path d="M{r+1} 2.3 H{W-r-1} M2.3 {r+1} V{H_-r-1}" stroke="#fff" stroke-width="1" opacity="0.22" fill="none"></path>'
                 f'<path d="M{r+1} {H_-2.4} H{W-r-1} M{W-2.4} {r+1} V{H_-r-1}" stroke="#000" stroke-width="1.3" opacity="0.4" fill="none"></path>')
    return out

FAS_IN, FAS_R = 7, 3.0   # corner fasteners: inset from the corner, radius
def fasteners(p, W, H_, rows=True):
    k, r = FAS_IN, FAS_R
    c = [(k, k), (W-k, k), (k, H_-k), (W-k, H_-k)]
    rv = ''
    if rows:
        e = k + r + 4.5
        n = max(2, int((W - 2 * e) // 12))
        for i in range(n + 1):
            xx = e + i * (W - 2 * e) / n
            rv += rivet(p, xx, 3.2) + rivet(p, xx, H_ - 3.2)
    return (V('fam_fas', 0, ''.join(bolt(p, a, b, r) for a, b in c) + rv) + V('fam_fas', 1, ''.join(bolt(p, a, b, r) for a, b in c))
            + V('fam_fas', 2, ''.join(screw(p, a, b, r) for a, b in c)))

def trim(p, W, y=8, h=6):
    band = O(f'<rect x="12" y="{y}" width="{W-24}" height="{h}" rx="1.2" fill="url(#{p}hz)"></rect><rect x="12" y="{y}" width="{W-24}" height="1.1" fill="#000" opacity="0.4"></rect>', 't')
    line = O(f'<rect x="12" y="{y + 2}" width="{W-24}" height="1.6" fill="#c99a25"></rect><rect x="12" y="{y + 3.6}" width="{W-24}" height="0.6" fill="#000" opacity="0.35"></rect>', 't')
    return V('fam_trim', 0, band) + V('fam_trim', 1, line)

def label(p, x, y, w, h, text, size=None):
    s = size or min(h * 0.7, 8.5)
    ty = y + h / 2 + s * 0.36
    plate = O(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="1.1" fill="url(#{p}cp)" stroke="#2a2925" stroke-width="0.6"></rect>'
              f'<rect x="{f(x+1)}" y="{f(y+0.8)}" width="{f(w-2)}" height="0.8" fill="#fff" opacity="0.35"></rect>'
              + ''.join(f'<circle cx="{f(a)}" cy="{f(b)}" r="0.7" fill="#4d4a40"></circle>' for a in (x+2, x+w-2) for b in (y+2, y+h-2))
              + sten(x + w/2, ty, text, s, '#24231e', 0.92, 'middle'), 'l')
    st = O(sten(x + w/2, ty, text, s * 1.05, None, 0.85, 'middle'), 'l')
    steel = O(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="1" fill="url(#{p}st)" stroke="#1b1c1a" stroke-width="0.6"></rect>'
              f'<text x="{f(x+w/2)}" y="{f(ty+0.5)}" {MONO} font-size="{f(s)}" fill="#fff" opacity="0.35" text-anchor="middle">{text}</text>'
              f'<text x="{f(x+w/2)}" y="{f(ty)}" {MONO} font-size="{f(s)}" fill="#1c1d1b" text-anchor="middle">{text}</text>', 'l')
    return V('fam_label', 0, plate) + V('fam_label', 1, st) + V('fam_label', 2, steel)

def bezel(p, x, y, w, h, r=2.5, round_=False):
    if round_:
        cx, cy, rr = x, y, w
        return O(V('fam_bezel', 0, f'<circle cx="{cx}" cy="{cy}" r="{rr+4.5}" fill="url(#{p}st)" stroke="#111" stroke-width="0.8"></circle>')
                 + V('fam_bezel', 1, f'<circle cx="{cx}" cy="{cy}" r="{rr+4}" fill="url(#{p}rb)" stroke="#000" stroke-width="0.8"></circle>')
                 + V('fam_bezel', 2, f'<circle cx="{cx}" cy="{cy}" r="{rr+4}" fill="url(#{p}pd)" stroke="#111" stroke-width="0.8"></circle>')
                 + f'<circle cx="{cx}" cy="{cy}" r="{rr+1.2}" fill="#0b0c0b"></circle>', 'b')
    return O(V('fam_bezel', 0, f'<rect x="{f(x-4.5)}" y="{f(y-4.5)}" width="{f(w+9)}" height="{f(h+9)}" rx="{r+2}" fill="url(#{p}st)" stroke="#111" stroke-width="0.8"></rect>'
                               + ''.join(f'<circle cx="{f(a)}" cy="{f(b)}" r="1" fill="url(#{p}bo)" stroke="#111" stroke-width="0.4"></circle>' for a in (x-2.3, x+w+2.3) for b in (y-2.3, y+h+2.3)))
             + V('fam_bezel', 1, f'<rect x="{f(x-4)}" y="{f(y-4)}" width="{f(w+8)}" height="{f(h+8)}" rx="{r+3}" fill="url(#{p}rb)" stroke="#000" stroke-width="0.8"></rect>')
             + V('fam_bezel', 2, f'<rect x="{f(x-4)}" y="{f(y-4)}" width="{f(w+8)}" height="{f(h+8)}" rx="{r+2}" fill="url(#{p}pd)" stroke="#111" stroke-width="0.8"></rect>')
             + f'<rect x="{f(x-1.2)}" y="{f(y-1.2)}" width="{f(w+2.4)}" height="{f(h+2.4)}" rx="{r}" fill="#0b0c0b"></rect>', 'b')

def glass(p, x, y, w, h, r=1.5, round_=False):
    if round_: return f'<circle cx="{x}" cy="{y}" r="{w}" fill="url(#{p}gl)"></circle>'
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{r}" fill="url(#{p}gl)"></rect>'
def glass_over(p, x, y, w, h, r=1.5, round_=False):
    if round_: return f'<circle cx="{x}" cy="{y}" r="{w}" fill="url(#{p}rf)"></circle>'
    return (f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{r}" fill="url(#{p}rf)"></rect>'
            f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="2.2" fill="#000" opacity="0.4"></rect>')

def knob(p, x, y, r=8):
    # the family's knob; its size with the skirt is r + 3.6 whatever the design (the collision check uses the biggest)
    sh = f'<circle cx="{f(x+0.6)}" cy="{f(y+1.5)}" r="{f(r+1)}" fill="#000" opacity="0.45" filter="url(#{p}sf)"></circle>'
    k0 = (f'<circle cx="{x}" cy="{y}" r="{f(r+1.2)}" fill="#1a1b19"></circle><circle cx="{x}" cy="{y}" r="{r}" fill="url(#{p}kb)"></circle>'
          f'<circle cx="{x}" cy="{y}" r="{f(r-0.6)}" fill="none" stroke="#080908" stroke-width="1.3" stroke-dasharray="0.9 1.2" opacity="0.85"></circle>'
          f'<circle cx="{x}" cy="{y}" r="{f(r*0.55)}" fill="url(#{p}kb)" stroke="#000" stroke-width="0.4"></circle>'
          f'<line x1="{x}" y1="{f(y-r*0.12)}" x2="{x}" y2="{f(y-r+1.4)}" stroke="#e8e4d6" stroke-width="1.4" stroke-linecap="round"></line>')
    k1 = (f'<circle cx="{x}" cy="{y}" r="{f(r+1)}" fill="#2a2c2b"></circle><circle cx="{x}" cy="{y}" r="{r}" fill="url(#{p}ks)" stroke="#2a2c2b" stroke-width="0.6"></circle>'
          f'<line x1="{x}" y1="{f(y-r*0.2)}" x2="{x}" y2="{f(y-r+1.2)}" stroke="#1d1e1c" stroke-width="1.5" stroke-linecap="round"></line>')
    ticks = ''.join(f'<line x1="{f(x+(r+2.2)*math.sin(a))}" y1="{f(y-(r+2.2)*math.cos(a))}" x2="{f(x+(r+3.4)*math.sin(a))}" y2="{f(y-(r+3.4)*math.cos(a))}" stroke="#e8e4d6" stroke-width="0.6" opacity="0.7"></line>'
                    for a in [(-2.4 + i * 0.6) for i in range(9)])
    k2 = (ticks + f'<circle cx="{x}" cy="{y}" r="{f(r+1.6)}" fill="url(#{p}kk)" stroke="#0a0705" stroke-width="0.6"></circle>'
          f'<circle cx="{x}" cy="{y}" r="{f(r*0.62)}" fill="url(#{p}kk)" stroke="#000" stroke-width="0.5"></circle>'
          f'<path d="M{x} {f(y-r-1.4)} L{f(x-1.4)} {f(y-r*0.62)} H{f(x+1.4)} Z" fill="#e8e4d6"></path>')
    hit = f'<circle cx="{x}" cy="{y}" r="{f(r+3.4)}" fill="none"></circle>'   # the biggest design, for the check
    return O(hit + sh + V('fam_knob', 0, k0) + V('fam_knob', 1, k1) + V('fam_knob', 2, k2), 'k')

def lamp(p, cx, cy, r, col, glow):
    return O(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r+4)}" fill="{col}" opacity="{glow}" filter="url(#{p}sf)" data-glow="1"></circle>'
             f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r+2.2)}" fill="url(#{p}st)"></circle><circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r+0.9)}" fill="#191a17"></circle>'
             f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{col}"></circle><circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="url(#{p}ln)"></circle>', 'm')

def key(p, x, y, w, h, txt='', fs=4.2, top=None, tc=None):
    top = top or H('kc.a'); tc = tc or H('kc.b')
    return O(f'<rect x="{f(x)}" y="{f(y+0.9)}" width="{f(w)}" height="{f(h)}" rx="1.3" fill="#000" opacity="0.5"></rect>'
             f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="1.3" fill="{top}" stroke="#0d0d0c" stroke-width="0.5"></rect>'
             f'<rect x="{f(x+0.8)}" y="{f(y+0.6)}" width="{f(w-1.6)}" height="{f(h*0.33)}" rx="0.8" fill="#fff" opacity="0.12"></rect>'
             + (f'<text x="{f(x+w/2)}" y="{f(y+h/2+fs*0.36)}" {COND} font-weight="600" font-size="{f(fs)}" fill="{tc}" text-anchor="middle">{txt}</text>' if txt else ''), 'y')

def litkey(p, x, y, w, h, top_txt, bot_txt, col, on, fs=None):
    fs = fs or h * 0.34
    t = (f'<text x="{f(x+w/2)}" y="{f(y+h*(0.43 if bot_txt else 0.62))}" {COND} font-weight="700" font-size="{f(fs)}" fill="{col}" text-anchor="middle">{top_txt}</text>'
         + (f'<text x="{f(x+w/2)}" y="{f(y+h*0.83)}" {COND} font-weight="700" font-size="{f(fs)}" fill="{col}" text-anchor="middle">{bot_txt}</text>' if bot_txt else ''))
    return O(f'<rect x="{f(x-1.4)}" y="{f(y-1.4)}" width="{f(w+2.8)}" height="{f(h+2.8)}" rx="2" fill="url(#{p}st)"></rect>'
             f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="1.2" fill="#121311"></rect>'
             f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="1.2" fill="{col}" opacity="{on}"></rect>' + t
             + f'<rect x="{f(x+1)}" y="{f(y+0.8)}" width="{f(w-2)}" height="{f(h*0.28)}" rx="0.8" fill="#fff" opacity="0.08"></rect>', 'y')

def vents(x, y, n, w):
    return O(''.join(f'<rect x="{f(x)}" y="{f(y+i*3.3)}" width="{f(w)}" height="1.6" rx="0.8" fill="#151613"></rect><rect x="{f(x)}" y="{f(y+i*3.3+1.7)}" width="{f(w)}" height="0.6" fill="#fff" opacity="0.15"></rect>' for i in range(n)), 'v')

def cables(p, x0, y0, n, span, drop):
    # behind the casing: out of its bottom edge and down (in a block the unit below covers them)
    rub = brd = ''
    for i in range(n):
        x = x0 + i * span / max(n - 1, 1)
        d = f'M{f(x)} {y0-8} L{f(x)} {y0} C{f(x-6)} {f(y0+drop*0.9)} {f(x+11)} {f(y0+drop)} {f(x+4+i*2)} {f(y0+drop+5)}'
        rub += (f'<path d="{d}" stroke="#0c0d0c" stroke-width="3.8" fill="none" stroke-linecap="round"></path><path d="{d}" stroke="#34383a" stroke-width="2.4" fill="none" stroke-linecap="round"></path>'
                f'<path d="{d}" stroke="#8a9090" stroke-width="0.6" fill="none" stroke-linecap="round" opacity="0.5" transform="translate(-0.6,-0.4)"></path>')
        brd += f'<path d="{d}" stroke="#121311" stroke-width="4" fill="none" stroke-linecap="round"></path><path d="{d}" stroke="url(#{p}br)" stroke-width="2.6" fill="none" stroke-linecap="round"></path>'
    return V('fam_cable', 0, rub) + V('fam_cable', 1, brd)

def scr(body): return f'<g opacity="{H("lit.o")}" data-scr="1">{body}</g>'

def unit_svg(p, W, H_, back, body, top, ph='p', mode='both'):
    # mode: both (preview), back (only what hangs behind), main (only the casing's rect, clipped as in game)
    vb = f'{-MG} {-MG} {W + 2*MG} {H_ + 2*MG}'
    s = f'<svg viewBox="{vb}" width="100%" style="display:block" data-w="{W}" data-h="{H_}">' + defs(p, W, H_, ph)
    if mode in ('both', 'back'):
        s += f'<g data-back="1">{back}</g>'
    if mode in ('both', 'main'):
        s += (f'<g data-main="1" clip-path="url(#{p}clip)"><g id="{p}body">{body}</g>'
              f'<use href="#{p}body" filter="url(#{p}wr)" pointer-events="none"></use>'
              f'<g mask="url(#{p}bm)" pointer-events="none">'
              f'<rect x="0" y="0" width="{W}" height="{H_}" filter="url(#{p}gm)" opacity="{H("w.gm")}"></rect>'
              f'<rect x="0" y="0" width="{W}" height="{H_}" filter="url(#{p}ru)" opacity="{H("w.rs")}"></rect>'
              f'<rect x="0" y="0" width="{W}" height="{H_}" filter="url(#{p}gn)" opacity="{H("w.n")}"></rect></g>'
              f'{top}</g>')
    if mode == 'both':
        grid = ''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="{H_}" stroke="#5bc0ff" stroke-width="0.6" stroke-dasharray="3 3"></line>' for x in range(M, W, M))
        grid += ''.join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#5bc0ff" stroke-width="0.6" stroke-dasharray="3 3"></line>' for y in range(M, H_, M))
        s += f'<g style="display:{H("gridOn")}" pointer-events="none"><rect x="0" y="0" width="{W}" height="{H_}" fill="none" stroke="#5bc0ff" stroke-width="1"></rect>{grid}</g>'
    return s + '</svg>'

# ------------------------------------------------------------------ the units (W x H in drawing units, 50 = one module)
def mcdu(p, mode):
    W, Hh = 150, 200
    back = cables(p, 52, Hh, 3, 40, 14)
    b = casing(p, W, Hh) + trim(p, W) + fasteners(p, W, Hh)
    b += V('mcdu_hood', 1, O(f'<path d="M24 25 L30 17 H120 L126 25 Z" fill="url(#{p}pd)" stroke="#111" stroke-width="0.8"></path>', 'h'))
    b += bezel(p, 30, 30, 90, 66)
    for i in range(6):
        y = 32 + i * 11
        for x in (9, 130):
            b += V('mcdu_lsk', 0, key(p, x, y, 11, 6, top='#9a9d98')) + V('mcdu_lsk', 1, key(p, x, y, 11, 6, top='#191a18'))
            b += V('mcdu_lsk', 2, key(p, x, y, 11, 6, top='#191a18') + f'<rect x="{x+0.5}" y="{y+4.6}" width="10" height="1" fill="#3ee07a" opacity="{H("lit.k")}"></rect>')
    # the strip under the screen: y 104-116
    b += V('mcdu_mid', 0, label(p, 10, 105, 36, 11, 'MCDU') + vents(52, 106, 3, 46))
    b += V('mcdu_mid', 1, label(p, 10, 105, 36, 11, 'MCDU') + lamp(p, 60, 110.5, 2.6, H('l.a0'), H('l.a0g')) + lamp(p, 79, 110.5, 2.6, H('l.a0'), H('l.a0g')) + lamp(p, 98, 110.5, 2.6, H('l.a0'), H('l.a0g'))
                       + sten(60, 119.2, 'FAIL', 3.4, None, 0.85, 'middle', 0.2) + sten(79, 119.2, 'FM', 3.4, None, 0.85, 'middle', 0.2) + sten(98, 119.2, 'MSG', 3.4, None, 0.85, 'middle', 0.2))
    b += V('mcdu_mid', 2, label(p, 10, 105, 36, 11, 'MCDU'))
    b += V('mcdu_brt', 0, knob(p, 132, 110, 4.6))
    b += V('mcdu_brt', 1, key(p, 113, 104, 13, 6, 'BRT', 3.6) + key(p, 113, 112, 13, 6, 'DIM', 3.6) + key(p, 129, 104, 13, 6, '▲', 3.6) + key(p, 129, 112, 13, 6, '▼', 3.6))
    full = ''.join(key(p, 10 + c * 22, 125 + r * 13.4, 19, 10) for c in range(6) for r in range(5))
    comp = ''.join(key(p, 11 + c * 33, 126 + r * 16.5, 29, 12.5) for c in range(4) for r in range(4))
    pages = ''.join(key(p, 10 + c * 22, 126 + r * 15, 19, 11, t, 3.6) for r, row in enumerate([['DIR', 'PROG', 'PERF', 'INIT', 'DATA', 'F-PLN'], ['RAD', 'FUEL', 'SEC', 'ATC', 'MENU', 'AIRP']]) for c, t in enumerate(row))
    pages += vents(30, 162, 6, 90)
    b += V('mcdu_keypad', 0, full) + V('mcdu_keypad', 1, comp) + V('mcdu_keypad', 2, pages)
    t = glass(p, 30, 30, 90, 66)
    lines = ['  F-PLN', 'ORIGIN', ' MSN1', ' MSN2', ' END']
    t += scr(''.join(f'<text x="34" y="{41 + i * 12}" {MONO} font-size="8" fill="{"#fff" if i == 0 else "#3ee07a"}" xml:space="preserve">{x}</text>' for i, x in enumerate(lines)))
    t += glass_over(p, 30, 30, 90, 66)
    return unit_svg(p, W, Hh, back, b, t, mode=mode)

FCU_G = {
    5: dict(W=250, cells=[36, 80, 124, 168], win=(14, 176), cw=32, hood=(10, 14, 190, 194), fs=13, lab=(14, 34), ven=(54, 44),
            pb=(202, 38), pbv=(204, 34), lamp=228, pwr=219, cab=(90, 5, 60)),
    4: dict(W=200, cells=[30, 64, 98, 132], win=(12, 138), cw=24, hood=(8, 12, 150, 154), fs=11, lab=(12, 30), ven=(48, 36),
            pb=(159, 30), pbv=(161, 26), lamp=177, pwr=168, cab=(70, 4, 50)),
}
def fcu(p, mode, n=5):
    G = FCU_G[n]; W, Hh = G['W'], 100
    cells = G['cells']
    back = cables(p, G['cab'][0], Hh, G['cab'][1], G['cab'][2], 12)
    b = casing(p, W, Hh) + trim(p, W) + fasteners(p, W, Hh)
    names = ['SPD', 'HDG', 'ALT', 'V/S']
    b += V('fcu_legend', 0, ''.join(O(sten(x, 24, t, 6, None, 0.85, 'middle'), 'l') for x, t in zip(cells, names)))
    b += V('fcu_legend', 1, ''.join(O(f'<rect x="{x-10}" y="17.5" width="20" height="8" rx="1" fill="url(#{p}st)" stroke="#111" stroke-width="0.5"></rect>'
                                     f'<text x="{x}" y="23.7" {MONO} font-size="6" fill="#1c1d1b" text-anchor="middle">{t}</text>', 'l') for x, t in zip(cells, names)))
    wx, ww = G['win']; cw = G['cw']
    b += V('fcu_win', 0, bezel(p, wx, 34, ww, 18)) + V('fcu_win', 1, ''.join(bezel(p, x - cw / 2, 34, cw, 18) for x in cells))
    h0, h1, h2, h3 = G['hood']
    b += V('fcu_hood', 1, O(f'<path d="M{h0} 33 L{h1} 29.8 H{h2} L{h3} 33 Z" fill="url(#{p}pd)" stroke="#111" stroke-width="0.6"></path>', 'h'))
    b += ''.join(knob(p, x, 70, 8) for x in cells)
    b += label(p, G['lab'][0], 83, G['lab'][1], 10, 'FCU') + vents(G['ven'][0], 85, 3, G['ven'][1])
    on = H('lit.ap'); px, pw = G['pb']
    pbs = litkey(p, px, 20, pw, 15, 'AP1', '', '#3ee07a', on, 7) + litkey(p, px, 42, pw, 15, 'EXPED', '', '#3ee07a', 0, 7) + litkey(p, px, 64, pw, 15, 'APPR', '', '#7fd8ff', 0, 7)
    b += V('fcu_pb', 0, pbs) + V('fcu_pb', 1, litkey(p, px, 42, pw, 15, 'AP1', '', '#3ee07a', on, 7))
    b += V('fcu_pb', 2, vents(G['pbv'][0], 30, 12, G['pbv'][1]))
    t = V('fcu_win', 0, glass(p, wx, 34, ww, 18)) + V('fcu_win', 1, ''.join(glass(p, x - cw / 2, 34, cw, 18) for x in cells))
    t += scr(''.join(f'<text x="{x}" y="{47 if G["fs"] < 13 else 48}" {COND} font-weight="600" font-size="{G["fs"]}" fill="#f0a830" text-anchor="middle">{v}</text>' for x, v in zip(cells, ['---', '090', '2400', '+0'])))
    t += V('fcu_win', 0, glass_over(p, wx, 34, ww, 18)) + V('fcu_win', 1, ''.join(glass_over(p, x - cw / 2, 34, cw, 18) for x in cells))
    t += V('fcu_lamp', 0, lamp(p, G['lamp'], 89, 3.2, H('l.g'), H('l.gg')) + O(sten(G['pwr'], 91, 'PWR', 4.2, None, 0.85, 'end'), 'l'))
    return unit_svg(p, W, Hh, back, b, t, mode=mode)

def fcu4(p, mode): return fcu(p, mode, 4)

def tcas(p, mode):
    W, Hh = 150, 100
    back = cables(p, 64, Hh, 2, 22, 10)
    b = casing(p, W, Hh) + trim(p, W) + fasteners(p, W, Hh)
    b += V('tcas_scope', 0, bezel(p, 42, 57, 26, 0, round_=True)) + V('tcas_scope', 1, bezel(p, 17, 32, 50, 50))
    b += V('tcas_mode', 0, bezel(p, 86, 25, 52, 13))
    b += V('tcas_tara', 0, O(sten(97, 64, 'TA', 5.5, None, 0.85, 'middle'), 'l') + O(sten(125, 64, 'RA', 5.5, None, 0.85, 'middle'), 'l'))
    b += label(p, 84, 80, 34, 10, 'TCAS')
    b += V('tcas_rk', 0, knob(p, 128, 84, 4.8))
    t = V('tcas_scope', 0, glass(p, 42, 57, 26, 0, round_=True)) + V('tcas_scope', 1, glass(p, 17, 32, 50, 50))
    t += V('tcas_mode', 0, glass(p, 86, 25, 52, 13))
    t += scr(f'<circle cx="42" cy="57" r="12" fill="none" stroke="#7fd8ff" stroke-width="0.8" stroke-dasharray="1.5 1.5"></circle><path d="M42 52 L45 60 L42 58.5 L39 60 Z" fill="#fff"></path>'
             f'<path d="M56 47 l2.5 2.5 l-2.5 2.5 l-2.5 -2.5 Z" fill="#ffb020"></path>' + V('tcas_mode', 0, f'<text x="112" y="34.5" {MONO} font-size="8" fill="#3ee07a" text-anchor="middle">TA/RA</text>'))
    t += V('tcas_scope', 0, glass_over(p, 42, 57, 26, 0, round_=True)) + V('tcas_scope', 1, glass_over(p, 17, 32, 50, 50)) + V('tcas_mode', 0, glass_over(p, 86, 25, 52, 13))
    t += V('tcas_tara', 0, lamp(p, 97, 52, 4, H('l.a'), H('l.ag')) + lamp(p, 125, 52, 4, H('l.r'), H('l.rg')))
    t += V('tcas_tara', 1, litkey(p, 86, 45, 22, 15, 'TA', '', '#ffb020', H('lit.ta'), 7) + litkey(p, 114, 45, 22, 15, 'RA', '', '#ff5a4f', 0, 7))
    return unit_svg(p, W, Hh, back, b, t, mode=mode)

ECAM_KEYS = ['ENG', 'RCT', 'ELEC', 'BALL', 'HULL']   # the ECAM's own pages (EcamPage), lit in game when shown
def ecam(p, mode):
    W, Hh = 150, 250
    back = cables(p, 52, Hh, 3, 40, 12)
    b = casing(p, W, Hh) + trim(p, W) + fasteners(p, W, Hh)
    b += V('ecam_masters', 0, label(p, 12, 21, 38, 11, 'ECAM')) + V('ecam_masters', 1, label(p, 12, 21, 38, 11, 'ECAM') + vents(60, 22, 3, 76))
    b += V('ecam_frames', 0, bezel(p, 17, 44, 116, 76) + bezel(p, 17, 146, 116, 72))
    b += V('ecam_frames', 1, bezel(p, 17, 44, 116, 174))
    b += V('ecam_frames', 0, V('ecam_brt', 0, knob(p, 30, 133, 3.6) + knob(p, 120, 133, 3.6) + O(sten(75, 135, 'BRT', 4, None, 0.8, 'middle'), 'l')))
    strip = V('ecam_strip', 0, vents(40, 228, 3, 70)) + V('ecam_strip', 1, ''.join(key(p, 13 + i * 25.4, 227, 22, 11, t, 4) for i, t in enumerate(ECAM_KEYS)))
    b += V('ecam_masters', 0, strip)
    t = V('ecam_frames', 0, glass(p, 17, 44, 116, 76) + glass(p, 17, 146, 116, 72)) + V('ecam_frames', 1, glass(p, 17, 44, 116, 174))
    memo = [('#fff', 'ENG 1'), ('#3ee07a', 'AUTOSONAR LTD'), ('#ffb020', 'VDR DEGRADED')]
    t += scr(''.join(f'<text x="22" y="{58 + i * 11}" {MONO} font-size="8" fill="{c}">{x}</text>' for i, (c, x) in enumerate(memo))
             + f'<text x="22" y="158" {MONO} font-size="8" fill="#fff">ELEC</text><rect x="22" y="165" width="40" height="18" fill="none" stroke="#3ee07a" stroke-width="0.8"></rect>')
    t += V('ecam_frames', 0, glass_over(p, 17, 44, 116, 76) + glass_over(p, 17, 146, 116, 72)) + V('ecam_frames', 1, glass_over(p, 17, 44, 116, 174))
    mw = lambda y: litkey(p, 60, y, 34, 17, 'MASTER', 'WARN', '#ff5a4f', H('lit.mw')) + litkey(p, 101, y, 34, 17, 'MASTER', 'CAUT', '#ffb020', H('lit.mc'))
    t += V('ecam_masters', 0, mw(18)) + V('ecam_masters', 1, mw(226))
    return unit_svg(p, W, Hh, back, b, t, mode=mode)

def grille(p, G):
    x, y, w, h = G
    frame = f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="3" fill="#121311" stroke="#000" stroke-width="0.8"></rect>'
    n = int((h - 6) // 4.4)
    hs = frame + ''.join(f'<rect x="{f(x+5)}" y="{f(y + (h - n * 4.4) / 2 + i * 4.4 + 1)}" width="{f(w-10)}" height="2.2" rx="1.1" fill="#030303"></rect>' for i in range(n))
    m = int((w - 8) // 6.4)
    vs = frame + ''.join(f'<rect x="{f(x + (w - m * 6.4) / 2 + i * 6.4 + 1.6)}" y="{f(y+4)}" width="3.2" height="{f(h-8)}" rx="1.5" fill="#030303"></rect>' for i in range(m))
    pf = f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="3" fill="url(#{p}pf)" stroke="url(#{p}st)" stroke-width="2"></rect>'
    r = min(w, h) / 2 - 1.5; cx, cy = x + w / 2, y + h / 2
    side = (w - 2 * r) / 2 - 4
    rd = (f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="url(#{p}st)"></circle><circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r-2.5)}" fill="url(#{p}pf)"></circle>'
          + ''.join(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * k)}" fill="none" stroke="#3a3c38" stroke-width="1.1"></circle>' for k in (0.35, 0.65))
          + f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r*0.18)}" fill="url(#{p}kb)"></circle>')
    if side >= 10:
        nv = int((h - 4) // 3.3)
        rd += vents(x + 1, y + (h - nv * 3.3) / 2, nv, side) + vents(x + w - 1 - side, y + (h - nv * 3.3) / 2, nv, side)
    ms = f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="3" fill="url(#{p}ms)" stroke="url(#{p}st)" stroke-width="2"></rect>'
    nl = int((h - 6) // 5)
    lv = frame + ''.join(f'<rect x="{f(x+3)}" y="{f(y + 3 + i * 5)}" width="{f(w-6)}" height="3.4" rx="0.6" fill="url(#{p}pd)"></rect>'
                         f'<rect x="{f(x+3)}" y="{f(y + 3 + i * 5)}" width="{f(w-6)}" height="0.7" fill="#fff" opacity="0.25"></rect>' for i in range(nl))
    return ''.join(V('spk_grille', i, O(g, 'g')) for i, g in enumerate([hs, vs, pf, rd, ms, lv]))

def speaker(p, mode, big=False):
    W, Hh = 150, (100 if big else 50)
    back = cables(p, 64, Hh, 2, 22, 8)
    b = casing(p, W, Hh) + fasteners(p, W, Hh)
    if big:
        b += trim(p, W)
        g1, g2, lab = (12, 20, 84, 68), (12, 20, 84, 52), (12, 77, 40, 11, None)
    else:   # too short for a trim band
        g1, g2, lab = (12, 8, 84, 34), (46, 8, 50, 34), (12, 19.5, 28, 11, 6)
    b += V('spk_name', 0, grille(p, g1))
    for i, nm in ((1, 'SPKR'), (2, 'AUDIO')):
        b += V('spk_name', i, grille(p, g2) + label(p, *lab[:4], nm, lab[4]))
    if big:
        b += V('spk_vol', 0, knob(p, 121, 36, 7) + O(sten(121, 57, 'VOL', 5, None, 0.85, 'middle'), 'l'))
        b += V('spk_vol', 1, key(p, 106, 24, 30, 12, '+', 7) + key(p, 106, 40, 30, 12, '−', 7))
        b += V('spk_vol', 2, O(f'<rect x="118" y="22" width="6" height="34" rx="3" fill="#0b0c0b" stroke="#000" stroke-width="0.6"></rect>'
                               f'<rect x="113" y="33" width="16" height="7" rx="1.5" fill="url(#{p}st)" stroke="#111" stroke-width="0.6"></rect><rect x="113" y="36" width="16" height="1" fill="#1c1d1b"></rect>', 'k'))
        t = V('spk_lamp', 1, lamp(p, 111, 69, 2.6, H('l.g'), H('l.gg')) + O(sten(117, 70.6, 'AUDIO', 3.8, None, 0.85, 'start', 0.1), 'l'))
        t += V('spk_mute', 1, litkey(p, 106, 77, 30, 12, 'MUTE', '', '#ffb020', 0, 5))
    else:
        b += V('spk_vol', 0, knob(p, 111, 19, 5) + O(sten(111, 39.5, 'VOL', 4.4, None, 0.85, 'middle'), 'l'))
        b += V('spk_vol', 1, key(p, 102, 9, 18, 13, '+', 6) + key(p, 102, 27, 18, 13, '−', 6))
        b += V('spk_vol', 2, O(f'<rect x="108" y="9" width="6" height="32" rx="3" fill="#0b0c0b" stroke="#000" stroke-width="0.6"></rect>'
                               f'<rect x="103" y="19" width="16" height="7" rx="1.5" fill="url(#{p}st)" stroke="#111" stroke-width="0.6"></rect><rect x="103" y="22" width="16" height="1" fill="#1c1d1b"></rect>', 'k'))
        t = V('spk_lamp', 1, lamp(p, 131.5, 14, 2.3, H('l.g'), H('l.gg')) + O(sten(131.5, 25, 'AUDIO', 3.2, None, 0.85, 'middle', 0.1), 'l'))
        t += V('spk_mute', 1, litkey(p, 122, 30, 14, 10, 'MUTE', '', '#ffb020', 0, 3.4))
    return unit_svg(p, W, Hh, back, b, t, mode=mode)

def speaker2(p, mode): return speaker(p, mode, True)

def nd(p, mode):
    W, Hh = 200, 200
    back = (V('nd_cab', 0, cables(p, 70, Hh, 3, 60, 14))
            + V('nd_mount', 1, f'<rect x="-22" y="50" width="30" height="16" rx="2" fill="url(#{p}sh)" stroke="#111" stroke-width="0.8"></rect><rect x="192" y="50" width="30" height="16" rx="2" fill="url(#{p}sh)" stroke="#111" stroke-width="0.8"></rect>'
                                f'<rect x="-22" y="134" width="30" height="16" rx="2" fill="url(#{p}sh)" stroke="#111" stroke-width="0.8"></rect><rect x="192" y="134" width="30" height="16" rx="2" fill="url(#{p}sh)" stroke="#111" stroke-width="0.8"></rect>'
                                + ''.join(bolt(p, x, y, 1.6) for x in (-15, 215) for y in (58, 142)))
            + V('nd_mount', 2, f'<rect x="90" y="-40" width="20" height="48" fill="url(#{p}sh)" stroke="#111" stroke-width="0.8"></rect><rect x="74" y="-44" width="52" height="8" rx="2" fill="url(#{p}st)"></rect>' + bolt(p, 79, -40, 1.4) + bolt(p, 121, -40, 1.4)))
    b = casing(p, W, Hh) + trim(p, W) + fasteners(p, W, Hh)
    scrn = {0: (40, 24, 120, 94), 1: (26, 24, 148, 94)}
    b += V('nd_hood', 1, O(f'<path d="M30 20.5 L36 16.5 H164 L170 20.5 Z" fill="url(#{p}pd)" stroke="#111" stroke-width="0.6"></path>', 'h'))
    b += V('nd_screen', 0, bezel(p, *scrn[0])) + V('nd_screen', 1, bezel(p, *scrn[1])) + V('nd_screen', 2, bezel(p, 100, 71, 48, 0, round_=True))
    b += V('nd_keys', 0, ''.join(key(p, 6.5, 34 + i * 22, 13, 9) + key(p, 180.5, 34 + i * 22, 13, 9) for i in range(4)))
    b += V('nd_keys', 1, ''.join(key(p, 28 + i * 24.4, 129, 21, 10) for i in range(6)))
    b += V('nd_plate', 0, label(p, 12, 150, 34, 12, 'ND')) + V('nd_plate', 1, label(p, 12, 150, 62, 12, 'NAV DISPLAY', 7))
    b += V('nd_modes', 1, vents(80, 152, 8, 58))
    b += V('nd_modes', 0, vents(80, 172, 4, 58))
    b += V('nd_brt', 0, knob(p, 152, 160, 5) + O(sten(152, 182, 'BRT', 4.6, None, 0.85, 'middle'), 'l'))
    b += V('nd_rk', 0, knob(p, 176, 160, 7) + O(sten(176, 182, 'RNG', 4.6, None, 0.85, 'middle'), 'l'))
    t = V('nd_screen', 0, glass(p, *scrn[0])) + V('nd_screen', 1, glass(p, *scrn[1])) + V('nd_screen', 2, glass(p, 100, 71, 48, 0, round_=True))
    dots = ''.join(f'<circle cx="{f(64 + i * 3.1)}" cy="{f(54 + 5 * math.sin(i * 0.5))}" r="0.9" fill="#c9d1d8"></circle><circle cx="{f(64 + i * 3.1)}" cy="{f(92 + 4 * math.cos(i * 0.6))}" r="0.9" fill="#c9d1d8"></circle>' for i in range(24))
    t += scr(f'<circle cx="100" cy="72" r="32" fill="none" stroke="#e8ecef" stroke-width="0.9"></circle>' + dots
             + f'<path d="M100 67 l5 9 l-5 -3 l-5 3 Z" fill="#ffd400"></path><path d="M104 72 L126 69 L142 75" stroke="#3ee07a" stroke-width="1.5" fill="none"></path>')
    t += V('nd_screen', 0, glass_over(p, *scrn[0])) + V('nd_screen', 1, glass_over(p, *scrn[1])) + V('nd_screen', 2, glass_over(p, 100, 71, 48, 0, round_=True))
    t += V('nd_lamp', 0, lamp(p, 20, 177, 3.2, H('l.g'), H('l.gg')) + O(sten(27, 178.8, 'VDR LINK', 4.4, None, 0.85, 'start', 0.2), 'l'))
    t += V('nd_modes', 0, litkey(p, 80, 150, 26, 14, 'MAP', '', '#3ee07a', H('lit.ap'), 6) + litkey(p, 112, 150, 26, 14, 'TFC', '', '#3ee07a', 0, 6))
    return unit_svg(p, W, Hh, back, b, t, mode=mode)

def vdr(p, mode):
    W, Hh = 200, 150
    back = (V('vdr_shape', 0, f'<path d="M60 6 Q100 -30 140 6" stroke="#0e0f0e" stroke-width="9" fill="none" stroke-linecap="round"></path><path d="M60 6 Q100 -30 140 6" stroke="url(#{p}sh)" stroke-width="6" fill="none" stroke-linecap="round"></path>')
            + V('vdr_vmount', 0, f'<path d="M24 142 h32 l5 16 h-42 Z M144 142 h32 l5 16 h-42 Z" fill="url(#{p}rb)" stroke="#000" stroke-width="0.7"></path>')
            + V('vdr_vmount', 1, f'<rect x="-24" y="44" width="248" height="16" rx="2" fill="url(#{p}sh)" stroke="#111" stroke-width="0.8"></rect>' + bolt(p, -16, 52, 1.8) + bolt(p, 216, 52, 1.8))
            + V('vdr_vmount', 2, f'<rect x="-8" y="146" width="216" height="10" rx="1.5" fill="url(#{p}st)" stroke="#111" stroke-width="0.8"></rect><rect x="-8" y="104" width="7" height="52" fill="url(#{p}st)"></rect><rect x="201" y="104" width="7" height="52" fill="url(#{p}st)"></rect>')
            + cables(p, 84, Hh, 3, 32, 10))
    b = V('vdr_shape', 0, casing(p, W, Hh)) + V('vdr_shape', 1, f'<rect x="0.8" y="0.8" width="{W-1.6}" height="{Hh-1.6}" rx="30" fill="url(#{p}pt)" stroke="#141612" stroke-width="1.6"></rect>'
             f'<path d="M30 2.3 H{W-30}" stroke="#fff" stroke-width="1" opacity="0.22"></path><path d="M30 {Hh-2.4} H{W-30}" stroke="#000" stroke-width="1.3" opacity="0.4"></path>')
    b += V('vdr_shape', 2, casing(p, W, Hh) + f'<rect x="3.5" y="3.5" width="{W-7}" height="{Hh-7}" rx="2" fill="none" stroke="#000" stroke-width="1" opacity="0.35"></rect>'
           + O(f'<rect x="1.5" y="28" width="4" height="20" rx="1" fill="url(#{p}st)"></rect><rect x="1.5" y="102" width="4" height="20" rx="1" fill="url(#{p}st)"></rect>', 'h'))
    tape = lambda x: O(f'<rect x="{x}" y="1.6" width="10" height="{Hh-3.2}" fill="url(#{p}tp)"></rect>', 't')
    b += V('vdr_tape', 0, V('vdr_shape', 0, tape(13) + tape(177))
                          + V('vdr_shape', 1, f'<defs><clipPath id="{p}rc"><rect x="0.8" y="0.8" width="{W-1.6}" height="{Hh-1.6}" rx="30"></rect></clipPath></defs><g clip-path="url(#{p}rc)">' + tape(20) + tape(170) + '</g>')
                          + V('vdr_shape', 2, tape(13) + tape(177)))
    b += V('vdr_shape', 0, fasteners(p, W, Hh, rows=False)) + V('vdr_shape', 2, ''.join(bolt(p, x, y, 2.6) for x in (9, 191) for y in (9, 141)))
    dk = '#1d1a14'
    en_fr = O(sten(100, 30, 'VOYAGE RECORDER', 12, dk, 0.92, 'middle', 0.3) + sten(100, 42.5, 'DO NOT OPEN', 9, dk, 0.92, 'middle', 0.3)
              + sten(100, 58, 'ENREGISTREUR DE VOYAGE', 8.2, dk, 0.88, 'middle', 0.2) + sten(100, 69.5, 'NE PAS OUVRIR', 8, dk, 0.88, 'middle', 0.2), 'l')
    en = O(sten(100, 38, 'VOYAGE RECORDER', 12.5, dk, 0.92, 'middle', 0.3) + sten(100, 58, 'DO NOT OPEN', 11, dk, 0.92, 'middle', 0.3), 'l')
    b += V('vdr_sten', 0, en_fr) + V('vdr_sten', 1, en) + V('vdr_sten', 2, O(sten(100, 58, 'VDR', 34, dk, 0.9, 'middle', 2), 'l'))
    hx, hy = 80, 86
    b += V('vdr_hatch', 0, O(f'<rect x="{hx}" y="{hy}" width="52" height="42" rx="2.5" fill="url(#{p}st)" stroke="#111" stroke-width="0.8"></rect>'
                             + ''.join(screw(p, a, c, 1.9) for a in (hx + 5, hx + 47) for c in (hy + 5, hy + 37)), 'h'))
    b += V('vdr_hatch', 1, O(f'<rect x="{hx}" y="{hy}" width="52" height="42" rx="2.5" fill="url(#{p}pd)" stroke="#111" stroke-width="0.8"></rect>'
                             f'<rect x="{hx + 4}" y="{hy + 16}" width="10" height="10" rx="1" fill="url(#{p}st)"></rect><rect x="{hx + 38}" y="{hy + 16}" width="10" height="10" rx="1" fill="url(#{p}st)"></rect>', 'h'))
    b += V('vdr_ulb', 0, O(f'<rect x="140" y="96" width="26" height="10" rx="5" fill="url(#{p}sh)" stroke="#1c1d1b" stroke-width="0.7"></rect><rect x="166" y="98.5" width="3.4" height="5" rx="1" fill="#2a2b28"></rect>', 'h')
                     + O(sten(153, 120, 'ULB', 6, dk, 0.85, 'middle'), 'l'))
    t = V('vdr_lamps', 0, lamp(p, 40, 94, 3.2, H('l.g'), H('l.gg')) + lamp(p, 40, 108, 3.2, H('l.rec'), H('l.recg')) + lamp(p, 40, 122, 3.2, H('l.f'), H('l.fg'))
          + O(sten(47, 96, 'PWR', 5, dk, 0.85), 'l') + O(sten(47, 110, 'REC', 5, dk, 0.85), 'l') + O(sten(47, 124, 'FAULT', 5, dk, 0.85, 'start', 0.1), 'l'))
    t += V('vdr_lamps', 1, lamp(p, 46, 108, 3.6, H('l.g'), H('l.gg')))
    return unit_svg(p, W, Hh, back, b, t, ph='vp', mode=mode)

def remote(p, mode):
    W, Hh = 70, 130
    back = (V('rem_ant', 0, f'<rect x="13" y="-10" width="9" height="16" rx="3" fill="url(#{p}rb)" stroke="#000" stroke-width="0.7"></rect>')
            + V('rem_ant', 1, f'<rect x="15.5" y="-38" width="4" height="44" rx="2" fill="url(#{p}sh)" stroke="#111" stroke-width="0.5"></rect><circle cx="17.5" cy="-38" r="2.6" fill="#1a1b19"></circle>')
            + V('rem_strap', 1, f'<path d="M60 112 C82 120 84 150 60 152 C46 153 44 140 52 128" stroke="#1b1c1a" stroke-width="4" fill="none"></path><path d="M60 112 C82 120 84 150 60 152 C46 153 44 140 52 128" stroke="#4a3a2a" stroke-width="2.4" fill="none"></path>'))
    b = casing(p, W, Hh)
    b += V('rem_grip', 0, O(f'<rect x="1.6" y="87" width="{W-3.2}" height="41.4" rx="6" fill="url(#{p}rb)" stroke="#000" stroke-width="0.8"></rect>'
                            + ''.join(f'<rect x="4" y="{91 + i * 6}" width="{W-8}" height="2" rx="1" fill="#000" opacity="0.45"></rect>' for i in range(6)), 'g'))
    b += V('rem_grip', 1, vents(14, 92, 9, 42))
    b += V('fam_fas', 2, screw(p, 7, 7, 2.5) + screw(p, 63, 7, 2.5)) + V('fam_fas', 0, bolt(p, 7, 7, 2.5) + bolt(p, 63, 7, 2.5)) + V('fam_fas', 1, bolt(p, 7, 7, 2.5) + bolt(p, 63, 7, 2.5))
    b += V('rem_screen', 0, bezel(p, 15, 14, 40, 14)) + V('rem_screen', 1, bezel(p, 15, 14, 40, 26))
    sw0 = O(f'<rect x="22" y="47" width="26" height="20" rx="3" fill="#1a1b19"></rect><path d="M24 49 H46 V57 H24 Z" fill="url(#{p}rb)"></path><path d="M24 57 H46 V65 H24 Z" fill="#0d0e0d"></path>'
            f'<text x="35" y="55" {COND} font-size="5" font-weight="700" fill="#d8d4c2" text-anchor="middle">ON</text><text x="35" y="63.5" {COND} font-size="5" font-weight="700" fill="#8a877b" text-anchor="middle">OFF</text>', 'y')
    sw1 = O(f'<rect x="24" y="47" width="22" height="20" rx="2" fill="#c99a25"></rect><rect x="27" y="50" width="16" height="14" rx="2" fill="#1a1b19"></rect>'
            f'<rect x="33.5" y="51" width="3" height="9" rx="1.5" fill="url(#{p}sh)"></rect><circle cx="35" cy="60" r="2.6" fill="url(#{p}bo)"></circle>', 'y')
    b += V('rem_screen', 0, V('rem_sw', 0, sw0) + V('rem_sw', 1, sw1))
    b += V('rem_screen', 1, f'<g transform="translate(0 10)">' + V('rem_sw', 0, sw0) + V('rem_sw', 1, sw1) + '</g>')
    b += O(sten(35, 84, 'PILOT', 5, None, 0.85, 'middle'), 'l')
    t = V('rem_screen', 0, glass(p, 15, 14, 40, 14) + scr(f'<text x="35" y="24" {MONO} font-size="7.5" fill="#3ee07a" text-anchor="middle">LINK</text>') + glass_over(p, 15, 14, 40, 14))
    t += V('rem_screen', 1, glass(p, 15, 14, 40, 26) + scr(f'<text x="35" y="24" {MONO} font-size="7.5" fill="#3ee07a" text-anchor="middle">LINK</text><text x="35" y="35" {MONO} font-size="6" fill="#fff" text-anchor="middle">AP1 NAV</text>') + glass_over(p, 15, 14, 40, 26))
    t += V('rem_screen', 0, lamp(p, 56, 56, 2.3, H('l.g'), H('l.gg'))) + V('rem_screen', 1, lamp(p, 56, 66, 2.3, H('l.g'), H('l.gg')))
    return unit_svg(p, W, Hh, back, b, t, mode=mode)

DRAW = {'mcdu': mcdu, 'fcu': fcu, 'fcu4': fcu4, 'tcas': tcas, 'ecam': ecam, 'spk': speaker, 'spk2': speaker2, 'nd': nd, 'vdr': vdr, 'rem': remote}
SIZE = {'mcdu': (150, 200), 'fcu': (250, 100), 'fcu4': (200, 100), 'tcas': (150, 100), 'ecam': (150, 250), 'spk': (150, 50), 'spk2': (150, 100), 'nd': (200, 200), 'vdr': (200, 150), 'rem': (70, 130)}
GROUPS = [{'id': 'fam', 'name': 'Whole family (every unit)', 'parts': [{'key': k, 'name': n, 'opts': o, 'def': d} for k, n, o, d in FAMILY]}]
for uid, name, mods, parts in UNITS:
    GROUPS.append({'id': uid, 'name': name, 'mods': mods, 'parts': [{'key': k, 'name': n, 'opts': o, 'def': d} for k, n, o, d in parts]})
