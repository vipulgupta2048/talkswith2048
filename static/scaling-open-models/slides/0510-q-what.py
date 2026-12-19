"""Slide #q-what. What Qwen is, in four numbers, beside its mascot."""
from lib import *

ID = "q-what"
ACT = 2
APPENDIX = False

QW = ('<div class="ab qw-lock" data-a="fade" style="--i:1;right:128px;top:82px;display:flex;align-items:center;gap:14px">'
      '<img src="img/qwen/qwen-mark.svg" width="52" height="52" alt="Qwen logo">'
      '<span style="font-weight:800;font-size:34px;letter-spacing:-.5px;color:#f2f1ee">Qwen</span></div>\n')

STATS = [('2023', 'first release'), ('Apache&nbsp;2.0', 'on most open weights'),
         ('119', 'languages in Qwen3'), ('150K+', 'derivatives on Hugging Face')]
tiles = ''
for k, (big, lab) in enumerate(STATS):
    x = 720 + (k % 2) * 556
    y = 360 + (k // 2) * 264
    tiles += (f'<div class="ab qs-tile" data-a="rise" style="--i:{k + 3};left:{x}px;top:{y}px;width:516px">'
              f'<p class="qs-big">{big}</p><p class="qs-lab">{lab}</p></div>\n')

SLIDE = kslide(ID, "What is Qwen", "04 Qwen", "",
    QW + khead('What is Qwen?', 'Alibaba Cloud’s model family, made by the Qwen team', size=72)
    + '<div class="ab qs-capy" data-a="zoom" style="--i:2;left:128px;top:388px">'
      '<img src="img/qwen/capybara-coder.png" width="460" height="460" alt="The Qwen capybara mascot, coding">'
      '<img class="qs-mark" src="img/qwen/qwen-mark.svg" width="110" height="110" alt=""></div>\n'
    + tiles
    + src('en.wikipedia.org/wiki/Qwen (releases, licences, 119 languages) · Hugging Face State of Open Models via The Next Web, Aug 2026 (151K derivatives), read 19 Dec 2026'),
    """Qwen is Alibaba Cloud's family of language and multimodal models, made by the Qwen team. First beta in April 2023, public in September 2023.
Most open models ship under Apache 2.0 on Hugging Face and ModelScope. Qwen3 was trained on 119 languages and dialects. Hugging Face lists over 200,000 variations built on Qwen.
The capybara is the mascot: you will see it again.""")
