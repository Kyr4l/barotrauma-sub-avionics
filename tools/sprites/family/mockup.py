# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Kyr4l
# The family builder board of the design canvas (FamilyBuilder.dc.html), or the units for the collision check (make_check.py).
#   python3 mockup.py <out folder> <apu image uri> [check]
import json, os, sys
from family import *
outdir, APU_URI = sys.argv[1], sys.argv[2]
CHECK = len(sys.argv) > 3

if CHECK:
    # the raw SVGs (holes unfilled) and the parts, for check.html
    json.dump({'units': {u: DRAW[u]('ck', 'both') for u in DRAW}, 'size': SIZE, 'groupOf': {'spk2': 'spk', 'fcu4': 'fcu'}, 'groups': GROUPS, 'paints': PAINTS, 'wears': WEARS, 'glass': GLASS,
               'inks': INKS, 'keycaps': KEYCAPS}, open(os.path.join(outdir, 'units.json'), 'w'))
    print('units.json')
    sys.exit(0)

# ------------------------------------------------------------------ the page
PX = 0.64   # the scene: 16 px in game drawn 32 px, so 50 drawing units = 32 px
BX, BY = 40 + 448 + 40, 40   # the units' area, right of the APU
# block: ECAM over the speaker over the VDR | MCDU over the TCAS | FCU over the ND (5 wide, like the 5 x 5 ND)
BLOCK = {'ecam': (0, 0), 'spk': (0, 5), 'spk2': (0, 5), 'mcdu': (3, 0), 'tcas': (3, 4), 'fcu': (6, 0), 'fcu4': (6, 0)}
SPREAD = {'ecam': (0, 1), 'mcdu': (5, 2), 'tcas': (5, 9), 'fcu': (10, 1), 'fcu4': (10, 1), 'spk': (19, 4), 'spk2': (19, 4), 'vdr': (19, 8)}
NDAT = {'B': (6, 2), 'S': (10, 5)}
REM = {'B': (13, 6), 'S': (24, 9)}
MODS = {u: m for u, _, m, _ in UNITS}
MODS['spk2'] = (3, 2); MODS['fcu4'] = (4, 2)
for tag, lay in (('B', BLOCK), ('S', SPREAD)):
    for n in (4, 5, 6):
        for sp, fc in (('spk', 'fcu'), ('spk2', 'fcu'), ('spk', 'fcu4'), ('spk2', 'fcu4')):
            units = {u: xy for u, xy in lay.items() if u not in ('spk', 'spk2', 'fcu', 'fcu4') or u in (sp, fc)}
            if tag == 'B': units['vdr'] = (0, 5 + MODS[sp][1])
            rects = [(u, x, y, x + MODS[u][0], y + MODS[u][1]) for u, (x, y) in units.items()] + [('nd', NDAT[tag][0], NDAT[tag][1], NDAT[tag][0] + n, NDAT[tag][1] + n)]
            for i in range(len(rects)):
                for j in range(i + 1, len(rects)):
                    a, b = rects[i], rects[j]
                    assert min(a[3], b[3]) <= max(a[1], b[1]) or min(a[4], b[4]) <= max(a[2], b[2]), (tag, n, sp, a, b)
            assert max(r[4] for r in rects) <= 11 and max(r[3] for r in rects) <= 25, (tag, rects)
def place(uid, x, y, mode, tag, top=None):
    W, Hh = SIZE[uid]
    if uid == 'nd':    # its scale (so its size) is a pick: the page works out its place
        return f'<div style="position:absolute;left:{H("nd" + tag + ".l")}px;top:{H("nd" + tag + ".t")}px;width:{H("ndW")}px">{DRAW[uid]("nd" + tag + mode[0], mode)}</div>'
    k = PX if uid != 'rem' else 0.085 / 0.16 * PX
    disp = f'display:{H("sv." + uid)};' if uid in ('spk', 'spk2', 'fcu', 'fcu4') else ''
    t = top if top else f'{y - MG * k:.1f}'
    return f'<div style="{disp}position:absolute;left:{x - MG * k:.1f}px;top:{t}px;width:{(W + 2 * MG) * k:.1f}px">{DRAW[uid](uid + tag + mode[0], mode)}</div>'
def layer(arr, tag, mode):
    s = ''.join(place(u, BX + mx * 32, BY + my * 32, mode, tag) for u, (mx, my) in arr.items())
    if tag == 'B': s += place('vdr', BX, 0, mode, tag, H('vdrB.t'))
    s += place('nd', 0, 0, mode, tag) + place('rem', BX + REM[tag][0] * 32, BY + REM[tag][1] * 32, mode, tag)
    return s
# everything behind first (cables, brackets, handles), then the casings: as in game, where they are decorative sprites behind
scene = (f'<img src="{APU_URI}" width="448" height="300" alt="The APU as in game" style="position:absolute;left:40px;top:{BY + 11 * 32 - 300}px">'
         f'<div style="display:{H("lay.block")}">' + layer(BLOCK, 'B', 'back') + layer(BLOCK, 'B', 'main') + '</div>'
         f'<div style="display:{H("lay.spread")}">' + layer(SPREAD, 'S', 'back') + layer(SPREAD, 'S', 'main') + '</div>')
main = ''.join(f'<div style="display:{H("show." + u)};width:{pw}px">{DRAW[u](u + "A", "both")}</div>'
               for u, pw in [('mcdu', 330), ('fcu', 640), ('fcu4', 540), ('tcas', 420), ('ecam', 270), ('spk', 600), ('spk2', 560), ('nd', 520), ('vdr', 620), ('rem', 230)])
PAGE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'family_page.html')).read()
out = PAGE
for k, v in {'__MAIN__': main, '__SCENE__': scene, '__GROUPS__': json.dumps(GROUPS, ensure_ascii=False), '__PAINTS__': json.dumps(PAINTS),
             '__WEARS__': json.dumps(WEARS), '__GLASS__': json.dumps(GLASS), '__INKS__': json.dumps(INKS), '__KEYCAPS__': json.dumps(KEYCAPS),
             '__PH__': '1520', '__BX__': str(BX), '__BY__': str(BY), '__BLOCKND__': '[6, 2]', '__SPREADND__': '[10, 5]'}.items():
    out = out.replace(k, v)
open(os.path.join(outdir, 'FamilyBuilder.dc.html'), 'w').write(out)
print('FamilyBuilder.dc.html', len(out))

