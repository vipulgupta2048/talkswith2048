"""Slide #tool-break. How open models break tool calls: six real failure shapes, each a tiny code card with the bad part marked."""
from lib import *

ID = "tool-break"
ACT = 2
APPENDIX = False

# (tag, key, bad value, what the schema wanted). Shapes from the commandcode.ai engineering blog posts of 5 and 11 May 2026.
CARDS = [
    ('array sent as a string', '"paths"', '"[\\"a.ts\\"]"', '["a.ts"]'),
    ('bare string, no array', '"paths"', '"a.ts"', '["a.ts"]'),
    ('empty {} placeholder', '"paths"', '{}', 'an array'),
    ('optional sent as null', '"offset"', 'null', 'leave it out'),
    ('path as a markdown link', '"path"', '"[a.md](http://a.md)"', '"a.md"'),
    ('limit without offset', '"limit"', '2000', 'offset and limit'),
]
W, GAP, H, VGAP, TOP = 533, 32, 212, 24, 368
out = ''
for k, (tag, key, bad, want) in enumerate(CARDS):
    x = 128 + (k % 3) * (W + GAP)
    y = TOP + (k // 3) * (H + VGAP)
    out += (f'<div class="ab tb-card" data-a="pop" style="--i:{k + 2};left:{x}px;top:{y}px;width:{W}px;height:{H}px">'
            f'<p class="tb-tag"><b>{k + 1:02d}</b>{esc(tag)}</p>'
            f'<p class="tb-code"><span class="c-k">{esc(key)}</span>: <span class="c-bad">{esc(bad)}</span></p>'
            f'<p class="tb-want">wanted <span>{esc(want)}</span></p>'
            f'<span class="tb-x" style="--i:{k + 7}">rejected</span></div>\n')

SLIDE = kslide(ID, "How open models break tool calls", "03 Harness", "",
    khead('How open models break tool calls', 'Almost right is still rejected. The agent stalls.', size=72) + out
    + src('Failure shapes seen in production across open model families: commandcode.ai engineering blog, 5 and 11 May 2026'),
    """HOW THEY BREAK (about 60 seconds). Six real shapes, all from production logs of open models.

SAY: "None of these is the model being dumb. Each call is almost right. An array sent as a string. A bare string where a list goes. An empty object as a placeholder. A null for something optional. A file path written as a markdown link, so a naive harness creates a file literally called that. A limit with no offset."
"A harness that does not repair them sends back a raw schema error. The model tries the same thing again. The agent stalls."
Then: "So what does repair actually do?"
""")
