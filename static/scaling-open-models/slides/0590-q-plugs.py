"""Slide #q-plugs. New in 2026: where Qwen plugs in, in daily life, in developer tools and on your own machine."""
from lib import *

ID = "q-plugs"
ACT = 2
APPENDIX = False

QW = ('<div class="ab qw-lock" data-a="fade" style="--i:1;right:128px;top:82px;display:flex;align-items:center;gap:14px">'
      '<img src="img/qwen/qwen-mark.svg" width="52" height="52" alt="Qwen logo">'
      '<span style="font-weight:800;font-size:34px;letter-spacing:-.5px;color:#f2f1ee">Qwen</span></div>\n')

S = 'fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
COLS = [
    ('In daily life', 'Qwen app, Jan 2026', f'<rect x="7" y="2.5" width="10" height="19" rx="2.5" {S}/><path d="M11 18.5h2" {S}/>',
     ['Taobao', 'Alipay', 'Fliggy', 'Amap', 'Taobao Instant Commerce']),
    ('In your tools', 'one API, two formats', f'<path d="M8 7 3 12l5 5M16 7l5 5-5 5" {S}/>',
     ['OpenAI format', 'Anthropic format', 'OpenRouter', 'Together AI', 'Qwen Code']),
    ('On your machine', 'Qwen4-35B-A3B runs in', f'<rect x="3" y="4" width="18" height="12" rx="2" {S}/><path d="M8 20h8M12 16v4" {S}/>',
     ['transformers', 'vLLM', 'SGLang', 'llama.cpp', 'Ollama', 'MLX', 'Docker Model Runner']),
]
cols = ''
for k, (h, sub, icon, chips) in enumerate(COLS):
    x = 128 + k * 568
    ch = ''.join(f'<span data-a="pop" style="--i:{5 + k * 2 + j * .5}">{c}</span>' for j, c in enumerate(chips))
    cols += (f'<div class="ab qg-col" data-a="rise" style="--i:{2 + k};left:{x}px;top:330px;width:528px">'
             f'<div class="qg-h"><div class="qg-ic"><svg viewBox="0 0 24 24" width="52" height="52" aria-hidden="true">{icon}</svg></div>'
             f'<div><h3>{h}</h3><p>{sub}</p></div></div><p class="qg-chips">{ch}</p></div>\n')

SLIDE = kslide(ID, "Qwen plugs in", "04 Qwen", "",
    QW + khead('New in 2026: Qwen plugs in everywhere', size=72)
    + cols
    + src('Alibaba Group, 15 Jan 2026 (Qwen app) · Model Studio newly released models, qwen4-max · together.ai and openrouter.ai Qwen4-Max model pages · hub.docker.com/r/ai/qwen4 · huggingface.co/Qwen/Qwen4-35B-A3B'),
    """Three kinds of integration this year.
Daily life: since January the Qwen app does tasks inside Alibaba's own apps: Taobao shopping, Alipay payments, Fliggy travel, Amap maps, Taobao Instant Commerce delivery.
Developer tools: qwen4-max speaks both the OpenAI and the Anthropic API formats, so tools built for either just work. Also on OpenRouter and Together AI, and in Qwen Code.
Your machine: Qwen4-35B-A3B runs in transformers, vLLM, SGLang, llama.cpp, Ollama, MLX and Docker Model Runner.""")
