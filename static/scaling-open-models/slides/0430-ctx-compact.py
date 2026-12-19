"""Slide #ctx-compact. Problem: a long agent session fills the context with old tool output, and the new work lands in the part
of the window where the model's attention degrades. Fix: compact early, at 50% of effective context, by dropping the oldest tool
results. Source: commandcode.ai engineering blog, 11 May 2026 (context compaction section)."""
from lib import *

ID = "ctx-compact"
ACT = 2
APPENDIX = False

L, W = 128, 1664


def seg(cls, flex, i, label=''):
    lab = f'<b>{label}</b>' if label else ''
    return f'<span class="cx-s {cls}" data-a="grow" style="--i:{i};flex:{flex}">{lab}</span>'


FULL = seg('cx-sys', 6, 2, 'sys') + ''.join(seg('cx-tool', 5.5, 3 + k * .35) for k in range(16)) + seg('cx-now', 6, 9, 'now')
LEAN = (seg('cx-sys', 6, 12, 'sys') + seg('cx-gone', 3, 13, '✂') + ''.join(seg('cx-tool', 5.5, 14 + k * .4) for k in range(4))
        + seg('cx-now', 6, 16, 'now') + '<span class="cx-free" style="flex:63.5"></span>')

SLIDE = kslide(ID, "Long sessions drown the model", "03 Harness", "",
    khead('Long sessions drown the model', 'Old tool output piles up. The new work lands where attention fades.', size=72)
    + f'''<p class="ab mono cx-lab" data-a="fade" style="--i:1;left:{L}px;top:378px">without compaction</p>
<p class="ab mono cx-warn" data-a="fade" style="--i:10;right:128px;top:378px">last ~10%: attention degrades</p>
<div class="ab cx-bar" style="left:{L}px;top:422px;width:{W}px">{FULL}<i class="cx-zone" data-a="fade" style="--i:10"></i></div>
<p class="ab mono cx-lab cx-ok" data-a="fade" style="--i:11;left:{L}px;top:562px">compact early</p>
<div class="ab cx-bar" style="left:{L}px;top:606px;width:{W}px">{LEAN}</div>
<div class="ab cx-mark" data-a="drop" style="--i:17;left:{L + W // 2 - 2}px;top:590px"></div>
<p class="ab mono cx-note" data-a="fade" style="--i:18;left:{L + W // 2 - 300}px;top:706px;width:600px">compact at 50% of effective context</p>
<p class="ab mono cx-note cx-gn" data-a="fade" style="--i:18;left:{L}px;top:706px">✂ oldest tool results dropped</p>
<p class="ab lede cx-line" data-a="rise" style="--i:19;left:{L}px;top:778px;width:{W}px">Old tool output is dead weight. The model already used it.</p>
''' + src('commandcode.ai engineering blog, 11 May 2026: compact at 50% of effective context, not of the advertised maximum'),
    """LONG SESSIONS (about 45 seconds). Problem first, fix second.

SAY: "An agent re-reads its whole context every turn, and most of it is old tool output: files it already read, test runs it already understood."
"Let it pile up and two things happen: you pay to re-read junk, and the newest, most important step lands at the very end of the window, where any model's attention gets weakest."
CLICK-FREE: the second bar. "So compact early. At half of the context the model can really use, not half of what the spec sheet says, drop the oldest tool results. The model already pulled what it needed out of them."
""")
