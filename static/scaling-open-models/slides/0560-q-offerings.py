"""Slide #q-offerings. Where people meet Qwen: apps, cloud and tools around the mark."""
from lib import *
import math

ID = "q-offerings"
ACT = 2
APPENDIX = False

QW = ('<div class="ab qw-lock" data-a="fade" style="--i:1;right:128px;top:82px;display:flex;align-items:center;gap:14px">'
      '<img src="img/qwen/qwen-mark.svg" width="52" height="52" alt="Qwen logo">'
      '<span style="font-weight:800;font-size:34px;letter-spacing:-.5px;color:#f2f1ee">Qwen</span></div>\n')

NODES = [('Qwen app', '100M monthly users in 2 months'), ('Qwen Studio', 'chat at chat.qwen.ai'),
         ('QwenWork', 'agent app for tasks'), ('QwenCloud API', 'Max, Plus, Flash'),
         ('Token Plan', 'credits for coding tools'), ('Qwen Code', 'terminal coding agent')]
CX, CY, RX, RY = 960, 572, 600, 188
NW, NH = 440, 104
nodes, spokes = '', ''
for k, (name, sub) in enumerate(NODES):
    # three on the left, three on the right
    side = -1 if k < 3 else 1
    row = k % 3
    x = CX + side * RX * (0.86 if row == 1 else 0.62)
    y = CY + (row - 1) * RY
    nodes += (f'<div class="ab qo-node qo-{"user" if side < 0 else "dev"}" data-a="pop" style="--i:{k + 4};left:{x - NW / 2:.0f}px;top:{y - NH / 2:.0f}px;width:{NW}px;height:{NH}px">'
              f'<b>{name}</b><span>{sub}</span></div>\n')
    ex = x - side * NW / 2
    spokes += f'<path d="M{CX + side * 92} {CY} Q {(CX + ex) / 2:.0f} {y:.0f} {ex:.0f} {y:.0f}" pathLength="1" data-a="draw" style="--i:{k + 3}"/>'

SLIDE = kslide(ID, "Where you meet Qwen", "04 Qwen", "",
    QW + khead('Where you meet Qwen', size=72)
    + f'<svg class="ab qo-spokes" width="1920" height="1080" viewBox="0 0 1920 1080" style="left:0;top:0" aria-hidden="true">{spokes}</svg>\n'
    + f'<div class="ab qo-core" data-a="zoom" style="--i:2;left:{CX - 90}px;top:{CY - 90}px"><img src="img/qwen/qwen-mark.svg" width="180" height="180" alt="Qwen logo"></div>\n'
    + nodes
    + src('Alibaba Group, 15 Jan 2026 (Qwen app) · Alibaba Cloud press release, 16 Nov 2026 (QwenCloud, QwenWork, Qwen Studio) · qwenlm.github.io/qwen-code-docs, Dec 2026'),
    """The same models reach people through six doors.
Qwen app: the consumer app, past 100 million monthly users within two months of launch (Alibaba, Jan 2026). Qwen Studio: chat on the web at chat.qwen.ai. QwenWork: the agent app that does tasks.
For builders: the QwenCloud API (Max, Plus, Flash), the Token Plan with monthly credits for coding tools, and Qwen Code, an open-source terminal coding agent.""")
