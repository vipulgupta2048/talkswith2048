"""Slide #q-cc-price. The Qwen line-up on Command Code, priced per 1M tokens: one bar per model (output price), with
input and cached input beside it. The newest flagship costs less than the one before it."""
from lib import *

ID = "q-cc-price"
ACT = 2
APPENDIX = False

QW = ('<div class="ab qw-lock" data-a="fade" style="--i:1;right:128px;top:82px;display:flex;align-items:center;gap:14px">'
      '<img src="img/qwen/qwen-mark.svg" width="52" height="52" alt="Qwen logo">'
      '<span style="font-weight:800;font-size:34px;letter-spacing:-.5px;color:#f2f1ee">Qwen</span></div>\n')

# (model, input, cached input, output) USD per 1M tokens, commandcode.ai/docs/enterprise, read 18 Dec 2026
P = [('Qwen 3.7 Flash', .03, .006, .13), ('Qwen 3.8 Omni Flash', .15, .016, .47), ('Qwen 3.8 Flash', .16, .016, .47),
     ('Qwen 3.8 27B', .40, .04, 3.00), ('Qwen 4 Max', 1.50, .075, 4.50), ('Qwen 3.8 Max', 2.00, .25, 6.00)]
WB, TOP, RH = 760, 352, 78


def usd(v):
    return f'${v:.3f}'.rstrip('0').rstrip('.') if v < .1 else f'${v:.2f}'


rows = ''
for k, (m, i, c, o) in enumerate(P):
    tone = 'max' if m == 'Qwen 4 Max' else ('flash' if 'Flash' in m else 'mid')
    rows += (f'<div class="ab cp-row cp-{tone}" style="left:128px;top:{TOP + k * RH}px;width:1664px;--i:{3 + k}">'
             f'<span class="cp-l" data-a="fade" style="--i:{3 + k}">{m}</span>'
             f'<span class="cp-b" data-a="grow" style="--i:{3 + k};width:{max(8, WB * o / 6):.0f}px"></span>'
             f'<span class="cp-v" data-a="pop" style="--i:{4 + k}">{usd(o)}</span>'
             f'<span class="cp-n">in {usd(i)} · cached {usd(c)}</span></div>\n')

SLIDE = kslide(ID, "Qwen prices", "04 Qwen", "",
    QW + khead('Pick the size for the job', 'Qwen models on Command Code, USD per 1M output tokens', size=72)
    + rows
    + src('commandcode.ai/docs/enterprise, read 18 Dec 2026 (input, cached input and output per 1M tokens)'),
    """One family, a 46x price range on output. The Flash models cost cents: Qwen 3.7 Flash is 13 cents per million output tokens.
Note the top two: the new Qwen 4 Max is cheaper than Qwen 3.8 Max on every line, $1.50 against $2.00 in, $4.50 against $6.00 out, and cached input is 7.5 cents.
Use Flash for the bulk of agent steps, Max when the task is hard.""")
