# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Kyr4l
# Writes check.html: every unit, every combination of its own parts (and the family parts that change shapes), measured in
# the browser with the real fonts: what leaves the unit's rect (clipped in game), text on text, text on a part, part on part.
#   python3 make_check.py <units.json> <check.html> [unit ...]   (units.json: python3 mockup.py <folder> x check)
import json, sys
data = json.load(open(sys.argv[1]))
only = sys.argv[3:]
DECOR = {'nd': {'mount', 'cab', 'size', 'lamp'}, 'vdr': {'vmount', 'vpaint'}, 'rem': {'strap'}, 'spk': {'size'}, 'fcu': {'size'}}
FAMV = [('fas', [0, 2]), ('trim', [0, 1]), ('label', [0, 1])]
html = '''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Black+Ops+One&family=Barlow+Condensed:wght@500;600;700&family=Share+Tech+Mono&display=block" rel="stylesheet">
<style>body{margin:0;font:12px monospace;background:#fff;color:#000}#box{position:absolute;left:0;top:0;opacity:0.01}pre{margin:4px;white-space:pre-wrap}</style></head>
<body><pre id="o">running</pre><div id="box"></div>
<script>
const DATA = ''' + json.dumps(data) + ''';
const ONLY = ''' + json.dumps(only) + ''', DECOR = ''' + json.dumps({k: list(v) for k, v in DECOR.items()}) + ''', FAMV = ''' + json.dumps(FAMV) + ''';
const MG = 46, S = 4;
function vals() {
  const P = (a) => ({ a: a[0], b: a[1], c: a[2], d: a[3], e: a[4] }), w = DATA.wears.Used, v = {};
  const add = (pre, o) => { for (const k in o) v[pre + '.' + k] = o[k]; };
  add('p', P(DATA.paints.Olive)); add('vp', P(DATA.paints.Orange)); add('w', w); add('g', { a: '#040706', b: '#17211d' });
  add('lit', { o: 0.5, k: 0.5, ap: 0.5, ta: 0.5, mw: 0.3, mc: 0.5 });
  add('l', { g: '#3ee07a', gg: 0.6, a: '#ffb020', ag: 0.6, r: '#262826', rg: 0, rec: '#3ee07a', recg: 0.6, f: '#262826', fg: 0, a0: '#262826', a0g: 0 });
  add('kc', { a: '#3a3b37', b: '#d8d4c2' }); v.ink = '#e2ddc8'; v.gridOn = 'none';
  return v;
}
const V = vals();
function leafBox(el, sr, sc) {
  const r = el.getBoundingClientRect();
  if (r.width === 0 && r.height === 0) return null;
  return [(r.left - sr.left) / sc - MG, (r.top - sr.top) / sc - MG, (r.right - sr.left) / sc - MG, (r.bottom - sr.top) / sc - MG];
}
const LEAF = 'rect,circle,ellipse,path,polygon,line,text';
function groupBox(g, sr, sc) {
  let b = null;
  for (const el of g.querySelectorAll(LEAF)) {
    if (el.closest('[data-glow]') || el.hasAttribute('data-glow')) continue;
    if (el.parentElement.closest('text')) continue;
    const x = leafBox(el, sr, sc); if (!x) continue;
    b = b ? [Math.min(b[0], x[0]), Math.min(b[1], x[1]), Math.max(b[2], x[2]), Math.max(b[3], x[3])] : x;
  }
  return b;
}
const ov = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
const fmt = (b) => '[' + b.map(x => x.toFixed(1)).join(',') + ']';
function desc(el) {
  if (el.tagName === 'text') return 'text "' + el.textContent + '"';
  const t = el.querySelector('text'); return (el.getAttribute('data-o') || el.tagName) + (t ? ' "' + t.textContent + '"' : '');
}
const out = [], t0 = performance.now();
Promise.all([document.fonts.load('10px "Black Ops One"'), document.fonts.load('600 10px "Barlow Condensed"'), document.fonts.load('700 10px "Barlow Condensed"'), document.fonts.load('10px "Share Tech Mono"')]).then(() => {
  out.push('fonts: ' + ['Black Ops One', 'Barlow Condensed', 'Share Tech Mono'].map(f => f + '=' + document.fonts.check('600 10px "' + f + '"')).join(' '));
  const box = document.getElementById('box');
  for (const uid in DATA.units) {
    if (ONLY.length && !ONLY.includes(uid)) continue;
    const [W, H] = DATA.size[uid];
    let svg = DATA.units[uid].replace(/style="display:\\{\\{d\\.([\\w]+)\\}\\}"/g, 'data-v="$1"').replace(/\\{\\{([\\w.]+)\\}\\}/g, (m, k) => (V[k] !== undefined ? V[k] : ''));
    box.innerHTML = svg;
    const el = box.querySelector('svg'); el.setAttribute('width', (W + 2 * MG) * S);
    const vs = [...el.querySelectorAll('[data-v]')];
    const gid = (DATA.groupOf || {})[uid] || uid, grp = DATA.groups.find(g => g.id === gid), fam = DATA.groups[0];
    const own = grp.parts.filter(q => !(DECOR[gid] || []).includes(q.key));
    // all combinations of the unit's own parts x the family variants
    let combos = [{}];
    for (const q of own) { const n = []; for (const c of combos) for (let i = 0; i < q.opts.length; i++) n.push(Object.assign({}, c, { [gid + '_' + q.key]: i })); combos = n; }
    let fc = [{}];
    for (const [k, list] of FAMV) { const n = []; for (const c of fc) for (const i of list) n.push(Object.assign({}, c, { ['fam_' + k]: i })); fc = n; }
    const base = {}; for (const g of DATA.groups) for (const q of g.parts) base[g.id + '_' + q.key] = q.def;
    const issues = new Map(); let n = 0;
    const main = el.querySelector('[data-main]');
    for (const c of combos) for (const f of fc) {
      const pick = Object.assign({}, base, c, f);
      for (const g of vs) { const m = g.getAttribute('data-v').match(/^(.*)_(\\d+)$/); g.style.display = pick[m[1]] === +m[2] ? 'inline' : 'none'; }
      n++;
      const sr = el.getBoundingClientRect(), sc = sr.width / (W + 2 * MG);
      const tag = Object.entries(c).map(([k, v]) => k.replace(gid + '_', '') + v).join(' ') + ' | ' + Object.entries(f).map(([k, v]) => k.replace('fam_', '') + v).join(' ');
      const note = (msg) => { if (!issues.has(msg)) issues.set(msg, { n: 0, ex: tag }); issues.get(msg).n++; };
      const texts = [], obs = [];
      for (const t of main.querySelectorAll('text')) { if (t.closest('[data-scr]')) continue; const b = leafBox(t, sr, sc); if (b) texts.push([t, b]); }
      for (const g of main.querySelectorAll('[data-o]')) { if (g.parentElement.closest('[data-o]')) continue; const b = groupBox(g, sr, sc); if (b) obs.push([g, b]); }
      // 1: inside the rect (what is outside is clipped in game)
      for (const l of main.querySelectorAll(LEAF)) {
        if (l.closest('[data-glow]') || l.closest('mask,clipPath,defs') || l.parentElement.closest('text')) continue;
        const b = leafBox(l, sr, sc); if (!b) continue;
        if (b[0] < -0.3 || b[1] < -0.3 || b[2] > W + 0.3 || b[3] > H + 0.3) note('OUTSIDE ' + desc(l.closest('[data-o]') || l) + ' ' + fmt(b));
      }
      // 1b: a plate's or a key's text stays on it
      for (const g of main.querySelectorAll('[data-o="l"],[data-o="y"]')) {
        const rs = [...g.querySelectorAll('rect')].map(r => leafBox(r, sr, sc)).filter(Boolean);
        if (!rs.length) continue;
        const rb = [Math.min(...rs.map(r => r[0])), Math.min(...rs.map(r => r[1])), Math.max(...rs.map(r => r[2])), Math.max(...rs.map(r => r[3]))];
        for (const t of g.querySelectorAll('text')) { const tb = leafBox(t, sr, sc); if (tb && (tb[0] < rb[0] + 0.5 || tb[2] > rb[2] - 0.5 || tb[1] < rb[1] - 0.3 || tb[3] > rb[3] + 0.3)) note('OFF ITS PLATE ' + desc(t) + ' ' + fmt(tb) + ' on ' + fmt(rb)); }
      }
      // 2: text on text
      for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++) {
        const [a, ba] = texts[i], [b, bb] = texts[j];
        if (a.closest('[data-o]') && a.closest('[data-o]') === b.closest('[data-o]')) continue;
        if (ov(ba, bb) > 0.3) note('TEXT/TEXT ' + desc(a) + ' x ' + desc(b));
      }
      // 3: text on a part; 4: part on part
      for (const [t, bt] of texts) for (const [g, bg] of obs) { if (g.contains(t)) continue; if (ov(bt, bg) > 0.3) note('TEXT/PART ' + desc(t) + ' x ' + desc(g) + ' ' + fmt(bg)); }
      for (let i = 0; i < obs.length; i++) for (let j = i + 1; j < obs.length; j++) {
        const [a, ba] = obs[i], [b, bb] = obs[j];
        const ka = a.getAttribute('data-o'), kb = b.getAttribute('data-o');
        if ((ka === 'h' && kb === 'b') || (ka === 'b' && kb === 'h')) continue;   // a glare lip sits on its bezel
        if (ov(ba, bb) > 1.0) note('PART/PART ' + desc(a) + ' ' + fmt(ba) + ' x ' + desc(b) + ' ' + fmt(bb));
      }
    }
    out.push('== ' + uid + ': ' + n + ' combinations, ' + issues.size + ' distinct issues');
    for (const [m, x] of issues) out.push('  ' + m + '   (' + x.n + 'x, e.g. ' + x.ex + ')');
  }
  out.push('time ' + Math.round(performance.now() - t0) + ' ms');
  document.getElementById('o').textContent = out.join('\\n');
});
</script></body></html>'''
open(sys.argv[2], 'w').write(html)
