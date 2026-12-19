"""Slide #cover. Scaling open models for any workload ."""
from lib import *

ID = "cover"
ACT = 1
APPENDIX = False

# ------------------------------------------------------------------ cover router
# One prompt enters the harness ring, then routes to three model tiers. Rest state = every lane drawn, every chip shown.
# Motion (css/slides/cover.css): lanes draw in, then packets run along them on a loop.
def _router():
    lanes = [(150, 'green', 'small', 'on device'),
             (330, 'blue', 'mid', 'open MoE'),
             (510, 'yellow', 'max', 'hosted')]
    paths, chips = '', ''
    for k, (y, c, tier, where) in enumerate(lanes):
        d = f'M 300 330 C 380 330, 360 {y}, 470 {y}'
        paths += (f'<path class="lane" d="{d}" pathLength="1" stroke="var(--{c}-m)" style="--k:{k}"/>'
                  f'<circle class="pkt" r="9" fill="var(--{c}-m)" style="--k:{k};offset-path:path(\'{d}\')"/>')
        chips += (f'<p class="ab rt-chip chip {c}" style="--k:{k};left:1580px;top:{300 + y - 28}px">'
                  f'<b>{tier}</b><span>{where}</span></p>\n')
    svg = (f'<svg class="ab router" style="left:1090px;top:300px" width="600" height="660" viewBox="0 0 600 660" aria-hidden="true">'
           f'<g fill="none" stroke-width="6" stroke-linecap="round">{paths}</g>'
           f'<path class="feed" d="M 190 -10 L 190 212" stroke="var(--ink)" stroke-width="4" stroke-dasharray="4 12" fill="none"/>'
           f'<circle class="drop" r="11" fill="var(--ink)" style="offset-path:path(\'M 190 -10 L 190 222\')"/>'
           f'<circle class="flash" cx="190" cy="330" r="110" fill="none" stroke="var(--blue)" stroke-width="6"/>'
           f'<circle class="core" cx="190" cy="330" r="110" fill="var(--white)" stroke="var(--blue-m)" stroke-width="4"/>'
           f'<circle class="ring-spin" cx="190" cy="330" r="132" fill="none" stroke="#615ced88" stroke-width="3" stroke-dasharray="6 14"/>'
           f'<text x="190" y="322" text-anchor="middle" font-family="Roboto Mono, monospace" font-size="30" fill="var(--ink)">harness</text>'
           f'<text x="190" y="362" text-anchor="middle" font-family="Roboto Mono, monospace" font-size="22" fill="var(--blue)">/route</text>'
           
           f'</svg>\n')
    return svg + chips


SLIDE = slide("cover", "Scaling open models for any workload", f'''<div class="panel"></div>
<div class="sweep" aria-hidden="true"></div>
<div class="cv-dots" aria-hidden="true"></div>
<p class="chip ab act" data-a="fade">Open models · Harnesses · Qwen</p>

<h1 class="ab" data-split="words" style="--cs:450ms;left:128px;top:250px;width:1100px">Scaling<br><span class="mark" data-a="hl" style="--hd:1.1s">open models</span><br>for any workload</h1>
<p class="ab lede" data-a="blur" style="--i:9;left:128px;top:690px;width:1000px">The harness picks the model, not the hype</p>
<p class="ab mono byline" data-a="fade" style="--i:11;left:128px;top:880px;width:1100px">Vipul Gupta <span class="sl">/</span> Harness Engineer <span class="sl">/</span> Command Code</p>
{_router()}''', '''OPENING (T+00:00). Let the title sit for three seconds. The lanes on the right are the whole talk in one picture:
one prompt, one harness, three sizes of open model. Small on your device, a mid open MoE, the hosted max.

First line: "Who here has swapped a closed model for an open one and watched the agent fall apart?"

DEMO: none.''')
