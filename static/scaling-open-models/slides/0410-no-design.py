"""Slide #no-design. Open models can't design: the default generated landing page next to a considered one, drawn in HTML.
The tells marked on the left are the ones the /design launch post lists (commandcode.ai/blog, 21 May 2026)."""
from lib import *

ID = "no-design"
ACT = 2
APPENDIX = False

FW, FH, FT = 800, 370, 410   # frame size and top


def mark(n, x, y, i, tone='bad'):
    return f'<i class="nd-m nd-{tone}" style="--i:{i};left:{x}px;top:{y}px">{n}</i>'


DEFAULT = ('<div class="nd-glow"></div>'
           '<div class="nd-nav"><i class="nd-logo"></i><i class="nd-bar" style="width:70px"></i><i class="nd-bar" style="width:70px"></i>'
           '<i class="nd-bar" style="width:70px"></i><i class="nd-gbtn nd-sm"></i></div>'
           '<p class="nd-gtext">Build the future</p>'
           '<i class="nd-bar nd-c" style="top:150px;width:380px"></i><i class="nd-bar nd-c" style="top:174px;width:300px"></i>'
           '<i class="nd-gbtn nd-cta"></i>'
           + ''.join(f'<div class="nd-card" style="left:{36 + k * 248}px"><i class="nd-ico"></i><i class="nd-bar" style="width:130px;top:58px"></i>'
                     f'<i class="nd-bar nd-dim" style="width:170px;top:80px"></i><i class="nd-bar nd-dim" style="width:140px;top:96px"></i></div>'
                     for k in range(3))
           + mark(1, 596, 70, 6) + mark(2, 700, 160, 7) + mark(3, 92, 220, 8) + mark(4, 754, 260, 9))

ROWS = [('INV-204', '₹18,400', 'paid'), ('INV-205', '₹6,250', 'paid'), ('INV-206', '₹41,000', 'due')]
CONSIDERED = ('<div class="nd-nav"><b class="nd-word">Ledger</b><i class="nd-bar nd-ink" style="width:64px;margin-left:auto"></i>'
              '<i class="nd-bar nd-ink" style="width:64px"></i><i class="nd-btn nd-sm"></i></div>'
              '<p class="nd-h">Invoices,<br>paid in a day.</p>'
              '<i class="nd-bar nd-ink nd-l" style="top:218px;width:250px"></i><i class="nd-bar nd-ink nd-l" style="top:242px;width:200px"></i>'
              '<i class="nd-btn nd-go"></i>'
              '<div class="nd-tab">' + ''.join(f'<p><span>{a}</span><span>{b}</span><span class="nd-{c}">{c}</span></p>' for a, b, c in ROWS) + '</div>'
              + mark(1, 236, 112, 3, 'ok') + mark(2, 384, 160, 4, 'ok') + mark(3, 200, 283, 5, 'ok'))

BAD = ['gradient text', 'glow on black', 'icon boxes', 'same card ×3']
GOOD = ['one clear message', 'the product itself', 'one accent']


def chips(items, tone):
    return ''.join(f'<span class="nd-chip nd-c{tone}"><b>{k + 1}</b>{t}</span>' for k, t in enumerate(items))


SLIDE = kslide(ID, "Open models can't design", "03 Harness", "",
    khead('Open models can’t design', 'Ask for a landing page, get the same template.', size=72)
    + f'''<p class="ab mono nd-lab" data-a="fade" style="--i:1;left:128px;top:366px">what you get by default</p>
<div class="ab nd-frame nd-def" data-a="rise" style="--i:2;left:128px;top:{FT}px;width:{FW}px;height:{FH}px">{DEFAULT}</div>
<div class="ab nd-chips" data-a="fade" style="--i:10;left:128px;top:800px;width:{FW}px">{chips(BAD, 'bad')}</div>
<div class="ab nd-right fragment" data-f="1" style="left:992px;top:366px;width:{FW}px;height:490px">
  <p class="mono nd-lab">what a designer ships</p>
  <div class="nd-frame nd-con" style="top:44px;width:{FW}px;height:{FH}px">{CONSIDERED}</div>
  <div class="nd-chips" style="top:434px;width:{FW}px">{chips(GOOD, 'ok')}</div>
</div>
''' + src('Observation, not a benchmark. Tells as listed in the /design launch post, commandcode.ai/blog, 21 May 2026'),
    """OPEN MODELS CAN'T DESIGN (about 45 seconds). An observation, not a statistic.

SAY: "Ask any model for a landing page. You get this: gradient headline, glow on black, a little icon box on top of every card, the same card three times. It works. It is also the same page everyone else got."
CLICK 1: "A designer starts from the product. One message, the real thing on screen, one accent. Open models are great at code. Taste is the part they do not bring."
"So we gave the harness some."
""")
