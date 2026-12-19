"""Slide #stat-spend. Tokens vs spend, as two 100% stacked bars."""
from lib import *

ID = "stat-spend"
ACT = 1
APPENDIX = False


def bar(top, label, open_pct, open_txt, closed_txt, i0):
    return (f'<p class="ab ss-lab" data-a="fade" style="--i:{i0};left:128px;top:{top + 34}px">{label}</p>\n'
            f'<div class="ab ss-bar" style="left:400px;top:{top}px;width:1392px">'
            f'<span class="ss-o" data-a="grow" style="--i:{i0 + 1};flex:{open_pct}"><b>{open_txt}</b></span>'
            f'<span class="ss-c" data-a="grow" style="--i:{i0 + 2};flex:{100 - open_pct}"><b>{closed_txt}</b></span></div>\n')


SLIDE = kslide(ID, "Tokens vs spend", "02 Cheap", "",
    khead('Volume went open. Money did not.', size=72)
    + bar(380, 'Tokens', 78, '78% open', '22% closed', 2)
    + bar(560, 'Spend', 25, '~25% open', '~75% closed', 6)
    + '<p class="ab ss-key mono" data-a="fade" style="--i:10;left:400px;top:740px"><i class="ss-o"></i> open-weight models &nbsp;&nbsp;&nbsp; <i class="ss-c"></i> closed models</p>\n'
    + src('OpenRouter, State of AI 2026: share of tokens and share of spend'),
    """The twist: most tokens are open, most money still goes to closed models. Somebody is overpaying, usually for work an open model could do.""")
