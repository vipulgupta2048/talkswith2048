"""Slide #act3. Chapter 04 title: Qwen. The Qwen mark and the Qwen coder capybara carry the chapter's identity."""
from lib import *
from pathlib import Path

ID = "act3"
ACT = 2
APPENDIX = False

# the Qwen mark, inline so its back plate can turn slowly behind the white mark (ids made unique for this slide)
_svg = (Path(__file__).resolve().parent.parent / 'img/qwen/qwen-mark.svg').read_text()
_svg = _svg.replace('id="qwg"', 'id="qwg-act3"').replace('url(#qwg)', 'url(#qwg-act3)')
_plate, _white = _svg.split('<path', 2)[1:3]
MARK = (f'<svg class="q-big" viewBox="0 0 100 100" width="560" height="560" aria-hidden="true">'
        f'{_svg.split("<defs>")[1].split("</defs>")[0].join(["<defs>", "</defs>"])}'
        f'<g class="q-plate"><path{_plate}</g><path{_white.split("</svg>")[0]}</svg>')

SLIDE = ksect(ID,
    act='04 Qwen',
    num='04',
    title='Meet Qwen.',
    sub='// one family, from a phone to a datacentre',
    motion=('zoom', 'data-a="blur"', 'fade'),
    glow='violet',
    notes="""CHAPTER 04, Qwen. Slow, cinematic motion. The mark on the right is Qwen's logo, the capybara is Qwen's mascot (here in its coder headband).
Line: "Most of you have used a Qwen model without knowing it. Let me introduce the family." """)
SLIDE.inner += (f'<div class="ab q-art" data-a="zoom" style="--i:1;left:1170px;top:170px;width:560px;height:560px">{MARK}</div>\n'
                '<img class="ab q-capy" data-overlay data-a="pop" style="--i:6;left:1500px;top:560px" src="img/qwen/capybara-coder.png" '
                'width="260" height="260" alt="The Qwen capybara mascot coding at a laptop">\n')
