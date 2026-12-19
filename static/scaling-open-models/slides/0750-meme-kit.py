"""Slide #meme-kit. Generated once from the deck spec; edit this file directly from now on."""
from lib import *

ID = "meme-kit"
ACT = 5
APPENDIX = False
R = 92.37
S_VALS = 'Vals.ai Terminal-Bench 4.1, updated 17 Dec 2026, mini-SWE-agent harness'
S_OR = 'OpenRouter, State of AI 2026'
S_DS = 'api-docs.deepseek.com pricing, DeepSeek V4.1 Flash 1214; USD/INR 92.37 (tradingeconomics, 18 Dec 2026)'
S_CC = 'commandcode.ai/pricing and docs, read 18 Dec 2026'
EST = 'Estimate: list prices, USD/INR 92.37, a 2M-token agent task (1.9M cached, 78K fresh, 22K out) per arXiv 2604.22750'

APPENDIX = True
names = list(MEME_TPL)
cells = ''
for k, n in enumerate(names):
    file, nw, nh, _ = MEME_TPL[n]
    cells += f'<figure class="mk-c" data-a="pop" style="--i:{k}"><img src="img/memes/templates/{file}" alt=""><figcaption>{n}</figcaption></figure>'
SLIDE = kslide(ID, "Meme kit", "Appendix", "", khead('The meme kit', 'meme("drake", ["top", "bottom"], left, top, width)', size=72) + f'<div class="ab mk" style="left:128px;top:390px;width:1664px">{cells}</div>\n', """The reusable meme library: templates in img/memes/templates, caption boxes in MEME_TPL in tools/lib.py.""")
