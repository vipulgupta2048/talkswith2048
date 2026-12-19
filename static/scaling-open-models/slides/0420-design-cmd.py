"""Slide #design-cmd. So we built /design: how the command works, drawn only from commandcode.ai/docs/design (read 19 Dec 2026).
Verified there: bare /design audits first when no report exists, then applies the most critical fixes; audit modes (checkup,
smell, review) only write reports, markdown as the source of truth plus HTML to view; treatment modes read the reports first,
then edit files; a mode may claim a change only when it is visible in the rendered output, otherwise it reports it as inspected."""
from lib import *

ID = "design-cmd"
ACT = 2
APPENDIX = False

R1, R2, H1, H2 = 372, 620, 200, 200
COLS = [(128, 440), (680, 520), (1312, 480)]


def box(col, top, h, cls, i, body, a='pop'):
    x, w = COLS[col]
    return f'<div class="ab dc-box {cls}" data-a="{a}" style="--i:{i};left:{x}px;top:{top}px;width:{w}px;height:{h}px">{body}</div>\n'


def row(name, what, score=''):
    s = f'<em>{score}</em>' if score else ''
    return f'<p class="dc-row"><code>{name}</code><span>{what}</span>{s}</p>'


AUDIT = '<b class="dc-t">1 · audit</b>' + row('checkup', 'six vitals', '/60') + row('smell', 'AI tells', '/10') + row('review', 'five lenses', '/50')
REPORTS = ('<b class="dc-t">2 · reports</b><p class="dc-doc"><i></i><span><code>.md</code> source of truth</span></p>'
           '<p class="dc-doc"><i></i><span><code>.html</code> to open in a browser</span></p>')
TREAT = ('<b class="dc-t">3 · treat</b><p class="dc-sub">reads the reports, then fixes</p><p class="dc-chips">'
         + ''.join(f'<code>{m}</code>' for m in ['deslop', 'relayout', 'recolor']) + '</p>')
EDIT = ('<b class="dc-t">4 · edit your code</b><p class="dc-chips dc-files">'
        + ''.join(f'<code>{f}</code>' for f in ['Hero.tsx', 'tokens.css']) + '</p><p class="dc-sub">your real files, not a mockup</p>')
CHECK = ('<b class="dc-t">5 · check the render</b><p class="dc-out dc-yes"><i>✓</i>visible: fixed</p>'
         '<p class="dc-out dc-no"><i>·</i>not visible: inspected only</p>')
CMD = '<p class="dc-cmd">$ /design<i class="cur"></i></p><p class="dc-sub">no report yet? it audits first</p>'


def arrow(d, i):
    return f'<path d="{d}" pathLength="1" class="dc-arrow" marker-end="url(#dc-ah)" data-a="draw" style="--i:{i}"/>'


# svg in stage coordinates minus (128, 372)
svg = ('<svg class="ab dc-svg" width="1664" height="488" viewBox="0 0 1664 488" style="left:128px;top:372px" aria-hidden="true">'
       '<defs><marker id="dc-ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
       '<path d="M0 0L10 5L0 10z" fill="#8d89f7"/></marker></defs>'
       + arrow('M446 100 L544 100', 2) + arrow('M1078 100 L1176 100', 4) + arrow('M1424 204 L1424 240', 6)
       + arrow('M1178 348 L1080 348', 8) + arrow('M546 348 L448 348', 10) + '</svg>\n')

SLIDE = kslide(ID, "So we built /design", "03 Harness", "",
    khead('So we built <span class="mark" data-a="hl" style="--hd:.8s">/design</span>', 'Audit first. Then fix. Then check the render.', size=72)
    + svg
    + box(0, R1, H1, 'dc-cmdbox', 1, CMD) + box(1, R1, H1, 'dc-audit', 3, AUDIT) + box(2, R1, H1, '', 5, REPORTS)
    + box(2, R2, H2, 'dc-treat', 7, TREAT) + box(1, R2, H2, '', 9, EDIT) + box(0, R2, H2, 'dc-check', 11, CHECK)
    + '<div class="dc-loop" data-decor style="position:absolute;left:128px;top:372px" aria-hidden="true"><i class="dc-dot"></i></div>\n'
    + src('commandcode.ai/docs/design, read 19 Dec 2026: audit modes only report, treatment modes read the reports first'),
    """SO WE BUILT /design (about 60 seconds). Walk the snake with the dot.

SAY: "Telling a model to have taste does not work. So we turned design into a procedure the harness runs."
"Type /design. If there is no report yet, it audits first. Three audits: a checkup scored out of 60, a smell test for the AI tells you just saw, scored out of 10, and a design review out of 50."
"They only write reports, markdown plus an HTML page you can open. Then the treatment modes read those reports before touching anything: deslop, relayout, recolor, typeset, and more. They edit your actual code, not a mockup."
"Last rule, my favourite: a mode may only say it fixed something if you can see it in the rendered page. Otherwise it has to say inspected."
Twenty modes in total; do not list them all.
""")
