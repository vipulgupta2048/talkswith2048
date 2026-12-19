"""Slide #tool-call. What a tool call is: the model writes a request, the harness runs it, the result goes back into the context.
Ported from the Lights, Camera, Harness slides #tools, #how-tools and #raw-tool-call, rebuilt in the dark kit."""
from lib import *

ID = "tool-call"
ACT = 2
APPENDIX = False

# the loop lives in the box x 128..880, y 372..860; the svg below is drawn in that box's own coordinates
OX, OY = 128, 372
MODEL = (206, 0, 340, 120)       # x, y, w, h inside the box
HARN = (452, 368, 300, 120)
TOOL = (0, 368, 300, 120)


def node(b, cls, big, small, i):
    x, y, w, h = b
    return (f'<div class="ab tc-node {cls}" data-a="pop" style="--i:{i};left:{OX + x}px;top:{OY + y}px;width:{w}px;height:{h}px">'
            f'<b>{big}</b><span>{small}</span></div>\n')


ARROWS = [  # (path in box coords, label, label x, label y, i)
    ('M482 128 L584 356', 'call', 620, 232, 3),
    ('M444 428 L314 428', 'runs it', 376, 379, 5),
    ('M168 356 L270 128', 'result', 132, 232, 7),
]
svg = ('<svg class="ab tc-svg" width="752" height="488" viewBox="0 0 752 488" style="left:128px;top:372px" aria-hidden="true">'
       '<defs><marker id="tc-ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
       '<path d="M0 0L10 5L0 10z" fill="#8d89f7"/></marker></defs>')
labels = ''
for d, lab, lx, ly, i in ARROWS:
    svg += f'<path d="{d}" pathLength="1" class="tc-arrow" marker-end="url(#tc-ah)" data-a="draw" style="--i:{i}"/>'
    labels += (f'<p class="ab mono tc-lab" data-a="fade" style="--i:{i + 1};left:{OX + lx - 70}px;top:{OY + ly - 20}px">{lab}</p>\n')
svg += '</svg>\n'
# the packet that travels the loop (model -> harness -> tool -> model), moved by offset-path in css
packet = '<div class="tc-loop" data-decor style="position:absolute;left:128px;top:372px" aria-hidden="true"><i class="tc-dot"></i></div>\n'

CALL = [('"name": ', '"edit_file",'), ('"arguments": {', ''), ('  "path": ', '"src/app.ts",'),
        ('  "old": ', '"port = 3000",'), ('  "new": ', '"port = 8080"'), ('}', '')]


def code(rows, i0):
    out = ''
    for k, (a, b) in enumerate(rows):
        a = esc(a)
        if '"' in a:
            q = a.index('"')
            a = a[:q] + '<span class="c-k">' + a[q:].rstrip() + '</span> '
        out += f'<span class="ln" data-a="fade" style="--i:{i0 + k}">{a}<span class="c-s">{esc(b)}</span></span>'
    return out


SLIDE = kslide(ID, "What is a tool call", "03 Harness", "",
    khead('What is a tool call', 'The model only writes a request. The harness runs it.', size=72)
    + svg + node(MODEL, 'tc-model', 'Qwen4-35B-A3B', 'writes the call', 1) + node(HARN, 'tc-harn', 'harness', 'runs it for real', 4)
    + node(TOOL, 'tc-tool', 'your machine', 'files, shell, tests', 6) + labels + packet
    + f'''<div class="ab tc-card tc-call" data-a="right" style="--i:3;left:992px;top:372px;width:800px">
  <p class="tc-bar"><i></i><i></i><i></i><span>model writes</span></p>
  <pre>{code(CALL, 4)}</pre>
</div>
<div class="ab tc-card tc-res fragment" data-f="1" style="left:992px;top:734px;width:800px">
  <p class="tc-bar"><i></i><i></i><i></i><span>harness sends back</span></p>
  <pre><span class="c-k">"result"</span>: <span class="c-g">"Edited src/app.ts"</span></pre>
</div>
''', """WHAT A TOOL CALL IS (about 45 seconds). Ported from the Lights, Camera, Harness tool slides.

SAY: "The model never touches your disk. It writes a small request: a tool name and some JSON arguments. Here Qwen asks to edit one file."
Point at the loop: "The harness, plain code, runs it on your machine, and the result goes back into the model's context. Then the model decides the next step. That loop, forty times, is an agent."

CLICK 1: the result card. "A name, some arguments, a result. That is the whole contract. Now watch what happens when an open model gets the contract slightly wrong."
""")
