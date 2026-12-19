"""Slide #q-name. Reading a Qwen model name: Qwen4-35B-A3B, part by part."""
from lib import *

ID = "q-name"
ACT = 2
APPENDIX = False

QW = ('<div class="ab qw-lock" data-a="fade" style="--i:1;right:128px;top:82px;display:flex;align-items:center;gap:14px">'
      '<img src="img/qwen/qwen-mark.svg" width="52" height="52" alt="Qwen logo">'
      '<span style="font-weight:800;font-size:34px;letter-spacing:-.5px;color:#f2f1ee">Qwen</span></div>\n')

# (text, colour class, card title, card line)
PARTS = [('Qwen', 'c1', 'the family', 'models from Alibaba Cloud’s Qwen team'),
         ('4', 'c2', 'the generation', 'fourth major release, out Nov and Dec 2026'),
         ('35B', 'c3', 'total size', '35 billion in the main model, plus a 20B lookup table'),
         ('A3B', 'c4', 'active size', 'about 3 billion do the work for each token')]

name = ''.join(f'<span class="{c}" data-a="pop" style="--i:{2 + k}">{t}</span>' + ('<b>-</b>' if k in (1, 2) else '')
               for k, (t, c, _, _) in enumerate(PARTS))
cards = ''.join(f'<div class="qn-card {c}" data-a="rise" style="--i:{7 + k}"><p class="qn-tag">{t}</p>'
                f'<p class="qn-t">{title}</p><p class="qn-l">{line}</p></div>'
                for k, (t, c, title, line) in enumerate(PARTS))

SLIDE = kslide(ID, "Reading the name", "04 Qwen", "",
    QW + khead('How to read a model name', size=72)
    + f'<p class="ab qn-name" style="left:128px;top:330px;width:1664px">{name}</p>\n'
    + f'<div class="ab qn-cards" style="left:128px;top:560px;width:1664px">{cards}</div>\n'
    + '<p class="ab qn-foot mono" data-a="fade" style="--i:12;left:128px;top:820px;width:1664px">35B in the model, 3B per token: that gap is what “mixture of experts” means.</p>\n'
    + src('huggingface.co/Qwen/Qwen4-35B-A3B model card (35B total, about 3B active per token), Dec 2026 · Alibaba Cloud press release, 16 Nov 2026'),
    """Decode the name once and every model page makes sense. Qwen is the family. 4 is the generation. 35B is everything stored, which is why the download is big. A3B means active 3B: only about three billion parameters work on each token, which is why it runs fast on a laptop. Same pattern elsewhere: a bigger total number means more memory, a bigger A number means more compute per token.""")
