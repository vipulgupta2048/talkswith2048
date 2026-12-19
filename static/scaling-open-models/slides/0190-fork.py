"""Slide #fork. Generated once from the deck spec; edit this file directly from now on."""
from lib import *

ID = "fork"
ACT = 4
APPENDIX = False
R = 92.37
S_VALS = 'Vals.ai Terminal-Bench 4.1, updated 17 Dec 2026, mini-SWE-agent harness'
S_OR = 'OpenRouter, State of AI 2026'
S_DS = 'api-docs.deepseek.com pricing, DeepSeek V4.1 Flash 1214; USD/INR 92.37 (tradingeconomics, 18 Dec 2026)'
S_CC = 'commandcode.ai/pricing and docs, read 18 Dec 2026'
EST = 'Estimate: list prices, USD/INR 92.37, a 2M-token agent task (1.9M cached, 78K fresh, 22K out) per arXiv 2604.22750'

SLIDE = kslide(ID, "The fork", "01 Subsidy", "", khead('Where do token prices go next?', 'nobody knows, and both roads are steep', size=72) + """
<svg class="ab fk" width="1664" height="340" viewBox="0 0 1664 340" style="left:128px;top:445px" aria-hidden="true">
  <path d="M3 170 L520 170" stroke="#f2f1ee" stroke-width="6" fill="none" pathLength="1" data-a="draw" style="--i:2"/>
  <path d="M520 170 C760 170, 820 10, 1180 10" stroke="#ff4d6d" stroke-width="8" fill="none" pathLength="1" data-a="draw" style="--i:5"/>
  <path d="M520 170 C760 170, 820 330, 1180 330" stroke="#3ddc84" stroke-width="8" fill="none" pathLength="1" data-a="draw" style="--i:7"/>
  <circle cx="520" cy="170" r="16" fill="#615ced"/>
  <text x="20" y="140" fill="#b9b8c9" font-family="Roboto Mono" font-size="28">today: subsidised</text>
</svg>
<div class="ab fk-l fk-up" data-a="right" style="--i:6;left:1340px;top:386px;width:440px"><b>Subsidies end</b><span>heavy users pay API prices: 13x to 70x today\u2019s plan</span></div>
<div class="ab fk-l fk-dn" data-a="right" style="--i:8;left:1340px;top:706px;width:440px"><b>Prices keep falling</b><span>~10x cheaper a year (a16z), 9x to 900x by task (Epoch AI)</span></div>
""" + src('Upbound, Jul 2026 \u00b7 SemiAnalysis via Tom\u2019s Guide, Jun 2026 \u00b7 a16z "LLMflation", Nov 2024 \u00b7 Epoch AI inference price trends, Mar 2025'), """The uncertainty slide. Either GPUs and tokens get expensive as subsidies end, or they get much cheaper. Say: we do not know. Then: here is what you can control.""", glow='orange')
