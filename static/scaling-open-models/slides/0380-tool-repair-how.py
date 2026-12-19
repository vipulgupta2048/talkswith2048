"""Slide #tool-repair-how. What tool call repair is: a pipeline, step by step. Verified against the commandcode.ai engineering
blog of 5 May 2026 (validate as is, walk the validator's issue list, try four shape repairs in order, validate again, then run
with a hint or send a readable retry message)."""
from lib import *

ID = "tool-repair-how"
ACT = 2
APPENDIX = False

BX, BY = 128, 380    # the svg and the packet layer share this origin
NODES = [  # (left, title, line, class, i)
    (128, 'broken call', '<code>"paths": "a.ts"</code>', 'rh-bad', 1),
    (458, 'validate', 'against the schema', '', 3),
    (788, 'read errors', 'one field at a time', '', 5),
    (1118, 'try fixes', 'one by one, in order', 'rh-fix', 7),
]
nodes = ''.join(f'<div class="ab rh-node {c}" data-a="pop" style="--i:{i};left:{x}px;top:530px"><b>{t}</b><span>{s}</span></div>\n'
                for x, t, s, c, i in NODES)


def p(d, i, cls='rh-arrow'):
    return f'<path d="{d}" pathLength="1" class="{cls}" marker-end="url(#rh-ah)" data-a="draw" style="--i:{i}"/>'


def S(pts):  # stage coordinates -> svg coordinates
    return ' '.join(f'{a}{x - BX} {y - BY}' for a, x, y in pts)


svg = ('<svg class="ab rh-svg" width="1664" height="420" viewBox="0 0 1664 420" style="left:128px;top:380px" aria-hidden="true">'
       '<defs><marker id="rh-ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
       '<path d="M0 0L10 5L0 10z" fill="context-stroke"/></marker></defs>'
       + p(S([('M', 390, 600), ('L', 450, 600)]), 2) + p(S([('M', 720, 600), ('L', 780, 600)]), 4)
       + p(S([('M', 1050, 600), ('L', 1110, 600)]), 6)
       + p(S([('M', 1380, 578), ('C', 1416, 578), ('', 1410, 500), ('', 1440, 500)]), 8, 'rh-arrow rh-ok')
       + p(S([('M', 1380, 622), ('C', 1416, 622), ('', 1410, 710), ('', 1440, 710)]), 9, 'rh-arrow rh-no')
       + p(S([('M', 588, 528), ('L', 588, 412), ('L', 1620, 412), ('L', 1620, 434)]), 10, 'rh-arrow rh-ok rh-by')
       + p(S([('M', 1248, 672), ('L', 1248, 819), ('L', 1110, 819)]), 12, 'rh-arrow rh-dash')
       + '</svg>\n')

SLIDE = kslide(ID, "What tool call repair is", "03 Harness", "",
    khead('What tool call repair is', 'Fix the shape before the call runs. Valid calls are never touched.', size=72)
    + svg + nodes
    + '<p class="ab mono rh-bylab" data-a="fade" style="--i:11;left:788px;top:433px">already valid: runs untouched</p>\n'
    + '''<div class="ab rh-out rh-a" data-a="right" style="--i:9;left:1448px;top:440px"><b>valid now: run it</b><span>repair logged</span></div>
<div class="ab rh-out rh-b" data-a="right" style="--i:10;left:1448px;top:650px"><b>still broken</b><span>a readable retry, not a raw error dump</span></div>
<p class="ab mono rh-fixlab" data-a="fade" style="--i:11;left:128px;top:742px">the four shape fixes</p>
<div class="ab rh-chips" style="left:128px;top:792px;width:1250px">
  <code data-a="pop" style="--i:12">"[…]" → […]</code><code data-a="pop" style="--i:13">"a" → ["a"]</code>
  <code data-a="pop" style="--i:14">null → omitted</code><code data-a="pop" style="--i:15">{} → array</code>
</div>
<div class="rh-loop" data-decor style="position:absolute;left:128px;top:380px" aria-hidden="true"><i class="rh-dot"></i></div>
''' + src('commandcode.ai engineering blog, 5 May 2026: four repairs, tried in order on each validation issue'),
    """WHAT REPAIR IS (about 60 seconds). Walk the pipeline left to right.

SAY: "Repair is boring code, on purpose. First, validate the call against the tool's schema. If it is valid, it runs untouched. Repair never rewrites a good call."
"If it fails, read the validator's own list of errors, one field at a time, and try a small set of shape fixes in order. A JSON string that should be an array gets parsed. A bare string gets wrapped in a list. A null for an optional field gets dropped."
"Validate again. If it passes, run it and log the repair (only the limit and offset default sends the model a note). If it still fails, send back a message the model can actually read, not a raw schema dump."
Order matters: parse the JSON string before wrapping a bare string, or you get a list holding a string of a list.
Next slide: one of these, up close.
""")
