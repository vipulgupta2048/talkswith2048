"""Slide #demo-1. Generated once from the deck spec; edit this file directly from now on."""
from lib import *

ID = "demo-1"
ACT = 2
APPENDIX = False

WHAT = 'Command Code fixes a failing test on DeepSeek V4.1 Flash, thinking high'
SETUP = '$ cmd -m deepseek/deepseek-v4.1-flash --effort high'
SHOW = ['Run the tests first: they fail', 'Paste the prompt, point at each tool call', 'Tests go green on screen', 'End on usage: about 27 paise for the whole fix']
PROMPTS = [('prompt', 'The tests are failing. Run them, find the bug in the source code (not in the tests), fix it, and run the tests again to show they pass.'), ('backup: build from scratch', 'Write a script that finds duplicate files in a folder and prints them in groups, with a test.'), ('crowd pleaser', 'Create a beautiful and fully functional Minesweeper clone in HTML/JS/CSS (all in one file).')]
TOP = 396  # both columns start here, clear of the TERMINAL DEMO title; everything ends above the source/handle zone

sh = ''.join(f'<li data-a="left" style="--i:{k + 4}">{x}</li>' for k, x in enumerate(SHOW))
pr = ''.join(f'<div class="kprompt" data-a="rise" style="--i:{k + 6}"><b>{esc(lab)}</b><p>{esc(t)}</p></div>'
             for k, (lab, t) in enumerate(PROMPTS))
SLIDE = kslide(ID, 'Demo 1', '03 Harness', 'T+15:42',
    '<p class="ab kdemo-n" data-a="stamp" style="--i:0">DEMO 1</p>\n'
    '<p class="ab kdemo-t" data-a="mask" style="--i:1">TERMINAL DEMO<i class="cur"></i></p>\n'
    f'<div class="ab kdemo-l" style="left:128px;top:{TOP - 7}px;width:720px"><h3 data-a="rise" style="--i:2">{WHAT}</h3>'
    f'<p class="mono kdsetup" data-a="fade" style="--i:3">{SETUP}</p><ul>{sh}</ul></div>\n'
    f'<div class="ab kdemo-r" style="left:900px;top:{TOP}px;width:892px">{pr}</div>\n',
    """DEMO 1, about 3 minutes, on the cart coupon repo. Tested on Vipul's Mac on 18 Dec with Command Code 1.98.0: 3 of 3 runs passed in 22 to 34 seconds, 93.7K input (79.1K cached), 774 output, 5 tool calls, about $0.0029 or 27 paise at list price. One transient API connection error seen in testing, so keep the recorded take open in a tab. Saturday is off-peak for DeepSeek.""", 'green', 'kdemo')
