"""Slide #ram. Generated once from the deck spec; edit this file directly from now on."""
from lib import *

ID = "ram"
ACT = 2
APPENDIX = False

QW = ('<div class="ab qw-lock" data-a="fade" style="--i:1;right:128px;top:82px;display:flex;align-items:center;gap:14px">'
      '<img src="img/qwen/qwen-mark.svg" width="52" height="52" alt="Qwen logo">'
      '<span style="font-weight:800;font-size:34px;letter-spacing:-.5px;color:#f2f1ee">Qwen</span></div>\n')

SLIDE = kbars(ID,
    tc='T+21:17',
    title='RAM',
    act='04 Qwen',
    head='The catch is RAM',
    rows=[('Typical laptop', 16, '16 GB', 'closed', 'not enough'), ('LM Studio minimum', 22, '22 GB', 'warn', 'per LM Studio'), ('In use, 4-bit (LM Studio)', 31, '~31 GB', 'warn', 'reported'), ('Ollama Q4_K_M download', 37, '37 GB', 'red', 'qwen4:35b-a3b')],
    source='LM Studio model page · ollama.com/library/qwen4 · Geeky Gadgets, 11 Dec 2026',
    top=409,
    wbar=860,
    notes="""This is why your laptop sounds like a jet.""")
SLIDE.inner += QW
