"""Slide #sources. Generated once from the deck spec; edit this file directly from now on."""
from lib import *

ID = "sources"
ACT = 5
APPENDIX = False
R = 92.37
S_VALS = 'Vals.ai Terminal-Bench 4.1, updated 17 Dec 2026, mini-SWE-agent harness'
S_OR = 'OpenRouter, State of AI 2026'
S_DS = 'api-docs.deepseek.com pricing, DeepSeek V4.1 Flash 1214; USD/INR 92.37 (tradingeconomics, 18 Dec 2026)'
S_CC = 'commandcode.ai/pricing and docs, read 18 Dec 2026'
EST = 'Estimate: list prices, USD/INR 92.37, a 2M-token agent task (1.9M cached, 78K fresh, 22K out) per arXiv 2604.22750'

APPENDIX = True
ITEMS = [
 'Vals.ai Terminal-Bench 4.1 (17 Dec 2026) and SWE-bench Verified (1 Sep 2026)',
 'OpenRouter State of AI 2026 \u00b7 composio.dev/bench harness compare (15 Oct 2026)',
 'Artificial Analysis Coding Agent Index via AlphaSignal (16 Dec) and AI Weekly (10 Dec 2026)',
 'Akita on Rails (22 Aug 2026) \u00b7 Digital Applied (Aug, Nov 2026)',
 'arXiv 2604.22750 agent token use \u00b7 docs.sarvam.ai pricing (19 Dec 2026) \u00b7 commandcode.ai model prices (19 Dec 2026)',
 'DeepSeek, Anthropic, OpenAI API pricing \u00b7 commandcode.ai pricing and docs (18 Dec 2026)',
 'Qwen: HF model cards, huggingface.co/blog/qwen4, Alibaba Cloud press room and Model Studio docs, qwenlm.github.io, arXiv 2601.04720, 2608.30320 \u00b7 Docker Hub ai/qwen4',
 'commandcode.ai docs: /design, taste, model prices \u00b7 Command Code blog (May 2026) \u00b7 vLLM tool calling docs \u00b7 LM Studio \u00b7 Ollama',
 'Sarvam Token Factory via MarkTechPost \u00b7 Cursor Start via TechCrunch \u00b7 The Dialogue \u00b7 Activate',
 'SemiAnalysis via Tom\u2019s Guide \u00b7 Upbound \u00b7 Epoch AI \u00b7 a16z \u00b7 BleepingComputer \u00b7 The New Stack \u00b7 The Next Web',
 'USD/INR 92.37 (tradingeconomics, 18 Dec 2026). All rupee costs are estimates at list prices.',
]
li = ''.join(f'<li data-a="fade" style="--i:{k + 1}">{t}</li>' for k, t in enumerate(ITEMS))
SLIDE = kslide(ID, "Sources", "Appendix", "", khead('Sources', size=72) + f'<ul class="ab srcs" style="left:128px;top:330px;width:1664px">{li}</ul>\n', """Full links are in the working notes and README.""")
