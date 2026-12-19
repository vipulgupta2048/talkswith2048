"""Slide #install. Generated once from the deck spec; edit this file directly from now on."""
from lib import *

ID = "install"
ACT = 2
APPENDIX = False

QW = ('<div class="ab qw-lock" data-a="fade" style="--i:1;right:128px;top:82px;display:flex;align-items:center;gap:14px">'
      '<img src="img/qwen/qwen-mark.svg" width="52" height="52" alt="Qwen logo">'
      '<span style="font-weight:800;font-size:34px;letter-spacing:-.5px;color:#f2f1ee">Qwen</span></div>\n')
R = 92.37
S_VALS = 'Vals.ai Terminal-Bench 4.1, updated 17 Dec 2026, mini-SWE-agent harness'
S_OR = 'OpenRouter, State of AI 2026'
S_DS = 'api-docs.deepseek.com pricing, DeepSeek V4.1 Flash 1214; USD/INR 92.37 (tradingeconomics, 18 Dec 2026)'
S_CC = 'commandcode.ai/pricing and docs, read 18 Dec 2026'
EST = 'Estimate: list prices, USD/INR 92.37, a 2M-token agent task (1.9M cached, 78K fresh, 22K out) per arXiv 2604.22750'

SLIDE = kslide(ID, "Install", "04 Qwen", "", khead('Two commands to a local model', size=72) +
  kterm(['# Ollama 0.40.21 or newer, about 37 GB', '$ ollama run qwen4:35b-a3b', '', '# or LM Studio CLI, about 22 GB', '$ lms get qwen/qwen4-35b-a3b', '$ lms load qwen/qwen4-35b-a3b'], 128, 360, 1664, 'zsh', i=2, size=40)
  + src('ollama.com/library/qwen4 \u00b7 lmstudio.ai model page qwen/qwen4-35b-a3b'), """Pull before the talk. Venue Wi-Fi will not download 37 GB.""", glow='green')
SLIDE.inner += QW
