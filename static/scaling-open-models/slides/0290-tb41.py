"""Slide #tb41. Terminal-Bench 4.1 as a scatter: accuracy against cost per test, log scale."""
from lib import *
import math

ID = "tb41"
ACT = 1
APPENDIX = False

# (model, accuracy %, cost per test $, tone, label side)
PTS = [('GPT-6.3 Astra', 71.72, 5.53, 'closed', 'r'), ('Claude Fable 5.2', 66.16, 14.56, 'closed', 'l'),
       ('Claude Opus 5.5', 62.12, 13.48, 'red', 'lb'), ('GPT-6.2 Sol', 58.08, 1.13, 'closed', 'r'),
       ('Qwen 4 Max', 49.49, 3.90, 'open', 'r'), ('MiniMax-M4', 44.95, 3.65, 'closed', 'rb'),
       ('DeepSeek V4.1 Flash', 44.95, 0.68, 'win', 'r')]
X0, X1, Y0, Y1 = 330, 1700, 730, 330          # plot box on the stage
C0, C1, A0, A1 = 0.5, 20.0, 40.0, 75.0       # cost (log) and accuracy ranges
xp = lambda c: X0 + (X1 - X0) * (math.log(c) - math.log(C0)) / (math.log(C1) - math.log(C0))
yp = lambda a: Y0 - (Y0 - Y1) * (a - A0) / (A1 - A0)

grid = ''
for c in (0.5, 1, 2, 5, 10, 20):
    x = xp(c)
    grid += f'<line x1="{x:.0f}" y1="{Y1}" x2="{x:.0f}" y2="{Y0}"/>'
    grid += f'<text class="tk" x="{x:.0f}" y="{Y0 + 40}" text-anchor="middle">${c:g}</text>'
for a in (40, 50, 60, 70):
    y = yp(a)
    grid += f'<line x1="{X0}" y1="{y:.0f}" x2="{X1}" y2="{y:.0f}"/>'
    grid += f'<text class="tk" x="{X0 - 18}" y="{y + 9:.0f}" text-anchor="end">{a}%</text>'

dots = ''
for k, (m, a, c, tone, side) in enumerate(PTS):
    x, y = xp(c), yp(a)
    dx, anchor = (26, 'start') if side[0] == 'r' else (-26, 'end')
    if side.endswith('b'):
        y_lab = y + 34
    else:
        y_lab = y - 4
    dots += (f'<g class="pt k-{tone}" data-a="pop" style="--i:{3 + k}">'
             f'<circle cx="{x:.0f}" cy="{y:.0f}" r="16"/>'
             f'<text class="nm" x="{x + dx:.0f}" y="{y_lab:.0f}" text-anchor="{anchor}">{m}</text>'
             f'<text class="vl" x="{x + dx:.0f}" y="{y_lab + 30:.0f}" text-anchor="{anchor}">{a:.1f}% · ${c:.2f}</text></g>')

SLIDE = kslide(ID, "Terminal-Bench 4.1", "02 Cheap", "",
    khead('Terminal-Bench 4.1: accuracy vs cost per test', size=64)
    + f'''<svg class="ab tbs" width="1920" height="1080" viewBox="0 0 1920 1080" style="left:0;top:0" aria-hidden="true">
<g class="gr" data-a="fade" style="--i:1">{grid}</g>
<text class="ax" x="{X1}" y="{Y0 + 80}" text-anchor="end">cost per test, log scale →</text>
<text class="ax" x="{X0}" y="{Y1 - 24}" text-anchor="start">↑ accuracy</text>
{dots}</svg>\n'''
    + src('Vals.ai Terminal-Bench 4.1, 17 Dec 2026, mini-SWE-agent harness. Green: open weights. Violet: Qwen 4 Max, closed weights.'),
    """Up is better, left is cheaper. The top right is where the bills come from. DeepSeek V4.1 Flash sits far left: 45% for 68 cents a test, against Opus 5.5 at 62% for $13.48, twenty times the cost. Qwen 4 Max is Alibaba's closed model.""")
