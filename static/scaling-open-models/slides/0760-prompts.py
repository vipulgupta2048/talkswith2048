"""Slide #prompts. Generated once from the deck spec; edit this file directly from now on."""
from lib import *

ID = "prompts"
ACT = 5
APPENDIX = False
R = 92.37
S_VALS = 'Vals.ai Terminal-Bench 4.1, updated 17 Dec 2026, mini-SWE-agent harness'
S_OR = 'OpenRouter, State of AI 2026'
S_DS = 'api-docs.deepseek.com pricing, DeepSeek V4.1 Flash 1214; USD/INR 92.37 (tradingeconomics, 18 Dec 2026)'
S_CC = 'commandcode.ai/pricing and docs, read 18 Dec 2026'
EST = 'Estimate: list prices, USD/INR 92.37, a 2M-token agent task (1.9M cached, 78K fresh, 22K out) per arXiv 2604.22750'

APPENDIX = True
P = [('Demo 1 \u00b7 cmd -m deepseek/deepseek-v4.1-flash --effort high', 'The tests are failing. Run them, find the bug in the source code (not in the tests), fix it, and run the tests again to show they pass.'),
     ('Demo 1 backup', 'Write a script that finds duplicate files in a folder and prints them in groups, with a test.')]
pr = ''.join(f'<div class="kprompt" data-a="rise" style="--i:{k + 2}"><b>{esc(a)}</b><p>{esc(b)}</p></div>' for k, (a, b) in enumerate(P))
SLIDE = kslide(ID, "Demo prompts", "Appendix", "", khead('Demo prompts, copy and paste', size=72) + f'<div class="ab kdemo-r" style="left:128px;top:320px;width:1664px">{pr}</div>\n' + src('Demo 1 tested on Vipul\u2019s Mac, 18 Dec 2026'), """Cheat sheet for the demos. """, glow='green')
