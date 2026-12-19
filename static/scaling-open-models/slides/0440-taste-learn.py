"""Slide #taste-learn. Problem: a model forgets your conventions, so you correct it again every session. Fix: learn from every
accept, reject and edit, keep the learnings in a plain markdown taste file with a confidence each, read them back every turn.
Source: commandcode.ai/docs/taste (read 19 Dec 2026). The three learnings shown are examples, the categories are the docs' own."""
from lib import *

ID = "taste-learn"
ACT = 2
APPENDIX = False

sess = ''
for k in range(3):
    again = '<em>again</em>' if k else ''
    sess += (f'<div class="ab tl-sess" data-a="left" style="--i:{2 + k * 2};left:128px;top:{404 + k * 120}px">'
             f'<span class="tl-n">session {k + 1}</span><p class="tl-say">use pnpm, not npm</p>{again}</div>\n')

LEARN = [('cli', 'use pnpm, not npm', 92, 'enforced'), ('typescript', 'type over interface', 64, 'enforced'),
         ('architecture', 'one component per file', 30, 'hint')]
rows = ''.join(f'<div class="tl-row" data-a="fade" style="--i:{11 + k}"><code>{c}</code><span>{t}</span>'
               f'<i class="tl-conf"><i data-a="grow" style="--i:{12 + k};width:{v}%"></i></i><em class="tl-{s}">{s}</em></div>'
               for k, (c, t, v, s) in enumerate(LEARN))

SLIDE = kslide(ID, "It forgets how you code", "03 Harness", "",
    khead('It forgets how you code', 'Every session starts from zero. So you correct it again.', size=72)
    + '<p class="ab mono tl-lab" data-a="fade" style="--i:1;left:128px;top:362px">the problem</p>\n' + sess
    + '<p class="ab mono tl-lab tl-labok" data-a="fade" style="--i:8;left:940px;top:362px">the fix: learn it once</p>\n'
    + '''<div class="ab tl-sig" style="left:940px;top:404px">
  <span data-a="pop" style="--i:8"><b class="tl-g">✓</b>accept</span><span data-a="pop" style="--i:9"><b class="tl-r">✕</b>reject</span><span data-a="pop" style="--i:10"><b class="tl-v">✎</b>edit</span>
</div>
<svg class="ab tl-svg" width="40" height="44" viewBox="0 0 40 44" style="left:1346px;top:470px" aria-hidden="true"><path d="M20 2 L20 34" pathLength="1" class="tl-arrow" data-a="draw" style="--i:10"/><path d="M8 26 L20 40 L32 26" class="tl-arrow"/></svg>
<div class="ab tl-file" data-a="rise" style="--i:10;left:940px;top:524px;width:852px"><p class="tl-fh"><i></i>taste.md<span>plain markdown, in your project</span></p>''' + rows + '''</div>
<p class="ab mono tl-back" data-a="fade" style="--i:15;left:940px;top:806px">↻ read back into every later turn</p>
''' + src('commandcode.ai/docs/taste, read 19 Dec 2026 (the three learnings are examples)'),
    """IT FORGETS (about 45 seconds). Problem left, fix right. The three learnings are examples; the mechanism is from the docs.

SAY: "Every new session, the model has never met you. You tell it pnpm, not npm. Tomorrow you tell it again. And again."
"The fix is to treat every accept, every reject and every edit you make as a signal. Turn the repeated ones into short learnings, each with a confidence score, in a plain markdown file in your repo that you can read and change."
"High confidence gets enforced. Low confidence stays a hint. And it is read back into every turn, so you say it once."
""")
