"""Slide #harness-ring. Generated once from the deck spec; edit this file directly from now on."""
from lib import *

ID = "harness-ring"
ACT = 2
APPENDIX = False
R = 92.37
S_VALS = 'Vals.ai Terminal-Bench 4.1, updated 17 Dec 2026, mini-SWE-agent harness'
S_OR = 'OpenRouter, State of AI 2026'
S_DS = 'api-docs.deepseek.com pricing, DeepSeek V4.1 Flash 1214; USD/INR 92.37 (tradingeconomics, 18 Dec 2026)'
S_CC = 'commandcode.ai/pricing and docs, read 18 Dec 2026'
EST = 'Estimate: list prices, USD/INR 92.37, a 2M-token agent task (1.9M cached, 78K fresh, 22K out) per arXiv 2604.22750'

PARTS = [('loop', 'plan, act, check', 0), ('tools', 'read, edit, run', 1), ('repair', 'fix bad tool calls', 2),
         ('context', 'keep it lean', 3), ('design', 'audit, then fix UI', 4), ('taste', 'learns your style', 5)]
import math
# The ring fits between the heading (ends ~265) and the foot (content ends by ~870): centre 960,590, radii 440 x 210.
CX, CY, RX, RY = 960, 590, 440, 210
NW, NH = 300, 120
SX, SY = CX - RX - 10, CY - RY - 10            # the svg's top-left on the stage
nodes = ''
centres = []
for name, sub, k in PARTS:
    a = -math.pi / 2 + k * math.pi / 3
    x, y = CX + RX * math.cos(a), CY + RY * math.sin(a)
    centres.append((x, y))
    nodes += (f'<div class="ab hr-node" data-a="pop" style="--i:{k + 3};left:{x - NW / 2:.0f}px;top:{y - NH / 2:.0f}px">'
              f'<b>{name}</b><span>{sub}</span></div>\n')


def _hidden(px, py, pad=14):
    return any(abs(px - x) < NW / 2 + pad and abs(py - y) < NH / 2 + pad for x, y in centres)


# the orbit is drawn only in the gaps between the nodes, so no stroke runs under a node's text
arcs, run = [], []
for i in range(721):
    t = 2 * math.pi * i / 720
    px, py = CX + RX * math.cos(t), CY + RY * math.sin(t)
    if _hidden(px, py):
        if len(run) > 1:
            arcs.append(run)
        run = []
    else:
        run.append((px - SX, py - SY))
if len(run) > 1:
    arcs.append(run)
orbit = ''.join(f'<path class="hr-orbit" d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in r)}" fill="none" stroke="#615ced" '
                f'stroke-width="3" stroke-dasharray="10 14"/>' for r in arcs)
SLIDE = kslide(ID, "The harness", "03 Harness", "", khead('What a harness is', size=72) + f"""
<svg class="ab hr-ring" width="{2 * RX + 20}" height="{2 * RY + 20}" viewBox="0 0 {2 * RX + 20} {2 * RY + 20}" style="left:{SX}px;top:{SY}px" aria-hidden="true">
  {orbit}
</svg>
<div class="ab hr-core" data-a="zoom" style="--i:1;left:{CX - NW // 2}px;top:{CY - NH // 2}px"><b>model</b><span>open weights</span></div>
{nodes}""", """Everything outside the circle is the harness: plain code around an open model. The next slides take the nodes one by one: tools, repair, design, context, taste.""")
