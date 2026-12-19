"""Slide #meme-scheme. Generated once from the deck spec; edit this file directly from now on."""
from lib import *

ID = "meme-scheme"
ACT = 4
APPENDIX = False

# Hand-placed print (not meme_slide2): smaller so the polaroid clears the handle, and the caption runs as one line
# in the strip above the two faces instead of the template's two-line box that crossed the right man's face.
_file, _nw, _nh, _ = MEME_TPL['scheme-nahi']
_w = 1091
_h = round(_w * _nh / _nw)
_left = (1920 - (_w + 28)) // 2
_top = 197
_fig = (f'<figure class="print kmeme" style="--r:-1.2deg;--p:0;--d:0ms;left:{_left}px;top:{_top}px;width:{_w + 28}px">'
        f'<div class="mwrap" style="height:{_h}px"><img src="img/memes/templates/{_file}" width="{_nw}" height="{_nh}" alt="">'
        f'<span class="mcap m-imp" style="left:2%;top:1%;width:96%;height:12%;font-size:3.5cqw;rotate:0deg">Frontier pricing, after the subsidy ends</span>'
        f'</div><figcaption></figcaption></figure>\n')

SLIDE = slide(ID, 'Scheme', chrome('01 Subsidy', 'T+40:03') + kbg() + _fig, """Meme beat.""", 'kit')
