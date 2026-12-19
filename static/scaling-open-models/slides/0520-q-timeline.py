"""Slide #q-timeline. Qwen's generations on one axis, Qwen4 at the end."""
from lib import *

ID = "q-timeline"
ACT = 2
APPENDIX = False

QW = ('<div class="ab qw-lock" data-a="fade" style="--i:1;right:128px;top:82px;display:flex;align-items:center;gap:14px">'
      '<img src="img/qwen/qwen-mark.svg" width="52" height="52" alt="Qwen logo">'
      '<span style="font-weight:800;font-size:34px;letter-spacing:-.5px;color:#f2f1ee">Qwen</span></div>\n')

GENS = [('Sep 2023', 'Qwen', '1.8B to 72B'), ('Jun 2024', 'Qwen2', 'Apache 2.0 arrives'),
        ('Sep 2024', 'Qwen2.5', '0.5B to 72B'), ('Apr 2025', 'Qwen3', '0.6B to 235B'),
        ('Feb 2026', 'Qwen3.5', '397B-A17B open'), ('Aug 2026', 'Qwen3.8', '2.4T, open'),
        ('Nov 2026', 'Qwen4', 'Max + 35B-A3B')]
n = len(GENS)
W = 1664 // n          # 237 px per column
out = '<div class="ab qt-axis" data-a="grow" style="--i:2;left:128px;top:538px;width:1664px"></div>\n'
for k, (when, name, what) in enumerate(GENS):
    x = 128 + k * W
    last = k == n - 1
    dot = ('<img class="qt-mark" src="img/qwen/qwen-mark.svg" width="72" height="72" alt="">' if last else '<i></i>')
    out += (f'<div class="ab qt-gen{" qt-now" if last else ""}" data-a="rise" style="--i:{k + 3};left:{x}px;top:384px;width:{W - 12}px">'
            f'<p class="qt-when">{when}</p>{dot}<h3>{name}</h3><p class="qt-what">{what}</p></div>\n')

SLIDE = kslide(ID, "Qwen timeline", "04 Qwen", "",
    QW + khead('A new generation every few months', size=72) + out
    + src('en.wikipedia.org/wiki/Qwen (release dates and sizes) · Alibaba Cloud press release, 16 Nov 2026 (Qwen4-Max) · huggingface.co/Qwen/Qwen4-35B-A3B'),
    """Three years, seven generations. Qwen2 was when most sizes moved to Apache 2.0. Qwen3 (April 2025) spans 0.6B to 235B.
Qwen3.5 in February 2026, Qwen3.8 in August with 2.4T open weights, and Qwen4 now: Qwen4-Max on 16 November (closed), Qwen4-35B-A3B on 4 December (open).""")
