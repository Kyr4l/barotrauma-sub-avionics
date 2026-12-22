# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Kyr4l
# The family's sprite sheets for the game, one per paint (Content/Items/avionics_<paint>.png), all with the same layout so a
# paint variant only names another texture. The parts are the family builder's code (CODE). Each unit's sprite is its casing,
# screens dark and lamps off: the mod draws what is lit (src/Links/Client.cs, EcamClient.cs). Firefox renders each sheet on
# black and on white, the alpha comes from the difference.
#   python3 render_sheets.py html <folder>   -> <folder>/sheet_<paint>_<b|w>.html
#   python3 render_sheets.py pack <folder>   -> <folder>/avionics_<paint>.png
import json, os, re, sys
import numpy as np
from PIL import Image
from family import DRAW, SIZE, GROUPS, PAINTS, WEARS, GLASS, INKS, KEYCAPS

CODE = 'AV2-000201010022-01011-000001-0100-0010-201000-11000001000-20000000-00010'
SHEETS = {'olive': 'Olive', 'navy': 'Navy grey', 'black': 'Black'}
SHEET_W, SHEET_H = 1024, 704
K = 2   # sheet pixels per drawing unit
# item identifier -> (drawing, x, y on the sheet, the drawing's box: x, y, w, h). The remote is carried, not on the grid:
# its stub antenna is part of its sprite (11 units above the casing; Client.cs adds them).
PLACES = {
    'ecam': ('ecam', 0, 0, (0, 0, 150, 250)),
    'mcdulink': ('mcdu', 304, 0, (0, 0, 150, 200)),
    'fculink': ('fcu4', 608, 0, (0, 0, 200, 100)),
    'tcasunit': ('tcas', 608, 204, (0, 0, 150, 100)),
    'ecamspeaker': ('spk', 608, 408, (0, 0, 150, 50)),
    'linkremote': ('rem', 304, 404, (0, -11, 70, 141)),
}
ICONS = {u: (608 + i * 68, 512) for i, u in enumerate(['mcdulink', 'fculink', 'tcasunit', 'ecam', 'ecamspeaker', 'linkremote'])}
DARK = '#262826'
FONTS = 'https://fonts.googleapis.com/css2?family=Black+Ops+One&family=Barlow+Condensed:wght@500;600;700&family=Share+Tech+Mono&display=block'

def picks():
    digits = CODE.split('-')[1:]
    assert len(digits) == len(GROUPS), 'the code does not match the builder'
    out = {}
    for g, ds in zip(GROUPS, digits):
        assert len(ds) == len(g['parts']), g['id']
        out[g['id']] = {q['key']: int(c, 36) for q, c in zip(g['parts'], ds)}
    return out

def values(pk, paint):
    v = {}
    for g in GROUPS:
        for q in g['parts']:
            for i in range(len(q['opts'])):
                v[f"d.{g['id']}_{q['key']}_{i}"] = 'inline' if pk[g['id']][q['key']] == i else 'none'
    opt = lambda gid, k: next(q for q in next(g for g in GROUPS if g['id'] == gid)['parts'] if q['key'] == k)['opts'][pk[gid][k]]
    for j, c in enumerate('abcde'):
        v['p.' + c] = PAINTS[paint][j]
        v['vp.' + c] = PAINTS[paint][j]
    v.update({'w.' + k: x for k, x in WEARS[opt('fam', 'wear')].items()})
    gl = GLASS[opt('fam', 'glass')]
    kc = KEYCAPS[opt('fam', 'keycap')]
    v.update({'g.a': gl[0], 'g.b': gl[1], 'ink': INKS[opt('fam', 'ink')], 'kc.a': kc[0], 'kc.b': kc[1]})
    v.update({'lit.' + k: '0' for k in ('o', 'k', 'ap', 'mw', 'mc', 'ta', 'ra')})
    for k in ('g', 'a', 'r', 'rec', 'f', 'a0'):
        v['l.' + k] = DARK
        v['l.' + k + 'g'] = '0'
    v['gridOn'] = 'none'
    return v

def fill(svg, v):
    def hole(m):
        assert m.group(1) in v, 'no value for ' + m.group(1)
        return v[m.group(1)]
    return re.sub(r'\{\{\s*([\w.]+)\s*\}\}', hole, svg)

def unit(ident, paint, v):
    draw, x, y, (bx, by, bw, bh) = PLACES[ident]
    svg = DRAW[draw](f'{ident}{paint[:2]}', 'main' if by == 0 else 'both')
    svg = re.sub(r'<svg viewBox="[^"]*" width="100%" style="display:block"',
                 f'<svg viewBox="{bx} {by} {bw} {bh}" width="{bw * K}" height="{bh * K}" style="position:absolute;left:{x}px;top:{y}px"', svg, count=1)
    return fill(svg, v)

def html(folder):
    pk = picks()
    assert pk['fcu']['size'] == 1 and pk['spk']['size'] == 0, 'the sheet places the 4 x 2 FCU and the 3 x 1 speaker'
    for key, paint in SHEETS.items():
        v = values(pk, paint)
        body = ''.join(unit(i, paint, v) for i in PLACES)
        for bg, col in (('b', '#000'), ('w', '#fff')):
            open(os.path.join(folder, f'sheet_{key}_{bg}.html'), 'w').write(
                f'<!doctype html><html><head><meta charset="utf-8"><link href="{FONTS}" rel="stylesheet">'
                f'<style>html,body{{margin:0;padding:0;background:{col};overflow:hidden;width:{SHEET_W}px;height:{SHEET_H}px;position:relative}}</style></head>'
                f'<body>{body}</body></html>')
    print(f'{SHEET_W}x{SHEET_H}')

def pack(folder):
    for key in SHEETS:
        b = np.asarray(Image.open(os.path.join(folder, f'sheet_{key}_b.png')).convert('RGB'), dtype=np.float32)[:SHEET_H, :SHEET_W]
        w = np.asarray(Image.open(os.path.join(folder, f'sheet_{key}_w.png')).convert('RGB'), dtype=np.float32)[:SHEET_H, :SHEET_W]
        a = np.clip(255 - (w - b).mean(axis=2), 0, 255)
        rgb = np.where(a[..., None] > 0, np.clip(b * 255 / np.maximum(a[..., None], 1), 0, 255), 0)
        sheet = Image.fromarray(np.dstack([rgb, a]).round().astype(np.uint8), 'RGBA')
        out = Image.new('RGBA', (SHEET_W, SHEET_H), (0, 0, 0, 0))
        for ident, (draw, x, y, (bx, by, bw, bh)) in PLACES.items():
            box = (x, y, x + bw * K, y + bh * K)
            im = sheet.crop(box)
            out.alpha_composite(im, (x, y))
            icon = im.crop(im.getbbox())
            icon.thumbnail((60, 60), Image.LANCZOS)   # a 2 px margin in the 64 px slot
            ix, iy = ICONS[ident]
            out.alpha_composite(icon, (ix + (64 - icon.width) // 2, iy + (64 - icon.height) // 2))
        out.save(os.path.join(folder, f'avionics_{key}.png'), optimize=True)
        print(f'avionics_{key}.png')

def rects():
    # the sourcerects for Content/Items/Links.xml
    for ident, (draw, x, y, (bx, by, bw, bh)) in PLACES.items():
        ix, iy = ICONS[ident]
        print(f'{ident}: sprite {x},{y},{bw * K},{bh * K}  icon {ix},{iy},64,64')

if __name__ == '__main__':
    {'html': html, 'pack': pack, 'rects': lambda _: rects()}[sys.argv[1]](sys.argv[2] if len(sys.argv) > 2 else '.')
