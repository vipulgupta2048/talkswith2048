"""Slide #q-tiers. Two ways to use Qwen: download the open weights, or call the API tiers on Alibaba Cloud Model Studio."""
from lib import *

ID = "q-tiers"
ACT = 2
APPENDIX = False

QW = ('<div class="ab qw-lock" data-a="fade" style="--i:1;right:128px;top:82px;display:flex;align-items:center;gap:14px">'
      '<img src="img/qwen/qwen-mark.svg" width="52" height="52" alt="Qwen logo">'
      '<span style="font-weight:800;font-size:34px;letter-spacing:-.5px;color:#f2f1ee">Qwen</span></div>\n')

RUN = ['transformers', 'vLLM', 'SGLang', 'llama.cpp', 'Ollama', 'MLX']
TIERS = [('Max', 'qwen4-max', 'reasoning, code'), ('Plus', 'qwen3.7-plus', 'balanced'),
         ('Flash', 'qwen3.8-flash', 'fast, low cost')]
run = ''.join(f'<span data-a="pop" style="--i:{6 + k}">{r}</span>' for k, r in enumerate(RUN))
tiers = ''.join(f'<div class="qt-tier qt-{t.lower()}" data-a="left" style="--i:{7 + k}"><b>{t}</b><code>{m}</code><span>{d}</span></div>'
                for k, (t, m, d) in enumerate(TIERS))
DL = ('<svg viewBox="0 0 24 24" width="64" height="64" aria-hidden="true"><path d="M12 3v12m0 0-5-5m5 5 5-5M4 19h16" fill="none" '
      'stroke="#8d89f7" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')
API = ('<svg viewBox="0 0 24 24" width="64" height="64" aria-hidden="true"><path d="M8 7 3 12l5 5M16 7l5 5-5 5M14 4l-4 16" fill="none" '
       'stroke="#8d89f7" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')

SLIDE = kslide(ID, "Two ways in", "04 Qwen", "",
    QW + khead('Two ways in: download it, or call it', size=72)
    + '<img class="ab qt-hub" data-a="zoom" style="--i:2;left:912px;top:300px" src="img/qwen/qwen-mark.svg" width="96" height="96" alt="Qwen logo">\n'
    + '<svg class="ab qt-fork" width="1920" height="1080" viewBox="0 0 1920 1080" style="left:0;top:0" aria-hidden="true">'
      '<path d="M920 360 C 760 360 504 360 504 420" pathLength="1" data-a="draw" style="--i:3"/>'
      '<path d="M1000 360 C 1160 360 1416 360 1416 420" pathLength="1" data-a="draw" style="--i:3"/></svg>\n'
    + f'<div class="ab qt-card" data-a="rise" style="--i:4;left:128px;top:430px;width:752px">'
      f'<div class="qt-h">{DL}<div><h3>Open weights</h3><p>Hugging Face · ModelScope</p></div></div>'
      f'<p class="qt-run">{run}</p><p class="qt-foot">Apache 2.0 on most · your hardware, your data</p></div>\n'
    + f'<div class="ab qt-card qt-api" data-a="rise" style="--i:5;left:1040px;top:430px;width:752px">'
      f'<div class="qt-h">{API}<div><h3>API tiers</h3><p>Alibaba Cloud Model Studio</p></div></div>'
      f'{tiers}<p class="qt-foot">OpenAI and Anthropic compatible</p></div>\n'
    + src('alibabacloud.com/help/en/model-studio/models and newly-released-models, read 19 Dec 2026 · huggingface.co/Qwen/Qwen4-35B-A3B'),
    """Two doors. Left: download the weights from Hugging Face or ModelScope and run them anywhere: transformers, vLLM, SGLang, llama.cpp, Ollama, MLX. Most are Apache 2.0.
Right: call the API on Alibaba Cloud Model Studio. Three tiers today: Max (qwen4-max) for hard reasoning and coding, Plus (qwen3.7-plus) balanced, Flash (qwen3.8-flash) fast and cheap.
qwen4-max speaks both the OpenAI and the Anthropic API formats, so existing tools plug in.""")
