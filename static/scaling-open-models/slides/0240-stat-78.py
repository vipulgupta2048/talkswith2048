"""Slide #stat-78. Open-weight share of OpenRouter tokens, a year apart, as two waffle grids."""
from lib import *

ID = "stat-78"
ACT = 1
APPENDIX = False


def waffle(n, on_cls, left, label, big, i0, d):
    cells = ''.join(f'<i class="{on_cls if k < n else ""}" style="--k:{k}"></i>' for k in range(100))
    return (f'<div class="ab wf" style="left:{left}px;top:350px;--d:{d}s">{cells}</div>\n'
            f'<p class="ab wf-big {on_cls}" data-a="pop" style="--i:{i0};left:{left}px;top:735px">{big}</p>\n'
            f'<p class="ab wf-lab" data-a="fade" style="--i:{i0 + 1};left:{left + 200}px;top:770px">{label}</p>\n')


SLIDE = kslide(ID, "78% of tokens", "02 Cheap", "",
    khead('Open-weight share of OpenRouter tokens: 31% to 78%', size=64)
    + waffle(31, 'was', 128, 'Dec 2025', '31%', 3, .5)
    + waffle(78, 'now', 760, 'Nov 2026', '78%', 6, 1.7)
    + '<p class="ab wf-note lede" data-a="rise" style="--i:9;left:1320px;top:400px;width:472px">Each square is 1% of all tokens on OpenRouter.<br><br>Developers already moved. <span class="mark" data-a="hl" style="--hd:2.6s">The bill did not.</span></p>\n'
    + src('OpenRouter, State of AI 2026: open-weight token share, week of 23 Nov 2026 vs week of 1 Dec 2025'),
    """Developers already voted with their tokens. 31 to 78 in a year. Let the right grid fill, then say: and yet, next slide.""", glow='green')
