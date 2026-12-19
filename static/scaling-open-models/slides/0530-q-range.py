"""Slide #q-range. The Qwen range as one chart: total parameters against active parameters, both log scale."""
from lib import *
import math

ID = "q-range"
ACT = 2
APPENDIX = False

QW = ('<div class="ab qw-lock" data-a="fade" style="--i:1;right:128px;top:82px;display:flex;align-items:center;gap:14px">'
      '<img src="img/qwen/qwen-mark.svg" width="52" height="52" alt="Qwen logo">'
      '<span style="font-weight:800;font-size:34px;letter-spacing:-.5px;color:#f2f1ee">Qwen</span></div>\n')

# (name, total B, active B, kind, label side, label dy)   kind: open | api | new (open, Qwen4) | newapi (Qwen4, API only)
PTS = [('Qwen3-0.6B', 0.6, 0.6, 'open', 'r', 16, ''),
       ('Qwen3.8-27B', 27, 27, 'open', 'l', 0, 'dense'),
       ('Qwen4-35B-A3B', 35, 3, 'new', 'b', 0, '3B active'),
       ('Qwen3.8-Flash-Next', 125, 6, 'open', 'r', 34, '125B, 6B active'),
       ('Qwen3.5-397B-A17B', 397, 17, 'open', 'l', 0, '17B active'),
       ('Qwen3.8 2.4T', 2400, 95, 'open', 'l', -20, '95B active'),
       ('Qwen4-Max', 2400, 71, 'newapi', 'l', 44, '71B active, API only')]
X0, X1, Y0, Y1 = 330, 1680, 760, 350
T0, T1, A0, A1 = 0.3, 5000, 0.5, 150
xp = lambda t: X0 + (X1 - X0) * math.log(t / T0) / math.log(T1 / T0)
yp = lambda a: Y0 - (Y0 - Y1) * math.log(a / A0) / math.log(A1 / A0)

grid = ''
for t, lab in ((1, '1B'), (10, '10B'), (100, '100B'), (1000, '1T')):
    x = xp(t)
    grid += f'<line x1="{x:.0f}" y1="{Y1}" x2="{x:.0f}" y2="{Y0}"/><text class="tk" x="{x:.0f}" y="{Y0 + 36}" text-anchor="middle">{lab}</text>'
for a, lab in ((1, '1B'), (10, '10B'), (100, '100B')):
    y = yp(a)
    grid += f'<line x1="{X0}" y1="{y:.0f}" x2="{X1}" y2="{y:.0f}"/><text class="tk" x="{X0 - 18}" y="{y + 8:.0f}" text-anchor="end">{lab}</text>'
# the dense line: every weight works on every token (active = total)
dl = f'M{xp(1):.0f} {yp(1):.0f} L{xp(150):.0f} {yp(150):.0f}'
_ang = math.degrees(math.atan2(yp(150) - yp(0.5), xp(150) - xp(0.5)))
_lx, _ly = xp(2.2), yp(2.2) + 34
dots = ''
for k, (nm, t, a, kind, side, dy, sub) in enumerate(PTS):
    x, y = xp(t), yp(a)
    dx, anc = {'r': (28, 'start'), 'l': (-28, 'end'), 'b': (0, 'middle')}[side]
    if side == 'b':
        dy = 56
    r = 12
    ring = ''
    dots += (f'<g class="pt k-{kind}" data-a="pop" style="--i:{4 + k}">{ring}<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}"/>'
             f'<text class="nm" x="{x + dx:.0f}" y="{y - 6 + dy:.0f}" text-anchor="{anc}">{nm}</text>'
             + (f'<text class="vl" x="{x + dx:.0f}" y="{y + 24 + dy:.0f}" text-anchor="{anc}">{sub}</text>' if sub else '') + '</g>')

SLIDE = kslide(ID, "The Qwen range", "04 Qwen", "",
    QW + khead('Every size, from 0.6B to 2.4T', size=72)
    + f'''<svg class="ab qr-plot" width="1920" height="1080" viewBox="0 0 1920 1080" style="left:0;top:0" aria-hidden="true">
<g class="gr" data-a="fade" style="--i:2">{grid}</g>
<path class="dense" d="{dl}" pathLength="1" data-a="draw" style="--i:3"/>
<text class="dlab" x="{_lx:.0f}" y="{_ly:.0f}" transform="rotate({_ang:.1f} {_lx:.0f} {_ly:.0f})">dense: every weight, every token</text>
<text class="ax" x="{X1}" y="{Y0 + 76}" text-anchor="end">total parameters, log scale →</text>
<text class="ax" x="{X0}" y="{Y1 - 24}">↑ active per token</text>
{dots}</svg>
<div class="ab qr-key" data-a="fade" style="--i:12;left:380px;top:390px"><p><i class="kk-o"></i>open weights</p><p><i class="kk-a"></i>API only</p><p><i class="kk-n"></i>Qwen4, new</p></div>
'''
    + src('en.wikipedia.org/wiki/Qwen · arXiv 2608.30320 · Alibaba Cloud, 16 Nov 2026 · HF Qwen/Qwen4-35B-A3B'),
    """Read it like this: right is a bigger model, up is more work per token. Dense models sit on the diagonal: every weight works on every token.
Everything below the line is mixture of experts: a big brain that wakes only a few experts per token. Qwen4-35B-A3B has 35B weights but only about 3B work on each token, which is why it runs on a laptop.
Qwen4-Max is the only API-only dot here: 2.4T total, 71B active. Qwen3.8's 2.4T model is open weights.""")
