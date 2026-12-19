"""Slide #try. Generated once from the deck spec; edit this file directly from now on."""
from lib import *

ID = "try"
ACT = 5
APPENDIX = False
R = 92.37
S_VALS = 'Vals.ai Terminal-Bench 4.1, updated 17 Dec 2026, mini-SWE-agent harness'
S_OR = 'OpenRouter, State of AI 2026'
S_DS = 'api-docs.deepseek.com pricing, DeepSeek V4.1 Flash 1214; USD/INR 92.37 (tradingeconomics, 18 Dec 2026)'
S_CC = 'commandcode.ai/pricing and docs, read 18 Dec 2026'
EST = 'Estimate: list prices, USD/INR 92.37, a 2M-token agent task (1.9M cached, 78K fresh, 22K out) per arXiv 2604.22750'

SLIDE = kslide(ID, "Try it today", "Outro", "", khead('Try it today', size=84) +
  kterm(['# a local model, free, private', '$ ollama run qwen4:35b-a3b', '', '# open models with a harness', '# commandcode.ai  \u00b7  Go $1 (\u20b992)  \u00b7  GOAT $10 (\u20b9924) a month, plus fee', '', '# the demo prompts: last slide of this deck'], 128, 330, 1664, 'tonight.sh', i=2, size=38), """Leave this up during questions.""", glow='green')
