"""Slide #meme-disaster. Generated once from the deck spec; edit this file directly from now on."""
from lib import *

ID = "meme-disaster"
ACT = 2
APPENDIX = False

QW = ('<div class="ab qw-lock" data-a="fade" style="--i:1;right:128px;top:82px;display:flex;align-items:center;gap:14px">'
      '<img src="img/qwen/qwen-mark.svg" width="52" height="52" alt="Qwen logo">'
      '<span style="font-weight:800;font-size:34px;letter-spacing:-.5px;color:#f2f1ee">Qwen</span></div>\n')

SLIDE = meme_slide2(ID,
    tc='T+24:45',
    title='Disaster girl',
    act='04 Qwen',
    tpl='disaster-girl',
    caps=['ollama run qwen4 on a 16&nbsp;GB laptop', 'Chrome tabs: 0'],
    cap='',
    maxh=620,
    notes="""Meme beat right after the demo.""")
SLIDE.inner += QW
