"""Slide #qwen-card. Qwen4, the newest generation: the closed flagship and the first open Qwen4 model, side by side.
Each grid is 100 cells = all the weights; the lit cells are the share that works on each token."""
from lib import *

ID = "qwen-card"
ACT = 2
APPENDIX = False

QW = ('<div class="ab qw-lock" data-a="fade" style="--i:1;right:128px;top:82px;display:flex;align-items:center;gap:14px">'
      '<img src="img/qwen/qwen-mark.svg" width="52" height="52" alt="Qwen logo">'
      '<span style="font-weight:800;font-size:34px;letter-spacing:-.5px;color:#f2f1ee">Qwen</span></div>\n')


def grid(lit, base):
    cells = ''.join(f'<i class="{"on" if k < lit else ""}" style="--i:{base + k // 10}"></i>' for k in range(100))
    return f'<div class="q4-grid">{cells}</div>'


def panel(x, i, name, date, lit, share, total, chips, tone):
    ch = ''.join(f'<span>{c}</span>' for c in chips)
    return (f'<div class="ab q4-p q4-{tone}" data-a="rise" style="--i:{i};left:{x}px;top:330px;width:812px">'
            f'<p class="q4-date">{date}</p><h3>{name}</h3>'
            f'<div class="q4-row">{grid(lit, i + 2)}<div class="q4-facts"><p class="q4-big">{share}</p>'
            f'<p class="q4-sub">{total}</p></div></div><p class="q4-chips">{ch}</p></div>\n')


SLIDE = kslide(ID, "Qwen4", "04 Qwen", "",
    QW + khead('Qwen4: the newest generation', size=72)
    + panel(128, 2, 'Qwen4-Max', '16 Nov 2026 · API', 3, '3%', 'of 2.4T weights work per token (71B)',
            ['1M context', 'native vision', 'closed weights'], 'max')
    + panel(980, 4, 'Qwen4-35B-A3B', '4 Dec 2026 · open weights', 9, '~9%', 'of 35B weights work per token (~3B)',
            ['1M context', 'text, image, video', 'Apache 2.0'], 'open')
    + src('Alibaba Cloud press release, 16 Nov 2026 (Qwen4-Max) · huggingface.co/Qwen/Qwen4-35B-A3B model card, Dec 2026'),
    """Two Qwen4 models are out. Each grid is all of the model's weights; the lit cells are the share that does the work for each token.
Qwen4-Max: 2.4 trillion weights, 71 billion active, about 3 percent. Closed, on the API since 16 November.
Qwen4-35B-A3B: the first Qwen4 you can download, 4 December, Apache 2.0. 35B weights, about 3B active, so it runs on a laptop. Both read a million tokens. The model card says the rest of the open Qwen4 series is on its way.""")
